# Thay đổi 07/12/2026 — dựng lại Instruction hợp nhất

| Mục | Thay đổi | File |
|---|---|---|
| Instruction | Bản 04/12 viết lại bằng lời mới, làm mất / nén nhiều quy tắc (Tính toán tối thiểu với Hệ số thanh toán hiện hành, cảnh báo HSTT < 1, Trích xuất đầy đủ, Khoản mục tài sản bất thường…). Dựng lại từ bản 17/11: logic không đổi giữ nguyên văn; logic nhiều lần cập nhật lấy bản mới nhất; phần BỔ SUNG theo BRD gộp vào hạng mục. | `src/templates/corp-income-guidance.md` |
| Đối chiếu | Mỗi dòng bản 17/11 → còn nguyên văn / tách ý / bị thay (quyết định nào) / cần xác nhận. | `docs/INSTRUCTION-DOI-CHIEU.md` |
| Test | Các quy tắc bắt buộc của Instruction; không còn nhãn đợt BRD; không còn giá trị cũ đã bị thay. | `testing/test_guidance_0712.py` |
| Report writer | Ghi chú `<!-- -->` đầu template không còn bị gửi cho LLM làm "dòng mẫu" của ô (ô Cảnh báo HĐKD trước đây nhận dòng ghi chú). | `src/agents/report_writer.py` (`describe_fields`) |

## Quyết định 07/12 (tối)

| Mục | Quyết định | File |
|---|---|---|
| Khung Đề xuất | Không thêm lại "Rủi ro còn lại & biện pháp giảm thiểu", "câu hỏi cho ĐVKD". | — |
| Khoản mục tài sản bất thường; DTT lệch sao kê / phần mềm bán hàng | Giữ trong Instruction, đánh dấu "[chỉ tham khảo — không hiển thị]". Không nối lại `structure_remarks`, không làm phần so sao kê. Prompt cấm LLM đưa vào báo cáo. | `corp-income-guidance.md`, `config/prompts/report_writer.md`, `config/prompts/credit_assessment.md` |
| Lọc cảnh báo 3b | Bỏ từ khóa "sao kê" khỏi bộ lọc cảnh báo của nhận xét 3b. | `src/utils/report/appendix_context.py` |
