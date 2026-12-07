from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import math

Q = "⚠ CHỜ KHÁCH XÁC NHẬN: "
P1, Z, K = "+1 lượt", "Không tính", "Giữ nguyên lượt cũ"
D = "—"

G = [
("1. MỜI THÀNH VIÊN", [
 ("1.1", "Mời thành viên",
  "Mục tiêu: đưa khách vào ChatGPT Team và ghi nhận lượt ADD cho Seller đã mời.\n"
  "Quy tắc chung: chỉ mời với quyền thành viên thường (không bao giờ cấp quyền quản trị Team). Hạn dùng = thời điểm bấm Mời + số ngày của gói (gói tháng 30 ngày, gói năm 365 ngày, hoặc tự nhập 1–3650 ngày). "
  "Seller bấm Mời là chủ sở hữu member đó. Mời nhiều email thì hệ thống xử lý lần lượt từng email, mỗi email có kết quả riêng. Email tự chuyển về chữ thường, bỏ khoảng trắng, bỏ trùng trong danh sách.",
  [
   ("Không chọn Team (để hệ thống tự chọn)", "Hệ thống chọn Team đang hoạt động đầu tiên còn chỗ trống và chưa có email này, rồi gửi lời mời. Thành công thì member ở trạng thái \"Đã mời\" kèm hạn dùng.", P1, ""),
   ("Chọn một Team cụ thể", "Team phải đang hoạt động, còn chỗ và chưa có email này. Không đủ điều kiện thì báo lý do và không mời.", "+1 nếu mời thành công", ""),
   ("Email đang dùng trong chính Team đó (chưa bị gỡ)", "Báo \"Email đã có trong Team\", không mời trùng. Vẫn mời được email này vào Team khác.", Z, ""),
   ("Email từng ở Team này nhưng đã bị gỡ", "Được mời lại như một lượt mới. Seller mời lần này là chủ sở hữu mới, hạn dùng tính lại từ lúc mời.", P1, "Lượt ADD cũ trước đó vẫn giữ nguyên."),
   ("Mời cùng một email vào 2 Team khác nhau", "Được phép. Mỗi Team là một member riêng, hạn dùng riêng.", "+1 cho mỗi Team", ""),
   ("Tất cả Team đã đầy", "Báo \"Hết chỗ trống\", không mời. Ghi vào lịch sử.", Z, ""),
   ("ChatGPT từ chối lời mời", "Báo lỗi kèm lý do ChatGPT trả về. Không lưu member.", Z, ""),
   ("Mất kết nối hoặc quá thời gian chờ, chưa biết ChatGPT đã nhận lời mời chưa",
    "Hệ thống không đoán. Member được lưu tạm ở trạng thái \"Đang xác nhận\", rồi hệ thống kiểm tra danh sách lời mời và thành viên trên ChatGPT. Thấy email thì coi là thành công. Không thấy thì coi là thất bại và xóa bản lưu tạm. Trong lúc đang xác nhận, dọn tự động không được gỡ email này.",
    "+1 chỉ khi xác nhận thành công", "Tránh trường hợp lời mời thật ra đã gửi, khách vào Team rồi bị dọn tự động gỡ nhầm vì tưởng là người lạ."),
   ("Bấm Mời 2 lần, hoặc hệ thống tự thử lại do lỗi mạng", "Không gửi trùng và không ghi trùng. Lần sau nhận thông báo \"Email đã có trong Team\".", "Chỉ 1 lượt", ""),
   ("2 người cùng mời 2 email vào Team chỉ còn 1 chỗ", "Hệ thống xử lý lần lượt, không bao giờ vượt số chỗ tối đa. Người sau được chuyển sang Team khác (nếu để tự chọn) hoặc nhận thông báo Team đã đầy (nếu chọn Team cụ thể).", D, ""),
   ("Admin/Owner mời thay cho Seller", "Đề xuất: Admin chọn Seller sở hữu khi mời. Lượt ADD tính cho Seller được chọn.", P1, Q + "Admin có được mời hộ Seller không? Nếu Admin tự mời thì lượt ADD tính cho ai?"),
  ]),
 ("1.2", "Tra cứu email trước khi mời",
  "Mục tiêu: biết trước email có mời được không, tránh mời trùng.\nQuy tắc chung: chỉ đọc dữ liệu trong hệ thống, không gọi ChatGPT nên trả kết quả ngay.",
  [
   ("Email chưa từng dùng", "Hiện \"Mời được\".", D, ""),
   ("Email đang dùng ở Team của chính Seller đó", "Hiện tên Team và hạn dùng còn lại.", D, ""),
   ("Email đang dùng ở Team của Seller khác", "Seller chỉ thấy \"Email đang được sử dụng ở Team X\", không thấy thông tin của Seller khác. Admin/Owner thấy đầy đủ.", D, ""),
  ]),
]),
("2. QUẢN LÝ MEMBER", [
 ("2.1", "Trạng thái và hạn dùng",
  "Mục tiêu: nhìn vào là biết khách nào đang dùng, ai sắp hết hạn để nhắc gia hạn.\n"
  "Quy tắc chung: Seller chỉ thấy member của mình; Admin/Owner thấy tất cả và lọc được theo Seller. Ngày giờ luôn tính theo giờ Việt Nam. Hạn dùng chỉ để quản lý gia hạn, không dùng để tính kết toán.",
  [
   ("Còn hạn trên 7 ngày", "Nhãn xanh \"Còn hạn\", hiện ngày hết hạn và số ngày còn lại.", D, ""),
   ("Còn hạn từ 7 ngày trở xuống", "Nhãn cam \"Sắp hết hạn\", chữ to, hiện số ngày còn lại.", D, Q + "Mốc \"sắp hết hạn\" là 7 ngày có được không?"),
   ("Đã quá hạn nhưng chưa bị gỡ khỏi Team", "Nhãn đỏ \"Hết hạn\". Member sẽ bị dọn tự động gỡ ở lượt kiểm tra kế tiếp của Team đó, trừ khi được gia hạn trước.", D, ""),
   ("Đã bị gỡ", "Nhãn xám \"Đã gỡ\" kèm lý do: Seller gỡ / tự động gỡ do hết hạn / đổi email.", D, ""),
   ("Đã mời nhưng khách chưa nhận lời mời", "Trạng thái \"Đã mời\". Dùng chức năng 2.6 để biết khách đã vào Team thật chưa.", D, ""),
   ("Member không có hạn dùng (dữ liệu cũ)", "Hiện \"Không thời hạn\". Không bao giờ bị gỡ vì hết hạn.", D, ""),
  ]),
 ("2.2", "Email quản lý Seller và 2 nút COPY",
  "Mục tiêu: liên hệ khách nhanh, với nội dung thống nhất cho mọi Seller.\n"
  "Quy tắc chung: mỗi dòng member có [COPY EMAIL] [email member] [COPY NỘI DUNG] và email quản lý của đúng Seller sở hữu member đó. Mẫu nội dung do Admin soạn ở Cài đặt; Seller chỉ dùng, không sửa được.",
  [
   ("Bấm COPY EMAIL", "Sao chép email member, hiện thông báo \"Đã sao chép email\".", D, ""),
   ("Bấm COPY NỘI DUNG", "Lấy mẫu chung, tự điền thông tin của khách đó (email, ngày hết hạn, số ngày còn lại, email quản lý Seller), sao chép rồi hiện thông báo.", D, ""),
   ("Admin chưa soạn mẫu", "Nút COPY NỘI DUNG báo \"Chưa có mẫu nội dung, liên hệ Admin\".", D, ""),
   ("Admin sửa mẫu", "Mọi Seller dùng mẫu mới ngay lập tức.", D, ""),
   ("Seller chưa khai báo email quản lý", "Ô email quản lý để trống. Admin thấy cảnh báo ở trang Quản lý Seller.", D, ""),
  ]),
 ("2.3", "Gia hạn",
  "Mục tiêu: cộng thêm thời gian cho khách mua tiếp.\n"
  "Quy tắc chung: gia hạn 1–3650 ngày. Chỉ Seller sở hữu member hoặc Admin/Owner được gia hạn. Gia hạn KHÔNG đổi chủ sở hữu, kể cả khi Admin gia hạn hộ. Không áp dụng cho tài khoản quản trị Team.",
  [
   ("Member còn hạn (đang dùng hoặc đã mời)", "Hạn mới = hạn cũ + số ngày. Ví dụ: hạn 10/01, gia hạn 30 ngày thì hạn mới là 09/02. Không cần thao tác gì trên ChatGPT.", Z + " (đề xuất)", "Đề xuất không tính lượt vì không có lần ADD mới."),
   ("Member đã quá hạn nhưng chưa bị gỡ khỏi Team", "Hạn mới = thời điểm gia hạn + số ngày. Dọn tự động kiểm tra lại hạn ngay trước khi gỡ, nên sẽ không gỡ member này nữa.", Z + " (đề xuất)", ""),
   ("Member đã bị gỡ, nhưng hạn cũ vẫn còn (bị gỡ sớm)", "Kiểm tra Team cũ còn chỗ, rồi mời lại vào đúng Team đó. Hạn mới = hạn cũ + số ngày.", "⚠ Chờ xác nhận", Q + "Lần mời lại này có tính +1 lượt ADD không?"),
   ("Member đã bị gỡ và hạn cũ đã hết", "Mời lại vào Team cũ. Hạn mới = thời điểm gia hạn + số ngày.", "⚠ Chờ xác nhận", Q + "Như trên."),
   ("Member đã bị gỡ và Team cũ đã đầy", "Báo \"Team đã đầy, không thể gia hạn\", không thay đổi gì. Seller có thể mời mới vào Team khác (tính là lượt ADD mới).", Z, ""),
   ("Mời lại bị ChatGPT từ chối hoặc mất kết nối", "Không đổi hạn dùng, báo lỗi. Trường hợp mất kết nối thì kiểm tra lại như mục 1.1.", Z, ""),
   ("Gia hạn đúng lúc dọn tự động đang chạy", "Hệ thống xử lý lần lượt từng thao tác. Nếu gia hạn xong trước thì dọn tự động thấy hạn mới và bỏ qua. Nếu dọn tự động gỡ trước thì gia hạn chuyển sang trường hợp \"đã bị gỡ\" ở trên.", D, ""),
   ("Seller gia hạn member của Seller khác", "Từ chối.", D, ""),
   ("Đã có email nhắc hạn đang chờ gửi theo hạn cũ", "Email đó tự hủy. Lịch nhắc mới tính theo hạn mới.", D, ""),
  ]),
 ("2.4", "Đổi email",
  "Mục tiêu: chuyển gói đang dùng sang email khác của khách.\n"
  "Quy tắc chung: chỉ đổi trong cùng Team. Giữ nguyên hạn dùng, chủ sở hữu và lượt ADD ban đầu; không tính thêm lượt. Lưu lại email cũ, email mới, ai đổi, lúc nào. "
  "Thứ tự xử lý: mời email mới trước; mời thành công rồi mới gỡ email cũ, để khách không bao giờ bị mất chỗ.",
  [
   ("Bình thường", "Mời email mới thành công, gỡ email cũ thành công, rồi cập nhật member sang email mới.", K, ""),
   ("Email mới sai định dạng hoặc trùng email cũ", "Báo lỗi, không làm gì.", D, ""),
   ("Email mới đang dùng trong cùng Team", "Báo lỗi, không đổi.", D, ""),
   ("Member đã bị gỡ", "Không cho đổi email. Phải gia hạn (mời lại) trước.", D, ""),
   ("Mời email mới thất bại", "Dừng lại. Email cũ vẫn dùng bình thường, không có gì thay đổi.", K, ""),
   ("Mời email mới thành công nhưng gỡ email cũ thất bại", "Member chuyển sang email mới. Email cũ được đánh dấu \"Chờ gỡ\" và hệ thống tự thử gỡ lại; Admin thấy cảnh báo. Trong lúc này Team tạm dùng 2 chỗ.", K, ""),
   ("Email cũ mới chỉ được mời, chưa nhận lời mời", "Hủy lời mời cũ thay vì gỡ thành viên.", K, ""),
   ("Email cũ không còn trên ChatGPT (khách tự rời)", "Bỏ qua bước gỡ, vẫn đổi email.", K, ""),
   ("Đổi email nhiều lần", "Mỗi lần đổi đều được lưu lịch sử. Vẫn chỉ có 1 lượt ADD gốc.", K, ""),
   ("Liên quan kết toán và nhắc hạn", "File kết toán ghi email tại thời điểm ADD, kèm email hiện tại nếu đã đổi. Email nhắc hạn sau đó gửi tới email mới.", D, ""),
  ]),
 ("2.5", "Gỡ member",
  "Mục tiêu: gỡ khách khỏi Team khi cần.\n"
  "Quy tắc chung: chỉ gỡ đúng email ở đúng Team được chọn; cùng email ở Team khác không bị ảnh hưởng. Seller chỉ gỡ được member của mình. Có bước xác nhận trước khi gỡ. Lượt ADD đã ghi luôn được giữ nguyên.",
  [
   ("Khách đã vào Team", "Gỡ khỏi Team trên ChatGPT, rồi chuyển member sang \"Đã gỡ\".", K, ""),
   ("Khách chưa nhận lời mời", "Hủy lời mời trên ChatGPT, rồi chuyển sang \"Đã gỡ\".", K, ""),
   ("Khách không còn trên ChatGPT (tự rời hoặc đã bị gỡ trước đó)", "Chỉ khi đã kiểm tra ĐẦY ĐỦ danh sách thành viên và lời mời mà không thấy email thì mới chuyển sang \"Đã gỡ\". Kiểm tra bị lỗi thì báo lỗi, không đổi gì.", K, ""),
   ("ChatGPT báo lỗi khi gỡ", "Báo lỗi, member giữ nguyên trạng thái cũ.", K, ""),
   ("Quá thời gian chờ khi gỡ", "Kiểm tra lại trên ChatGPT. Email không còn thì chuyển sang \"Đã gỡ\". Vẫn còn, hoặc kiểm tra lỗi, thì báo lỗi để thử lại.", K, ""),
   ("Gỡ rồi mời lại cùng email", "Lần mời lại là một lượt ADD mới. Ví dụ của khách: ADD A, gỡ A, ADD lại A, ADD B = 3 lượt.", "+1 cho lần mời lại", ""),
  ]),
 ("2.6", "Kiểm tra khách đã vào Team chưa",
  "Mục tiêu: biết khách đã nhận lời mời và vào Team thật hay chưa.\n"
  "Quy tắc chung: chỉ danh sách thành viên thật trên ChatGPT mới chứng minh \"Đã vào\"; lời mời chưa nhận được tính là \"Chưa vào\". Chức năng này chỉ để xem, không thay đổi trạng thái hay hạn dùng.",
  [
   ("Có trong danh sách thành viên trên ChatGPT", "Hiện \"Đã vào\".", D, ""),
   ("Không có (mới mời, khách chưa nhận)", "Hiện \"Chưa vào\".", D, ""),
   ("Không lấy được đủ danh sách (lỗi, bị chặn)", "Hiện \"Chưa kiểm tra được\", không kết luận cho bất kỳ ai.", D, ""),
   ("Team đông người", "Kiểm tra có thể mất 1–2 phút do ChatGPT giới hạn tốc độ. Màn hình hiện \"Đang kiểm tra\", có kết quả thì hiện kèm giờ kiểm tra.", D, ""),
   ("Seller kiểm tra", "Seller chỉ thấy kết quả của member của mình.", D, ""),
  ]),
]),
("3. TEAM VÀ PROXY", [
 ("3.1", "Quản lý Team",
  "Mục tiêu: quản lý các tài khoản ChatGPT Team đang bán.\n"
  "Quy tắc chung: mỗi Team có tên, mã tài khoản, token truy cập, số chỗ tối đa (mặc định 7) và trạng thái. Token không bao giờ hiện đầy đủ trên màn hình. Số chỗ đã dùng = số member chưa bị gỡ (đã mời + đang dùng).",
  [
   ("Thêm Team trùng mã tài khoản với Team đã có (kể cả Team đã ngừng dùng)", "Báo lỗi, không tạo.", D, ""),
   ("Sửa Team mà để trống ô token", "Giữ nguyên token cũ.", D, ""),
   ("Tạm dừng Team", "Không mời mới vào Team này. Member hiện có vẫn dùng bình thường. Dọn tự động bỏ qua Team này.", D, ""),
   ("Ngừng dùng Team", "Ẩn Team khỏi danh sách. Toàn bộ member, lượt ADD và kỳ kết toán liên quan vẫn được giữ.", D, ""),
   ("Giảm số chỗ tối đa xuống thấp hơn số người đang dùng", "Không gỡ ai. Chỉ chặn mời thêm cho đến khi số người giảm xuống.", D, ""),
   ("Token Team hết hạn hoặc bị thu hồi", "Mọi thao tác với Team đó báo \"Token hết hạn\" và Team hiện cảnh báo. Admin cập nhật token mới; không cần thử lại hay đổi proxy.", D, ""),
  ]),
 ("3.2", "Đối chiếu thành viên thực tế",
  "Mục tiêu: phát hiện người lạ hoặc sai lệch giữa hệ thống và ChatGPT. Chỉ Admin/Owner dùng.",
  [
   ("Có trên ChatGPT và có trong hệ thống", "Khớp.", D, ""),
   ("Chỉ có trên ChatGPT", "Đánh dấu \"Người lạ\". Dọn tự động sẽ gỡ người này, trừ chủ Team và quản trị Team.", D, ""),
   ("Chỉ có trong hệ thống", "Khách chưa nhận lời mời, hoặc đã tự rời Team.", D, ""),
   ("Không lấy được đủ danh sách", "Báo lỗi, không hiện danh sách thiếu.", D, ""),
  ]),
 ("3.3", "Proxy",
  "Mục tiêu: giữ kết nối tới ChatGPT ổn định và không lộ IP máy chủ.\n"
  "Quy tắc chung: mọi kết nối tới ChatGPT đều đi qua proxy. Proxy lỗi thì dừng thao tác, KHÔNG tự kết nối thẳng.",
  [
   ("Thêm hoặc đổi proxy", "Kiểm tra kết nối trước khi lưu. Sai tài khoản proxy hoặc không kết nối được thì báo lỗi, không lưu.", D, ""),
   ("Proxy lỗi kết nối", "Thao tác báo lỗi, proxy hiện trạng thái \"Lỗi\".", D, ""),
   ("Bị ChatGPT/Cloudflare chặn", "Proxy hiện trạng thái \"Bị chặn\". Dọn tự động tạm dừng 6 giờ, Admin được cảnh báo để đổi proxy.", D, ""),
   ("Ý nghĩa \"ADD proxy tự động\"", "Có 3 cách hiểu: (a) nhập/đổi proxy trên web; (b) mỗi Team dùng một proxy riêng; (c) có danh sách proxy, tự chuyển sang proxy khác khi proxy đang dùng bị chặn.", D, Q + "Khách muốn (a), (b) hay (c)?"),
  ]),
]),
("4. SELLER", [
 ("4.1", "Quản lý Seller",
  "Mục tiêu: cấp và quản lý tài khoản bán hàng.\n"
  "Quy tắc chung: mỗi Seller có mã riêng, tên đăng nhập, tên hiển thị và email quản lý. Lượt ADD gắn theo mã Seller, không theo tên hiển thị. Seller không bao giờ xem hay thao tác được dữ liệu của Seller khác, kể cả khi cố truy cập trực tiếp.",
  [
   ("Tạo Seller trùng tên đăng nhập", "Báo lỗi.", D, ""),
   ("Đổi tên hiển thị hoặc email quản lý", "Không ảnh hưởng lượt ADD và member đã có. Màn hình member hiện email quản lý mới.", D, ""),
   ("Khóa Seller", "Seller không đăng nhập được, phiên đang mở bị đăng xuất. Member của Seller vẫn dùng bình thường và vẫn được nhắc hạn. Lượt chưa kết toán vẫn chờ Admin đóng kỳ.", K, ""),
   ("Xóa Seller đã có dữ liệu", "Không cho xóa, chỉ cho khóa, để giữ lịch sử kết toán.", K, ""),
   ("Đặt lại mật khẩu Seller", "Seller bị đăng xuất khỏi mọi nơi, phải đăng nhập lại bằng mật khẩu mới.", D, ""),
  ]),
]),
("5. KẾT TOÁN", [
 ("5.1", "Ghi nhận lượt ADD (tổng hợp mọi trường hợp)",
  "Mục tiêu: đây là căn cứ tính tiền với Seller, phải chính xác tuyệt đối.\n"
  "Quy tắc chung: mỗi lần ADD thành công = 1 lượt, lưu thành một bản ghi riêng, độc lập với member: mã lượt, Seller, Team, email lúc ADD, thời điểm ADD, trạng thái (chưa / đã kết toán), mã kỳ. Bản ghi không bao giờ bị xóa.",
  [
   ("Mời mới thành công", "Tạo 1 lượt.", P1, ""),
   ("Mời thất bại", "Không tạo lượt.", Z, ""),
   ("Mất kết nối, chưa rõ kết quả", "Kiểm tra trên ChatGPT, xác nhận thành công mới tạo lượt.", "+1 nếu xác nhận", ""),
   ("Bấm 2 lần hoặc hệ thống tự thử lại", "Không tạo lượt trùng cho cùng một lần ADD.", "Chỉ 1 lượt", ""),
   ("Gỡ member (Seller gỡ hoặc tự động gỡ)", "Lượt vẫn giữ nguyên.", K, ""),
   ("Gỡ rồi mời lại cùng email", "Tạo lượt mới, độc lập với lượt cũ.", P1, ""),
   ("Đổi email", "Không tạo lượt mới. Lượt gốc ghi thêm thông tin đổi email.", K, ""),
   ("Gia hạn khi member chưa bị gỡ", "Không tạo lượt.", Z + " (đề xuất)", ""),
   ("Gia hạn khi member đã bị gỡ (phải mời lại)", "", "⚠ Chờ xác nhận", Q + "Có tính +1 không?"),
   ("Khách được mời nhưng không bao giờ nhận lời mời", "Theo spec, lượt được tính khi ADD thành công (lời mời được ChatGPT chấp nhận).", "+1 (theo spec)", Q + "Lượt tính lúc gửi lời mời thành công, hay chỉ khi khách thật sự vào Team?"),
  ]),
 ("5.2", "Bảng kết toán theo Seller",
  "Mục tiêu: Admin nhìn một lần biết mỗi Seller đang có bao nhiêu lượt chưa kết toán; Seller xem đúng số của mình.\n"
  "Quy tắc chung: Admin và Seller xem cùng một nguồn dữ liệu, nên số luôn khớp nhau.",
  [
   ("Admin/Owner xem", "Mỗi Seller một dòng: tên, email quản lý, số lượt chưa kết toán, số kỳ đã đóng, trạng thái kỳ hiện tại. Mở chi tiết để xem từng lượt.", D, ""),
   ("Seller xem", "Chỉ thấy số lượt chưa kết toán, danh sách chi tiết và lịch sử kỳ của chính mình. Không đóng kỳ được, không sửa được gì.", D, ""),
   ("Một email được ADD nhiều lần", "Hiện đủ từng lượt trên từng dòng, không gộp.", D, ""),
  ]),
 ("5.3", "Đóng kỳ",
  "Mục tiêu: chốt số lượt của một Seller để thanh toán.\n"
  "Quy tắc chung: đóng kỳ riêng cho từng Seller; chỉ Admin/Owner được đóng. Kỳ bắt đầu từ lúc đóng kỳ trước (kỳ đầu tiên bắt đầu từ lượt ADD đầu tiên) và kết thúc lúc đóng. Mã kỳ tăng dần KY0001, KY0002… Đóng kỳ chỉ là ghi nhận trên web, không phải hệ thống chuyển tiền.",
  [
   ("Đóng kỳ bình thường", "Màn hình xác nhận hiện tên Seller, email quản lý, tổng số lượt và danh sách lượt. Admin xác nhận thì các lượt đó chuyển sang \"Đã kết toán\" và gắn mã kỳ; số chưa kết toán về 0.", D, ""),
   ("Có lượt ADD mới phát sinh trong lúc Admin đang xem màn hình xác nhận", "Hệ thống chỉ chốt đúng danh sách đã hiện trên màn hình xác nhận. Lượt mới được tính vào kỳ sau.", D, ""),
   ("Admin bấm Hủy ở màn hình xác nhận", "Không thay đổi gì.", D, ""),
   ("Seller không có lượt nào chưa kết toán", "Nút Đóng kỳ bị mờ, không tạo kỳ rỗng.", D, ""),
   ("2 Admin cùng đóng kỳ một Seller", "Chỉ lần đầu thành công. Người sau nhận thông báo \"Kỳ đã được đóng\".", D, ""),
   ("Đóng kỳ Seller 1", "Seller khác không bị ảnh hưởng.", D, ""),
   ("Sau khi đóng kỳ, member bị gỡ hoặc đổi email", "Số liệu kỳ đã đóng không thay đổi.", D, ""),
   ("Đóng nhầm kỳ", "Đề xuất: chỉ Owner được mở lại kỳ gần nhất, và việc mở lại được ghi vào lịch sử.", D, Q + "Có cho mở lại kỳ đã đóng không?"),
  ]),
 ("5.4", "Lịch sử kỳ và xuất Excel",
  "Mục tiêu: có file gửi Seller và lưu trữ để đối chiếu.\nQuy tắc chung: kỳ đã đóng giữ vĩnh viễn. Mỗi lượt ADD là một dòng trong file, tổng số dòng khớp với tổng số lượt của kỳ.",
  [
   ("Xuất Excel kỳ đã đóng", "File tên dạng Seller1_KetToan_KY0001.xlsx, gồm: mã kỳ, Seller, email quản lý, thời gian kỳ, từng lượt (mã lượt, email lúc ADD, Team, thời điểm ADD, trạng thái) và tổng số lượt. Dữ liệu là dữ liệu đã chốt.", D, ""),
   ("Lượt có email đã đổi sau khi ADD", "File ghi email lúc ADD, thêm cột \"email hiện tại\".", D, ""),
   ("Xuất Excel kỳ đang mở", "Đề xuất: cho xuất, file ghi rõ \"TẠM TÍNH – chưa chốt\".", D, ""),
   ("Seller tự xuất file", "Chỉ xuất được kỳ của mình, khi Admin bật tính năng này.", D, Q + "Có bật cho Seller ngay từ đầu không?"),
   ("Có tính tiền trong file không", "", D, Q + "Kết toán chỉ đếm số lượt, hay cần thêm đơn giá và thành tiền? Nếu có tiền thì đơn giá theo Seller hay theo Team?"),
  ]),
 ("5.5", "Dữ liệu cũ khi chuyển hệ thống",
  "Mục tiêu: không tự tạo số liệu không có căn cứ.",
  [
   ("Lượt mời có lịch sử ghi rõ ràng trong hệ thống cũ", "Khôi phục thành lượt ADD, kèm danh sách để khách kiểm tra lại.", "Khôi phục", ""),
   ("Dữ liệu nhập từ Excel hoặc lịch sử cũ không rõ ràng", "Không tự tạo lượt. Báo khách rõ khoảng thời gian nào không có dữ liệu; lượt chỉ bắt đầu được ghi từ ngày chạy hệ thống mới.", Z, ""),
  ]),
]),
("6. EMAIL NHẮC HẠN (chỉ Admin/Owner cấu hình)", [
 ("6.1", "Nhắc hạn tự động",
  "Mục tiêu: nhắc khách gia hạn mà không cần làm tay.\n"
  "Quy tắc chung: gửi từ Gmail của shop. Mặc định nhắc trước hạn 7 ngày và 2 ngày, tối đa 4 mốc, bật/tắt và sửa số ngày được từng mốc. Số ngày còn lại tính theo ngày lịch Việt Nam. "
  "Với mỗi member, mỗi mốc của mỗi hạn dùng chỉ gửi 1 email. Tối đa 500 email/ngày (giới hạn của Gmail), các email gửi cách nhau một khoảng.",
  [
   ("Quét hằng ngày lúc 0h", "Tìm member chưa bị gỡ có số ngày còn lại trùng với một mốc, rồi đưa vào hàng chờ gửi. Ví dụ: hạn 20/01, mốc 7 và 2 thì gửi ngày 13/01 và ngày 18/01.", D, ""),
   ("Đã gửi mốc 7 ngày cho hạn này", "Các lần quét sau không gửi lại mốc đó.", D, ""),
   ("Khách gia hạn trước khi email kịp gửi", "Email đang chờ bị bỏ. Lịch nhắc tính lại theo hạn mới.", D, ""),
   ("Khách gia hạn sau khi đã nhận email mốc 7", "Hạn mới là một chu kỳ mới, các mốc nhắc của hạn mới vẫn được gửi bình thường.", D, ""),
   ("Member bị gỡ hoặc đổi email trước giờ gửi", "Email đó bị bỏ. Nếu là đổi email thì các lần nhắc sau gửi tới email mới.", D, ""),
   ("Gửi lỗi", "Thử lại sau 15 phút, tối đa 3 lần. Vẫn lỗi thì đánh dấu \"Thất bại\"; Admin xem lý do và bấm gửi lại. Không bao giờ gửi trùng.", D, ""),
   ("Vượt 500 email trong ngày", "Phần còn lại dời sang ngày hôm sau.", D, ""),
   ("Vừa bật tính năng hoặc thêm mốc mới", "Quét ngay, nhưng chỉ gửi cho member trúng mốc hôm nay, không gửi bù các mốc đã qua.", D, ""),
   ("Gmail mất kết nối", "Tạm ngừng gửi, cảnh báo Admin. Email đang chờ được giữ lại, kết nối lại thì gửi tiếp.", D, ""),
   ("Member đã quá hạn", "Không gửi email nhắc.", D, ""),
   ("Gửi thử", "Gửi ngay một email mẫu tới địa chỉ do Admin nhập, để kiểm tra nội dung.", D, ""),
  ]),
]),
("7. DỌN MEMBER TỰ ĐỘNG", [
 ("7.1", "Dọn member hết hạn và người lạ",
  "Mục tiêu: Team chỉ có người đang trả tiền.\n"
  "Quy tắc chung: mỗi lượt kiểm tra 1 Team, xoay vòng lần lượt qua các Team. Admin chọn bao lâu chạy một lượt (10 phút đến 24 giờ) và bật/tắt được. Chỉ căn cứ danh sách thành viên thật trên ChatGPT. KHÔNG BAO GIỜ gỡ chủ Team hay quản trị Team. Các lần gỡ cách nhau 8–15 giây để tránh bị ChatGPT chặn.",
  [
   ("Member quá hạn vẫn còn trong Team", "Gỡ khỏi Team và chuyển sang \"Đã gỡ\" với lý do hết hạn.", K, ""),
   ("Người có trong Team nhưng không có trong hệ thống (người lạ)", "Gỡ khỏi Team và ghi vào lịch sử.", D, ""),
   ("Member quá hạn đã tự rời Team", "Chỉ cập nhật sang \"Đã gỡ\".", K, ""),
   ("Member quá hạn nhưng chưa từng nhận lời mời", "Chuyển sang \"Đã gỡ\". Nếu sau đó khách mới nhận lời mời thì lượt kiểm tra kế tiếp sẽ gỡ như người lạ.", K, ""),
   ("Chủ Team hoặc quản trị Team", "Không bao giờ gỡ. Có thêm danh sách email miễn trừ cho từng Team.", D, ""),
   ("Member vừa được gia hạn trong lúc đang kiểm tra", "Ngay trước khi gỡ, hệ thống đọc lại hạn dùng. Hạn đã được gia hạn thì bỏ qua.", D, ""),
   ("Email đang ở trạng thái \"Đang xác nhận\" (mục 1.1)", "Không gỡ.", D, ""),
   ("Không lấy được đủ danh sách thành viên", "Bỏ qua cả lượt kiểm tra Team đó, không gỡ ai.", D, ""),
   ("Bị ChatGPT/Cloudflare chặn", "Tạm dừng dọn tự động 6 giờ và cảnh báo Admin.", D, ""),
   ("Gỡ thất bại", "Ghi lỗi; lượt kiểm tra sau sẽ thử lại.", D, ""),
   ("Team đang tạm dừng, hoặc tắt dọn tự động", "Không chạy. Admin vẫn có thể bấm \"Chạy ngay\" cho 1 Team, có bước xác nhận.", D, ""),
  ]),
]),
("8. LỊCH SỬ HỆ THỐNG", [
 ("8.1", "Lịch sử thao tác",
  "Mục tiêu: biết ai đã làm gì, lúc nào, để kiểm soát và giải quyết khiếu nại.\n"
  "Quy tắc chung: mọi thao tác đều được ghi lại (mời, gia hạn, đổi email, gỡ, dọn tự động, đóng kỳ, gửi email, đổi cài đặt), gồm: ai làm, lúc nào, Team, email, kết quả, lý do nếu lỗi. Không ai sửa hay xóa được lịch sử.",
  [
   ("Admin/Owner xem", "Xem toàn bộ, lọc theo ngày (giờ Việt Nam), Team, email, người làm, loại thao tác, kết quả. Xuất được file theo bộ lọc.", D, ""),
   ("Seller xem", "Không có trang Lịch sử hệ thống. Chỉ xem được lịch sử thao tác của từng member của mình.", D, ""),
  ]),
]),
]

F = "Arial"
wb = Workbook(); ws = wb.active; ws.title = "Tính năng"
widths = {"A": 7, "B": 38, "C": 74, "D": 20, "E": 40}
for k, v in widths.items(): ws.column_dimensions[k].width = v
thin = Side(style="thin", color="D9D9D9")
navy, blue_l, grey_l = "1F4E78", "DDEBF7", "F2F2F2"

def est(text, width):
    if not text: return 1
    return sum(max(1, math.ceil(len(p) / (width * 1.05))) for p in str(text).split("\n"))

r = 1
ws.merge_cells("A1:E1"); ws["A1"] = "ĐẶC TẢ TÍNH NĂNG – WEBSITE QUẢN LÝ SLOT GPT TEAM"
ws["A1"].font = Font(name=F, size=15, bold=True, color=navy); ws.row_dimensions[1].height = 30
ws.merge_cells("A2:E2")
ws["A2"] = ("Cách đọc: mỗi chức năng có Mục tiêu và Quy tắc chung; bên dưới là từng trường hợp (TH) và cách hệ thống xử lý. "
            "\"Team\" = một tài khoản ChatGPT Team. \"Lượt ADD\" = đơn vị kết toán với Seller. Chữ đỏ = cần khách xác nhận.")
ws["A2"].font = Font(name=F, size=10, italic=True, color="595959")
ws["A2"].alignment = Alignment(wrap_text=True, vertical="top"); ws.row_dimensions[2].height = 30
r = 4
for i, h in enumerate(["TH", "Tình huống", "Hệ thống xử lý", "Lượt ADD (kết toán)", "Ghi chú / Cần khách xác nhận"], 1):
    c = ws.cell(row=r, column=i, value=h)
    c.font = Font(name=F, bold=True, color="FFFFFF", size=10.5); c.fill = PatternFill("solid", start_color=navy)
    c.alignment = Alignment(vertical="center", wrap_text=True, horizontal="center" if i in (1, 4) else "left", indent=0 if i in (1, 4) else 1)
ws.row_dimensions[r].height = 26
ws.freeze_panes = "A5"
r += 1

for gname, feats in G:
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(row=r, column=1, value=gname)
    c.font = Font(name=F, size=12, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", start_color="2E75B6")
    c.alignment = Alignment(vertical="center", indent=1); ws.row_dimensions[r].height = 24
    r += 1
    for code, name, desc, cases in feats:
        a = ws.cell(row=r, column=1, value=code); b = ws.cell(row=r, column=2, value=name)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
        cc = ws.cell(row=r, column=3, value=desc)
        for x in (a, b, cc):
            x.fill = PatternFill("solid", start_color=blue_l)
            x.alignment = Alignment(vertical="top", wrap_text=True, indent=0 if x is a else 1, horizontal="center" if x is a else "left")
        for col in (4, 5): ws.cell(row=r, column=col).fill = PatternFill("solid", start_color=blue_l)
        a.font = Font(name=F, bold=True, size=10.5, color=navy); b.font = Font(name=F, bold=True, size=11, color=navy)
        cc.font = Font(name=F, size=10)
        ws.row_dimensions[r].height = max(24, 14 * est(desc, 74 + 20 + 40 - 4) + 10)
        r += 1
        for n, (sit, how, add, note) in enumerate(cases, 1):
            vals = [f"TH{n}", sit, how, add, note]
            for col, v in enumerate(vals, 1):
                x = ws.cell(row=r, column=col, value=v)
                x.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if col in (1, 4) else "left", indent=0 if col in (1, 4) else 1)
                x.border = Border(bottom=thin)
                x.font = Font(name=F, size=10, bold=(col == 2), color="404040" if col == 1 else "000000")
            dcell = ws.cell(row=r, column=4)
            if add.startswith("+1"): dcell.font = Font(name=F, size=10, bold=True, color="00803C")
            elif add.startswith("⚠"): dcell.font = Font(name=F, size=10, bold=True, color="C00000")
            elif add == D: dcell.font = Font(name=F, size=10, color="A6A6A6")
            ecell = ws.cell(row=r, column=5)
            ecell.font = Font(name=F, size=10, bold=note.startswith("⚠"), color="C00000" if note.startswith("⚠") else "595959", italic=not note.startswith("⚠"))
            lines = max(est(sit, 38), est(how, 74), est(add, 20), est(note, 40))
            ws.row_dimensions[r].height = max(20, 14 * lines + 8)
            r += 1
    r += 1

ws.sheet_view.showGridLines = False
ws.page_setup.orientation = "landscape"; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.print_title_rows = "4:4"
out = "/home/bach/workspace/SourceGPT/claude-docs/Danh-sach-tinh-nang.xlsx"
wb.save(out)
nf = sum(len(f) for _, f in G); nc = sum(len(c[3]) for _, f in G for c in f)
nq = sum(1 for _, f in G for c in f for k in c[3] if k[3].startswith("⚠"))
print(out, f"{len(G)} nhóm, {nf} chức năng, {nc} trường hợp, {nq} câu hỏi")
