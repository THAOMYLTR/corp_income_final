# Thay đổi 08/12/2026 — đọc ngày đăng ký lần đầu (ô Năm thành lập)

Rà soát cách lấy ngày đăng ký kinh doanh. Quy tắc chọn ngày (ngày đầy đủ ưu tiên; chỉ có năm → 01/01/năm;
ngày sớm nhất các hồ sơ; < 12 tháng → Bad corp) **không đổi** — đã đúng. Sửa 2 chỗ hở:

| Lỗi | Hậu quả | Sửa | File |
|---|---|---|---|
| Bộ đọc ngày chỉ nhận đúng `dd/mm/yyyy`, `mm/yyyy`, `yyyy`, `yyyy-mm-dd`. LLM chép nguyên văn GCN ("ngày 26 tháng 12 năm 2015") hoặc kèm chữ ("26/12/2015 (lần đầu)") → không đọc được | Ngày ĐKKD bị bỏ → năm của hồ sơ khác thắng (vd in 01/01/2016); cảnh báo lệch ngày thành lập sai; luật < 12 tháng tính sai | `parse_date` đọc thêm: ngày bằng chữ (có / không chữ "ngày"), "tháng m năm yyyy", "năm yyyy", ngày kèm chữ, ISO có giờ. Giá trị đúng định dạng xử lý như cũ. Năm 2 chữ số vẫn không đọc (dễ sai). | `src/agents/calculator/legal_checks.py` (`_date_core`, `parse_date`, `_dates_conflict`) |
| Prompt chỉ ghi "ngày đăng ký lần đầu", không nói ngày nào KHÔNG lấy | LLM có thể lấy ngày "Đăng ký thay đổi lần thứ N" → DN nhiều năm bị coi thành lập < 12 tháng → Bad corp | Prompt: lấy dòng "Đăng ký lần đầu, ngày …"; đổi sang dd/mm/yyyy; KHÔNG lấy ngày thay đổi, ngày ký / sửa điều lệ, ngày cấp bản sao / chứng thực, ngày in / tra cứu / khảo sát | `config/prompts/legal_basic_extraction.md` |

Test: `testing/test_founding_0812.py`.
Đổi prompt → chạy lại case để LLM trích xuất lại (OCR có cache, không OCR lại).

## Trạng thái case dừng vì thiếu hồ sơ

| Lỗi | Sửa | File |
|---|---|---|
| Case dừng ở bước kiểm tra hồ sơ ("Cần bổ sung thêm tài liệu" — vd không có tài liệu pháp lý nào) vẫn hiện `OK` (nhóm DN trống) | Trạng thái `THIẾU HỒ SƠ` khi không có kết quả thẩm định | `src/utils/batch.py` · test `testing/test_batch_status_0812.py` |
| Thư mục case không có / không có file (CASES_DIR sai, chưa chạy sort_documents) → notebook chính vẫn chạy, báo "không có tài liệu pháp lý", trạng thái OK, `files: 0` | Dừng case đó với `LỖI: Thư mục case không có hoặc không có file: <đường dẫn> — kiểm tra CASES_DIR…` | `src/utils/batch.py` |
