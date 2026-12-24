# Thay đổi 24/12 — Tỷ lệ góp vốn "83,000" = 83%

- `config/prompts/shareholders_extraction.md`: số trong cột tỷ lệ luôn là phần trăm; "83,000" ghi 83.
- `src/agents/calculator/legal_checks.py`: `parse_pct` gọi thêm `_fix_pct_scale` — tỷ lệ từ 1.000 đến 100.000 thì chia 1.000 (83000 → 83); tỷ lệ > 100 khác thì coi như không đọc được.
- `src/agents/extraction/shareholders_extraction.py` + `structured_extraction.py`: `"ownership_pct": 83,500` không có ngoặc kép làm hỏng JSON và mất cả danh sách thành viên → sửa thành 83.5 trước khi đọc JSON; tỷ lệ được đổi thành số ngay sau khi trích xuất.
- `src/eval/coverage.py`: dùng cùng `parse_pct` khi chấm tỷ lệ góp vốn.
- `testing/test_pct_2412.py`: test mới.
