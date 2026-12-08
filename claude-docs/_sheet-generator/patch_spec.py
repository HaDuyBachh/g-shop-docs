# --- Bổ sung sau khi đối chiếu spec "GÓP Ý SỬA ĐỔI BOT" (05/12) ---
def set_desc(code, desc):
    feats, i = feat(code); c_, n_, _, cs_ = feats[i]; feats[i] = (c_, n_, desc, cs_)
def add_cases(code, cases, at=None):
    feats, i = feat(code); cs_ = feats[i][3]
    if at is None: cs_.extend(cases)
    else: cs_[at:at] = cases

# 5.1: đủ trường dữ liệu theo spec III.3.4
set_desc("5.1",
  "Mục tiêu: đây là căn cứ tính tiền với Seller, phải chính xác tuyệt đối.\n"
  "Quy tắc chung: mỗi lần bán thành công (mời mới hoặc Mua lại) = 1 lượt; gia hạn không tính lượt. "
  "Mỗi lượt là một bản ghi riêng, độc lập với member: mã lượt, Seller sở hữu, Team, email lúc ADD, mã member trên ChatGPT (nếu ChatGPT trả về), thời điểm ADD thành công, trạng thái (chưa / đã kết toán), mã kỳ sau khi chốt, thông tin gỡ hoặc đổi email về sau. "
  "Bản ghi không bao giờ bị xóa. Mỗi lượt chỉ thuộc tối đa một kỳ kết toán. "
  "Không bao giờ dùng số member hiện tại để tính kết toán.")
edit_case("5.1", "Gỡ member", how="Lượt vẫn giữ nguyên, ghi thêm vào lượt: ai gỡ, lúc nào, lý do.")

# 5.2: trường hiển thị ở trang chi tiết (spec IV.4.2)
edit_case("5.2", "Admin/Owner xem",
  how="Mỗi Seller một dòng: tên, email quản lý, số lượt chưa kết toán, số kỳ đã đóng, trạng thái kỳ hiện tại, nút Xem chi tiết và nút Đóng kỳ. "
      "Trang chi tiết liệt kê từng lượt chưa kết toán: mã lượt, email member, thông tin member (Team, hạn dùng, trạng thái hiện tại), thời điểm ADD, trạng thái kết toán.")

# 5.3: dữ liệu lưu của mỗi kỳ (spec IV.4.5, IX)
set_desc("5.3",
  "Mục tiêu: chốt số lượt của một Seller để thanh toán.\n"
  "Quy tắc chung: đóng kỳ riêng cho từng Seller; chỉ Admin/Owner được đóng, quyền được kiểm tra ở máy chủ. "
  "Kỳ bắt đầu từ lúc đóng kỳ trước (kỳ đầu tiên bắt đầu từ lượt ADD đầu tiên) và kết thúc lúc đóng. "
  "Mỗi kỳ lưu: mã kỳ (KY0001, KY0002…), Seller, thời điểm bắt đầu và kết thúc, tổng số lượt, danh sách từng lượt, người đóng kỳ, thời điểm đóng, trạng thái kỳ. "
  "Việc đóng kỳ làm trọn vẹn một lần: hoặc chốt đủ toàn bộ danh sách, hoặc không thay đổi gì, không bao giờ chốt dở dang. "
  "Đóng kỳ chỉ là ghi nhận trên web, không phải hệ thống chuyển tiền.")

# 5.4: thêm "thông tin member" vào file
edit_case("5.4", "Xuất Excel kỳ đã đóng",
  how="File tên dạng Seller1_KetToan_KY0001.xlsx, gồm: mã kỳ, Seller, email quản lý, thời gian kỳ, từng lượt (mã lượt, email lúc ADD, thông tin member, Team, thời điểm ADD, trạng thái kết toán) và tổng số lượt. Dữ liệu là dữ liệu đã chốt; tổng số dòng luôn khớp tổng số lượt của kỳ.")
edit_case("5.4", "Xuất Excel kỳ đang mở", how="Cho xuất, file ghi rõ \"TẠM TÍNH – chưa chốt\".")

# 6.1: chỉ Admin, và các chức năng quản lý email nhắc hạn đang có ở bản cũ
set_desc("6.1",
  "Mục tiêu: nhắc khách gia hạn mà không cần làm tay.\n"
  "Quy tắc chung: chỉ Admin/Owner thấy và quản lý; website Seller không có menu này. "
  "Gửi từ Gmail của shop, tới đúng email của khách. "
  "Mặc định nhắc trước hạn 7 ngày và 2 ngày, tối đa 4 mốc, bật/tắt và sửa số ngày được từng mốc. "
  "Số ngày còn lại tính theo ngày lịch Việt Nam. "
  "Với mỗi member, mỗi mốc của mỗi hạn dùng chỉ gửi 1 email. "
  "Mỗi email đều ghi trạng thái: chờ gửi, đã gửi, thất bại, đã hủy. "
  "Tối đa 500 email/ngày (giới hạn của Gmail), các email gửi cách nhau một khoảng.")
add_cases("6.1", [
  ("Kết nối Gmail của shop", "Admin/Owner đăng nhập Gmail và cấp quyền gửi thư một lần. Có nút ngắt kết nối. Màn hình hiện Gmail đang dùng.", D, ""),
  ("Soạn mẫu email nhắc hạn", "Admin/Owner sửa tiêu đề và nội dung, dùng được các biến (email, ngày hết hạn, số ngày còn lại, email quản lý Seller) và xem trước với dữ liệu mẫu.", D, ""),
  ("Xem hàng chờ gửi", "Lọc theo trạng thái, email, Team, ngày. Chọn nhiều email để \"Gửi ngay\" hoặc \"Hủy\" (chỉ với email chưa gửi hoặc gửi thất bại).", D, ""),
  ("Thống kê", "Hiện số email chờ gửi, đã gửi hôm nay, thất bại, đã hủy và số email còn được gửi trong ngày.", D, ""),
  ("Quét thủ công", "Admin/Owner bấm quét ngay để đưa các member trúng mốc hôm nay vào hàng chờ, kể cả khi đang tắt gửi tự động. Không gửi trùng email đã có.", D, ""),
])

# 2.1: danh sách sắp hết hạn / vừa bị gỡ hôm nay, xuất danh sách member (bản cũ đang có)
add_cases("2.1", [
  ("Danh sách cần chú ý ở trang Mời", "Ngay dưới khu mời hiện 2 danh sách: member sắp hết hạn (kèm nút COPY EMAIL / COPY NỘI DUNG) và member vừa bị dọn tự động gỡ trong hôm nay do hết hạn. Seller chỉ thấy member của mình.", D, ""),
  ("Lọc và xuất danh sách member của một Team", "Lọc theo email, ngày thêm, trạng thái, đã vào / chưa vào; Admin/Owner lọc thêm theo Seller. Xuất danh sách đang xem ra file Excel. Seller chỉ xuất được member của mình.", D, ""),
])

# 10. Phân quyền (spec II.2.2, I, IX)
PQ = "Có"
G.append(("10. PHÂN QUYỀN", [
 ("10.1", "Quyền theo từng chức năng",
  "Mục tiêu: mỗi vai trò chỉ thấy và làm đúng phần việc của mình.\n"
  "Quy tắc chung: Seller dùng website riêng, giao diện giống website Admin nhưng bỏ các menu không có quyền. "
  "Hai website dùng chung máy chủ và dữ liệu nên số liệu luôn khớp. "
  "Quyền được kiểm tra ở máy chủ cho từng yêu cầu, không chỉ ẩn menu; Seller gọi thẳng vào máy chủ cũng bị từ chối và ghi nhật ký (8.1). "
  "Owner và Admin hiện có quyền như nhau, và có đầy đủ quyền của Seller.",
  [
   ("Mời thành viên (1.1–1.3)", "Owner, Admin, Seller: Có. Lượt ADD tính cho người bấm Mời / Mua lại.", D, ""),
   ("Quản lý member (2.1–2.6)", "Owner, Admin: Có, với mọi member. Seller: Có, chỉ với member do mình bán.", D, ""),
   ("Quản lý Team và đối chiếu thành viên (3.1, 3.2)", "Owner, Admin: Có. Seller: Không. Riêng đổi Gmail owner của Team: chỉ Owner.", D, ""),
   ("Proxy (3.3)", "Chỉ Owner, qua công cụ đổi proxy riêng. Admin chỉ xem trạng thái. Seller: Không.", D, ""),
   ("Quản lý Seller (4.1)", "Owner, Admin: Có. Seller: Không.", D, ""),
   ("Kết toán (5.1–5.5)", "Owner, Admin: xem mọi Seller, đóng kỳ, xuất Excel. Mở lại kỳ: chỉ Owner. Seller: chỉ xem dữ liệu của mình, xuất Excel khi được bật, không đóng hay sửa được gì.", D, ""),
   ("Email nhắc hạn (6.1)", "Owner, Admin: Có. Seller: Không, website Seller không có menu này.", D, ""),
   ("Cài đặt (mẫu COPY NỘI DUNG, mốc sắp hết hạn, dọn tự động…)", "Owner, Admin: Có. Seller: Không. Seller chỉ dùng mẫu COPY NỘI DUNG, không sửa được.", D, ""),
   ("Dọn member tự động (7.1)", "Owner, Admin: cấu hình, bật/tắt, chạy ngay. Seller: Không.", D, ""),
   ("Lịch sử hệ thống (8.1–8.5)", "Owner, Admin: xem toàn bộ. Seller: Không có menu Lịch sử hệ thống.", D, ""),
   ("Sao lưu (9.1)", "Chỉ Owner.", D, ""),
   ("Seller thao tác dữ liệu của Seller khác", "Từ chối ở máy chủ, ghi \"Bị từ chối quyền\" và cảnh báo Admin/Owner.", D, ""),
  ]),
]))

# 11. Tiêu chí nghiệm thu (spec XI) — mỗi tiêu chí trỏ về mục trong sheet
G.append(("11. TIÊU CHÍ NGHIỆM THU", [
 ("11.1", "Danh sách kiểm thử khi bàn giao",
  "Mục tiêu: bàn giao chỉ đạt khi mọi dòng dưới đây làm đúng.\n"
  "Quy tắc chung: kiểm thử trên môi trường thử trước, có bản sao lưu và phương án quay lại bản cũ trước khi chạy chính thức.",
  [
   ("Tạo 2 Seller, kiểm tra phân quyền dữ liệu", "Mỗi Seller chỉ thấy member, lượt ADD và kỳ của mình.", D, "Mục 4.1, 10.1"),
   ("ADD thành công 1 member", "Tăng 1 lượt chưa kết toán.", P1, "Mục 1.1, 5.1"),
   ("ADD thất bại", "Không tăng lượt.", Z, "Mục 1.1, 5.1"),
   ("Gỡ member", "Lượt đã ghi vẫn còn.", K, "Mục 2.5, 5.1"),
   ("ADD lại cùng email sau khi gỡ", "Tăng thêm 1 lượt.", P1, "Mục 2.5, 5.1"),
   ("Đổi email trực tiếp", "Không tăng lượt.", K, "Mục 2.4"),
   ("Gia hạn khách còn hạn", "Không tăng lượt, kể cả khi phải mời lại.", Z, "Mục 2.3"),
   ("Mua lại khách đã hết hạn", "Tăng 1 lượt.", P1, "Mục 1.3"),
   ("Hệ thống tự thử lại do lỗi mạng / bấm 2 lần", "Không tính trùng một lần ADD.", "Chỉ 1 lượt", "Mục 1.1, 5.1"),
   ("So sánh trang kết toán Admin và Seller", "Danh sách lượt chưa kết toán giống hệt nhau.", D, "Mục 5.2"),
   ("Đóng kỳ Seller 1", "Số chưa kết toán của Seller 1 về 0 trên cả 2 website.", D, "Mục 5.3"),
   ("Đóng kỳ Seller 1, xem Seller 2", "Seller 2 không thay đổi.", D, "Mục 5.3"),
   ("ADD mới sau khi đóng kỳ", "Được tính vào kỳ mới.", P1, "Mục 5.3"),
   ("Xem lại kỳ cũ", "Kỳ cũ và danh sách chi tiết còn đầy đủ.", D, "Mục 5.4"),
   ("Xuất Excel kỳ", "Đủ từng lượt, đúng email lúc ADD, tổng số lượt khớp.", D, "Mục 5.4"),
   ("Bấm COPY EMAIL và COPY NỘI DUNG", "Hai nút chạy độc lập; nội dung lấy từ mẫu chung do Admin soạn.", D, "Mục 2.2"),
   ("Email nhắc hạn", "Không gửi trùng; dừng khi khách gia hạn, bị gỡ hoặc đã quá hạn.", D, "Mục 6.1"),
   ("Seller gọi thẳng máy chủ để lấy dữ liệu Seller khác", "Bị từ chối và ghi nhật ký.", D, "Mục 8.1, 10.1"),
   ("Có người leo quyền owner trong Team", "Lượt quét kế tiếp gỡ người đó và cảnh báo khẩn.", D, "Mục 7.1"),
   ("Toàn bộ chức năng cũ", "Vẫn hoạt động bình thường.", D, "Toàn bộ sheet 1–9"),
  ]),
]))

# 8.4: khớp spec II.2.2 (Seller không có menu Lịch sử hệ thống)
edit_case("8.4", "Seller xem", how="Seller không có menu Lịch sử hệ thống. Trong trang member, Seller chỉ xem được lịch sử của member do mình bán.")
