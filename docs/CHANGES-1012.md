# Thay đổi 10/12/2026 — Cảnh báo HĐKD ngắn gọn như bản cũ

| Nguyên nhân | Sửa | File |
|---|---|---|
| Prompt viết báo cáo (04/12) đổi từ "làm đúng phần bổ sung BRD 16/10 mục 2" thành "làm đúng mục 2 của GUIDANCE" → LLM dùng cả danh sách "Cảnh báo khi" / "Ưu tiên sử dụng … sao kê" chung (Instruction dựng lại 07/12) và tự thêm đối chiếu: ngành ≠ sao kê, TSC ≠ CIC, chi phí lưu kho trên sao kê, đối tác trùng tên… | Ô NhanXetHDKD CHỈ ghi các cảnh báo trong danh sách của ô; không thêm đối chiếu khác (sao kê, CIC, VAT, tên / tỷ trọng đối tác); danh sách "Cảnh báo khi" chung là tiêu chí, không in | `config/prompts/report_writer.md` (quy tắc 6), `src/templates/corp-income-cell-specs.md` (NhanXetHDKD), Instruction mục 2 (Cảnh báo HĐKD) |
| Cảnh báo nối liền một đoạn "- a - b - c" (07/12: ghi chú đầu template không còn gửi cho LLM, mất gợi ý "lines") | Code tách mỗi cảnh báo một dòng "- "; câu có " - " ở giữa không bị tách | `src/agents/report_writer.py` (`one_warning_per_line`) |

Danh sách cảnh báo của ô và các phần khác giữ nguyên. Test: `testing/test_hdkd_warnings_1012.py`.
