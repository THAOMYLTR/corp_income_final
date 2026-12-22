<!--
Khung viết cho từng ô do LLM viết (report writer). Sửa file này để đổi cách viết,
không cần sửa code.

Cách dùng: mỗi ô là một mục "## TenO" (đúng tên biến trong template, không có {{ }}).
Nội dung bên dưới là khung LLM PHẢI theo — thứ tự các phần, số câu, cách mở đầu.
Ô không có mục ở đây thì LLM viết theo quy tắc chung (config/prompts/report_writer.md).
Ghi chú trong khối này không gửi cho LLM.

Khớp với corp-income-guidance.md (Instruction 22/12) và corp-income-structure.md:
6 ô LLM viết = SanPhamDichVu (2a), TruSoChinh / NhaXuong / KhoHang / NhanXetHDKD (2b),
KetLuanNguonThuDoanhNghiep (5b). Mọi ô khác do code điền.
-->

## SanPhamDichVu
Đúng 3 dòng ngắn nối bằng "<br>", KHÔNG ghi nguồn / tên file:
Loại hình: <sản xuất / thương mại / dịch vụ xây lắp / dịch vụ khác>
Tên ngành: <tên theo "nganh_tcb">
Diễn giải chi tiết: <sản phẩm / dịch vụ chính, quy mô — dưới 25 từ>
- Loại hình: ghi đúng "loai_hinh_kinh_doanh.ten" (code đã chọn: báo cáo khảo sát thực địa trước; báo cáo thực địa không ghi
  thì theo bảng ngành TCB). Đa loại hình: ghi loại hình có tỷ trọng lớn nhất kèm tỷ trọng / giá trị. "ten" trống:
  ghi "Đề nghị người dùng đánh giá bổ sung".
- Tên ngành: lấy theo báo cáo khảo sát thực địa, đối chiếu bảng ngành TCB — ghi đúng tên trong "nganh_tcb". Chưa có
  "nganh_tcb": ghi tên ngành như báo cáo thực địa / hồ sơ + "(chưa đối chiếu bảng ngành TCB)".
- Diễn giải chi tiết: có "san_pham_dich_vu_bao_cao_thuc_dia" thì bắt đầu ĐÚNG bằng câu đó (báo cáo thực địa được ưu tiên);
  báo cáo thực địa không có thông tin thì ghi "—".

## TruSoChinh
Địa chỉ trụ sở chính + "(đi thuê / thuộc sở hữu của thành viên góp vốn / thuộc sở hữu của doanh nghiệp / chưa xác định đi thuê hay sở hữu)".
- Ưu tiên địa chỉ trong báo cáo khảo sát thực địa; không có thì dùng "dia_chi_tsc_tren_dkkd".
- Đi thuê hay sở hữu: đọc hợp đồng thuê, GCN QSDĐ nếu có; không có tài liệu thì ghi "(chưa xác định đi thuê hay sở hữu)" — KHÔNG ghi tắt "(chưa xác định)" vì dễ hiểu nhầm là địa chỉ chưa xác định.
- Không ghi cảnh báo trong ô này (cảnh báo địa chỉ thuộc ô NhanXetHDKD). Không có địa chỉ nào: "Chưa có thông tin trong hồ sơ".

## NhaXuong
Địa chỉ nhà xưởng + "(đi thuê / thuộc sở hữu của thành viên góp vốn / thuộc sở hữu của doanh nghiệp / chưa xác định đi thuê hay sở hữu)",
ưu tiên báo cáo khảo sát thực địa. Hồ sơ không có nhà xưởng thì ghi đúng "—" (hệ thống tự ẩn dòng).

## KhoHang
Địa chỉ kho hàng + "(đi thuê / thuộc sở hữu của thành viên góp vốn / thuộc sở hữu của doanh nghiệp / chưa xác định đi thuê hay sở hữu)",
ưu tiên báo cáo khảo sát thực địa. Hồ sơ không có kho hàng thì ghi đúng "—" (hệ thống tự ẩn dòng).

## NhanXetHDKD
Dòng "Cảnh báo HĐKD" dưới bảng mục 2 — CHỈ ghi các cảnh báo trong danh sách dưới đây (Instruction mục 2, ô Cảnh báo HĐKD),
KHÔNG thêm cảnh báo hay phép đối chiếu nào khác (sao kê, CIC, tờ khai VAT…). Mỗi cảnh báo một dòng bắt đầu bằng "- ",
ngắn (dưới 25 từ), không ghi tên file / thư mục / nguồn; chỗ không tương đồng ghi "<A> ≠ <B>" và kết thúc bằng
"— đề nghị người dùng đánh giá lại":
- địa chỉ TSC không khớp giữa ĐKKD ("dia_chi_tsc_tren_dkkd"), báo cáo khảo sát thực địa và hình ảnh site visit;
- ngành nghề thực tế khác ngành nghề đăng ký;
- không xác định được sản phẩm / dịch vụ;
- hình ảnh thực địa: (i) thiếu biển hiệu công ty, hoặc biển hiệu không có tên doanh nghiệp; (ii) không có người làm việc /
  số người làm việc / máy móc không phù hợp ngành nghề và loại hình theo báo cáo thực địa;
- báo cáo khảo sát thực địa thiếu thông tin ngành nghề;
- ngành nghề theo dữ liệu thẩm định KHDN nội bộ TCB (nếu KH ETC TCB) ≠ ngành nghề trên báo cáo thực địa;
- không có cả 03 địa chỉ (trụ sở chính, kho hàng, nhà xưởng);
- đối tác đầu vào có tỷ trọng ≥ 80% ("mo_hinh_hdkd.dau_vao", "share_pct");
- đối tác đầu ra có tỷ trọng ≥ 80% ("mo_hinh_hdkd.dau_ra", "share_pct");
- tên đối tác đầu vào trùng với tên doanh nghiệp;
- tên đối tác đầu ra trùng với tên doanh nghiệp.
KHÔNG lặp lại cảnh báo đã có trong ô CanhBaoPhapLy (mục 1b, xem "gia_tri_da_dien").
Không có cảnh báo nào thì ghi đúng "—" (hệ thống tự ẩn dòng).

## KetLuanNguonThuDoanhNghiep
NGẮN GỌN — tối đa ~90 từ, KHÔNG ghi nguồn / tên file. Dùng đúng "quyet_dinh" của "danh_gia_tin_dung" và nhóm trong
"phan_nhom_doanh_nghiep" (KHÔNG tự phân nhóm lại): Bad corp → Không sử dụng (không dự phóng); Normal corp → tối đa
Sử dụng có điều kiện; Good corp và không còn rủi ro trung bình trở lên → Sử dụng. Viết đúng khung, bỏ phần không có nội dung:
**Đề xuất: <Sử dụng / Sử dụng có điều kiện / Không sử dụng> nguồn thu doanh nghiệp để đánh giá năng lực trả nợ lần này.**
**Lý do:** tối đa 3 gạch đầu dòng, mỗi dòng dưới 20 từ, có số liệu — nêu cơ sở pháp lý, tài chính, tín dụng (và PAKD có
cơ sở hay không, nếu có PAKD). Bad corp: nêu đúng tiêu chí trong "phan_nhom_doanh_nghiep" (DN không hoạt động theo tra cứu
thuế; mã số thuế không đồng nhất giữa các chứng từ; thành lập < 12 tháng tính từ ngày đăng ký lần đầu; DN không hoạt động theo
thẩm định thực tế; Bad finance; Bad bureau).
**Tham khảo:** (CHỈ Bad corp, khi "thu_nhap_ghi_nhan.gia_tri_trieu_dong" có số) một dòng: "Lợi tức / cổ tức tối đa có thể chia
cho KH theo số liệu lịch sử: <gia_tri_trieu_dong> triệu đồng — không dùng để đánh giá năng lực trả nợ lần này."
**Điều kiện:** (chỉ khi "Sử dụng có điều kiện") tối đa 2 gạch đầu dòng — việc phải hoàn tất trước giải ngân.
**Hồ sơ cần bổ sung:** (chỉ khi thiếu tài liệu quan trọng) tối đa 2 gạch đầu dòng, cụ thể, làm được ngay.
Không nhắc lại công thức / giá trị thu nhập — hệ thống in ngay bên dưới (trừ dòng **Tham khảo** của Bad corp, chỉ ghi giá trị).
