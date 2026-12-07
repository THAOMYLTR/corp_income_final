"""[08/12] A case stopped before extraction (missing documents) is THIẾU HỒ SƠ, not OK."""

import tempfile
import unittest
from pathlib import Path

from src.utils.batch import run_cases


class _Stopped:
    def process(self, inputs, **_):
        return {"response": "# Cần bổ sung thêm tài liệu", "document_classifications": []}


class BatchStatus0812Test(unittest.TestCase):
    def test_stopped_case_is_not_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "case_a" / "ho_so_phap_ly").mkdir(parents=True)
            (Path(tmp) / "case_a" / "ho_so_phap_ly" / "x.txt").write_text("x", encoding="utf-8")
            rows = run_cases(_Stopped(), ["case_a"], Path(tmp), Path(tmp) / "logs")
        self.assertEqual(rows[0]["status"], "THIẾU HỒ SƠ")


    def test_missing_or_empty_case_folder_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "empty").mkdir()
            rows = run_cases(_Stopped(), ["missing", "empty"], Path(tmp), Path(tmp) / "logs")
        self.assertEqual([r["status"] for r in rows], ["LỖI", "LỖI"])
        self.assertIn("CASES_DIR", rows[0]["error"])


if __name__ == "__main__":
    unittest.main()
