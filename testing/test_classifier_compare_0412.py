"""[04/12] src/eval/classifier_compare.py — độ chính xác và chi phí phân loại của từng model."""

import csv
import tempfile
import types
import unittest
from pathlib import Path

from src.agents.supervisor import Supervisor
from src.config import Config
from src.eval.classifier_compare import compare_models, load_labels, make_label_template, summarize
from src.utils.sorting import sort_cases
from testing.test_sorting_3011 import BCTC, LEGAL


class FakeModel:
    """Trả lời theo tên file; ``wrong`` = các file trả sai; có khối suy nghĩ như model thật."""

    def __init__(self, answers, wrong=(), tokens=(1000, 200), reasoning=False):
        self.answers, self.wrong, self.tokens, self.reasoning = answers, set(wrong), tokens, reasoning
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        name = messages[1].content.split("Filename: ", 1)[1].split("\n", 1)[0]
        answer = "bao_cao_tai_chinh" if name in self.wrong else self.answers[name]
        text = '{"document_type": "%s", "confidence": 0.9, "reasoning": "x"}' % answer
        content = [{"type": "reasoning", "summary": []}, {"type": "text", "text": text}] if self.reasoning else text
        return types.SimpleNamespace(content=content, usage_metadata={"input_tokens": self.tokens[0],
                                                                      "output_tokens": self.tokens[1]})


class ClassifierCompareTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        raw = root / "raw" / "case_1"
        raw.mkdir(parents=True)
        (raw / "giay_dang_ky_kinh_doanh.txt").write_text(LEGAL, encoding="utf-8")
        (raw / "bao_cao_tai_chinh_2024.txt").write_text(BCTC, encoding="utf-8")
        (raw / "scan_0001.txt").write_text("Biên bản làm việc với khách hàng tại cửa hàng", encoding="utf-8")
        sort_cases(Supervisor(Config()), ["case_1"], root / "raw", root / "cases", root / "phan_loai")
        cls.labels_csv = make_label_template(root / "phan_loai", ["case_1"], root / "dap_an.csv")
        # người kiểm tra: scan_0001 là báo cáo khảo sát thực địa
        with cls.labels_csv.open(encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        for r in rows:
            if r["file"] == "scan_0001.txt":
                r["ma_loai_dung"] = "bao_cao_thuc_dia"
        with cls.labels_csv.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        cls.labels = load_labels(cls.labels_csv)
        truth = {r["file"]: r["ma_loai_dung"] for r in cls.labels}
        cls.good = FakeModel(truth, tokens=(1000, 300), reasoning=True)
        cls.cheap = FakeModel(truth, wrong={"scan_0001.txt"}, tokens=(1000, 100))
        cls.rows = compare_models({"sonnet": {"llm": cls.good, "gia_vao": 3.0, "gia_ra": 15.0},
                                   "glm": {"llm": cls.cheap, "gia_vao": 0.1, "gia_ra": 0.4}},
                                  cls.labels, runs=2)
        cls.summary = {s["model"]: s for s in summarize(cls.rows, cls.labels)}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_model_classifies_every_file_each_run(self):
        self.assertEqual(len(self.labels), 3)
        self.assertEqual((self.good.calls, self.cheap.calls), (6, 6))
        self.assertEqual(self.summary["sonnet"]["so_lan_goi"], 6)

    def test_accuracy(self):
        self.assertEqual(self.summary["sonnet"]["chinh_xac_loai"], 1.0)        # reasoning block ignored
        self.assertAlmostEqual(self.summary["glm"]["chinh_xac_loai"], 2 / 3, places=3)
        self.assertEqual(self.summary["glm"]["so_file_mo_ho"], 1)              # only scan_0001 is vague
        self.assertEqual(self.summary["glm"]["chinh_xac_file_mo_ho"], 0.0)
        self.assertEqual(self.summary["sonnet"]["on_dinh_giua_cac_lan"], 1.0)

    def test_cost_from_tokens_and_prices(self):
        # sonnet: 6 calls × (1000 × 3 + 300 × 15) / 1e6 = 6 × 0.0075
        self.assertAlmostEqual(self.summary["sonnet"]["chi_phi_tong"], 0.045, places=6)
        self.assertAlmostEqual(self.summary["sonnet"]["chi_phi_1000_file_moi_file"], 7.5, places=4)
        self.assertAlmostEqual(self.summary["sonnet"]["chi_phi_1000_file_pipeline"], 2.5, places=4)  # 1/3 vague
        self.assertEqual((self.summary["glm"]["token_vao_tb"], self.summary["glm"]["token_ra_tb"]), (1000, 100))

    def test_no_price_means_tokens_only_and_bad_labels_refused(self):
        rows = compare_models({"x": {"llm": self.cheap}}, self.labels[:1])
        self.assertIsNone(summarize(rows, self.labels)[0]["chi_phi_tong"])
        bad = Path(self.tmp.name) / "bad.csv"
        bad.write_text("case,file,file_goc,loai_may,ma_loai_dung,ghi_chu\nc,f,p,x,khong_co_loai_nay,\n",
                       encoding="utf-8-sig")
        with self.assertRaisesRegex(ValueError, "khong_co_loai_nay"):
            load_labels(bad)


if __name__ == "__main__":
    unittest.main()
