# Thay đổi 10/12/2026 — Cảnh báo HĐKD ngắn gọn như bản cũ

| Nguyên nhân | Sửa | File |
|---|---|---|
| Prompt viết báo cáo (04/12) đổi từ "làm đúng phần bổ sung BRD 16/10 mục 2" thành "làm đúng mục 2 của GUIDANCE" → LLM dùng cả danh sách "Cảnh báo khi" / "Ưu tiên sử dụng … sao kê" chung (Instruction dựng lại 07/12) và tự thêm đối chiếu: ngành ≠ sao kê, TSC ≠ CIC, chi phí lưu kho trên sao kê, đối tác trùng tên… | Ô NhanXetHDKD CHỈ ghi các cảnh báo trong danh sách của ô; không thêm đối chiếu khác (sao kê, CIC, VAT, tên / tỷ trọng đối tác); danh sách "Cảnh báo khi" chung là tiêu chí, không in | `config/prompts/report_writer.md` (quy tắc 6), `src/templates/corp-income-cell-specs.md` (NhanXetHDKD), Instruction mục 2 (Cảnh báo HĐKD) |
| Cảnh báo nối liền một đoạn "- a - b - c" (07/12: ghi chú đầu template không còn gửi cho LLM, mất gợi ý "lines") | Code tách mỗi cảnh báo một dòng "- "; câu có " - " ở giữa không bị tách | `src/agents/report_writer.py` (`one_warning_per_line`) |

Danh sách cảnh báo của ô và các phần khác giữ nguyên. Test: `testing/test_hdkd_warnings_1012.py`.

## CIC, PAKD, kết luận Bad corp (10/12 tối)

| Mục | Thay đổi | File |
|---|---|---|
| Dư nợ VND + USD | Prompt CIC ghi mỗi loại tiền một dòng (`currency`), số USD như in; diễn biến 12 tháng thêm `balance_usd`. Code: USD × 26.000 VND (báo cáo ÷ 10^6 → triệu đồng), cộng vào dư nợ VND. Ghi chú dưới bảng dư nợ "Dư nợ USD quy đổi theo tỷ giá 26.000 VND/USD". Instruction mục 4. | `config/prompts/cic_extraction.md`, `src/agents/extraction/cic_extraction.py` (`USD_VND_RATE`), `src/agents/calculator/cic_metrics.py`, `src/utils/report/appendix_context.py` |
| Tổng giá trị TSBĐ | Prompt CIC ghi `asset_code` (mã TSBĐ). Code cộng theo mã tài sản phân biệt — một tài sản in nhiều lần (nhiều TCTD / hợp đồng / bản in R20) chỉ cộng một lần (tổng, theo TCB / TCTD khác, theo từng TCTD). Không có mã → so tên + chủ sở hữu + giá trị. Chú thích (**) ghi rõ. Instruction mục 4. | như trên (`collateral_key`) |
| PAKD "Lợi nhuận" | PAKD chỉ ghi "Lợi nhuận" → hiểu là LNST (`plan_profit_after_tax`); chỉ ghi rõ "lợi nhuận trước thuế" thì để trống. | `config/prompts/plan_extraction.md` |
| Bad corp | Vẫn "Không sử dụng", không dự phóng; nay vẫn tính lợi tức / cổ tức tối đa chia được cho KH theo số liệu lịch sử, in dưới đề xuất là **tham khảo**; ô Đề xuất thêm dòng **Tham khảo:** với giá trị. Eval kiểm tra công thức cả với Bad corp. Instruction mục 5, 7, 5b. | `appendix_context.py` (`income_block`), `corp-income-guidance.md`, `corp-income-cell-specs.md`, `report_writer.md`, `src/eval/post_run.py` |

Test: `testing/test_cic_income_1012.py`.
