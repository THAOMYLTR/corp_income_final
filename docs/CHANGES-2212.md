# Thay đổi 22/12/2026 — Instruction theo bản người dùng gửi

`src/templates/corp-income-guidance.md` thay bằng bản người dùng gửi 22/12, giữ nguyên văn (chỉ định dạng markdown).
Sửa định dạng khi dán: ký tự gạch đầu dòng Word; "()" → "(*)" (dấu sao bị mất khi dán — ghi không escape vì file gửi
nguyên văn cho LLM); "b6." → "6."; "TSĐB" → "TSBĐ"; "->" → "→"; ngoặc kép cong → thẳng; ")-1" / ")− 1" → ") − 1";
dòng gộp hai ý (" - Nếu Chi phí lãi vay…") tách thành hai gạch đầu dòng. Kiểm tra hai chiều bằng script: không mất dòng
nào, không thêm dòng nào ngoài bản người dùng.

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

## Chỗ chính Instruction 22/12 có thể mâu thuẫn / nhầm (giữ nguyên văn — chờ người dùng xác nhận)

| # | Chỗ | Vấn đề |
|---|---|---|
| A | 3. "Biến động doanh thu = DT N-1 / DT N-2" | Không có "− 1", trong khi dòng "mỗi cột … − 1" và Good finance "> 0%" ngụ ý có "− 1" (tỷ số không trừ 1 luôn > 0%) |
| B | 2. Mô hình HĐKD — "Đầu ra: … (Báo cáo khảo sát thực địa → Hợp đồng đầu vào → Hóa đơn đầu vào → Ghi Có TK 131 …)" | Đầu ra nhưng ghi "hợp đồng / hóa đơn đầu vào"; bản trước ghi "Ghi Nợ TK 131" cho doanh thu bán hàng |
| C | 1a "chỗ các nguồn không khớp ghi ở Cảnh báo pháp lý", "Năm thành lập … Cảnh báo nếu không khớp" | Danh sách Cảnh báo pháp lý mới không còn mục lệch tên / NĐDPL / năm thành lập giữa các nguồn |
| D | 1b "Ưu tiên tại Báo cáo khảo sát thực địa" và "Văn bản mới hơn có tỷ lệ thì thay văn bản cũ" | Hai quy tắc chọn tỷ lệ góp vốn có thể ra kết quả khác nhau (thực địa cũ hơn Sổ cổ đông mới) |
| E | Bad finance: "thuế … TH <> 20%, cần cảnh báo để yêu cầu người dùng đánh giá lại"; "DT BQ tháng giảm > 20% → cảnh báo doanh thu suy giảm" | Ghi trong danh sách Bad finance nhưng câu chữ là "cảnh báo" — chưa rõ là tiêu chí Bad finance hay chỉ cảnh báo |
| F | Bad finance / cảnh báo "DTT khác biệt lớn so với …" | Không có ngưỡng "lớn" (code đang dùng lệch > 20% với tờ khai VAT) |
| G | Mục 2 "Cảnh báo khi: Không có một trong 3 địa chỉ" và ô Cảnh báo HĐKD "Không có cả 03 địa chỉ" | Hai mức khác nhau (danh sách chung không in — ô in theo "cả 03") |
| H | Phân công "[chỉ tham khảo — không hiển thị]" | Không còn quy tắc nào mang nhãn này; prompt vẫn coi "DTT lệch sao kê" là chỉ tham khảo, trong khi Instruction mới coi là cảnh báo / Bad finance |

## File LLM đọc kèm Instruction — đã chỉnh theo Instruction 22/12

| File | Thay đổi |
|---|---|
| `src/templates/corp-income-cell-specs.md` | Ô Sản phẩm / dịch vụ: 4 loại hình (sản xuất / thương mại / dịch vụ xây lắp / dịch vụ khác); tên ngành lấy theo báo cáo thực địa, đối chiếu bảng ngành TCB. Ô Cảnh báo HĐKD: danh sách 11 mục theo Instruction (thêm đối tác ≥ 80%, tên đối tác trùng tên DN, TSC lệch giữa ĐKKD / thực địa / ảnh, "không có cả 03 địa chỉ"; bỏ thiếu loại hình, ảnh ↔ sản phẩm, hợp đồng ↔ thực địa, "reflag rủi ro cao", mua đi bán lại). Ghi chú đầu file: Instruction 22/12. |
| `config/prompts/report_writer.md` | Quy tắc 6 không còn cấm xét tên / tỷ trọng đối tác (Instruction mới có cảnh báo đối tác). Quy tắc 11 không còn dựa vào nhãn "[chỉ tham khảo]" (Instruction không còn quy tắc nào mang nhãn) và bỏ "khoản mục tài sản bất thường": nói thẳng hệ thống chưa so DTT với sao kê. |
| `config/prompts/credit_assessment.md` | Như quy tắc 11 ở trên. |
| `src/agents/calculator/industry.py` | Nhãn loại hình "dịch vụ" → "dịch vụ khác". |

Còn chờ quyết định (không sửa): Bad corp dòng **Tham khảo** lợi tức; ghi "đi thuê / sở hữu" sau địa chỉ; Good corp luôn
"Sử dụng" (Instruction mới bỏ "khi không còn rủi ro trung bình trở lên"); DTT lệch sao kê (cảnh báo thật hay chưa kiểm tra);
các mục code ở bảng trên.

## Code chỉnh theo Instruction 22/12 (14:36)

| # | Mục | Đã sửa | File |
|---|---|---|---|
| 1 | CIC hợp lệ | 30 ngày (trước 31) | `cic_metrics.py` (`MAX_REPORT_AGE_DAYS`), `src/eval/coverage.py` |
| 2 | Bad bureau | nợ xấu trong 5 năm (trước 24 tháng) hoặc nợ cần chú ý 12 tháng | `cic_metrics.py` |
| 3 | Good bureau | bỏ điều kiện "không chậm thanh toán thẻ 3 năm" (vẫn đọc từ CIC, không dùng để phân nhóm) | `cic_metrics.py` |
| 4 | Bad finance | thêm: DTT lệch tờ khai VAT cùng kỳ > 20% (năm đủ 12 tháng); thuế TNDN / LNTT khác 20,0% (so đúng, làm tròn 1 số lẻ; bỏ biên ± 2 điểm %); DT BQ tháng năm N (VAT) giảm > 20% so với N-1 (in một lần ở nhận xét 3b) | `financial_metrics.py` |
| 5 | DTT lệch sao kê / phần mềm bán hàng | CHƯA làm: hệ thống chưa trích xuất doanh thu từ sao kê / phần mềm bán hàng. Prompt dặn LLM không tự nêu | — |
| 7 | 1b tỷ lệ góp vốn | ưu tiên Báo cáo khảo sát thực địa → Sổ cổ đông / DS thành viên → Điều lệ → ĐKKD…; TNHH MTV / DNTN giữ ĐKKD trước (chủ sở hữu 100%) | `legal_checks.py` (`_MEMBER_DOC_PRIORITY`, `_SOLE_OWNER_DOC_PRIORITY`) |
| 8 | Cảnh báo pháp lý | đúng danh sách Instruction: chưa xác định KH vay; không hoạt động theo tra cứu MST / theo thực địa; MST không đồng nhất; thay đổi NĐDPL / thành viên 12 tháng; thành viên / tỷ lệ góp vốn không đồng nhất giữa Điều lệ, Sổ cổ đông, thực địa (mới: so cả tỷ lệ; chỉ so 3 loại văn bản này); tổng ≠ 100%. Bỏ khỏi ô: lệch tên / TSC / NĐDPL / năm thành lập, "chưa có kết quả tra cứu", thiếu tỷ lệ, tổng vốn góp ≠ vốn điều lệ, danh sách AML/WL/BL | `legal_checks.py` (`pct_mismatch`, `MEMBER_COMPARE_TYPES`), `appendix_context.py` (`LEGAL_WARNING_CODES`, `_members_differ`) |
| 10 | Địa chỉ | chỉ ghi địa chỉ, không ghi thuê / sở hữu | `corp-income-cell-specs.md` |
| 11 | Bad Corp | chỉ "Không sử dụng" + cơ sở; bỏ dòng lợi tức tham khảo (10/12) | `appendix_context.py` (`income_block`), `cell-specs`, `report_writer.md` |
| — | Good Corp | luôn "Sử dụng" (code ép như Bad / Normal); eval chỉ chấp nhận "Sử dụng" | `report_writer.py` (`assess_credit`), `credit_assessment.md`, `report_writer.md`, `cell-specs`, `src/eval/post_run.py` |
| 12 | Biến động DT | giữ "− 1" (dòng "mỗi cột … − 1" và Good finance "> 0%" của Instruction) | — |

Test: `testing/test_instruction_2212.py` (mới); cập nhật `test_display_1311.py` (thứ tự văn bản cổ đông), `test_brd_1610.py`
(thuế, VAT → Bad finance), `test_brd_2710.py` (thẻ không chặn Good bureau), `test_cic_income_1012.py` (Bad corp không còn tham khảo).

## Câu chữ: "<>" → "khác" / "khác với"

Instruction: 12 chỗ "<>" đổi thành "khác" (TH khác 20%) hoặc "khác với" (hai nội dung so với nhau). Không đổi quy tắc.

## Quyết định 22/12 (15:43)

- Cảnh báo AML / WL / BL và các mục không có trong Instruction: bỏ khỏi ô Cảnh báo pháp lý (giữ như đã sửa).
- Thuế TNDN / LNTT: so đúng 20%, không có biên. Lưu ý: Luật 67/2025/QH15 áp dụng từ kỳ tính thuế 2025 có thuế suất 15%
  (DT năm trước ≤ 3 tỷ) và 17% (trên 3 đến 50 tỷ) — vì vậy (16:18) chọn phương án A: chỉ cảnh báo ở 3b,
  KHÔNG làm Bad finance; bỏ dòng thuế khỏi danh sách Bad finance trong Instruction. Bảng code ở trên (mục 4) theo quyết định này.
- DTT so với sao kê / phần mềm bán hàng: giữ nguyên câu chữ Instruction; code chưa so (chưa có bước trích xuất).
