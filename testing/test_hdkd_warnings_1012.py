"""[10/12] Cảnh báo HĐKD: chỉ danh sách của ô, mỗi cảnh báo một dòng."""

import unittest
from pathlib import Path

from src.agents.report_writer import one_warning_per_line

ROOT = Path(__file__).resolve().parents[1]


class HdkdWarnings1012Test(unittest.TestCase):
    def test_one_per_line(self):
        self.assertEqual(one_warning_per_line("- A - B — đề nghị kiểm tra - C"), "- A\n- B — đề nghị kiểm tra\n- C")
        self.assertEqual(one_warning_per_line("- A\n- B"), "- A\n- B")
        self.assertEqual(one_warning_per_line("- A<br>- B"), "- A\n- B")

    def test_left_alone(self):
        for text in ("Không có địa chỉ nhà xưởng", "—", "- Chỉ một cảnh báo",
                     "Tờ khai 01/2026-06/2026 thiếu - đề nghị bổ sung"):
            self.assertEqual(one_warning_per_line(text), text)

    def test_rules_close_the_list(self):
        prompt = (ROOT / "config" / "prompts" / "report_writer.md").read_text(encoding="utf-8")
        specs = (ROOT / "src" / "templates" / "corp-income-cell-specs.md").read_text(encoding="utf-8")
        self.assertIn("KHÔNG tự thêm phép đối", prompt)
        self.assertIn("CHỈ ghi các cảnh báo trong danh sách dưới đây", specs)


if __name__ == "__main__":
    unittest.main()
