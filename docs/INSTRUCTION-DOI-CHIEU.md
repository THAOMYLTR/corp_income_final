> **Đã thay thế (22/12):** Instruction hiện tại là bản người dùng gửi 22/12 — xem `docs/CHANGES-2212.md`. File này chỉ còn giá trị lịch sử (đối chiếu bản 17/11 → 07/12).

# Đối chiếu Instruction — bản 17/11 → bản hợp nhất 07/12

File: `src/templates/corp-income-guidance.md` (gửi nguyên văn cho LLM viết báo cáo và LLM nhận định tín dụng).

## Vì sao có bản 07/12

Bản hợp nhất 04/12 viết lại toàn bộ bằng lời mới và nén nội dung. Nhiều dòng không đổi logic bị rút gọn,
đổi chỗ hoặc mất (ví dụ mục "Tính toán tối thiểu" với Hệ số thanh toán hiện hành, cảnh báo "HSTT nhỏ hơn 1",
danh sách "Trích xuất đầy đủ", "Khoản mục tài sản bất thường", "Hoạt động thực tế không phù hợp hồ sơ pháp lý").

Bản 07/12 làm lại theo đúng nguyên tắc:
- Gốc là bản 17/11 (Instruction final + các phần "BỔ SUNG THEO BRD").
- Logic **không đổi** → giữ **nguyên văn** ở đúng hạng mục (mục 1–7 và CÁCH VIẾT).
- Logic có **nhiều lần cập nhật** → chỉ giữ bản **mới nhất**; các phần "BỔ SUNG THEO BRD 16/10, 27/10, 29/10" được gộp vào hạng mục tương ứng, bỏ nhãn đợt.

Kiểm tra bằng máy: mỗi dòng của bản 17/11 hoặc còn nguyên văn trong bản mới, hoặc nằm ở bảng dưới (đã tách ý / được thay).
Test `testing/test_guidance_0712.py` giữ các mục bắt buộc không bị mất lần nữa.

## Các dòng không còn nguyên văn — đi đâu

### Chỉ tách ý / đổi chỗ (logic giữ nguyên)

| Bản 17/11 | Bản 07/12 |
|---|---|
| Phần BỔ SUNG 16/10 mục 1 (ID T24, MST/NĐDPL, năm thành lập, họ tên & tỷ lệ góp vốn, TNHH MTV/DNTN 100%, mối quan hệ, bocaodientu) | Mục 1 → 1a, 1b (nguyên ý, tách dòng) |
| Phần BỔ SUNG 16/10 mục 2 (3 dòng sản phẩm, đối chiếu ảnh / KHDN nội bộ / hợp đồng, địa chỉ, đầu vào–đầu ra) | Mục 2 → Sản phẩm / dịch vụ, Địa chỉ, Mô hình HĐKD, Cảnh báo HĐKD |
| Phần BỔ SUNG 16/10 mục 3 (nguồn, nguyên tắc 1–3, cảnh báo bất thường, trạng thái tài chính, phân nhóm) | Mục 3 → Nguồn và nguyên tắc lấy số, Cảnh báo dấu hiệu bất thường BCTC, Trạng thái tài chính, Phân nhóm tài chính |
| Phần BỔ SUNG 16/10 mục 4 (CIC 1 tháng, S10A/R20, 2.9/2.7, phân nhóm bureau) | Mục 4 → Dư nợ tại TCTD, Phân nhóm bureau |
| Phần BỔ SUNG 27/10 mục 2 (sơ đồ 5 tầng, trái/phải, ≤ 5 đối tác) | Mục 2 → Mô hình HĐKD |
| Phần BỔ SUNG 27/10 mục 3 (tên năm, dòng VAT, biến động mỗi cột) | Mục 3 → 3b, Nguồn và nguyên tắc lấy số |
| Phần BỔ SUNG 29/10 (không bảng Phân nhóm; 1b chép thực địa; "—" dòng tự ẩn; mục 3, 4 code viết; dự phóng theo bảng ngành) | Nguyên tắc chung (Bố cục, Phân công), 1b, mục 2, 5a |
| Mục 7: "Thu nhập doanh nghiệp ghi nhận = (LNST hợp lý − Nghĩa vụ TDH + Khấu hao) × Tỷ lệ góp vốn" | Mục 7 — Giá trị nguồn thu: công thức BỔ SUNG 16/10 (cùng kết quả) + ghi chú "tương đương" công thức cũ |
| "MST không khớp tuyệt đối không giữa…", "…bocaodientu.com.vn" | Sửa lỗi chữ: "không khớp tuyệt đối giữa…", "bocaodientu.gov.vn" |
| Mỗi tiêu đề phụ "**1. Pháp lý doanh nghiệp** [code]", "> Phần bổ sung…" | Bỏ — nội dung đã nằm trong mục chính |

### Được thay bằng quyết định mới hơn

| Bản 17/11 (ý cũ) | Thay bằng | Quyết định |
|---|---|---|
| Good finance: biến động DT năm N > −20% (BỔ SUNG 16/10) | > 0% | BRD 27/10 |
| Chi phí lãi vay không tương quan với dư nợ BQ CIC × 10%/năm | Ngoài khoảng 6% – 14%/năm | BRD 29/10 |
| Doanh thu dự phóng khả thi = min[DT PAKD, DT năm N × (1 + tăng trưởng ngành)] | min[DT PAKD; max(DT thực tế năm kế hoạch theo tờ khai VAT; DT năm N × (1 + tăng trưởng ngành × k))] | 12/11 |
| LNST sử dụng để trả nghĩa vụ TDH (không có quy tắc khi thiếu số) | = 0 khi không xác định được gốc TDH hoặc khấu hao | 10/11 |
| "Phân nhóm (chỉ hiển thị khi POC)" | Không in trên báo cáo; dùng để phân nhóm DN | BRD 29/10 |
| Ô "Nhận xét về pháp lý Khách hàng" (số năm hoạt động, % vốn góp KH vay, có là NĐDPL không, cảnh báo) | Template 05/11 không còn ô này: các cảnh báo nằm ở "Cảnh báo pháp lý" (1b) | Template 05/11 |
| Đầu vào / đầu ra là bảng; "ô thừa ghi —" | Sơ đồ mô hình HĐKD 5 tầng | BRD 27/10 |
| "Không có phương án: ẩn bảng" | Ghi "KH không cung cấp phương án kinh doanh" | Template 05/11 |
| Ô kết luận 1–3 câu + 3 câu ví dụ "Trên cơ sở KHDN…" | Khung Đề xuất / Lý do / Điều kiện / Hồ sơ cần bổ sung | 12/11 (ô Đề xuất chỉ một khung) |
| Khung chung mỗi ô nhận xét: Kết luận / Căn cứ / Cảnh báo / Ảnh hưởng tới quyết định | Mỗi ô LLM có khung riêng; không thêm "Ảnh hưởng tới quyết định" | 12/11 (nhận xét mục 1, 3, 4 do code viết từ 29/10) |
| Ví dụ ĐẠT có "<tên file BCTC>", "(<tên file VAT>)" | Ví dụ không ghi tên file | BRD 29/10 |

### Đã quyết định (07/12)

| Bản 17/11 | Quyết định | Hiện tại |
|---|---|---|
| Khung ô kết luận có "Rủi ro còn lại & biện pháp giảm thiểu" và "câu hỏi cho ĐVKD" | **Không thêm lại** | Khung ô Đề xuất: Đề xuất / Lý do / Điều kiện / Hồ sơ cần bổ sung |
| "Khoản mục tài sản bất thường" (cảnh báo mục 3) | **Giữ trong Instruction, không hiển thị trên báo cáo; không nối lại hàm** `structure_remarks` | Instruction ghi "[chỉ tham khảo — không hiển thị]" |
| "DTT khác biệt lớn so với sao kê / phần mềm bán hàng" | **Giữ trong Instruction, không hiển thị; không làm phần so sánh** | Tách thành dòng riêng "[chỉ tham khảo — không hiển thị]"; dòng so với tờ khai VAT (> 20%) vẫn hiển thị |
| "Loại trừ doanh thu với nhóm mua đi bán lại (nếu có)" | Giữ | Code chưa tự loại trừ; LLM nêu trong Lý do / Điều kiện của Đề xuất |

Quy tắc "[chỉ tham khảo — không hiển thị]": code không tính, không có trong template; prompt
`report_writer.md` (quy tắc 11) và `credit_assessment.md` cấm LLM viết các kiểm tra này vào bất kỳ ô nào
hoặc dùng làm rủi ro / lý do / điều kiện.
