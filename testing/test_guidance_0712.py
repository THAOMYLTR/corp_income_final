"""[07/12] The Instruction must keep every key rule (the 04/12 rewrite lost several).

Each phrase below is a rule of the Instruction; if a later edit removes or rewords one,
this test names it so the change is made on purpose (update docs/INSTRUCTION-DOI-CHIEU.md).
"""

import re
import unittest
from pathlib import Path

GUIDANCE = Path(__file__).resolve().parents[1] / "src" / "templates" / "corp-income-guidance.md"

MUST_HAVE = {   # [22/12] theo Instruction người dùng gửi 22/12
    # 1. Pháp lý
    "Đối chiếu Điều lệ / Sổ cổ đông": "Sổ cổ đông (đối với CTCP)/ Sổ chứng nhận lưu ký (đối với CTCP)/ Danh sách thành viên góp vốn (đối với CT TNHH).",
    "Không hoạt động theo thực địa": "Doanh nghiệp không hoạt động theo kết quả thực địa",
    "Tổng tỷ lệ ≠ 100%": "Tổng tỷ lệ sở hữu ≠ 100%",
    "1b ưu tiên thực địa": "Họ tên, tỷ lệ góp vốn: Ưu tiên tại Báo cáo khảo sát thực địa",
    "TNHH MTV / DNTN 100%": "người sở hữu 100% doanh nghiệp",
    "Năm thành lập đủ ngày / 01/01": "hiển thị 01/01/năm thành lập",
    "Người đứng ra vay (*)": '"(*)", chú thích "(*) Người đứng ra vay."',
    # 2. HĐKD
    "Đối tác >= 80%": "Tồn tại đối tác đầu vào có tỷ trọng >= 80%",
    "Đối tác trùng tên DN": "Tên đối tác đầu ra trùng với tên doanh nghiệp",
    "Loại hình theo bảng ngành": "lấy theo ngành trong bảng ngành TCB",
    "HĐKD chỉ danh sách của ô": "không in thêm",
    # 3. Tài chính
    "Trích xuất đầy đủ": "Trích xuất đầy đủ",
    "Tính toán tối thiểu": "Tính toán tối thiểu",
    "HSTT công thức": "Hệ số thanh toán hiện hành (HSTT)\n     = Tài sản ngắn hạn / Nợ ngắn hạn",
    "Nhận xét HSTT 3 mức": "1 – 3 → Cân đối vốn của doanh nghiệp ở mức an toàn",
    "Chất lượng lợi nhuận": "(Lợi nhuận khác + Doanh thu hoạt động tài chính) / Lợi nhuận trước thuế",
    "Ngưỡng chất lượng LN": "Ngưỡng từ 25% đến dưới 50%",
    "Thuế 20%": "TH khác 20%",
    "Lãi vay bào mòn": "Lãi vay bào mòn phần lớn lợi nhuận gộp",
    "Lãi vay 6–14%": "(6-14%/năm)",
    "TT133": "biểu mẫu theo TT133",
    "Good finance": "biến động DT năm N-1/N-2 > 0%, ROS năm N-1 > 0%, HSTTHH năm N-1 ≥ 1",
    "Kiểm toán loại trừ iGlobal": "iGlobal - MST 0312075184",
    # 4. Tín dụng
    "CIC 30 ngày": "trong 1 tháng (30 ngày)",
    "USD 26000": "tỷ giá 26000 VND",
    "TSBĐ mã phân biệt": "mã tài sản phân biệt",
    "Bad bureau 5 năm": "KHDN có nợ xấu trong 5 năm hoặc nợ cần chú ý trong 12 tháng",
    # 5, 6, 7
    "Bad Corp MST": "Mã số thuế không đồng nhất giữa các chứng từ.",
    "Good Corp không Bad": "Không thuộc nhóm Bad Corp.",
    "PAKD tăng mạnh không cơ sở": "DT kế hoạch > 20% DT năm gần nhất mà PAKD không ghi cơ sở",
    "DT dự phóng sàn VAT": "DT thực tế năm kế hoạch theo tờ khai VAT",
    "LNST trả TDH = 0": "LNST sử dụng để trả nghĩa vụ TDH bằng 0",
    "Lợi tức tối đa": "Lợi tức / cổ tức tối đa chia được cho KHCN",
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
        self.assertNotIn("<>", text)                   # [22/12] viết "khác" / "khác với"
        self.assertNotIn("(31 ngày)", text)            # [22/12] 30 ngày
        self.assertNotIn("nợ xấu trong 24 tháng", text)  # [22/12] 5 năm
        self.assertNotIn("\\*", text)                 # gửi nguyên văn cho LLM — không escape markdown


class ReferenceOnly0712Test(unittest.TestCase):
    """Two rules stay in the Instruction but never reach the report."""

    MARK = "[chỉ tham khảo — không hiển thị]"

    def test_prompts_forbid_them(self):
        # [22/12] Instruction không còn nhãn; prompt nói thẳng: hệ thống chưa so DTT với sao kê
        root = GUIDANCE.parents[2] / "config" / "prompts"
        for name in ("report_writer.md", "credit_assessment.md"):
            text = (root / name).read_text(encoding="utf-8")
            self.assertIn("CHƯA so DTT với sao kê", text, name)
            self.assertNotIn("khoản mục tài sản bất thường", text, name)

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
