### name: corp-income-assessment

description: >-
  Hướng dẫn đánh giá nguồn thu từ doanh nghiệp của khách hàng cá nhân sở hữu doanh nghiệp hoặc góp vốn doanh nghiệp. Bao gồm pháp lý doanh nghiệp, hoạt động kinh doanh, tài chính, thông tin tín dụng, phương án kinh doanh và xác định nguồn thu doanh nghiệp được sử dụng để trả nợ nghĩa vụ cá nhân.

##### NGUYÊN TẮC CHUNG

- Chỉ sử dụng thông tin, số liệu có nguồn chứng minh cụ thể.
- Mọi nhận định phải dẫn chiếu từ hồ sơ khách hàng cung cấp, báo cáo khảo sát thực địa, CIC hoặc dữ liệu nội bộ (căn cứ vào các nguồn này; trên báo cáo KHÔNG ghi tên file, thư mục hay nguồn — chỗ hai nguồn khác nhau ghi ngắn "A ≠ B").
- Không tự suy diễn khi thiếu dữ liệu.
- Các cảnh báo xuất hiện trong từng bước đánh giá phải được nhắc lại trong phần nhận xét tương ứng.
- Mọi kết luận phải nêu rõ cơ sở dữ liệu sử dụng.

**Phân công code / LLM**
- Các quy tắc có số liệu / ngưỡng / phân nhóm được thực hiện bằng code (ghi "[code]") — kết quả nằm trong "gia_tri_da_dien", "tai_chinh", "tin_dung_cic", "phan_nhom_doanh_nghiep", "thu_nhap_ghi_nhan". LLM KHÔNG tính lại, KHÔNG phân nhóm lại và KHÔNG được viết mâu thuẫn với các kết quả này.
- Quy tắc ghi "[chỉ tham khảo — không hiển thị]" là tiêu chí đánh giá để người thẩm định tham khảo: hệ thống không kiểm tra và KHÔNG đưa lên báo cáo. LLM không nhắc tới các quy tắc này ở bất kỳ ô nào (Cảnh báo HĐKD, Đề xuất) và không dùng làm lý do / rủi ro / điều kiện.
- LLM ("[LLM]") chỉ viết 6 ô: Sản phẩm / dịch vụ, Trụ sở chính, Nhà xưởng, Kho hàng, Cảnh báo HĐKD (mục 2) và Đề xuất (mục 7); và đưa ra nhận định tín dụng tổng thể trước khi viết. Nhận xét mục 3 và mục 4 nằm trong bảng, do code viết.

**Bố cục báo cáo (Phụ lục 01)**
1. Pháp lý doanh nghiệp (a. thông tin cơ bản, b. thành viên góp vốn / ban lãnh đạo, Cảnh báo pháp lý) · 2. Hoạt động kinh doanh (a. sản phẩm / dịch vụ, b. địa chỉ, mô hình HĐKD, Cảnh báo HĐKD) · 3. Tài chính (3a cơ cấu tài sản, 3b quy mô và hiệu quả hoạt động) · 4. Dư nợ tại TCTD (không có ô nhận xét riêng) · 5. Kết luận nguồn thu doanh nghiệp (5a dự phóng theo PAKD, 5b đề xuất và giá trị nguồn thu).
- Báo cáo không có bảng "Phân nhóm" — nhóm Bad / Normal / Good vẫn được tính và quyết định đề xuất.

##### 1. PHÁP LÝ DOANH NGHIỆP

- Xác định:
  - Tên doanh nghiệp.
  - MST.
  - Năm thành lập.
  - Người đại diện pháp luật.
  - Tình trạng hoạt động.

- Đối chiếu giữa:
  - ĐKKD.
  - Báo cáo khảo sát thực địa.
  - Dữ liệu nội bộ.
  - Dữ liệu tra cứu bên ngoài.

- Cảnh báo khi:
  - Doanh nghiệp ngừng hoạt động.
  - Doanh nghiệp thay đổi người đại diện pháp luật trong 12 tháng gần nhất.
  - Doanh nghiệp thay đổi thành viên góp vốn trong 12 tháng gần nhất.
  - Thông tin không nhất quán giữa các nguồn.

**1a. Thông tin cơ bản về pháp lý doanh nghiệp** [code]
- ID T24: tra cứu MST trên hệ thống nội bộ TCB (T24).
- Tên DN, MST, Người đại diện theo PL: ưu tiên ĐKKD → Điều lệ / Sổ cổ đông → Báo cáo khảo sát thực địa. Ô chỉ ghi giá trị; chỗ các nguồn không khớp ghi ở Cảnh báo pháp lý.
- Năm thành lập: ưu tiên ĐKKD, ghi đủ "Đăng ký lần đầu … thay đổi lần thứ …". Năm thành lập = ngày đăng ký lần đầu = ngày thành lập sớm nhất mà các hồ sơ ghi. Hồ sơ có đủ ngày tháng năm thành lập → hiển thị đủ ngày (dd/mm/yyyy); hồ sơ chỉ có năm thành lập → hiển thị 01/01/năm thành lập. Ngày đầy đủ được ưu tiên; hồ sơ chỉ ghi năm hoặc tháng/năm chỉ được chọn khi cả giai đoạn đó sớm hơn ngày đầy đủ sớm nhất. Cảnh báo nếu không khớp.
- Tình trạng hoạt động: theo tra cứu thuế (masothue.com); bôi đỏ, đậm nếu không hoạt động / tạm dừng. Không có kết quả tra cứu → "Chưa có kết quả tra cứu".

**1b. Thành viên góp vốn & người đại diện theo pháp luật** [code]
- Họ tên, tỷ lệ góp vốn: ưu tiên Sổ cổ đông / Sổ chứng nhận lưu ký (CTCP) / Danh sách thành viên góp vốn (TNHH), sau đó Điều lệ. Văn bản mới hơn có tỷ lệ thì thay văn bản cũ; không tự chia vốn góp cho vốn điều lệ.
- Nếu là loại hình công ty TNHH một thành viên hoặc doanh nghiệp tư nhân thì chủ sở hữu hoặc chủ doanh nghiệp ghi trên ĐKKD sẽ chính là người sở hữu 100% doanh nghiệp.
- Mối quan hệ: ghi nếu cổ đông là người đại diện theo PL; quan hệ giữa các thành viên ưu tiên lấy từ báo cáo khảo sát thực địa.
- Chức vụ, mối quan hệ với KH vay, mức độ ảnh hưởng, đánh giá năng lực lấy từ báo cáo khảo sát thực địa; không có → "—".
- Thứ tự dòng: thành viên góp vốn (tỷ lệ giảm dần) → NĐDPL không góp vốn → người chỉ có trong báo cáo thực địa. Người đứng ra vay đánh dấu "(*)", chú thích "(*) Người đứng ra vay." dưới bảng. Thành viên chưa rõ tỷ lệ → "—"; người không góp vốn → "0".
- Thay đổi thành viên góp vốn / NĐDPL trong 12 tháng: tra cứu bocaodientu.gov.vn.

**Cảnh báo pháp lý** [code] — chỉ hiện khi có:
- Chưa xác định được KH vay.
- Tên, TSC, NĐDPL, năm thành lập, MST không phù hợp giữa các nguồn (nêu các giá trị khác nhau).
- DN không hoạt động / tạm ngưng; trạng thái hoạt động trên trang web về ĐKDN và thuế (masothue.com) không khớp.
- Tổng tỷ lệ sở hữu ≠ 100%; thiếu tỷ lệ; tổng vốn góp lệch vốn điều lệ.
- KH mới góp vốn / NĐDPL thay đổi trong 12 tháng; DN có thay đổi tên / vốn / địa chỉ / người đại diện / thành viên góp vốn trong 12 tháng gần nhất tính đến thời điểm vay (theo Báo cáo thực địa của ĐVKD, thông tin tra cứu tại bocaodientu.gov.vn).
- Thông tin hệ thống nội bộ chưa cập nhật theo GCN ĐKDN / external data.
- Nợ thuế, nợ BHXH, tranh chấp, xử phạt.

##### 2. HOẠT ĐỘNG KINH DOANH

- Xác định:
  - Loại hình hoạt động (sản xuất/thương mại/dịch vụ).
  - Sản phẩm hoặc dịch vụ chính.
  - Trụ sở, kho hàng, nhà xưởng.
  - Đầu vào và đầu ra chính.

- Ưu tiên sử dụng:
  - Báo cáo khảo sát thực địa trên Đăng ký Kinh doanh (ĐKKD).
  - Hợp đồng kinh tế.
  - Hóa đơn VAT.
  - Sao kê tài khoản doanh nghiệp.

- Cảnh báo khi:
  - Ngành nghề thực tế khác ngành nghề đăng ký.
  - Không xác định được sản phẩm dịch vụ.
  - Hoạt động thực tế không phù hợp hồ sơ pháp lý.
  - Thiếu bằng chứng về hoạt động kinh doanh.
  - MST không khớp tuyệt đối giữa các nguồn dữ liệu.
  - Trạng thái hoạt động trên trang web về ĐKDN và thuế (masothue.com) không khớp.
  - Doanh nghiệp có thay đổi tên/vốn/địa chỉ/người đại diện/ thành viên góp vốn trong 12 tháng gần nhất tính đến thời điểm vay theo Báo cáo thực địa của ĐVKD, thông tin tra cứu tại bocaodientu.gov.vn.
  - Thông tin hệ thống nội bộ chưa cập nhật theo GCN ĐKDN/external data.
  - Kết luận/cảnh báo tình trạng pháp lý của doanh nghiệp nếu thông tin (tên, TSC, DDPL, năm thành lập) không phù hợp và trạng thái DN không hoạt động/ tạm ngưng hoạt động.
  - (Các cảnh báo về MST, trạng thái hoạt động, thay đổi trong 12 tháng, thông tin nội bộ, tên / TSC / NĐDPL / năm thành lập đã hiển thị ở Cảnh báo pháp lý mục 1 — không lặp lại ở Cảnh báo HĐKD.)

**Sản phẩm / dịch vụ** [LLM] — viết đúng 3 dòng:
- "Loại hình: sản xuất / thương mại / dịch vụ" — ưu tiên báo cáo khảo sát thực địa (ĐVKD phỏng vấn KH). Báo cáo thực địa không ghi loại hình → lấy theo ngành trong bảng ngành TCB (ngành sản xuất / thương mại / dịch vụ / xây lắp) [code]. Đa loại hình: nêu loại hình có tỷ trọng lớn nhất và giá trị. Không xác định được: ghi "Đề nghị người dùng đánh giá bổ sung".
- "Tên ngành: …" theo bảng ngành TCB ("nganh_tcb"); chưa xác định thì ghi tên ngành như hồ sơ và ghi chú "chưa đối chiếu bảng ngành TCB".
- "Diễn giải chi tiết: …" nếu báo cáo thực địa có thông tin; không có → "—".

**Địa chỉ** [LLM] — Trụ sở chính, Nhà xưởng, Kho hàng:
- Ưu tiên báo cáo thực địa; BẮT BUỘC có ít nhất 1 trong 3 địa chỉ (không có → cảnh báo). TSC không có trong báo cáo thực địa thì dùng địa chỉ TSC trên ĐKKD ("dia_chi_tsc_tren_dkkd").
- Mỗi địa chỉ ghi thêm: đi thuê hay thuộc sở hữu của thành viên góp vốn / của doanh nghiệp (đọc hợp đồng thuê, GCN QSDĐ nếu có; không có → "chưa xác định đi thuê hay sở hữu").
- Nhà xưởng / kho hàng không có trong hồ sơ thì ghi "—" (dòng tự ẩn).

**Mô hình hoạt động kinh doanh** [code vẽ sơ đồ]
- Thứ tự nguồn: báo cáo khảo sát thực địa → hợp đồng / hóa đơn đầu vào, đầu ra → sổ chi tiết TK 131 (phải thu KH) / 331 (phải trả người bán).
- Sơ đồ 5 tầng: sản phẩm đầu vào → (tối đa 5) đối tác đầu vào → doanh nghiệp → (tối đa 5) đối tác đầu ra → sản phẩm đầu ra.
- Đầu vào: xếp theo giá trị mua hàng giảm dần (báo cáo thực địa / hợp đồng / Ghi Có TK 331 năm gần nhất). Đầu ra: theo giá trị bán hàng giảm dần (Ghi Nợ TK 131).
- Nhà cung cấp luôn bên TRÁI (mũi tên đi vào DN), khách mua luôn bên PHẢI (mũi tên đi ra) — tuyệt đối không đảo ngược.
- Ít hơn 5 đối tác thì chỉ ghi số có thật; không bịa tên, không gộp phần còn lại thành "khác"; không có tỷ trọng / giá trị thì chỉ ghi tên đối tác và sản phẩm.

**Cảnh báo HĐKD** [LLM] — chỉ ghi các cảnh báo dưới đây (danh sách "Cảnh báo khi" ở đầu mục 2 là tiêu chí chung, không in thêm), mỗi cảnh báo một dòng; không có thì "—" (dòng tự ẩn). Mỗi chỗ không tương đồng phải cảnh báo "yêu cầu người dùng đánh giá lại":
- Báo cáo thực địa thiếu loại hình, ngành nghề. (Thiếu loại hình nhưng đã lấy được loại hình theo bảng ngành TCB → không cảnh báo thiếu loại hình.)
- Không có địa chỉ nào trong 3 địa chỉ (TSC, nhà xưởng, kho hàng); địa chỉ TSC trên ĐKKD không khớp địa chỉ đọc được trên ảnh site visit.
- Hình ảnh thực địa thiếu biển hiệu hoặc biển hiệu không có tên DN, không có người làm việc / số người làm việc / máy móc không phù hợp ngành nghề và loại hình.
- Hình ảnh thực địa (chữ đọc được từ ảnh: biển hiệu, nhãn hàng) không tương đồng với sản phẩm / dịch vụ trong báo cáo thực địa. Ảnh chỉ có văn phòng / địa điểm không có sản phẩm thì bỏ qua đối chiếu này.
- Hợp đồng kinh tế, hóa đơn đầu ra: sản phẩm / dịch vụ đầu ra không tương đồng với báo cáo thực địa. Hợp đồng nguyên tắc không xác định sản phẩm thì bỏ qua.
- Dữ liệu thẩm định KHDN nội bộ TCB (nếu KH ETC TCB): ngành nghề kinh doanh không tương đồng với báo cáo thực địa → "reflag rủi ro cao".
- Đối tác trên sơ đồ không khớp báo cáo thực địa; đối tác chính cùng NĐDPL / cùng địa chỉ TSC với DN → cảnh báo mua đi bán lại, đề nghị người dùng đánh giá.

##### 3. TÀI CHÍNH DOANH NGHIỆP [code]

- Trích xuất đầy đủ:
  - Tổng tài sản.
  - Tài sản ngắn hạn.
  - Tài sản dài hạn.
  - Nợ phải trả.
  - Vốn chủ sở hữu.
  - Doanh thu.
  - Lợi nhuận.

- Tính toán tối thiểu:

  1. Biến động doanh thu
     = Doanh thu năm N / Doanh thu năm N-1 - 1

  2. ROS
     = Lợi nhuận sau thuế (LNST) / Doanh thu thuần

  3. Hệ số thanh toán hiện hành (HSTT)
     = Tài sản ngắn hạn / Nợ phải trả ngắn hạn

  4. % Tỷ trọng (bảng 3a)
     = Khoản mục / Tổng tài sản

  5. Chất lượng lợi nhuận (nhận xét 3b)
     = (Lợi nhuận khác + Doanh thu hoạt động tài chính) / Lợi nhuận trước thuế (LNTT)

- Cảnh báo:
  - Tổng tài sản khác tổng nguồn vốn.
  - Doanh thu suy giảm trên 20%.
  - Lợi nhuận sau thuế/ doanh thu thuần nhỏ hơn 0% hoặc ROS nhỏ hơn 0%.
  - Hệ số thanh toán hiện hành nhỏ hơn 1.
  - Khoản mục tài sản bất thường. [chỉ tham khảo — không hiển thị]
  - BCTC không nhất quán.

**Nguồn và nguyên tắc lấy số**
- Nguồn: nêu rõ BCTC thuế hay kiểm toán ("BCTC kiểm toán năm …" / "BCTC thuế năm …"); tờ khai VAT các quãng thời gian nào; sao kê các quãng thời gian nào (nếu có). Năm N-1 = năm gần nhất có BCTC đủ năm; N-2 = năm trước đó; một năm có cả BCTC kiểm toán và BCTC thuế → dùng BCTC kiểm toán.
- Nguyên tắc 1: ưu tiên BCTC của KH (TT200 điền theo bảng; TT133 tính TSNH = Tiền + ĐTTC NH + Phải thu + HTK + TS khác; TSDH = Tổng TS − TSNH; Nợ NH = Nợ phải trả; Nợ DH = 0). Đơn vị: triệu VND.
- Nguyên tắc 2: tờ khai VAT → doanh thu các tháng năm N, so với doanh thu năm N-1.
- Nguyên tắc 3: biến động doanh thu, ROS, hệ số thanh toán hiện hành.
- Biến động doanh thu mỗi cột = doanh thu năm đó / doanh thu năm trước − 1 (cột đầu chỉ khi có dữ liệu; không so năm đủ 12 tháng với năm đầu thành lập chưa đủ 12 tháng).

**Cảnh báo dấu hiệu bất thường BCTC**
- Công ty kiểm toán thuộc danh sách loại trừ; Tổng TS ≠ Tổng NV; số liệu cuối kỳ năm trước ≠ đầu kỳ năm sau; chênh lệch LN chưa phân phối giữa hai kỳ > LNST trong kỳ.
- DTT trên BCTC khác biệt lớn so với tờ khai VAT cùng kỳ (lệch > 20% với năm có đủ 12 tháng tờ khai).
- DTT trên BCTC khác biệt lớn so với sao kê / phần mềm bán hàng cùng kỳ. [chỉ tham khảo — không hiển thị]
- Chi phí lãi vay / dư nợ BQ 12 tháng trên CIC ngoài khoảng 6% – 14%/năm.
- Thuế TNDN / LNTT ≠ 20% (± 2 điểm %, trừ ngành / địa bàn ưu đãi).
- DTT − giá vốn ≠ LN gộp; biến động doanh thu ngoài khoảng −80% … +200% → nghi đọc sai số liệu / kỳ báo cáo, kiểm tra lại BCTC.

**Trạng thái tài chính**
- Phân khúc theo doanh thu năm gần nhất (LC (Large Corp) ≥ 2000 tỷ; MM ≥ 600 tỷ; USME ≥ 200 tỷ; SME ≥ 80 tỷ, MSME < 80 tỷ).
- DT giảm > 20% → HĐKD suy giảm.
- (Thu nhập khác + DT tài chính) / LNTT > 20% → lợi nhuận phụ thuộc hoạt động tài chính / thu nhập khác.
- Chi phí lãi vay / LN gộp > 50%.
- ROS < 0.
- Hệ số thanh toán hiện hành < 1.

**3a. Cơ cấu tài sản**
- Bảng: Chỉ tiêu · N-2 · % Tỷ trọng · N-1 · % Tỷ trọng · Nhận xét. Dòng: "Tổng tài sản" và các khoản mục chiếm từ 20% tổng tài sản trở lên ở một trong hai năm; dòng cuối là Hệ số thanh toán hiện hành của từng năm.
- Nhận xét, theo thứ tự:
  1. Hệ số thanh toán hiện hành năm N-1: < 1 → Doanh nghiệp đang gặp rủi ro mất khả năng thanh toán; 1 – 3 → Cân đối vốn của doanh nghiệp ở mức an toàn; > 3 → Vốn ngắn hạn đang sử dụng chưa hiệu quả.
  2. Cảnh báo dấu hiệu bất thường của BCTC (nếu có).

**3b. Quy mô và hiệu quả hoạt động**
- Bảng: Doanh thu thuần, LNST của N-2, N-1 và cột Tăng/giảm; dòng LN sau thuế / DTT. Cột năm hiển thị tên năm (vd 2024, 2025). Dòng doanh thu ghi thêm "Doanh thu theo tờ khai VAT đến tháng … là … triệu đồng, …% doanh thu năm N-1".
- Nhận xét, theo thứ tự:
  1. Doanh thu theo tờ khai VAT các tháng năm N. Doanh thu BQ tháng năm N (tờ khai VAT) / doanh thu BQ tháng năm N-1 − 1 < −20% → cảnh báo doanh thu suy giảm, đề nghị đánh giá lại nguyên nhân.
  2. Phân khúc TCB theo doanh thu thuần năm gần nhất; DT giảm > 20% → HĐKD suy giảm.
  3. Chất lượng lợi nhuận: < 25% → tốt, lợi nhuận đến từ hoạt động kinh doanh cốt lõi; 25% đến < 50% → trung bình, một phần lợi nhuận không đến từ hoạt động cốt lõi; ≥ 50% → kém, lợi nhuận không đến từ hoạt động cốt lõi; < 0 (hoặc LNTT = 0) → không nhận xét.
  4. ROS so với ROS ngành TCB (theo phân khúc).
  5. Các cảnh báo còn lại của trạng thái tài chính và dấu hiệu bất thường BCTC.

**Phân nhóm tài chính** (không in trên báo cáo; dùng để phân nhóm DN)
- **Bad finance** — BCTC mâu thuẫn trọng yếu nếu vi phạm vào một trong các yếu tố:
  a. Với BCTC kiểm toán, công ty kiểm toán thuộc danh sách loại trừ (CÔNG TY TNHH KIỂM TOÁN VÀ TƯ VẤN BÌNH AN - MST 0102662764, Công ty TNHH Kiểm toán iGlobal - MST 0312075184);
  b. Tổng tài sản <> Tổng nguồn vốn;
  c. Số liệu cuối kỳ của năm trước <> số liệu đầu kỳ của năm tiếp theo (trừ một số trường hợp đặc biệt: thay đổi năm tài chính, thay đổi chế độ kế toán hoặc tổ chức lại doanh nghiệp);
  d. Chênh lệch lợi nhuận chưa phân phối giữa kỳ này và kỳ trước vượt quá lợi nhuận sau thuế phát sinh trong kỳ, trừ khi có điều chỉnh hồi tố hoặc phân phối lại lợi nhuận.
- **Good finance** — biến động DT năm N > 0%, ROS năm N > 0%, HSTT ≥ 1.
- **Normal finance** — còn lại.

##### 4. THÔNG TIN TÍN DỤNG [code]

- Tổng hợp:
  - Dư nợ ngắn hạn.
  - Dư nợ trung dài hạn.
  - Dư nợ khác.
  - TSBĐ.
  - Chất lượng tín dụng.

- Cảnh báo:
  - Có nợ cần chú ý trong 12 tháng gần nhất.
  - Có nợ xấu trong 5 năm gần nhất.
  - Doanh nghiệp thuộc Blacklist hoặc Watchlist.
  - Nghĩa vụ nợ lớn bất thường.

**Dư nợ tại TCTD**
- Chỉ chấp nhận bản tin CIC S10A và R20 tra cứu trong 1 tháng (31 ngày) tính đến thời điểm phân tích; cũ hơn → cảnh báo lấy lại.
- S10A: dư nợ ngắn hạn, trung dài hạn, cam kết ngoại bảng — cộng các dòng theo từng TCTD. R20: tên TSBĐ, chủ sở hữu, giá trị.
- Dư nợ: cộng cả dư nợ VND và dư nợ USD; dư nợ USD × tỷ giá 26.000 VND ÷ 10^6 để quy đổi về triệu đồng [code]. Báo cáo ghi chú "Dư nợ USD quy đổi theo tỷ giá 26.000 VND/USD".
- Tổng giá trị TSBĐ: cộng theo mã tài sản phân biệt — một tài sản xuất hiện nhiều lần trên R20 (nhiều TCTD, nhiều hợp đồng, nhiều bản in) chỉ cộng một lần [code].
- Bảng theo từng TCTD: dư nợ ngắn hạn, TDH, khác (gồm cam kết ngoại bảng), tổng; tên, giá trị, chủ sở hữu TSBĐ (R20). Tên TCTD viết tắt theo bảng viết tắt ngân hàng (các chi nhánh của một ngân hàng gộp một cột; tên không có trong bảng giữ như CIC ghi). Không có cam kết ngoại bảng → ẩn dòng; không có CIC → "Không có thông tin CIC".
- Nợ cần chú ý: phần 2.9 (12 tháng). Nợ xấu: phần 2.7 (05 năm).

**Phân nhóm bureau** (không in trên báo cáo)
- **Bad bureau** — hit tiêu chí chính sách TCB (KHDN có nợ xấu trong 24 tháng hoặc nợ cần chú ý trong 12 tháng).
- **Good bureau** — không nợ xấu 05 năm, không chậm thanh toán thẻ trong 03 năm, và dư nợ BQ 12 tháng / doanh thu BQ tháng ≤ 6 (thương mại), 9 (sản xuất), 9 (xây lắp), 6 (dịch vụ khác).
- **Normal bureau** — còn lại.

##### 5. PHÂN NHÓM DOANH NGHIỆP [code]

**Nguyên tắc phân nhóm và ghi nhận cơ sở**

**Bad Corp**

Khách hàng được phân loại **Bad Corp** khi thuộc ít nhất một trong các tiêu chí sau:

- **Pháp lý doanh nghiệp:**
  - Doanh nghiệp không hoạt động theo thông tin tra cứu thuế.
  - Mã số thuế không đồng nhất giữa các chứng từ.
  - Thời gian thành lập dưới 12 tháng (tính từ ngày đăng ký lần đầu trên giấy Đăng ký Kinh doanh).

- **Hoạt động kinh doanh:**
  - Doanh nghiệp không hoạt động theo kết quả thẩm định thực tế.

- **Tài chính doanh nghiệp:**
  - Thuộc nhóm Bad Finance.

- **Thông tin tín dụng:**
  - Thuộc nhóm Bad Bureau.

(Lệch tên, địa chỉ TSC, NĐDPL, ngày thành lập giữa các chứng từ chỉ là cảnh báo ở mục 1, không làm Bad Corp.)

**Khuyến nghị:** Không sử dụng nguồn thu doanh nghiệp và không thực hiện đánh giá dự phóng. Vẫn tính lợi tức / cổ tức tối đa có thể chia cho KH theo số liệu lịch sử để tham khảo (không dùng để đánh giá năng lực trả nợ).

**Good Corp**

Khách hàng được phân loại **Good Corp** khi đáp ứng đồng thời toàn bộ các tiêu chí sau:

- **Tài chính doanh nghiệp:**
  - Thuộc nhóm Good Finance.

- **Thông tin tín dụng:**
  - Thuộc nhóm Good Bureau.

- Không thuộc nhóm Bad Corp.

**Normal Corp**

Khách hàng được phân loại **Normal Corp** khi:

- Không thuộc nhóm Bad Corp.
- Không đáp ứng đầy đủ các tiêu chí của nhóm Good Corp.

Normal / Good Corp → khuyến nghị sử dụng nguồn thu doanh nghiệp.

##### 6. PHƯƠNG ÁN KINH DOANH

- Chỉ tổng hợp thông tin khách hàng cung cấp.
- Không tự đánh giá tính khả thi của phương án ngoài các quy tắc được quy định.
- Cảnh báo khi:
  - Mâu thuẫn với khảo sát thực địa.
  - Mâu thuẫn với kết quả kinh doanh lịch sử.
  - Doanh thu kế hoạch tăng mạnh không có cơ sở: DT kế hoạch > 20% DT năm gần nhất mà PAKD không ghi cơ sở.

**5a. Dự phóng theo phương án kinh doanh** [code điền số]
- Bảng phương án kinh doanh chỉ hiện khi KH có PAKD; không có → ghi "KH không cung cấp phương án kinh doanh". Cột "Cơ sở của Khách hàng" ẩn khi PAKD không ghi cơ sở.
- Có phương án: điền doanh thu, lợi nhuận và cơ sở của KH; Thực hiện (BCTC N-1) · Kế hoạch (PAKD) · Tăng/giảm.
- ROS và tăng trưởng "theo am hiểu ngành TCB" theo bảng ngành TCB (phân khúc theo doanh thu). "Theo dự phóng": tăng trưởng = DTT dự phóng / DTT thực hiện − 1; ROS = LNST KH / DT KH. Cột "Lệch" = theo dự phóng − theo ngành.
- Cơ sở dự phóng: tỷ lệ thực hiện doanh thu theo tờ khai thuế năm kế hoạch / kế hoạch.

##### 7. KẾT LUẬN NGUỒN THU DOANH NGHIỆP

Bad Corp:
- Không khuyến nghị sử dụng nguồn thu doanh nghiệp (không dự phóng).
- Vẫn tính lợi tức / cổ tức tối đa có thể chia cho KH theo số liệu lịch sử (LNST hợp lý = LNST N-1 − DT tài chính − thu nhập khác; trừ LNST trả nghĩa vụ TDH; × tỷ lệ góp vốn) [code] — ghi trong kết luận là số THAM KHẢO, không dùng để đánh giá năng lực trả nợ lần này.

Normal/Good Corp:
- Xác định LNST hợp lý.
- Loại trừ các khoản thu nhập bất thường.
- Loại trừ doanh thu với nhóm mua đi bán lại (nếu có). (Code chưa tự loại trừ phần này — có dấu hiệu mua đi bán lại thì nêu trong Lý do / Điều kiện của Đề xuất.)

- Kết luận phải nêu rõ:
  - Có sử dụng nguồn thu doanh nghiệp hay không.
  - Cơ sở pháp lý.
  - Cơ sở tài chính.
  - Cơ sở tín dụng.
  - Giá trị thu nhập ghi nhận cuối cùng (code in ngay dưới đề xuất).

**Giá trị nguồn thu** [code] — in ngay dưới đề xuất; LLM không nhắc lại công thức.
- TH không sử dụng phương án kinh doanh: LNST hợp lý = LNST năm N-1 − doanh thu tài chính năm N-1 − thu nhập khác năm N-1.
- TH sử dụng phương án kinh doanh (có PAKD, xác định được ngành TCB, không phải Bad Corp):
  - Doanh thu dự phóng khả thi = min[ DT theo PAKD ; max( DT thực tế năm kế hoạch theo tờ khai VAT ; DT năm N × (1 + tăng trưởng ngành) ) ]; Good Corp: tăng trưởng ngành × 1,5.
  - Tỷ suất lợi nhuận dự phóng khả thi = min{ ROS theo PAKD ; max[ ROS lịch sử năm N ; ROS ngành ] }.
  - Lợi nhuận dự phóng khả thi (LNST hợp lý) = tỷ suất lợi nhuận dự phóng khả thi × doanh thu dự phóng khả thi.
- LNST sử dụng để trả nghĩa vụ TDH = nghĩa vụ trả gốc TDH hằng năm − khấu hao trong năm. Trong trường hợp không xác định được nghĩa vụ trả gốc TDH hằng năm hoặc không xác định được khấu hao trong năm thì LNST sử dụng để trả nghĩa vụ TDH bằng 0.
- Lợi tức / cổ tức tối đa chia được cho KHCN = (LNST hợp lý − LNST sử dụng để trả nghĩa vụ TDH) × tỷ lệ góp vốn (của người đứng ra vay, dòng "(*)" ở 1b).
  (Tương đương công thức thu nhập doanh nghiệp ghi nhận = (LNST hợp lý − Nghĩa vụ TDH của doanh nghiệp + Khấu hao) × Tỷ lệ góp vốn.)

**5b. Đề xuất** [LLM] — ô "KetLuanNguonThuDoanhNghiep", viết như tờ trình phê duyệt:
- **Đề xuất:** Sử dụng / Sử dụng có điều kiện / Không sử dụng nguồn thu doanh nghiệp để đánh giá năng lực trả nợ lần này.
  - Bad Corp → bắt buộc "Không sử dụng".
  - Normal Corp → tối đa "Sử dụng có điều kiện".
  - Good Corp và không còn rủi ro trung bình trở lên → "Sử dụng".
- **Lý do:** 2–3 lý do mạnh nhất, có số liệu — cơ sở pháp lý, tài chính, tín dụng (và PAKD có cơ sở hay không). Bad Corp: nêu đúng tiêu chí làm DN thành Bad Corp.
- **Tham khảo:** (chỉ Bad Corp) lợi tức / cổ tức tối đa có thể chia cho KH = giá trị code đã tính (triệu đồng) — không dùng để đánh giá năng lực trả nợ lần này.
- **Điều kiện:** (nếu "có điều kiện") việc phải hoàn tất trước giải ngân.
- **Hồ sơ cần bổ sung:** (chỉ khi thiếu tài liệu quan trọng) cụ thể, làm được ngay.

---

##### CÁCH VIẾT (BẮT BUỘC CHO MỌI Ô LLM VIẾT)

Mục tiêu: người phê duyệt đọc 30 giây là biết NÊN hay KHÔNG NÊN dùng nguồn thu doanh nghiệp, và vì sao.

**1. Khung:** mỗi ô viết đúng khung của ô đó (mục 2 và 5b ở trên), đúng thứ tự, bỏ phần không có nội dung, không thêm phần ngoài khung. Mỗi gạch đầu dòng = 1 sự kiện + con số / ngày / tên, ngắn, KHÔNG ghi nguồn / tên file. Hồ sơ không có dữ liệu cho một ô → "Chưa có thông tin trong hồ sơ".

**2. Cách nghĩ khi nhận xét — luôn tự hỏi:**
- KH vay (bao gồm KH, hoặc vợ/chồng KH, hoặc KH đồng trả nợ) có THỰC SỰ sở hữu và kiểm soát doanh nghiệp không (tỷ lệ góp vốn, NĐDPL, thay đổi gần đây)?
- Hoạt động kinh doanh có được CHỨNG MINH bằng tài liệu độc lập không (thực địa, hợp đồng, hóa đơn, VAT), hay chỉ có lời KH?
- Số liệu có NHẤT QUÁN giữa BCTC, tờ khai VAT, CIC, thực địa không? Chỗ nào lệch thì nói rõ lệch bao nhiêu.
- Lợi nhuận có đủ và bền để chia cho KH cá nhân trả nợ không, sau khi doanh nghiệp trả nợ của chính nó?

**3. Cấm:**
- Câu chung chung không có số: "tương đối ổn định", "khá tốt", "có tiềm năng", "nhìn chung", "đáng kể".
- Khen mà không có căn cứ; làm nhẹ cảnh báo; kết luận mâu thuẫn với phân nhóm doanh nghiệp.
- Tự tạo số tiền, tỷ lệ, ngày tháng; lặp lại nguyên văn số liệu đã có trong bảng mà không rút ra ý nghĩa; ghi tên file / nguồn.

**4. Ví dụ (số X, Y, Z chỉ minh họa — luôn dùng số thật trong hồ sơ):**
- KHÔNG ĐẠT: "Doanh nghiệp hoạt động tương đối ổn định, doanh thu có tăng trưởng, tình hình tài chính khá tốt."
- ĐẠT (ô Đề xuất, Normal Corp):
  "**Đề xuất: Sử dụng có điều kiện nguồn thu doanh nghiệp để đánh giá năng lực trả nợ lần này.**
  **Lý do:**
  - DTT năm N-1 đạt X triệu đồng (+Y% so với năm N-2), nhưng doanh thu theo tờ khai VAT các tháng năm N mới bằng Z% năm N-1.
  - Hệ số thanh toán hiện hành < 1 — tài sản ngắn hạn không đủ trả nợ ngắn hạn.
  **Điều kiện:**
  - Bổ sung sao kê tài khoản 12 tháng để xác nhận dòng tiền trước giải ngân."
