"""[10/12] CIC: dư nợ VND + USD (× 26.000); TSBĐ theo mã tài sản phân biệt; PAKD "lợi nhuận" = LNST;
Bad corp vẫn tính lợi tức / cổ tức tham khảo."""

import unittest
from datetime import date
from pathlib import Path

from src.agents.calculator import cic_metrics
from src.agents.extraction.cic_extraction import USD_VND_RATE, normalize_amounts
from src.utils.report.appendix_context import income_block

ROOT = Path(__file__).resolve().parents[1]


def cic_record(data):
    return {"pass": "cic", "document": "cic.pdf", "data": normalize_amounts(data)}


class UsdDebt1012Test(unittest.TestCase):
    def test_usd_added_to_vnd_in_million(self):
        data = {"report_type": "S10A", "query_date": "01/12/2026", "source_unit": "trieu dong",
                "lenders": [{"name": "Vietcombank", "currency": "VND", "short_term": 1000},
                            {"name": "Vietcombank", "currency": "USD", "short_term": 50_000}],
                "monthly_balances_12m": [{"month": "11/2026", "balance": 1000, "balance_usd": 50_000}]}
        cic = cic_metrics.compute([cic_record(data)], date(2026, 12, 10), None)
        # 1.000 triệu + 50.000 USD × 26.000 = 1.000 + 1.300 triệu
        self.assertAlmostEqual(cic["rows"]["Total"]["short_term"], (1000 + 50_000 * USD_VND_RATE / 1e6) * 1e6)
        self.assertAlmostEqual(cic["monthly"][0][1], 2300 * 1e6)
        self.assertTrue(cic["usd_converted"])
        self.assertEqual(len(cic["lenders"]), 1)

    def test_vnd_only_unchanged(self):
        data = {"report_type": "S10A", "query_date": "01/12/2026", "source_unit": "trieu dong",
                "lenders": [{"name": "BIDV", "short_term": 500}]}
        cic = cic_metrics.compute([cic_record(data)], date(2026, 12, 10), None)
        self.assertAlmostEqual(cic["rows"]["Total"]["short_term"], 500e6)
        self.assertFalse(cic["usd_converted"])


class CollateralByCode1012Test(unittest.TestCase):
    def test_same_code_counted_once(self):
        cols = [{"asset_code": "TS-01", "name": "QSDĐ A", "value": 10_000, "lender": "Vietcombank"},
                {"asset_code": "TS-01", "name": "QSDĐ A", "value": 10_000, "lender": "Vietcombank"},
                {"asset_code": "TS 01", "name": "QSDĐ A", "value": 10_000, "lender": "BIDV"},
                {"asset_code": "TS-02", "name": "Ô tô", "value": 1_000, "lender": "BIDV"}]
        data = {"report_type": "R20", "query_date": "01/12/2026", "source_unit": "trieu dong", "collaterals": cols}
        printed_twice = [cic_record(dict(data, collaterals=[dict(c) for c in cols])) for _ in range(2)]
        cic = cic_metrics.compute(printed_twice, date(2026, 12, 10), None)
        self.assertAlmostEqual(cic["rows"]["Total"]["collateral"], 11_000e6)
        by_name = {l["name"]: l["collateral_value"] for l in cic["lenders"]}
        self.assertAlmostEqual(by_name["Vietcombank"], 10_000e6)
        self.assertAlmostEqual(by_name["BIDV"], 11_000e6)

    def test_no_code_falls_back_to_name_owner_value(self):
        a = {"name": "Nhà", "owner": "X", "value": 5}
        self.assertEqual(cic_metrics.collateral_key(a), cic_metrics.collateral_key(dict(a)))
        self.assertNotEqual(cic_metrics.collateral_key(a), cic_metrics.collateral_key(dict(a, value=6)))


class PlanProfit1012Test(unittest.TestCase):
    def test_prompt_reads_profit_as_lnst(self):
        prompt = (ROOT / "config" / "prompts" / "plan_extraction.md").read_text(encoding="utf-8")
        self.assertIn('→ HIỂU LÀ LNST', prompt)


class BadCorpReference1012Test(unittest.TestCase):
    def test_bad_corp_shows_reference_dividend(self):
        corp = {"group": "Bad corp", "bad_reasons": ["Mã số thuế không đồng nhất giữa các chứng từ"]}
        income = {"year": 2025, "lnst": 5354e6, "financial_income": 2373e6, "other_income": 9e6,
                  "historical_lnst": 2972e6, "reasonable_lnst": 2972e6, "projection": None,
                  "annual_lt_principal": None, "depreciation": None, "lnst_for_lt_debt": 0.0,
                  "ownership_pct": 11.19, "value": 2972e6 * 0.1119, "missing": [],
                  "warnings": ["Bad corp — không thực hiện đánh giá dự phóng"]}
        text = income_block(corp, income)
        self.assertIn("Không sử dụng nguồn thu doanh nghiệp", text)
        # [22/12] Instruction: Bad Corp chỉ "Không khuyến nghị sử dụng" — bỏ dòng lợi tức tham khảo (10/12)
        self.assertNotIn("Tham khảo", text)
        self.assertNotIn("Lợi tức / cổ tức tối đa chia được cho KHCN", text)

    def test_rules_mention_reference(self):
        specs = (ROOT / "src" / "templates" / "corp-income-cell-specs.md").read_text(encoding="utf-8")
        guide = (ROOT / "src" / "templates" / "corp-income-guidance.md").read_text(encoding="utf-8")
        self.assertNotIn("**Tham khảo:**", specs)                        # [22/12] bỏ
        self.assertIn("tỷ giá 26000 VND", guide)
        self.assertIn("mã tài sản phân biệt", guide)


if __name__ == "__main__":
    unittest.main()
