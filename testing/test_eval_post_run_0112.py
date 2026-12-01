"""[01/12] src/eval/post_run.py — eval báo cáo sau khi chạy (OCR, số liệu, công thức Instruction)."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.eval.post_run import FAIL, PASS, WARN, evaluate_cases, evaluate_run, vn_number
from src.utils.batch import save_run
from testing.test_corp_income_workflow import (GCN, FakeWriterChain, supervisor_with_fakes,
                                               write_dossier)

# Chữ "OCR" của hồ sơ CÓ các tên và số mà lượt trích xuất giả trả về (BCTC in theo triệu đồng).
DOSSIER = {
    "ho_so_phap_ly/GCN_DKDN_ABC.txt": (
        "GIẤY CHỨNG NHẬN ĐĂNG KÝ DOANH NGHIỆP\nCÔNG TY TNHH THƯƠNG MẠI ABC\nMã số doanh nghiệp: 0101234567\n"
        "Người đại diện theo pháp luật: Trần Thị B\nThành viên: Nguyễn Văn A 60%; Công ty CP Đầu tư XYZ 30%\n"),
    "ho_so_tai_chinh/BCTC_2025.txt": (
        "BẢNG CÂN ĐỐI KẾ TOÁN tại ngày 31/12/2025 Đơn vị tính: triệu đồng\n"
        "Tài sản ngắn hạn 100 30.000 28.000\nTài sản dài hạn 200 20.000\nTổng cộng tài sản 270 50.000 45.000\n"
        "Nợ phải trả 300 30.000 26.000\nNợ ngắn hạn 310 32.000 20.000\nVốn chủ sở hữu 400 20.000 19.000\n"
        "Tổng nguồn vốn 440 50.000 45.000\nDoanh thu thuần 70.000 100.000\nGiá vốn 60.000\nLợi nhuận gộp 10.000\n"
        "Lợi nhuận trước thuế 2.500\nLợi nhuận sau thuế 2.000 3.000\nKhấu hao 500\n"),
}


def make_run(root: Path) -> Path:
    from testing.test_corp_income_workflow import ANSWERS, FIN, MEMBERS, REP

    answers = {("GCN_DKDN_ABC.txt", "legal_basic"): GCN, ("GCN_DKDN_ABC.txt", "shareholders"): MEMBERS,
               ("GCN_DKDN_ABC.txt", "legal_rep"): REP, ("BCTC_2025.txt", "financial"): FIN}
    write_dossier(root / "case_x", DOSSIER)
    sup = supervisor_with_fakes([])
    sup.config.report_writer_llm = object()
    with mock.patch.dict(ANSWERS, answers, clear=True), \
            mock.patch("src.agents.report_writer.build_writer_chain", lambda llm: FakeWriterChain([])):
        result = sup.process([str(root / "case_x")], agent="CORP_INCOME_AGENT", loan_program="KHDN",
                             loan_date="13/10/2026", borrower_names=["Nguyễn Văn A"])
    return save_run(result, root / "logs" / "case_x_20261201_090000", "case_x")


class EvalPostRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.run_dir = make_run(cls.root)
        cls.rows = evaluate_run(cls.run_dir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def result(self, check):
        return [r["ket_qua"] for r in self.rows if r["kiem_tra"] == check]

    def test_vn_number(self):
        self.assertEqual((vn_number("45.000"), vn_number("1,40"), vn_number("-30,0%"), vn_number("—")),
                         (45000, 1.4, -0.3, None))

    def test_report_matches_ocr(self):
        self.assertEqual(self.result("Mã số thuế (1a)"), [PASS])
        self.assertEqual(self.result("Tên doanh nghiệp"), [PASS])
        self.assertEqual(self.result("Tỷ lệ góp vốn Nguyễn Văn A"), [PASS])
        self.assertEqual(self.result("total_assets năm 2025"), [PASS])
        self.assertEqual(self.result("current_liabilities năm 2025"), [PASS])
        row = next(r for r in self.rows if r["kiem_tra"] == "net_revenue năm 2025")
        self.assertIn("(trieu dong)", row["bao_cao"])                        # printed unit kept → matched in triệu

    def test_formulas_recomputed(self):
        for check in ("HSTT 2025 = TSNH / Nợ NH", "3b ROS 2025 = LNST / DTT",
                      "3b Tăng/giảm Doanh thu thuần = 2025 / 2024 − 1"):
            self.assertEqual(self.result(check), [PASS], check)
        self.assertNotIn(FAIL, [r["ket_qua"] for r in self.rows if r["nhom"].startswith(("B.", "C."))])
        self.assertTrue((self.run_dir / "eval_final_response_case_x.csv").is_file())

    def test_wrong_numbers_are_caught(self):
        bad = self.root / "logs" / "case_x_20261201_100000"
        bad.mkdir()
        for f in self.run_dir.iterdir():
            if f.is_file():
                (bad / f.name).write_bytes(f.read_bytes())
        (bad / "ocr").mkdir()
        for f in (self.run_dir / "ocr").iterdir():
            (bad / "ocr" / f.name).write_bytes(f.read_bytes())
        corp = json.loads((bad / "corp_income.json").read_text(encoding="utf-8"))
        corp["financials"]["years"]["2025"]["current_assets"] = 31_000e6          # data no longer matches OCR / report
        (bad / "corp_income.json").write_text(json.dumps(corp, ensure_ascii=False), encoding="utf-8")
        md = (bad / "final_response_case_x.md").read_text(encoding="utf-8").replace("<td>-30,0%</td>", "<td>-20,0%</td>")
        (bad / "final_response_case_x.md").write_text(md, encoding="utf-8")
        rows = {r["kiem_tra"]: r["ket_qua"] for r in evaluate_run(bad)}
        self.assertEqual(rows["current_assets năm 2025"], FAIL)
        self.assertEqual(rows["HSTT 2025 = TSNH / Nợ NH"], FAIL)
        self.assertEqual(rows["3b Tăng/giảm Doanh thu thuần = 2025 / 2024 − 1"], FAIL)

    def test_evaluate_cases_takes_the_latest_run(self):
        summary, details, covered = evaluate_cases(["case_x", "case_khong_co"], self.root / "logs")
        self.assertIn("do_phu", summary[0])
        self.assertTrue(covered and all(c["case"] == "case_x" for c in covered))
        self.assertTrue(summary[0]["thu_muc"].endswith(("case_x_20261201_090000", "case_x_20261201_100000")))
        self.assertIn("loi", summary[1])
        self.assertTrue(details and all(d["case"] == "case_x" for d in details))


class Coverage0112Test(unittest.TestCase):
    """[01/12] Độ phủ = thông tin ĐẠT / thông tin template cần và có trong hồ sơ."""

    @classmethod
    def setUpClass(cls):
        from src.eval.post_run import coverage_run

        cls.tmp = tempfile.TemporaryDirectory()
        cls.run_dir = make_run(Path(cls.tmp.name))
        cls.rows, cls.summary = coverage_run(cls.run_dir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_score_is_reproducible_from_the_rows(self):
        counted = [r for r in self.rows if r["co_trong_ho_so"] == "Có"]
        self.assertEqual(self.summary["so_thong_tin"], len(counted))
        self.assertAlmostEqual(self.summary["do_phu"], sum(r["diem"] for r in counted) / len(counted), places=4)
        self.assertEqual(self.summary["dat_nguong_95"], "Có" if self.summary["do_phu"] >= 0.95 else "Không")
        self.assertTrue((self.run_dir / "coverage_final_response_case_x.csv").is_file())

    def test_missing_in_dossier_is_not_counted(self):
        status = next(r for r in self.rows if r["thong_tin"].startswith("Tình trạng hoạt động"))
        self.assertEqual((status["co_trong_ho_so"], status["diem"]), ("Không", ""))      # no tra cứu in the dossier
        self.assertEqual(self.summary["4. Dư nợ TCTD"], "—")                               # no CIC

    def test_a_dropped_member_lowers_the_score(self):
        from src.eval.coverage import coverage
        from src.eval.post_run import load_run

        run = load_run(self.run_dir)
        run["md"] = "\n".join(l for l in run["md"].splitlines() if not l.startswith("| Công ty CP Đầu tư XYZ"))
        rows, summary = coverage(run, run["extractions"])
        row = next(r for r in rows if r["thong_tin"] == "1b Thành viên / ban lãnh đạo: Công ty CP Đầu tư XYZ")
        self.assertEqual((row["co_tren_bao_cao"], row["diem"]), ("Không", 0))
        self.assertLess(summary["do_phu"], self.summary["do_phu"])


if __name__ == "__main__":
    unittest.main()
