"""[24/12] Tỷ lệ góp vốn in "83,000" là 83%, kể cả khi LLM trả về số 83000."""

import json
import unittest
from datetime import date

from src.agents.calculator.legal_checks import check_shareholders, parse_pct
from src.agents.extraction.shareholders_extraction import fix_pct_comma, normalize_amounts


class PctScaleTest(unittest.TestCase):
    def test_three_decimals(self):
        for value, expected in [("83,000", 83), ("83.000", 83), ("83,000%", 83), (83000, 83), ("83000", 83),
                                (11190, 11.19), (100000, 100), (5000, 5), ("100,000", 100)]:
            self.assertAlmostEqual(parse_pct(value), expected, msg=repr(value))

    def test_normal_values_unchanged(self):
        for value, expected in [(83, 83), (7.5, 7.5), ("7,5%", 7.5), (0.5, 0.5), (100, 100), (0, 0)]:
            self.assertEqual(parse_pct(value), expected)

    def test_impossible_is_none(self):
        for value in (835, 1_000_000_000, "1.000.000.000"):
            self.assertIsNone(parse_pct(value))

    def test_members_total_100(self):
        record = {"pass": "shareholders", "document": "a.pdf", "document_type": "dieu_le", "source": "customer",
                  "data": {"members": [{"name": "Nguyễn Văn A", "ownership_pct": 83000},
                                       {"name": "Trần Thị B", "ownership_pct": "17,000"}]}}
        result = check_shareholders([record], date(2026, 12, 24), None, ["Nguyễn Văn A"])
        self.assertEqual([m["ownership_pct"] for m in result["summary"]["members"]], [83.0, 17.0])
        self.assertIn("ownership_100", [f.code for f in result["findings"]])

    def test_unquoted_comma_no_longer_breaks_json(self):
        broken = '{"members": [{"name": "A", "ownership_pct": 83,500, "page": 1}, {"name": "B", "ownership_pct": 16,500}]}'
        with self.assertRaises(ValueError):
            json.loads(broken)
        data = normalize_amounts(json.loads(fix_pct_comma(broken)))
        self.assertEqual([m["ownership_pct"] for m in data["members"]], [83.5, 16.5])

    def test_good_answer_untouched(self):
        good = '{"members": [{"name": "A", "ownership_pct": 83,\n "page": 1}, {"ownership_pct": null}]}'
        self.assertIs(fix_pct_comma(good), good)

    def test_quoted_becomes_number_for_every_reader(self):
        for raw in ("83,500", "83.500", 83500, "83,500%"):
            data = normalize_amounts({"members": [{"name": "A", "ownership_pct": raw}]})
            self.assertEqual(data["members"][0]["ownership_pct"], 83.5, msg=repr(raw))


if __name__ == "__main__":
    unittest.main()
