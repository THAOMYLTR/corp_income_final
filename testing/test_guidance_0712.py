"""[07/12] The Instruction must keep every key rule (the 04/12 rewrite lost several).

Each phrase below is a rule of the Instruction; if a later edit removes or rewords one,
this test names it so the change is made on purpose (update docs/INSTRUCTION-DOI-CHIEU.md).
"""

import re
import unittest
from pathlib import Path

GUIDANCE = Path(__file__).resolve().parents[1] / "src" / "templates" / "corp-income-guidance.md"

MUST_HAVE = {
    # 3. Tài chính
    "Trích xuất đầy đủ": "Trích xuất đầy đủ",
    "Tính toán tối thiểu": "Tính toán tối thiểu",
    "HSTT công thức": "Hệ số thanh toán hiện hành (HSTT)\n     = Tài sản ngắn hạn / Nợ phải trả ngắn hạn",
    "Cảnh báo HSTT < 1": "Hệ số thanh toán hiện hành nhỏ hơn 1",
    "Trạng thái tài chính HSTT < 1": "- Hệ số thanh toán hiện hành < 1.",
    "Nhận xét HSTT 3 mức": "1 – 3 → Cân đối vốn của doanh nghiệp ở mức an toàn",
    "Khoản mục tài sản bất thường": "Khoản mục tài sản bất thường",
    "Chất lượng lợi nhuận": "(Lợi nhuận khác + Doanh thu hoạt động tài chính) / Lợi nhuận trước thuế",
    "Ngưỡng chất lượng LN": "25% đến < 50%",
    "Thu nhập khác > 20%": "(Thu nhập khác + DT tài chính) / LNTT > 20%",
    "TT133": "TT133 tính TSNH",
    "Lãi vay 6–14%": "6% – 14%/năm",
    "Good finance > 0%": "biến động DT năm N > 0%, ROS năm N > 0%, HSTT ≥ 1",
    "Kiểm toán loại trừ iGlobal": "iGlobal - MST 0312075184",
    # 1, 2
    "Đối chiếu 4 nguồn": "Dữ liệu tra cứu bên ngoài.",
    "TNHH MTV / DNTN 100%": "người sở hữu 100% doanh nghiệp",
    "Năm thành lập đủ ngày / 01/01": "hiển thị 01/01/năm thành lập",
    "Người đứng ra vay (*)": "(*) Người đứng ra vay.",
    "HĐKD không phù hợp pháp lý": "Hoạt động thực tế không phù hợp hồ sơ pháp lý.",
    "Mua đi bán lại": "cảnh báo mua đi bán lại",
    # 4, 5, 6, 7
    "CIC 1 tháng": "trong 1 tháng (31 ngày)",
    "Good bureau thẻ 3 năm": "không chậm thanh toán thẻ trong 03 năm",
    "Bad Corp MST": "Mã số thuế không đồng nhất giữa các chứng từ.",
    "Good Corp không Bad": "Không thuộc nhóm Bad Corp.",
    "PAKD tăng mạnh không cơ sở": "DT kế hoạch > 20% DT năm gần nhất mà PAKD không ghi cơ sở",
    "DT dự phóng sàn VAT": "DT thực tế năm kế hoạch theo tờ khai VAT",
    "LNST trả TDH = 0": "LNST sử dụng để trả nghĩa vụ TDH bằng 0",
    "Lợi tức tối đa": "Lợi tức / cổ tức tối đa chia được cho KHCN",
    "Loại trừ mua đi bán lại": "Loại trừ doanh thu với nhóm mua đi bán lại (nếu có).",
}


class Guidance0712Test(unittest.TestCase):
    def test_every_key_rule_is_present(self):
        text = GUIDANCE.read_text(encoding="utf-8")
        missing = [name for name, phrase in MUST_HAVE.items() if phrase not in text]
        self.assertEqual(missing, [], f"Instruction mất quy tắc: {missing}")

    def test_no_batch_labels(self):
        text = GUIDANCE.read_text(encoding="utf-8")
        self.assertNotIn("BỔ SUNG THEO BRD", text)
        self.assertIsNone(re.search(r"\[(?:BRD |Sửa )?\d{1,2}/\d{1,2}\]", text))

    def test_superseded_values_are_gone(self):
        text = GUIDANCE.read_text(encoding="utf-8")
        self.assertNotIn("> -20%, ROS", text)          # Good finance cũ
        self.assertNotIn("× 10%/năm", text)            # lãi vay cũ
        self.assertNotIn("Ảnh hưởng tới quyết định", text)


class ReferenceOnly0712Test(unittest.TestCase):
    """Two rules stay in the Instruction but never reach the report."""

    MARK = "[chỉ tham khảo — không hiển thị]"

    def test_both_rules_are_marked(self):
        text = GUIDANCE.read_text(encoding="utf-8")
        self.assertIn("Khoản mục tài sản bất thường. " + self.MARK, text)
        self.assertIn("so với sao kê / phần mềm bán hàng cùng kỳ. " + self.MARK, text)
        self.assertIn("so với tờ khai VAT cùng kỳ (lệch > 20%", text)  # this one still shows

    def test_prompts_forbid_them(self):
        root = GUIDANCE.parents[2] / "config" / "prompts"
        for name in ("report_writer.md", "credit_assessment.md"):
            self.assertIn(self.MARK, (root / name).read_text(encoding="utf-8"), name)

    def test_template_and_report_code_do_not_show_them(self):
        root = GUIDANCE.parents[2]
        template = (root / "src" / "templates" / "corp-income-structure.md").read_text(encoding="utf-8")
        code = (root / "src" / "utils" / "report" / "appendix_context.py").read_text(encoding="utf-8")
        for text in (template, code):
            self.assertNotIn("tài sản bất thường", text)
            self.assertNotIn("phần mềm bán hàng", text)
        self.assertNotIn('"sao kê"', code)
        self.assertNotIn("structure_remarks(", code)


if __name__ == "__main__":
    unittest.main()
