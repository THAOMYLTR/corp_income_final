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


class HdkdList2212Test(unittest.TestCase):
    """[22/12] Danh sách ô Cảnh báo HĐKD theo Instruction 22/12."""

    def test_new_items_and_removed_ones(self):
        specs = (ROOT / "src" / "templates" / "corp-income-cell-specs.md").read_text(encoding="utf-8")
        hdkd = specs[specs.index("## NhanXetHDKD"):specs.index("## KetLuanNguonThuDoanhNghiep")]
        for item in ("tỷ trọng ≥ 80%", "trùng với tên doanh nghiệp", "không có cả 03 địa chỉ",
                     "hình ảnh site visit", "ngành nghề thực tế khác ngành nghề đăng ký"):
            self.assertIn(item, hdkd)
        for gone in ("mua đi bán lại", "reflag", "hợp đồng kinh tế"):
            self.assertNotIn(gone, hdkd)
        prompt = (ROOT / "config" / "prompts" / "report_writer.md").read_text(encoding="utf-8")
        self.assertNotIn("tên / tỷ trọng đối tác", prompt)


if __name__ == "__main__":
    unittest.main()
