# Thay đổi 04/12/2026 — chuyển sang Claude Sonnet 5.5 (effort) và Instruction hợp nhất

## 1. LLM: Claude Sonnet 5.5 của ngân hàng

Sonnet 5.5 **không nhận** `temperature` / `top_p` / `top_k` (trả lỗi 400) và luôn suy nghĩ trước khi trả lời;
độ sâu suy nghĩ chỉnh bằng **effort** (`low` / `medium` / `high`).

| Mục | Thay đổi | File |
|---|---|---|
| `build_llm` | `temperature` chỉ gửi khi lời gọi truyền vào (mặc định không gửi). Tham số mới `effort` (hoặc biến `LLM_EFFORT`) gửi trong body: `{"output_config": {"effort": …}}`; endpoint không nhận thì đặt `LLM_EFFORT_PARAM=reasoning_effort` → `{"reasoning_effort": …}`. Giá trị sai báo lỗi ngay khi build. | `src/config.py` |
| Notebook chính — cell 2 | Khối D: `MODEL_*` = `analytics_ai.rmd_bau.claude-sonnet-5-5-rmd_bau`, `LLM_EFFORT=medium`, `LLM_MAX_TOKENS=32000`, `LLM_TIMEOUT_SECONDS=300` (phần suy nghĩ tính vào token đầu ra và cần thêm thời gian). URL + token vẫn trong `.env`. | `local_underwriting_agents.ipynb` |
| Notebook chính — cell Config | Bỏ `temperature`; effort theo vai trò: phân loại `low`; pháp lý cơ bản, cổ đông, BCTC, viết báo cáo `medium`; người đại diện, nợ thuế / tranh chấp `low`. | như trên |
| `sort_documents.ipynb` | Cell 2 khối D như trên; phân loại `effort="low"`. | `sort_documents.ipynb` |
| `.env.example` | Mặc định là Sonnet 5.5 của ngân hàng (trước đây vẫn ghi gpt-4o / gpt-4o-mini từ bản đầu): `LLM_PROVIDER` để trống (tự chọn `databricks_invocations`), `MODEL_*` = `analytics_ai.rmd_bau.claude-sonnet-5-5-rmd_bau`, `ANTHROPIC_API_BASE` + `DATABRICKS_API_TOKEN`, `LLM_EFFORT`, `LLM_EFFORT_PARAM`, `LLM_MAX_TOKENS=32000`, `LLM_TIMEOUT_SECONDS=300`. OpenAI / Anthropic / Databricks serving giữ làm khối thay thế. | `.env.example` |
| Cell 2 (3 notebook) | Khối Sonnet 5.5 lên đầu, ghi "ĐANG DÙNG"; OpenAI / Databricks serving / Anthropic chuyển xuống mục "THAY THẾ — KHÔNG DÙNG". | `local_underwriting_agents.ipynb`, `sort_documents.ipynb`, `compare_classifiers.ipynb` |
| Biến `LLM_SEND_TEMPERATURE` (bản Databricks) | Không cần nữa: code không gửi temperature trừ khi truyền vào. | — |

Kiểm tra sau khi đổi: chạy cell `check_llm_setup(config)` — gọi thử mỗi model với đúng effort.

## 2. Instruction hợp nhất (`src/templates/corp-income-guidance.md`)

Trước: phần gốc + 3 phần "BỔ SUNG THEO BRD 16/10 / 27/10 / 29/10" chồng nhau (340 dòng), có chỗ mâu thuẫn
(vd Good finance "> −20%" và "> 0%"; công thức nguồn thu ghi 2 cách; ô nhận xét pháp lý do LLM viết đã bỏ).
Nay: **một bản duy nhất, 182 dòng**, theo nguyên tắc: hạng mục có nhiều lần cập nhật → giữ logic mới nhất;
không đổi → giữ nguyên. Không còn ngày / nhãn đợt BRD trong file. Lịch sử thay đổi nằm ở `docs/CHANGES-*.md`.

Logic hiện hành được ghi (khớp code): ưu tiên nguồn 1a; năm thành lập (02/12); 1b (TNHH MTV / DNTN 100%,
người vay "(*)"); cảnh báo pháp lý; 6 ô LLM mục 2 và 5b; mô hình HĐKD; cách lấy số BCTC (kiểm toán trước thuế,
TT133); công thức; 3a (≥ 20%, hai cột %, HSTT < 1 / 1–3 / > 3, bất thường BCTC); 3b (VAT, phân khúc, chất lượng
LN = (LN khác + DT TC) / LNTT < 25% / 25–< 50% / ≥ 50%, ROS ngành, cảnh báo); Bad / Good / Normal finance
(Good: DT > 0%); CIC 31 ngày, bureau; Bad / Good / Normal corp (chỉ MST mới Bad); PAKD (DT khả thi có sàn VAT,
k = 1,5 Good corp); khung ô Đề xuất; giá trị nguồn thu (gốc TDH − khấu hao, = 0 khi thiếu).

Các prompt gửi LLM cũng bỏ nhãn đợt ("[BRD 29/10]", "[Sửa …]", "[13/11]"…), nội dung giữ nguyên:
`config/prompts/*.md`, `src/templates/corp-income-cell-specs.md`. `report_writer.md` viết lại gọn (15 → 10 quy tắc,
bỏ quy tắc trùng với Instruction).

## 3. So sánh model ở bước phân loại (độ chính xác + chi phí)

| Mục | Nội dung | File |
|---|---|---|
| Notebook mới | `compare_classifiers.ipynb`: tạo file đáp án từ bảng phân loại của `sort_documents` (người kiểm tra sửa cột `ma_loai_dung`), cho từng model phân loại MỌI file bằng đúng prompt của pipeline `RUNS` lần, ra bảng tổng hợp + danh sách file phân sai, lưu `logs/so_sanh_phan_loai_<giờ>.csv` (và `_chi_tiet_`). | `compare_classifiers.ipynb` |
| Chỉ số | Độ chính xác theo mã loại, theo ô upload, trên file mơ hồ (từ khóa không đủ chắc — chỉ những file này gọi LLM khi chạy thật), độ chính xác pipeline (từ khóa + model); độ ổn định giữa các lần; số lỗi; token vào / ra trung bình (token ra gồm phần suy nghĩ); thời gian; chi phí tổng, / 1.000 file nếu mọi file gọi LLM, / 1.000 file khi chạy thật. Giá / 1 triệu token do người dùng nhập. | `src/eval/classifier_compare.py` (mới) |
| `build_llm` | Tham số `effort_param` cho từng lời gọi (vd Sonnet `output_config`, GLM `reasoning_effort` chạy cùng lúc). | `src/config.py` |

Test: `testing/test_config.py` (`Effort0412Test`), `testing/test_classifier_compare_0412.py`.
