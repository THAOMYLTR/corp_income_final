"""[22/12] Code theo Instruction 22/12: CIC 30 ngày, nợ xấu 5 năm, Bad finance mới, 1b ưu tiên thực địa,
danh sách Cảnh báo pháp lý."""

import unittest
from datetime import date

from src.agents.calculator import cic_metrics, legal_checks
from src.agents.calculator import financial_metrics as fm

AS_OF = date(2026, 12, 22)
M = 1_000_000


def s10a(query_date="01/12/2026", **extra):
    data = {"report_type": "S10A", "query_date": query_date, "source_unit": "dong",
            "lenders": [{"name": "VCB", "short_term": 10 * M}],
            "monthly_balances_12m": [{"month": f"{m:02d}/2026", "balance": 10 * M} for m in range(1, 13)], **extra}
    return {"pass": "cic", "document": "cic.pdf", "data": data}


class Cic2212Test(unittest.TestCase):
    def test_30_days(self):
        ok = cic_metrics.compute([s10a("22/11/2026")], AS_OF, 1200 * M, "thuong_mai")     # 30 ngày
        old = cic_metrics.compute([s10a("21/11/2026")], AS_OF, 1200 * M, "thuong_mai")    # 31 ngày
        self.assertFalse(any("quá 1 tháng" in w for w in ok["warnings"]))
        self.assertTrue(any("quá 1 tháng" in w for w in old["warnings"]))

    def test_bad_debt_within_5_years_is_bad_bureau(self):
        three_years = cic_metrics.compute([s10a(bad_debt_5y=[{"lender": "VCB", "date": "01/2024"}])],
                                          AS_OF, 1200 * M, "thuong_mai")
        self.assertEqual(three_years["group"], "Bad bureau")
        self.assertIn("5 năm", three_years["group_reason"])


from testing.test_brd_1610 import GOOD_2024, GOOD_2025, fin   # dữ liệu mẫu BCTC chuẩn của bộ test


class BadFinance2212Test(unittest.TestCase):
    def test_vat_monthly_drop_is_bad_finance_and_printed_once(self):
        vat = [{"period_type": "month", "month": m, "year": 2026, "revenue": 50 * M} for m in range(1, 7)]
        r = fm.compute([fin("BCTC.pdf", [GOOD_2025, GOOD_2024]),
                        {"pass": "vat", "document": "VAT.pdf", "data": {"returns": vat}}], AS_OF)
        self.assertEqual(r["group"], "Bad finance")
        self.assertTrue(any("tờ khai VAT) giảm" in w for w in r["material_warnings"]))
        self.assertFalse(any("tờ khai VAT) giảm" in w for w in r["pl_warnings"]))     # đã có ở nhận xét 3b

    def test_instruction_bad_finance_has_no_tax_line(self):
        from src.agents.report_writer import load_guidance
        text = load_guidance()
        bad = text[text.index("- **Bad finance**"):text.index("- **Good finance**")]
        self.assertNotIn("Thuế Doanh nghiệp", bad)
        self.assertEqual(text.count("TH khác 20%"), 3)      # vẫn là cảnh báo ở mục 3 và 3b

    def test_tax_is_compared_with_exactly_20_percent(self):
        def flagged(lnst):
            year = dict(GOOD_2025, profit_before_tax=100_000 * M, profit_after_tax=lnst * M)
            r = fm.compute([fin("BCTC.pdf", [year])], AS_OF)
            return any("Thuế TNDN" in w for w in r["other_warnings"])
        self.assertFalse(flagged(80_000))       # 20,0%
        self.assertFalse(flagged(80_001))       # 19,999% → in 20,0%
        self.assertTrue(flagged(81_000))        # 19,0% (trước đây trong biên ±2)
        self.assertTrue(flagged(83_000))        # 17%

    def test_clean_statements_stay_good(self):
        self.assertEqual(fm.compute([fin("BCTC.pdf", [GOOD_2025, GOOD_2024])], AS_OF)["group"], "Good finance")


def rec(pass_name, doc_type, data, date_=None):
    data = dict(data, document_date=date_) if date_ else data
    return {"pass": pass_name, "source": "customer", "document": f"{doc_type}.pdf", "document_type": doc_type,
            "data": data}


class Legal2212Test(unittest.TestCase):
    def run_items(self, recs):
        return legal_checks.run_all_checks(recs, AS_OF)

    def test_field_report_ratio_first(self):
        recs = [rec("shareholders", "so_dang_ky_co_dong", {"members": [{"name": "Nguyễn Văn A", "ownership_pct": 60}]}),
                rec("shareholders", "bao_cao_thuc_dia", {"members": [{"name": "Nguyễn Văn A", "ownership_pct": 55}]})]
        members = self.run_items(recs)[2]["summary"]["members"]
        self.assertEqual(members[0]["ownership_pct"], 55.0)

    def test_ratio_mismatch_between_charter_register_and_field_report(self):
        recs = [rec("shareholders", "dieu_le", {"members": [{"name": "Nguyễn Văn A", "ownership_pct": 60},
                                                           {"name": "Trần B", "ownership_pct": 40}]}),
                rec("shareholders", "bao_cao_thuc_dia", {"members": [{"name": "Nguyễn Văn A", "ownership_pct": 55},
                                                                    {"name": "Trần B", "ownership_pct": 45}]})]
        codes = {f["code"] for f in self.run_items(recs)[2]["findings"]}
        self.assertIn("pct_mismatch", codes)

    def test_dkkd_member_list_is_not_compared(self):
        # ĐKKD CTCP chỉ in người đại diện → không coi là lệch danh sách thành viên
        recs = [rec("shareholders", "gcn_dkdn", {"members": [{"name": "Nguyễn Văn A"}]}),
                rec("shareholders", "dieu_le", {"members": [{"name": "Nguyễn Văn A", "ownership_pct": 60},
                                                           {"name": "Trần B", "ownership_pct": 40}]})]
        codes = {f["code"] for f in self.run_items(recs)[2]["findings"]}
        self.assertNotIn("member_mismatch", codes)

    def test_legal_warning_cell_only_lists_instruction_items(self):
        from src.utils.report.appendix_context import LEGAL_WARNING_CODES
        self.assertEqual(set(LEGAL_WARNING_CODES),
                         {"status_not_active", "site_not_operating", "tax_code_mismatch", "rep_changed_12m",
                          "transfer_12m", "borrower_new_member", "member_mismatch", "pct_mismatch",
                          "ownership_not_100"})


class Conclusion2212Test(unittest.TestCase):
    def test_good_corp_is_always_su_dung(self):
        from unittest import mock
        from src.agents import report_writer
        with mock.patch.object(report_writer, "call_llm", return_value={"quyet_dinh": "Sử dụng có điều kiện"}), \
             mock.patch.object(report_writer, "build_assessment_chain", return_value=None):
            answer, note = report_writer.assess_credit(object(), {}, "Good corp")
        self.assertEqual(answer["quyet_dinh"], "Sử dụng")
        self.assertIn("Good corp", note)

    def test_cells_follow_instruction(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        specs = (root / "src" / "templates" / "corp-income-cell-specs.md").read_text(encoding="utf-8")
        for cell in ("## TruSoChinh", "## NhaXuong", "## KhoHang"):
            block = specs[specs.index(cell):].split("\n## ")[0]
            self.assertNotIn("đi thuê /", block, cell)               # bỏ ghi đi thuê / sở hữu
        self.assertNotIn("**Tham khảo:**", specs)
        self.assertIn("Good corp → Sử dụng.", specs)


if __name__ == "__main__":
    unittest.main()
