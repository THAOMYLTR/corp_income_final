# Thay đổi 01/12/2026 — notebook eval sau khi chạy (post-run)

| Mục | Nội dung | File |
|---|---|---|
| Notebook mới | `eval_post_run.ipynb`: chạy sau notebook chính, không gọi LLM. Mỗi case lấy thư mục kết quả mới nhất `OUTPUT_DIR/<case>_<giờ>/`, kiểm tra `final_response_<case>.md`. Bảng tổng hợp (ĐẠT / LỆCH / CẢNH BÁO mỗi case), bảng các dòng cần xem, lưu `OUTPUT_DIR/eval_<giờ>.csv` và `eval_final_response_<case>.csv` trong thư mục của case. | `eval_post_run.ipynb` |
| A. Báo cáo ↔ OCR | MST (cho phép dấu cách / chấm / gạch giữa các chữ số), tên DN, NĐDPL, thành viên 1b (so không dấu), tỷ lệ góp vốn ("60%"), mọi số tài chính (Tổng TS, TSNH, TSDH, Tiền, Phải thu, HTK, TSCĐ, Nợ, Nợ NH, VCSH, Tổng NV, DTT, LN gộp, DT TC, TN khác, LN khác, LNTT, LNST, khấu hao) có trong chữ OCR của **đúng file nguồn** (`_source`), theo đơn vị in trên BCTC. Số do code tự suy (TT133) → CẢNH BÁO. | `src/eval/post_run.py` (mới) |
| B. Báo cáo ↔ dữ liệu | Số trên 3a, 3b = `corp_income.json` (triệu đồng, ±1). | như trên |
| C. Tính lại theo Instruction | % tỷ trọng 3a; HSTT = TSNH / Nợ NH; tăng/giảm DTT, LNST; ROS; nhận xét HSTT (< 1 / 1–3 / > 3); chất lượng LN = (LN khác + DT TC) / LNTT (< 25% / 25–< 50% / ≥ 50%, < 0 không nhận xét); Tổng TS = Tổng NV (lệch thì phải có cảnh báo); nhóm tài chính; nhóm DN (tiêu chí 17/11); đề xuất 5b theo nhóm; LNST hợp lý, LNST trả nợ TDH, giá trị nguồn thu, tỷ lệ góp vốn = người vay (*). Code tính **riêng**, ngưỡng viết lại ở đầu file — Instruction đổi thì sửa ở đó. | như trên |
| D. Ô LLM | Lỗi writer / nhận định; ô sản phẩm, địa chỉ trống; số trong đề xuất 5b không có ở phần code tính (nghi LLM tự tính / bịa). | như trên |
| **Độ phủ (assessment scoring)** | Độ phủ = số thông tin ĐẠT / số thông tin template cần VÀ có trong hồ sơ; ngưỡng 95% (`COVERAGE_TARGET`). Danh mục: 1a tên DN, MST, năm thành lập, NĐDPL, tình trạng; 1b từng thành viên / ban lãnh đạo + tỷ lệ góp vốn; 2 sản phẩm / dịch vụ, địa chỉ TSC, từng đối tác trên sơ đồ; 3 nguồn BCTC, Tổng TS / DTT / LNST / HSTT từng năm N-2, N-1, DT theo VAT; 4 dư nợ từng TCTD, nợ cần chú ý, nợ xấu; 5 dự phóng PAKD, đề xuất, giá trị nguồn thu (hoặc lý do Bad corp). ĐẠT = có trên báo cáo và không sai nguồn (tên / số có trong OCR hoặc bằng giá trị trích xuất). Hồ sơ không có → không tính. Mỗi dòng ghi có trong hồ sơ / có trên báo cáo / đúng nguồn / điểm → chấm lại bằng tay được. Bảng tổng hợp có `do_phu`, `dat_nguong_95`, điểm từng mục; mỗi case ghi `coverage_final_response_<case>.csv`, cả lô `OUTPUT_DIR/coverage_<giờ>.csv`. | `src/eval/coverage.py` (mới), `src/eval/post_run.py` (`coverage_run`), `eval_post_run.ipynb` |
| Đơn vị in trên BCTC | Lượt trích xuất BCTC giữ `printed_unit` (đơn vị in trên BCTC) trong `financial_extraction.json` — trước đây bị ghi đè thành "dong". Run cũ không có trường này: eval thử mọi đơn vị. | `src/agents/extraction/financial_extraction.py` |

Thứ tự: `sort_documents.ipynb` (nếu hồ sơ chưa xếp ô) → `local_underwriting_agents.ipynb` → `eval_post_run.ipynb`.

Giới hạn: eval tìm số / tên trong chữ OCR — OCR đọc sai thì báo LỆCH dù hồ sơ gốc đúng (mở `ocr/<file>.txt` để phân biệt). Nhóm bureau chỉ kiểm tra phần nợ xấu / nợ cần chú ý; dự phóng PAKD (5a) chưa tính lại.

Test: `testing/test_eval_post_run_0112.py`.
