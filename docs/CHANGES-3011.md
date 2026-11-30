# Thay đổi 30/11/2026 — notebook phân loại hồ sơ chạy riêng

| Mục | Nội dung | File |
|---|---|---|
| Notebook mới | `sort_documents.ipynb`: đọc hồ sơ thô `RAW_DIR/<case>/` (thư mục con tùy ý), phân loại theo document matrix, **chép** sang `CASES_DIR/<case>/<ô upload>/`. File gốc giữ nguyên. | `sort_documents.ipynb` |
| Phân loại | Dùng đúng `Supervisor._classify_document` của notebook chính, không giới hạn ô: từ khóa trong `document_matrix.yaml`; LLM (`MODEL_DOCUMENT`) chỉ khi hai loại sát điểm. Không nhận diện được → `ho_so_khac`. File trùng nội dung chỉ chép một lần. | `src/utils/sorting.py` (mới) |
| Bảng phân loại | `logs/phan_loai/<case>.csv`: file gốc, ô upload, mã + tên loại hồ sơ, nguồn, độ tin cậy, cách phân loại (từ khóa / LLM / sửa tay / không nhận diện), cần xem lại (không nhận diện, LLM lỗi, độ tin cậy < 0,8), lý do, đọc bằng, file đích. | như trên |
| Sửa phân loại | `CORRECTIONS = {case: {tên file: tên ô hoặc mã loại hồ sơ}}`, chạy lại: các file lần trước đã chép bị xóa và chép lại theo bảng mới. | như trên |
| OCR | Cache theo nội dung file → notebook chính không OCR lại nếu cùng cache. Đặt `OCR_CACHE_DIR` trên Volume để giữ cache giữa các lần chạy / cluster. | (có sẵn) |
| Notebook chính | Chỉ thêm ghi chú ở cell thông số. Không đổi cách chạy. | `local_underwriting_agents.ipynb` |

Thứ tự: `sort_documents.ipynb` (xem bảng, sửa `CORRECTIONS` nếu cần) → `local_underwriting_agents.ipynb` với cùng `CASES_DIR`, `TESTCASE_IDS`.

Test: `testing/test_sorting_3011.py`.
