# Thay đổi 22/12/2026 — Instruction theo bản người dùng gửi

`src/templates/corp-income-guidance.md` thay bằng bản người dùng gửi 22/12, giữ nguyên văn (chỉ định dạng markdown).
Sửa định dạng khi dán: ký tự gạch đầu dòng Word; "()" → "(\*)" (dấu sao bị mất khi dán); "b6." → "6."; "TSĐB" → "TSBĐ";
dòng gộp hai ý (" - Nếu Chi phí lãi vay…") tách thành hai gạch đầu dòng.

Test cập nhật theo nội dung mới: `testing/test_guidance_0712.py` (danh sách quy tắc bắt buộc), `test_cic_income_1012.py`,
`test_business_type_0812.py`.

## Instruction mới khác code / prompt hiện tại (chưa sửa — chờ quyết định)

| # | Instruction 22/12 | Code / prompt hiện tại |
|---|---|---|
| 1 | CIC hợp lệ trong 30 ngày | 31 ngày (`MAX_REPORT_AGE_DAYS`) |
| 2 | Bad bureau: nợ xấu trong 5 năm | nợ xấu trong 24 tháng (`BAD_DEBT_LOOKBACK_DAYS = 730`) |
| 3 | Good bureau: không nợ cần chú ý 12 tháng, không nợ xấu 5 năm, dư nợ BQ / DT BQ tháng ≤ ngưỡng | còn điều kiện "không chậm thanh toán thẻ 3 năm" |
| 4 | Bad finance thêm: DTT ≠ tờ khai VAT / sao kê / phần mềm bán hàng; thuế TNDN / LNTT ≠ 20%; DT BQ tháng (VAT) giảm > 20% | Bad finance chỉ 4 tiêu chí a–d; ba điều kiện này hiện chỉ là cảnh báo |
| 5 | DTT ≠ sao kê / phần mềm bán hàng là cảnh báo thật | code chỉ so tờ khai VAT; prompt report_writer / credit_assessment cấm LLM nhắc "DTT lệch sao kê" (quyết định 07/12) |
| 6 | "Khoản mục tài sản bất thường" không còn | prompt vẫn nhắc trong quy tắc "[chỉ tham khảo — không hiển thị]" |
| 7 | 1b: tỷ lệ góp vốn ưu tiên Báo cáo khảo sát thực địa → Sổ cổ đông / DS thành viên → Điều lệ | ưu tiên Sổ cổ đông → ĐKKD → tra cứu → Điều lệ (`_MEMBER_DOC_PRIORITY`); thực địa chỉ bổ sung người |
| 8 | Cảnh báo pháp lý: thêm "không hoạt động theo kết quả thực địa", "thành viên / tỷ lệ góp vốn không đồng nhất giữa Điều lệ, Sổ cổ đông, thực địa"; bỏ lệch tên / TSC / NĐDPL / năm thành lập, nợ thuế / BHXH, nội bộ chưa cập nhật | code vẫn sinh các cảnh báo cũ |
| 9 | Cảnh báo HĐKD: thêm đối tác ≥ 80%, tên đối tác trùng tên DN; bỏ đối chiếu ảnh ↔ sản phẩm, hợp đồng ↔ thực địa, mua đi bán lại; "Không có cả 03 địa chỉ" | danh sách của ô trong `corp-income-cell-specs.md` vẫn là danh sách cũ |
| 10 | Địa chỉ: không còn ghi đi thuê / sở hữu | `cell-specs` vẫn yêu cầu "(… / chưa xác định đi thuê hay sở hữu)" |
| 11 | Bad Corp: "Không khuyến nghị sử dụng" — không nhắc lợi tức tham khảo | code + `cell-specs` vẫn in lợi tức / cổ tức tham khảo cho Bad corp (quyết định 10/12) |
| 12 | "Biến động doanh thu = DT N-1 / DT N-2" (không "− 1"); dòng "mỗi cột … − 1" vẫn giữ | code tính "− 1" |
