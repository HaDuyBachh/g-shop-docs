# --- 07/12: sửa theo code review đã duyệt (1,2,3,5,6,7,8,9,10) ---
# 1. Không lách quy trình chuyển quyền bằng cách mời lại
edit_case("1.1", "Email từng ở Team này nhưng đã bị gỡ",
  how="Nếu lần trước chính người này bán (hoặc Owner mời): được mời lại như một lượt mới, hạn tính lại từ lúc mời. Nếu lần trước thuộc Seller khác: phải gửi \"Yêu cầu chuyển quyền quản lý\" và được Owner đồng ý trước (mục 4.2).")
edit_case("1.1", "Mời cùng một email vào 2 Team khác nhau",
  how="Được phép khi email đó đang có chỗ CÒN HẠN của Seller khác: mời vào Team khác để bán thêm 1 chỗ, như mời mới. Chỗ mới thuộc người mời lần này, chỗ cũ vẫn thuộc Seller cũ, mỗi chỗ có hạn dùng riêng.")
add_cases("1.1", [
  ("Email từng là khách của Seller khác nhưng đã hết hạn hoặc đã bị gỡ", "Không mời được ngay, kể cả vào Team khác. Phải gửi \"Yêu cầu chuyển quyền quản lý\", Owner đồng ý rồi mới mời hoặc Mua lại được.", D, "Chặn việc Seller khác lấy khách mà Owner không biết."),
], at=5)

# 2. Đếm chỗ đã dùng từ dữ liệu hệ thống, không gọi thêm ChatGPT
desc_sub("3.1", "Số chỗ đã dùng = số member chưa bị gỡ (đã mời + đang dùng).",
  "Số chỗ đã dùng = đã mời + đang dùng + \"Đang xác nhận\" + email cũ \"Chờ gỡ\". Số này đếm ngay trong hệ thống, không gọi thêm ChatGPT mỗi lần mời; số thật trên ChatGPT được cập nhật mỗi lần dọn tự động quét Team đó.")
add_cases("3.1", [
  ("Số người thật trên ChatGPT (lần quét gần nhất) lớn hơn số hệ thống đếm", "Lấy số lớn hơn để quyết định Team còn chỗ hay không, và cảnh báo Owner kiểm tra.", D, ""),
  ("ChatGPT từ chối lời mời vì Team đã hết chỗ", "Xử lý như mời thất bại (mục 1.1), không tính lượt.", Z, ""),
])

# 3. Một lượt chỉ thuộc đúng 1 kỳ hợp lệ
desc_sub("5.3", "Kỳ bắt đầu từ lúc đóng kỳ trước (kỳ đầu tiên bắt đầu từ lượt ADD đầu tiên) và kết thúc lúc đóng.",
  "Kỳ gồm đúng danh sách lượt đã chốt trên màn hình xác nhận; thời điểm bắt đầu và kết thúc chỉ để hiển thị.")
desc_sub("5.3", "trạng thái kỳ (Đã đóng / Đã thanh toán / Đã mở lại)", "trạng thái kỳ (Đã đóng / Đã thanh toán / Đã hủy do mở lại)")
edit_case("5.3", "Đóng nhầm kỳ",
  how="Owner được mở lại CHỈ kỳ đã đóng gần nhất của Seller đó, bắt buộc ghi lý do. Kỳ đó chuyển sang \"Đã hủy do mở lại\" và không còn chứa lượt nào; các lượt quay về \"Chưa kết toán\". Lần đóng sau tạo kỳ mới với mã mới. Nhờ vậy một lượt luôn chỉ thuộc đúng một kỳ còn hiệu lực. Việc mở lại được ghi nhật ký (ai, lúc nào, lý do, danh sách lượt).")
add_cases("5.3", [
  ("Vừa mở lại một kỳ, chưa đóng lại, muốn mở tiếp kỳ cũ hơn", "Không cho. Phải đóng lại kỳ mới trước, để không mở ngược dây chuyền về các kỳ cũ.", D, ""),
  ("Xem hoặc xuất Excel kỳ \"Đã hủy do mở lại\"", "Chỉ hiện thông tin kỳ, lý do và thời điểm mở lại, không còn danh sách lượt; tổng số ngày bằng 0.", D, ""),
])

# 5. Gia hạn khi Team cũ đầy + lịch sử sử dụng đầy đủ
edit_case("2.3", "Member còn hạn, đã bị gỡ và Team cũ đã đầy",
  how="Mời vào Team khác còn chỗ (tự chọn, hoặc người bán chọn), rồi hạn mới = hạn cũ + số ngày, khách không mất số ngày còn lại. Ghi là \"Gia hạn (mời sang Team khác)\".", add=P1)
add_cases("2.5", [
  ("Lịch sử sử dụng của khách", "Mỗi lần khách ở trong một Team đều được lưu thành 1 dòng: Team, vào lúc nào, bị gỡ lúc nào, ai gỡ hoặc tự động gỡ, lý do, số ngày đã ở trong Team. Xem được ở trang member và Lịch sử bán hàng (Seller chỉ thấy khách của mình).", D, "Chỉ để tra cứu; kết toán vẫn tính số ngày đã bán."),
])

# 6 + 7. Sao lưu: không giữ trên máy chủ; chỉ có quyền tải lên
set_desc("9.1",
  "Mục tiêu: máy chủ hỏng, bị xóa hay bị chiếm quyền thì vẫn còn đủ dữ liệu để dựng lại hệ thống và đối chiếu.\n"
  "Quy tắc chung: mỗi ngày tự sao lưu TOÀN BỘ dữ liệu (Team, member, lượt, kỳ kết toán, nhật ký, cài đặt) thành 1 file nén, rồi tải lên một thư mục Google Drive riêng. "
  "File được mã hóa bằng khóa công khai: máy chủ chỉ giữ khóa để mã hóa, khóa để giải mã do Owner cất riêng, nên máy chủ bị chiếm cũng không mở được file sao lưu. "
  "Hệ thống CHỈ có quyền tải lên: không xóa, không sửa được bản đã tải lên; chỉ Owner xóa được. "
  "Máy chủ không giữ bản sao lưu: tải lên và kiểm tra xong thì xóa file trên máy chủ. "
  "Chỉ Owner cấu hình, xem lịch sử sao lưu và bấm sao lưu ngay. Mọi lần sao lưu đều được ghi nhật ký.")
edit_case("9.1", "Lần đầu kết nối Google Drive",
  how="Owner tạo thư mục sao lưu và cấp cho hệ thống quyền chỉ tải lên. Hệ thống không đọc được file khác trên Drive và không xóa hay sửa được file đã tải lên.",
  note="Google Drive cá nhân không có quyền \"chỉ tải lên\" sẵn. Làm bằng Bộ nhớ dùng chung (Shared drive) với vai trò Người đóng góp nếu có Google Workspace, hoặc một Apps Script miễn phí do Owner sở hữu làm cổng nhận file.")
edit_case("9.1", "Giữ bao nhiêu bản",
  how="Trên Google Drive: giữ tất cả, hệ thống không bao giờ tự xóa (và cũng không có quyền xóa). Trên máy chủ: không giữ, xóa ngay sau khi tải lên thành công.",
  note="Mỗi bản lớn dần theo dữ liệu; Drive miễn phí 15 GB có thể đầy sau khoảng 1 năm.")
edit_case("9.1", "Tải lên thất bại", how="Thử lại sau 15 phút, tối đa 3 lần. Vẫn lỗi thì cảnh báo Owner trên web và qua email. Riêng file chưa tải lên được thì giữ tạm trên máy chủ cho đến khi tải lên thành công.")
edit_case("9.1", "Máy chủ bị chiếm quyền", how="Kẻ xâm nhập không giải mã được bản sao lưu (máy chủ không có khóa giải mã) và không xóa được các bản đã tải lên Drive (hệ thống chỉ có quyền tải lên).")
edit_case("8.5", "Máy chủ bị chiếm quyền hoặc hỏng ổ đĩa", how="Mỗi ngày dữ liệu và nhật ký được sao lưu lên Google Drive (mục 9.1); máy chủ không xóa được các bản đã tải lên. Mất máy chủ vẫn còn bằng chứng.")

# 8. Quét xoay vòng là bắt buộc để không bị OpenAI chặn
desc_sub("7.1", "Mỗi lượt kiểm tra 1 Team, xoay vòng lần lượt qua các Team.",
  "Mỗi lượt kiểm tra 1 Team, xoay vòng lần lượt qua các Team. Đây là BẮT BUỘC: quét nhiều Team cùng lúc hoặc dồn dập sẽ bị OpenAI chặn ngay. "
  "Vì vậy mỗi Team chỉ được kiểm tra 1 lần mỗi vòng (số Team × chu kỳ): người leo quyền, khách hết hạn, người lạ được phát hiện chậm nhất sau 1 vòng. Nên đặt chu kỳ ngắn để vòng quét ngắn (ví dụ 20 Team, chu kỳ 10 phút thì mỗi Team được kiểm tra khoảng 3 giờ một lần).")
edit_case("7.1", "Có người khác đang giữ quyền owner",
  how="Ngay khi lượt quét Team đó phát hiện: gỡ ngay, làm trước mọi việc khác của lượt quét. Ghi nhật ký và gửi cảnh báo khẩn cho Owner (trên web và email).")

# 9. Quyền bán tạm của Admin chỉ trên Team thử nghiệm do Owner chỉ định
add_cases("3.1", [("Đánh dấu Team thử nghiệm", "Owner đánh dấu một hoặc vài Team là \"Team thử nghiệm\" để Admin kiểm thử. Chỉ Owner đánh dấu hoặc bỏ đánh dấu được.", D, "")])
edit_case("4.1", "Owner bật quyền bán hàng tạm thời cho Admin",
  how="Admin mời, gia hạn, mua lại được, nhưng CHỈ trên Team thử nghiệm do Owner chỉ định; không đụng được member thật của Seller. Quyền tự tắt sau 24 giờ (Owner tắt sớm được). Lượt tạo ra được đánh dấu \"Thử nghiệm\", không tính vào kết toán.")
edit_case("1.1", "Admin mời khi Owner đã bật quyền bán tạm thời", how="Chỉ mời được vào Team thử nghiệm do Owner chỉ định. Lượt được đánh dấu \"Thử nghiệm\" và không tính vào kết toán.")
edit_case("10.1", "Mời, gia hạn, mua lại", how="Owner, Seller: Có. Admin: chỉ khi Owner bật quyền tạm thời (tự tắt sau 24 giờ), chỉ trên Team thử nghiệm do Owner chỉ định, lượt là \"Thử nghiệm\".")

# 10. Đổi email ở Team đầy: giữ đúng ý khách, Owner có thao tác xử lý
edit_case("2.4", "Member đã bị gỡ", how="Không cho đổi email. Phải Gia hạn (nếu còn hạn) hoặc Mua lại (nếu đã hết hạn) trước.")
add_cases("2.4", [
  ("Owner đổi email cho khách ở Team đầy", "Owner có thao tác riêng: gỡ (hoặc hủy lời mời) email cũ trước, rồi mời email mới. Mời email mới lỗi thì mời lại email cũ. Mời lại email cũ cũng lỗi thì cảnh báo đỏ để Owner xử lý tay; chỗ đó vẫn được giữ cho khách.", K, "Seller không có thao tác này; Seller nhận thông báo \"Team đã đầy, liên hệ Owner\"."),
])
