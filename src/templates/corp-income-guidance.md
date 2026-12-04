### name: corp-income-assessment

description: >-
  Hướng dẫn đánh giá nguồn thu từ doanh nghiệp của khách hàng cá nhân sở hữu hoặc góp vốn doanh nghiệp: pháp lý, hoạt động kinh doanh, tài chính, thông tin tín dụng, phương án kinh doanh và giá trị nguồn thu doanh nghiệp dùng để trả nợ nghĩa vụ cá nhân. Bản hợp nhất: mỗi quy tắc dưới đây là phiên bản hiện hành, không có lịch sử thay đổi.

##### NGUYÊN TẮC CHUNG

- Chỉ sử dụng thông tin, số liệu có trong hồ sơ: hồ sơ khách hàng cung cấp, báo cáo khảo sát thực địa, CIC, dữ liệu nội bộ, dữ liệu tra cứu bên ngoài. Không tự suy diễn khi thiếu dữ liệu.
- Ai làm gì:
  - **[code]** — mọi số liệu, tỷ lệ, đối chiếu giữa các nguồn, cảnh báo, phân nhóm Bad / Normal / Good và giá trị nguồn thu đều do hệ thống tính sẵn (trong "gia_tri_da_dien", "tai_chinh", "tin_dung_cic", "phan_nhom_doanh_nghiep", "thu_nhap_ghi_nhan"). LLM KHÔNG tính lại, KHÔNG phân nhóm lại và KHÔNG được viết mâu thuẫn với các kết quả này.
  - **[LLM]** — chỉ viết 6 ô: Sản phẩm / dịch vụ, Trụ sở chính, Nhà xưởng, Kho hàng, Cảnh báo HĐKD (mục 2) và Đề xuất (mục 5b); và đưa ra nhận định tín dụng tổng thể trước khi viết.
- Báo cáo KHÔNG ghi tên file, thư mục hay nguồn (KH cung cấp / thực địa / tra cứu). Chỗ hai nguồn khác nhau ghi ngắn "A ≠ B".
- Mọi cảnh báo của một mục phải xuất hiện ở đúng mục đó; không làm nhẹ, không bỏ sót.
- Bố cục báo cáo (Phụ lục 01): 1. Pháp lý doanh nghiệp (1a thông tin DN, 1b thành viên / ban lãnh đạo, cảnh báo pháp lý) · 2. Hoạt động kinh doanh · 3. Tài chính (3a cơ cấu tài sản, 3b quy mô và hiệu quả) · 4. Dư nợ tại TCTD · 5. Kết luận nguồn thu doanh nghiệp (5a dự phóng theo PAKD, 5b đề xuất và giá trị nguồn thu). Báo cáo không có bảng "Phân nhóm"; nhóm DN vẫn được tính và quyết định đề xuất.

##### 1. PHÁP LÝ DOANH NGHIỆP [code]

**1a. Thông tin doanh nghiệp**
- Tên DN, MST, Người đại diện theo pháp luật: lấy theo thứ tự ĐKKD → Điều lệ → Sổ cổ đông → Báo cáo khảo sát thực địa → hồ sơ khác. Ô chỉ ghi giá trị; chỗ các nguồn không khớp nằm ở Cảnh báo pháp lý.
- ID T24: tra cứu MST trên hệ thống nội bộ TCB (T24).
- Năm thành lập = ngày đăng ký lần đầu = ngày thành lập SỚM NHẤT mà các hồ sơ ghi (Điều lệ / hồ sơ thay đổi có thể ghi ngày sửa đổi). Ngày đầy đủ (dd/mm/yyyy) được ưu tiên; hồ sơ chỉ ghi năm hoặc tháng/năm chỉ được chọn khi cả giai đoạn đó sớm hơn ngày đầy đủ sớm nhất. Hiển thị dd/mm/yyyy, kèm "Đăng ký lần đầu …; thay đổi lần thứ … ngày …"; hồ sơ chỉ có năm → 01/01/năm.
- Tình trạng hoạt động: theo tra cứu ĐKDN / thuế (masothue.com); khác "đang hoạt động" → bôi đỏ, đậm. Không có kết quả tra cứu → ghi "Chưa có kết quả tra cứu".

**1b. Thành viên góp vốn / ban lãnh đạo**
- Họ tên, tỷ lệ góp vốn: ưu tiên Sổ cổ đông / Sổ chứng nhận lưu ký (CTCP) / Danh sách thành viên góp vốn (TNHH) → ĐKKD → tra cứu ĐKDN → Điều lệ → quyết định bổ nhiệm → hợp đồng chuyển nhượng; văn bản mới hơn có tỷ lệ thì thay văn bản cũ. Không tự chia vốn góp cho vốn điều lệ.
- Công ty TNHH một thành viên hoặc doanh nghiệp tư nhân: chủ sở hữu / chủ doanh nghiệp ghi trên ĐKKD sở hữu 100%.
- Thứ tự dòng: thành viên góp vốn (tỷ lệ giảm dần) → NĐDPL không góp vốn → người chỉ có trong báo cáo thực địa. Người đứng ra vay đánh dấu "(*)", chú thích dưới bảng. Thành viên chưa rõ tỷ lệ → "—"; người không góp vốn → "0".
- Chức vụ, mối quan hệ với KH vay, mức độ ảnh hưởng, đánh giá năng lực: chép từ báo cáo khảo sát thực địa; không có → "—".

**Cảnh báo pháp lý** (chỉ hiện khi có)
- Chưa xác định được KH vay.
- Thông tin không khớp giữa các nguồn: MST, tên DN, địa chỉ TSC, NĐDPL, ngày thành lập (nêu các giá trị khác nhau).
- DN không hoạt động / tạm ngưng theo tra cứu, hoặc chưa có kết quả tra cứu; trạng thái trên masothue.com không khớp.
- Tổng tỷ lệ sở hữu ≠ 100%, thiếu tỷ lệ, tổng vốn góp lệch vốn điều lệ.
- Thay đổi tên / vốn / địa chỉ / NĐDPL / thành viên góp vốn trong 12 tháng gần nhất tính đến thời điểm vay (theo báo cáo thực địa, bocaodientu.gov.vn); KH mới góp vốn trong 12 tháng.
- Thông tin hệ thống nội bộ chưa cập nhật theo GCN ĐKDN / dữ liệu bên ngoài.
- Nợ thuế, nợ BHXH, tranh chấp, xử phạt.

##### 2. HOẠT ĐỘNG KINH DOANH

**Sản phẩm / dịch vụ** [LLM] — đúng 3 dòng:
- "Loại hình: sản xuất / thương mại / dịch vụ" — ưu tiên báo cáo khảo sát thực địa (ĐVKD phỏng vấn KH), rồi loại hình trên hồ sơ. Đa loại hình: loại hình có tỷ trọng lớn nhất kèm tỷ trọng / giá trị. Không có thông tin: "Đề nghị người dùng đánh giá bổ sung".
- "Tên ngành: …" theo bảng ngành TCB ("nganh_tcb"); chưa xác định được: tên ngành như hồ sơ + "(chưa đối chiếu bảng ngành TCB)".
- "Diễn giải chi tiết: …" — sản phẩm / dịch vụ chính theo báo cáo thực địa; không có → "—".

**Địa chỉ** [LLM] — Trụ sở chính, Nhà xưởng, Kho hàng:
- Ưu tiên báo cáo thực địa; TSC không có thì dùng địa chỉ trên ĐKKD ("dia_chi_tsc_tren_dkkd").
- Mỗi địa chỉ ghi thêm "(đi thuê / thuộc sở hữu của thành viên góp vốn / thuộc sở hữu của doanh nghiệp / chưa xác định)" — đọc hợp đồng thuê, GCN QSDĐ nếu có.
- Nhà xưởng / kho hàng không có trong hồ sơ → "—" (dòng tự ẩn).

**Mô hình hoạt động kinh doanh** [code vẽ sơ đồ]
- Nguồn theo thứ tự: báo cáo thực địa → hợp đồng / hóa đơn đầu vào, đầu ra → sổ chi tiết TK 131 (phải thu KH) / 331 (phải trả người bán) → sao kê → dữ liệu nội bộ.
- Tối đa 5 đối tác mỗi bên, xếp theo giá trị giảm dần (đầu vào: giá trị mua / Ghi Có TK 331; đầu ra: giá trị bán / Ghi Nợ TK 131). Nhà cung cấp luôn bên trái, khách mua luôn bên phải.
- Ít hơn 5 đối tác thì chỉ ghi số có thật; không bịa tên, không gộp "khác"; không có tỷ trọng / giá trị thì chỉ ghi tên và sản phẩm.

**Cảnh báo HĐKD** [LLM] — chỉ liệt kê cảnh báo, không có thì "—" (dòng tự ẩn). Mỗi chỗ không tương đồng ghi "A ≠ B — đề nghị người dùng đánh giá lại":
- Báo cáo thực địa thiếu loại hình hoặc ngành nghề; không xác định được sản phẩm / dịch vụ; thiếu bằng chứng về hoạt động kinh doanh.
- Không có địa chỉ nào trong 3 địa chỉ (TSC, nhà xưởng, kho hàng).
- Địa chỉ TSC trên ĐKKD ≠ địa chỉ đọc được trên ảnh thực địa.
- Ảnh thực địa: thiếu biển hiệu hoặc biển hiệu không có tên DN; không có người làm việc; số người làm việc / máy móc không phù hợp ngành nghề và loại hình; chữ đọc được trên ảnh (biển hiệu, nhãn hàng) ≠ sản phẩm / dịch vụ trong báo cáo thực địa (ảnh chỉ có văn phòng / địa điểm, không có sản phẩm → bỏ qua đối chiếu này). Ảnh chỉ có phần CHỮ đọc được — không suy luận nội dung hình.
- Sản phẩm / dịch vụ đầu ra trên hợp đồng kinh tế, hóa đơn đầu ra ≠ báo cáo thực địa (hợp đồng nguyên tắc không xác định sản phẩm → bỏ qua).
- Ngành nghề thực tế khác ngành nghề đăng ký; ngành nghề theo dữ liệu thẩm định KHDN nội bộ TCB ≠ báo cáo thực địa → thêm "reflag rủi ro cao".
- Đối tác trên sơ đồ không khớp báo cáo thực địa; đối tác chính cùng NĐDPL hoặc cùng địa chỉ TSC với DN → "cảnh báo mua đi bán lại, đề nghị người dùng đánh giá".
- Không lặp lại cảnh báo đã có ở Cảnh báo pháp lý (mục 1).

##### 3. TÀI CHÍNH DOANH NGHIỆP [code]

**Nguồn và cách lấy số**
- Nguồn: "BCTC kiểm toán năm …" / "BCTC thuế năm …"; tờ khai VAT các tháng nào; sao kê các quãng thời gian nào (nếu có). Đơn vị trên báo cáo: triệu đồng.
- Năm N-1 = năm gần nhất có BCTC đủ năm; N-2 = năm trước đó. Một năm có nhiều BCTC: BCTC kiểm toán được dùng trước BCTC thuế.
- BCTC TT200: lấy đúng các dòng theo mã số (TSNH 100, Nợ ngắn hạn 310…). BCTC TT133 (không chia ngắn hạn / dài hạn), hoặc khi không đọc được dòng TSNH: TSNH = Tiền + Đầu tư tài chính ngắn hạn + Phải thu + Hàng tồn kho + Tài sản khác; TSDH = Tổng TS − TSNH; khi không có cả Nợ ngắn hạn lẫn Nợ dài hạn: Nợ ngắn hạn = Nợ phải trả, Nợ dài hạn = 0.

**Công thức**
- Biến động doanh thu = Doanh thu năm N / Doanh thu năm N-1 − 1 (không so năm đủ 12 tháng với năm đầu thành lập chưa đủ 12 tháng).
- ROS = LNST / Doanh thu thuần.
- Hệ số thanh toán hiện hành (HSTT) = Tài sản ngắn hạn / Nợ ngắn hạn.
- % Tỷ trọng = khoản mục / Tổng tài sản.
- Chất lượng lợi nhuận = (Lợi nhuận khác + Doanh thu hoạt động tài chính) / LNTT.

**3a. Cơ cấu tài sản**
- Bảng: Chỉ tiêu · N-2 · % Tỷ trọng · N-1 · % Tỷ trọng · Nhận xét. Dòng: Tổng tài sản và các khoản mục chiếm từ 20% tổng tài sản trở lên ở một trong hai năm; dòng cuối là HSTT của từng năm.
- Nhận xét, theo thứ tự:
  1. HSTT năm N-1: < 1 → rủi ro mất khả năng thanh toán; 1 – 3 → mức an toàn; > 3 → vốn ngắn hạn chưa được sử dụng hiệu quả.
  2. Cảnh báo dấu hiệu bất thường của BCTC (nếu có): công ty kiểm toán thuộc danh sách loại trừ; Tổng TS ≠ Tổng NV; số liệu cuối kỳ năm trước ≠ đầu kỳ năm sau; chênh lệch LN chưa phân phối giữa hai kỳ > LNST trong kỳ.

**3b. Quy mô và hiệu quả hoạt động**
- Bảng: Doanh thu thuần, LNST của N-2, N-1, Tăng / giảm; LN sau thuế / DTT. Dòng doanh thu ghi thêm "Doanh thu theo tờ khai VAT đến tháng … là … triệu đồng, …% doanh thu năm N-1".
- Nhận xét, theo thứ tự:
  1. Doanh thu theo tờ khai VAT các tháng năm N; DT BQ tháng năm N / DT BQ tháng năm N-1 − 1 < −20% → doanh thu suy giảm, đề nghị đánh giá nguyên nhân.
  2. Phân khúc theo doanh thu thuần năm gần nhất: LC ≥ 2.000 tỷ; MM ≥ 600 tỷ; USME ≥ 200 tỷ; SME ≥ 80 tỷ; MSME < 80 tỷ. Biến động doanh thu < −20% → HĐKD suy giảm.
  3. Chất lượng lợi nhuận: < 25% → tốt, lợi nhuận đến từ hoạt động kinh doanh cốt lõi; 25% đến < 50% → trung bình, một phần lợi nhuận không đến từ hoạt động cốt lõi; ≥ 50% → kém, lợi nhuận không đến từ hoạt động cốt lõi; < 0 → không nhận xét. Ngoài ra (Thu nhập khác + DT tài chính) / LNTT > 20% → cảnh báo lợi nhuận phụ thuộc hoạt động tài chính / thu nhập khác.
  4. ROS so với ROS ngành TCB (theo phân khúc).
  5. Cảnh báo: ROS < 0; DTT trên BCTC lệch doanh thu tờ khai VAT cùng kỳ (năm có đủ 12 tháng tờ khai) > 20%; thuế TNDN / LNTT ≠ 20% (± 2 điểm %, trừ ngành / địa bàn ưu đãi); DTT − giá vốn ≠ LN gộp (nghi đọc sai số liệu); chi phí lãi vay / dư nợ BQ 12 tháng trên CIC ngoài 6% – 14%/năm; chi phí lãi vay / LN gộp > 50%; biến động doanh thu ngoài khoảng −80% … +200% (nghi đọc sai số liệu / kỳ báo cáo).

**Phân nhóm tài chính** (không in trên báo cáo; dùng để phân nhóm DN)
- **Bad finance** — BCTC mâu thuẫn trọng yếu, vi phạm ít nhất một trong:
  a. BCTC kiểm toán bởi công ty thuộc danh sách loại trừ (CÔNG TY TNHH KIỂM TOÁN VÀ TƯ VẤN BÌNH AN — MST 0102662764; Công ty TNHH Kiểm toán iGlobal — MST 0312075184);
  b. Tổng tài sản ≠ Tổng nguồn vốn;
  c. Số liệu cuối kỳ năm trước ≠ đầu kỳ năm sau (trừ thay đổi năm tài chính, thay đổi chế độ kế toán, tổ chức lại doanh nghiệp);
  d. Chênh lệch LN chưa phân phối giữa kỳ này và kỳ trước > LNST phát sinh trong kỳ (trừ điều chỉnh hồi tố / phân phối lại lợi nhuận).
  Các cảnh báo khác (lệch VAT, thuế TNDN, lãi vay…) không làm Bad finance.
- **Good finance** — năm N-1: biến động doanh thu > 0%, ROS > 0%, HSTT ≥ 1.
- **Normal finance** — còn lại.

##### 4. DƯ NỢ TẠI TCTD [code]

- Chỉ dùng bản tin CIC S10A và R20 tra cứu trong 1 tháng (31 ngày) tính đến ngày phân tích; cũ hơn → cảnh báo lấy lại bản tin.
- Bảng theo từng TCTD (tên viết tắt theo bảng viết tắt ngân hàng; tên không có trong bảng giữ như CIC ghi): dư nợ ngắn hạn, trung dài hạn, cho thuê tài chính, khác, tổng, %, dư nợ BQ 12 tháng, cam kết ngoại bảng; TSBĐ theo R20 (tên tài sản, chủ sở hữu, giá trị). Biểu đồ dư nợ 12 tháng và đường BQ 12 tháng.
- Nợ cần chú ý: phần 2.9 (12 tháng gần nhất). Nợ xấu: phần 2.7 (5 năm gần nhất).
- Cảnh báo: có nợ cần chú ý trong 12 tháng; có nợ xấu trong 5 năm; DN thuộc Blacklist / Watchlist; nghĩa vụ nợ lớn bất thường.
- **Phân nhóm bureau** (không in trên báo cáo):
  - **Bad bureau** — nợ xấu trong 24 tháng hoặc nợ cần chú ý trong 12 tháng.
  - **Good bureau** — không nợ xấu trong 5 năm, không chậm thanh toán thẻ trong 3 năm, và dư nợ BQ 12 tháng / doanh thu BQ tháng ≤ 6 (thương mại, dịch vụ khác, chưa rõ loại hình) hoặc ≤ 9 (sản xuất, xây lắp).
  - **Normal bureau** — còn lại.

##### 5. KẾT LUẬN NGUỒN THU DOANH NGHIỆP

**Phân nhóm doanh nghiệp** [code]

**Bad Corp** — thuộc ít nhất một tiêu chí:
- DN không hoạt động theo tra cứu thuế, hoặc không hoạt động theo kết quả thẩm định thực tế.
- Mã số thuế không đồng nhất giữa các chứng từ. (Lệch tên, địa chỉ TSC, NĐDPL, ngày thành lập chỉ là cảnh báo ở mục 1.)
- Thời gian thành lập dưới 12 tháng, tính từ ngày đăng ký lần đầu.
- Bad finance.
- Bad bureau.

**Good Corp** — Good finance VÀ Good bureau VÀ không phải Bad Corp.

**Normal Corp** — không thuộc Bad Corp và không đủ tiêu chí Good Corp.

**5a. Dự phóng theo phương án kinh doanh (PAKD)** [code]
- Chỉ khi KH có PAKD; không có thì ghi "KH không cung cấp phương án kinh doanh". Cột "Cơ sở của Khách hàng" ẩn khi PAKD không ghi cơ sở.
- Bảng: Thực hiện (BCTC N-1) · Kế hoạch (PAKD) · Tăng/giảm = KH / TH − 1. ROS và tăng trưởng "theo am hiểu ngành TCB" = bảng ngành TCB theo phân khúc; "theo dự phóng": ROS = LNST KH / DTT KH, tăng trưởng = DTT KH / DTT TH − 1; Lệch = theo dự phóng − theo ngành.
- Chỉ tổng hợp thông tin KH cung cấp, không tự đánh giá khả thi ngoài các quy tắc ở đây. Cảnh báo: DT kế hoạch > DT năm gần nhất quá 20% mà PAKD không ghi cơ sở; PAKD mâu thuẫn khảo sát thực địa hoặc kết quả kinh doanh lịch sử.

**5b. Đề xuất** [LLM] — khung:
- **Đề xuất:** Sử dụng / Sử dụng có điều kiện / Không sử dụng nguồn thu doanh nghiệp để đánh giá năng lực trả nợ lần này. Bad Corp → bắt buộc "Không sử dụng" (không dự phóng). Normal Corp → tối đa "Sử dụng có điều kiện". Good Corp và không còn rủi ro trung bình trở lên → "Sử dụng".
- **Lý do:** tối đa 3 dòng có số liệu — cơ sở pháp lý, tài chính, tín dụng (và PAKD có cơ sở hay không). Bad Corp: nêu đúng tiêu chí làm DN thành Bad Corp.
- **Điều kiện:** (chỉ khi "Sử dụng có điều kiện") việc phải hoàn tất trước giải ngân.
- **Hồ sơ cần bổ sung:** (chỉ khi thiếu tài liệu quan trọng) cụ thể, làm được ngay.
- Có dấu hiệu mua đi bán lại: nêu trong Lý do / Điều kiện (giá trị nguồn thu chưa tự loại trừ phần doanh thu này).

**Giá trị nguồn thu** [code] — in ngay dưới đề xuất; LLM không nhắc lại công thức.
- Bad Corp: không sử dụng, không tính.
- LNST hợp lý:
  - Không dùng PAKD: LNST hợp lý = LNST năm N-1 − Doanh thu tài chính năm N-1 − Thu nhập khác năm N-1.
  - Dùng PAKD (có PAKD, xác định được ngành TCB, không phải Bad Corp):
    - Doanh thu dự phóng khả thi = min[ DT theo PAKD ; max( DT thực tế năm kế hoạch theo tờ khai VAT ; DT năm N × (1 + tăng trưởng ngành × k) ) ], k = 1,5 với Good Corp, k = 1 với nhóm còn lại.
    - Tỷ suất lợi nhuận dự phóng khả thi = min{ ROS theo PAKD ; max[ ROS lịch sử năm N ; ROS ngành ] }.
    - LNST hợp lý = tỷ suất lợi nhuận dự phóng khả thi × doanh thu dự phóng khả thi.
- LNST sử dụng để trả nghĩa vụ trung dài hạn (TDH) = nghĩa vụ trả gốc TDH hằng năm − khấu hao trong năm (không âm). Không xác định được nghĩa vụ trả gốc TDH hoặc khấu hao → bằng 0.
- Lợi tức / cổ tức tối đa chia được cho KHCN = (LNST hợp lý − LNST sử dụng để trả nghĩa vụ TDH) × tỷ lệ góp vốn của người đứng ra vay (dòng "(*)" ở 1b).

##### 6. CÁCH VIẾT [LLM]

Mục tiêu: người phê duyệt đọc 30 giây là biết NÊN hay KHÔNG NÊN dùng nguồn thu doanh nghiệp, và vì sao.

**Nhận định tín dụng trước khi viết** — luôn tự hỏi:
- KH vay (KH, vợ/chồng KH hoặc KH đồng trả nợ) có THỰC SỰ sở hữu và kiểm soát doanh nghiệp không (tỷ lệ góp vốn, NĐDPL, thay đổi gần đây)?
- Hoạt động kinh doanh có được CHỨNG MINH bằng tài liệu độc lập không (thực địa, hợp đồng, hóa đơn, tờ khai VAT), hay chỉ có lời KH?
- Số liệu có NHẤT QUÁN giữa BCTC, tờ khai VAT, CIC, thực địa không? Lệch ở đâu, lệch bao nhiêu?
- Lợi nhuận có đủ và bền để chia cho KH cá nhân trả nợ không, sau khi doanh nghiệp trả nợ của chính nó?

**Quy tắc viết**
- Mỗi ô viết đúng khung của ô đó (6 ô ở trên), đúng thứ tự, bỏ phần không có nội dung, không thêm phần ngoài khung.
- Mỗi gạch đầu dòng = 1 sự kiện + con số / ngày / tên cụ thể, ngắn (dưới 25 từ). Số tiền theo triệu đồng như bảng.
- Hồ sơ không có dữ liệu cho một ô → "Chưa có thông tin trong hồ sơ".

**Cấm**
- Câu chung chung không có số: "tương đối ổn định", "khá tốt", "có tiềm năng", "nhìn chung", "đáng kể".
- Khen không có căn cứ; làm nhẹ cảnh báo; kết luận mâu thuẫn với phân nhóm doanh nghiệp.
- Tự tạo số tiền, tỷ lệ, ngày tháng; lặp lại nguyên văn số liệu đã có trong bảng mà không rút ra ý nghĩa; ghi tên file / nguồn.

**Ví dụ (X, Y, Z chỉ minh họa — luôn dùng số thật trong hồ sơ)**
- KHÔNG ĐẠT: "Doanh nghiệp hoạt động tương đối ổn định, doanh thu có tăng trưởng, tình hình tài chính khá tốt."
- ĐẠT (ô Đề xuất, Normal Corp):
  "**Đề xuất: Sử dụng có điều kiện nguồn thu doanh nghiệp để đánh giá năng lực trả nợ lần này.**
  **Lý do:**
  - DTT năm N-1 đạt X triệu đồng (+Y%), nhưng doanh thu tờ khai VAT các tháng năm N mới bằng Z% năm N-1.
  - HSTT 0,85 < 1 — tài sản ngắn hạn không đủ trả nợ ngắn hạn.
  **Điều kiện:**
  - Bổ sung sao kê tài khoản DN 12 tháng xác nhận dòng tiền trước giải ngân."
