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

## Biến môi trường endpoint (07/12 tối)

| Mục | Thay đổi | File |
|---|---|---|
| Tên biến URL | `DATABRICKS_SERVING_BASE` = URL serving endpoints của Databricks. Tên cũ `ANTHROPIC_API_BASE` vẫn đọc được (cùng giá trị — không phải API Anthropic). | `src/config.py` (`serving_base`), `.env.example`, README, `docs/DATABRICKS.md` |
| Token | Thứ tự: `api_key=` → `DATABRICKS_API_TOKEN` → `DATABRICKS_TOKEN` → `OPENAI_API_KEY` (trước đây `OPENAI_API_KEY` đứng trước — key `sk-` cũ có thể bị gửi nhầm). Thiếu token → lỗi nêu `DATABRICKS_API_TOKEN`. | `src/config.py` |
| Notebook cell 2 | Khối "ĐANG DÙNG" ghi rõ `LLM_PROVIDER=databricks_invocations`, 3 bước: (1) URL, (2) token, (3) tên endpoint; in ra URL sẽ gọi và có token hay chưa. | 3 notebook có gọi LLM |
| `.env.example` | Ghi chú cùng dòng sau ô trống bị python-dotenv đọc thành giá trị (`TESSERACT_CMD`, `OCR_CACHE_DIR`, `OCR_TIMEOUT_SECONDS` → OCR hỏng). Mọi ghi chú nay ở dòng riêng. | `.env.example` |
| Ô trống | `TESSERACT_CMD=` trống → tìm tesseract mặc định; `OCR_TIMEOUT_SECONDS=` trống → 120 giây/trang (trước đây lỗi). | `ocr.py`, `supervisor.py`, `sorting.py`, `classifier_compare.py` |
