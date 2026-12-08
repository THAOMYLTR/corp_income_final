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

## Loại hình kinh doanh theo bảng ngành TCB

Instruction cũ (05/11 → 17/11) chỉ lấy loại hình từ báo cáo khảo sát thực địa; không có → "Đề nghị người dùng đánh giá bổ sung".
Báo cáo thực địa mẫu MB không có ô "Loại hình" (chỉ Sản phẩm/dịch vụ) → loại hình luôn trống dù ngành đã khớp bảng ngành TCB.

| Mục | Thay đổi | File |
|---|---|---|
| Quy tắc | Báo cáo thực địa (rồi dữ liệu nội bộ) trước; không ghi → theo **ngành trong bảng ngành TCB**: tên ngành tiếng Anh `Manufacturing…` → sản xuất, `Trading…` → thương mại, `…Construction…` → dịch vụ xây lắp, `Services…` → dịch vụ; tên tiếng Anh "Others" thì xét tên tiếng Việt (Sản xuất / Thương mại / Xây dựng / Dịch vụ…). Không xác định (chủ đầu tư KCN, nhà phát triển BĐS, trung gian tài chính, "Khác") → vẫn "Đề nghị người dùng đánh giá bổ sung". | `src/agents/calculator/industry.py` (`business_type_of`), `src/agents/specialist.py` |
| Ngưỡng Good bureau | Dùng cùng loại hình (trước đây loại hình trống → ngưỡng 6). | `src/agents/specialist.py` |
| Ô Sản phẩm / dịch vụ | LLM ghi đúng `loai_hinh_kinh_doanh.ten` code đã chọn. | `src/templates/corp-income-cell-specs.md`, Instruction mục 2 |

Test: `testing/test_business_type_0812.py`.

## Địa chỉ — ghi rõ "(chưa xác định đi thuê hay sở hữu)"

Không có hợp đồng thuê / GCN QSDĐ cho một địa chỉ → trước ghi tắt "(chưa xác định)" sau địa chỉ, dễ hiểu nhầm là địa chỉ
chưa xác định. Nay ghi "(chưa xác định đi thuê hay sở hữu)". File: `src/templates/corp-income-cell-specs.md` (ô Trụ sở chính,
Nhà xưởng, Kho hàng), Instruction mục 2 (Địa chỉ).

## Cảnh báo "báo cáo thực địa thiếu loại hình" (thay đổi so với Instruction 17/11)

Theo quyết định 08/12: báo cáo thực địa không ghi loại hình nhưng code đã lấy được loại hình theo bảng ngành TCB → Cảnh báo HĐKD
KHÔNG ghi "thiếu loại hình". Không lấy được → vẫn cảnh báo. Cảnh báo thiếu ngành nghề giữ nguyên.
File: `src/templates/corp-income-cell-specs.md` (ô NhanXetHDKD), Instruction mục 2 (Cảnh báo HĐKD).

## 5a — chọn phương án kinh doanh đầy đủ nhất

| Lỗi | Sửa | File |
|---|---|---|
| Nhiều file "Đề nghị cấp tín dụng" (giấy đề nghị vay vốn, PAKD…) cùng chạy lượt PAKD; code lấy file đầu tiên có doanh thu kế hoạch. Thứ tự file đổi (sau sort_documents) → file chỉ có DT / giá vốn được chọn → 5a mất LNST KH, năm kế hoạch, cơ sở dự phóng, ROS theo dự phóng | Chọn file có doanh thu kế hoạch và **nhiều trường nhất** (DT, LNST, năm, giá vốn, cơ sở); bằng nhau giữ thứ tự cũ | `src/utils/report/appendix_context.py` (`pick_plan`) · test `testing/test_pick_plan_0812.py` |
