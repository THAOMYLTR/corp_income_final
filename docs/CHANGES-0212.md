# Thay đổi 02/12/2026 — ngày đăng ký lần đầu (ô Năm thành lập)

**Lỗi:** hồ sơ có ngày thành lập đầy đủ (vd ĐKKD "26/12/2015") nhưng báo cáo vẫn in "Đăng ký lần đầu 01/01/2015".
**Nguyên nhân:** một hồ sơ khác chỉ ghi năm (vd báo cáo thực địa / tra cứu "2015") được đọc thành 01/01/2015.
Code lấy ngày **sớm nhất** trong các hồ sơ, nên 01/01/2015 luôn thắng ngày thật 26/12/2015. Lỗi này cũng làm
luật "thành lập < 12 tháng" (Bad corp) tính từ 01/01: DN thành lập 26/12/2025 bị coi như từ 01/01/2025.

**Sửa:**

| Hồ sơ ghi | Trước | Nay |
|---|---|---|
| ĐKKD 26/12/2015 + thực địa "2015" | 01/01/2015 | **26/12/2015** |
| ĐKKD 26/12/2015 + "12/2015" | 01/12/2015 | **26/12/2015** |
| ĐKKD 26/12/2015 + "2014" (cả năm 2014 sớm hơn) | 01/01/2014 | 01/01/2014 |
| ĐKKD 26/12/2015 + "03/2015" | 01/03/2015 | 01/03/2015 |
| Chỉ có "2015" | 01/01/2015 | 01/01/2015 (theo yêu cầu: chỉ có năm → 01/01/năm) |

Quy tắc: ngày đầy đủ (dd/mm/yyyy) được ưu tiên; ngày chỉ ghi năm hoặc tháng/năm chỉ được chọn khi **cả giai đoạn
đó** nằm trước ngày đầy đủ sớm nhất. Hiển thị luôn dd/mm/yyyy (chỉ có năm → 01/01/năm).

| File | Thay đổi |
|---|---|
| `src/utils/report/appendix_context.py` | Hàm mới `first_registration_text` (ngày + chữ hiển thị); `first_registration` (luật < 12 tháng) dùng hàm này; ô Năm thành lập dùng hàm này. |
| `src/eval/post_run.py` | Tính lại nhóm DN (luật < 12 tháng) theo cùng quy tắc. |
| `testing/test_display_1311.py` | `FirstRegistration0212Test`. |

Không đổi: cảnh báo "Ngày thành lập không khớp giữa các nguồn" (1b) — vẫn chỉ so năm khi một nguồn chỉ ghi năm.
