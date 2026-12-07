"""[08/12] Ngày đăng ký lần đầu: ngày viết bằng chữ / kèm chữ vẫn đọc được; prompt nêu rõ ngày nào không lấy."""

import unittest
from datetime import date
from pathlib import Path

from src.agents.calculator.legal_checks import _dates_conflict, parse_date
from src.utils.report.appendix_context import first_registration_text


def rec(doc, value):
    return {"pass": "legal_basic", "document_type": doc, "document": doc, "data": {"establishment_date": value}}


class ParseDate0812Test(unittest.TestCase):
    def test_plain_formats_unchanged(self):
        self.assertEqual(parse_date("26/12/2015"), date(2015, 12, 26))
        self.assertEqual(parse_date("2015-12-26"), date(2015, 12, 26))
        self.assertEqual(parse_date("12/2015"), date(2015, 12, 1))
        self.assertEqual(parse_date("12/2015", end_of_period=True), date(2015, 12, 31))
        self.assertEqual(parse_date("2015"), date(2015, 1, 1))

    def test_words_and_extra_text(self):
        for text in ("ngày 26 tháng 12 năm 2015", "Ngày 26 tháng 12 năm 2015", "26 tháng 12 năm 2015",
                     "26/12/2015 (lần đầu)", "2015-12-26T00:00:00"):
            with self.subTest(text=text):
                self.assertEqual(parse_date(text), date(2015, 12, 26))
        self.assertEqual(parse_date("tháng 3 năm 2015", end_of_period=True), date(2015, 3, 31))
        self.assertEqual(parse_date("Năm 2015"), date(2015, 1, 1))

    def test_still_unreadable(self):
        for text in ("26/12/15", "31/02/2015", "", None, "không rõ"):
            self.assertIsNone(parse_date(text))


class FirstRegistration0812Test(unittest.TestCase):
    def test_dkkd_date_in_words_is_kept(self):
        found = first_registration_text([rec("gcn_dkdn", "ngày 26 tháng 12 năm 2015"), rec("bao_cao_thuc_dia", "2016")])
        self.assertEqual(found, (date(2015, 12, 26), "26/12/2015"))

    def test_no_false_mismatch(self):
        self.assertFalse(_dates_conflict(["ngày 26 tháng 12 năm 2015", "26/12/2015"]))
        self.assertFalse(_dates_conflict(["26 tháng 12 năm 2015", "2015"]))
        self.assertTrue(_dates_conflict(["26 tháng 12 năm 2015", "27/12/2015"]))

    def test_prompt_names_the_dates_not_to_take(self):
        prompt = (Path(__file__).resolve().parents[1] / "config" / "prompts" / "legal_basic_extraction.md").read_text(encoding="utf-8")
        for phrase in ("Đăng ký lần đầu", "Đăng ký thay đổi lần", "điều lệ", "bản sao"):
            self.assertIn(phrase, prompt)


if __name__ == "__main__":
    unittest.main()
