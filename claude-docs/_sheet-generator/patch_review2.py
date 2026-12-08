# --- Review lần 2 của khách (07/12): phân vai Owner/Admin(dev)/Seller, kết toán theo ngày, chuyển quyền, bảo mật ---
import re as _re

def insert_feat(after_code, feature):
    feats, i = feat(after_code); feats.insert(i + 1, feature)

# ===== B1. Đổi "Admin/Owner" -> "Owner" toàn bộ, giữ lại các chỗ nói về vai trò Admin =====
_KEEP = {"Owner, Admin, Seller": "\x01", "Owner, Admin hay Seller": "\x02", "Seller → Admin": "\x03"}
def _role(t):
    if not t: return t
    for k, v in _KEEP.items(): t = t.replace(k, v)
    t = t.replace("Admin/Owner", "Owner").replace("website Admin", "website quản trị").replace("(Seller, Admin, Owner)", "(Seller, Owner)")
    t = _re.sub(r"\bAdmin\b", "Owner", t)
    for k, v in _KEEP.items(): t = t.replace(v, k)
    return t
for _g, _feats in G:
    for _i, (_c, _n, _d, _cs) in enumerate(_feats):
        _cs[:] = [tuple(_role(x) for x in case) for case in _cs]
        _feats[_i] = (_c, _role(_n), _role(_d), _cs)

# ===== 1. Mời thành viên =====
feats, i = feat("1.1"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("Chỉ mời với quyền thành viên thường (không bao giờ cấp quyền quản trị Team).",
    "Chỉ mời với quyền thành viên thường. Máy chủ chặn mọi yêu cầu mời với quyền owner hoặc quản trị Team, kể cả khi ai đó tự sửa yêu cầu gửi lên; giao diện không có ô chọn quyền."), cs_)
edit_case("1.1", "Mời cùng một email vào 2 Team khác nhau",
    how="Được phép, kể cả khi email đó đang là khách còn hạn của Seller khác: mời vào Team khác như mời mới. Chỗ mới thuộc người mời lần này, chỗ cũ vẫn thuộc Seller cũ, mỗi chỗ có hạn dùng riêng.")
edit_case("1.1", "Owner tự mời", how="Owner cũng bán được. Người bấm Mời là chủ sở hữu member, lượt ADD tính cho Owner.")
add_cases("1.1", [
  ("Admin mời khi Owner đã bật quyền bán tạm thời", "Mời bình thường để kiểm thử. Lượt được đánh dấu \"Thử nghiệm\" và không tính vào kết toán.", Z, "Xem 4.1."),
  ("Có người cố gửi lệnh mời với quyền owner hoặc quản trị Team", "Máy chủ từ chối, không gửi gì lên ChatGPT, ghi nhật ký và cảnh báo khẩn cho Owner.", Z, "Lỡ có người mời được với quyền owner là có thể mất cả Team."),
])
edit_case("1.2", "Email đang dùng ở Team của Seller khác",
    how="Seller chỉ thấy \"Email đang có người quản lý\", không thấy tên Team, tên Seller hay thông tin khác của khách. Kèm nút \"Yêu cầu chuyển quyền quản lý\" (mục 4.2). Owner thấy đầy đủ.")
edit_case("1.3", "Seller khác muốn bán cho khách này",
    how="Seller khác không thấy member này. Muốn mua lại cho khách thì gửi \"Yêu cầu chuyển quyền quản lý\" (mục 4.2); Owner đồng ý thì Seller mới Mua lại được, lượt tính cho Seller mới. Muốn bán thêm 1 chỗ ở Team khác thì mời mới bình thường (mục 1.1).")

# ===== 2. Quản lý member =====
edit_case("2.1", "Lọc và xuất danh sách member của một Team",
    how="Lọc theo email, ngày thêm, trạng thái, đã vào / chưa vào; Owner lọc thêm theo Seller và xuất danh sách ra Excel. Seller chỉ xuất được member của mình, và chỉ khi Owner đã bật quyền xuất cho riêng Seller đó (mặc định tắt).")
feats, i = feat("2.3"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("Chỉ chủ sở hữu member hoặc Owner được gia hạn; gia hạn không đổi chủ sở hữu member.",
    "Chỉ chủ sở hữu member hoặc Owner được gia hạn; gia hạn không đổi chủ sở hữu member. Seller khác muốn gia hạn phải được chuyển quyền quản lý trước (mục 4.2)."), cs_)
edit_case("2.3", "Seller gia hạn member của Seller khác",
    how="Từ chối và ghi nhật ký \"Bị từ chối quyền\". Muốn gia hạn thì gửi \"Yêu cầu chuyển quyền quản lý\" (mục 4.2).")
feats, i = feat("2.4"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_ + " Mỗi chỗ đổi email tối đa 2 lần trong một chu kỳ hạn (Owner chỉnh được trong Cài đặt). Không bao giờ vượt số chỗ tối đa của Team.", cs_)
edit_case("2.4", "Mời email mới thành công nhưng gỡ email cũ thất bại",
    how="Member chuyển sang email mới. Email cũ được đánh dấu \"Chờ gỡ\" và hệ thống tự thử gỡ lại; Owner thấy cảnh báo. Trong lúc này Team tạm dùng 2 chỗ, vẫn nằm trong số chỗ tối đa vì chỉ đổi email khi Team còn chỗ trống.")
add_cases("2.4", [
  ("Team đã đủ số chỗ tối đa", "Báo \"Team đã đầy, liên hệ Owner\", không đổi gì. Không bao giờ vượt số chỗ tối đa.", D, ""),
  ("Đã đổi đủ số lần cho phép trong chu kỳ hạn này", "Không đổi ngay. Seller gửi yêu cầu đổi email, Owner duyệt (Đồng ý / Từ chối) rồi hệ thống mới đổi. Yêu cầu và kết quả duyệt đều ghi nhật ký.", D, "Chống bán 1 chỗ cho nhiều khách bằng cách đổi email liên tục."),
  ("Một Seller đổi email nhiều bất thường", "Cảnh báo Owner (số lần đổi trong tháng, những chỗ bị đổi nhiều).", D, ""),
  ("Khách gia hạn hoặc mua lại", "Bắt đầu chu kỳ hạn mới, số lần đổi email được tính lại từ 0.", D, ""),
])

# ===== 3. Team và Proxy =====
feats, i = feat("3.1"); c_, n_, d_, cs_ = feats[i]
d_ = d_.replace("Token không bao giờ hiện đầy đủ trên màn hình.",
    "Token được mã hóa khi lưu trong cơ sở dữ liệu và không bao giờ hiện đầy đủ trên màn hình. Owner và Admin quản lý Team; riêng đổi Gmail owner chỉ Owner làm được.")
feats[i] = (c_, n_, d_, cs_)
edit_case("3.1", "Token Team hết hạn hoặc bị thu hồi",
    how="Mọi thao tác với Team đó báo \"Token hết hạn\" và Team hiện cảnh báo. Owner hoặc Admin cập nhật token mới; không cần thử lại hay đổi proxy.")
add_cases("3.1", [
  ("Đếm ngược hạn token", "Mỗi Team hiện số ngày còn lại của token (thường khoảng 9 ngày), lấy từ chính token.", D, ""),
  ("Token còn từ 2 ngày trở xuống", "Cảnh báo trên web và gửi email cho Owner. Hết hạn thì xử lý như trường hợp \"Token Team hết hạn\" ở trên.", D, ""),
  ("Hiện Gmail owner của Team", "Trang Owner hiện Gmail owner ngay dưới tên Team. Website Seller không hiện.", D, ""),
  ("Tài khoản owner của Team đăng nhập ChatGPT từ nơi lạ", "Không làm được: ChatGPT không cho xem lịch sử đăng nhập qua API. Owner nên tự bật xác minh 2 bước và cảnh báo đăng nhập của Google/ChatGPT cho Gmail owner.", D, "Đã báo không làm được (theo yêu cầu khách)."),
])
edit_case("3.2", "Chỉ có trên ChatGPT",
    how="Đánh dấu \"Người lạ\" và lưu vào danh sách người ngoài hệ thống (mục 8.3). Dọn tự động sẽ gỡ người này. Chỉ Gmail owner chỉ định và email miễn trừ do Owner khai báo được giữ lại; ai khác đang giữ quyền owner hoặc quản trị Team thì bị gỡ ngay và cảnh báo khẩn (mục 7.1).")
set_feat("3.3", "Proxy (nút đổi proxy, chỉ Owner)",
  "Mục tiêu: giữ kết nối tới ChatGPT ổn định, không lộ IP máy chủ, và chỉ Owner đổi được proxy.\n"
  "Quy tắc chung: mọi kết nối tới ChatGPT đều đi qua proxy. Proxy lỗi thì dừng thao tác, KHÔNG tự kết nối thẳng. "
  "Nút đổi proxy chỉ Owner thấy và dùng được; Admin chỉ xem trạng thái, Seller không thấy gì. "
  "Mật khẩu proxy luôn được che và mã hóa khi lưu.",
  [
   ("Owner đổi proxy", "Owner bấm \"Đổi proxy\", nhập proxy mới và nhập mã Google Authenticator để xác nhận. Hệ thống thử kết nối tới ChatGPT qua proxy mới; được thì áp dụng ngay, không cần khởi động lại.", D, ""),
   ("Proxy mới không kết nối được hoặc sai tài khoản proxy", "Không áp dụng, giữ nguyên proxy cũ, báo lỗi.", D, ""),
   ("Nhập sai mã Google Authenticator", "Không đổi, ghi nhật ký. Sai nhiều lần thì khóa chức năng đổi proxy 15 phút và cảnh báo Owner.", D, ""),
   ("Đang có thao tác chạy đúng lúc đổi proxy", "Thao tác đang chạy làm nốt bằng proxy cũ. Thao tác mới dùng proxy mới.", D, ""),
   ("Admin hoặc Seller cố gọi thẳng lệnh đổi proxy lên máy chủ", "Máy chủ từ chối, ghi \"Bị từ chối quyền\" và cảnh báo Owner.", D, ""),
   ("Mỗi lần đổi proxy", "Ghi nhật ký: ai, lúc nào, proxy cũ → proxy mới (che mật khẩu proxy), kết quả kiểm tra kết nối.", D, ""),
   ("Proxy lỗi kết nối", "Thao tác trên web báo lỗi, trang Team hiện proxy trạng thái \"Lỗi\" và cảnh báo Owner và Admin.", D, ""),
   ("Bị ChatGPT/Cloudflare chặn", "Proxy hiện trạng thái \"Bị chặn\". Dọn tự động tạm dừng 6 giờ, Owner được cảnh báo để đổi proxy.", D, ""),
  ])
insert_feat("3.3", ("3.4", "Tự tải hóa đơn (invoice) và biên lai (receipt) của Team",
  "Mục tiêu: mỗi tháng có đủ hóa đơn và biên lai thanh toán của từng Team trên Google Drive để theo dõi chi phí.\n"
  "Quy tắc chung: ChatGPT không có API chính thức để tải hóa đơn; chỉ tài khoản owner của Team xem được mục Billing. "
  "Hệ thống thử tải tự động; Team nào không tải được thì nhắc Owner tải tay. Chỉ Owner xem và cấu hình.",
  [
   ("Tải tự động được", "Mỗi tháng tải hóa đơn và biên lai mới nhất của Team lên thư mục Google Drive, tên thư mục theo Team + tháng.", D, "Tính năng thử nghiệm: phải kiểm tra trên Team thật mới biết làm được không."),
   ("File đã có trên Drive", "Không tải lại.", D, ""),
   ("Token không đủ quyền xem Billing, hoặc ChatGPT chặn", "Báo Owner. Từ đó mỗi tháng nhắc Owner tải tay cho Team đó, và có chỗ để Owner tải file lên vào đúng thư mục.", D, ""),
   ("Tải lỗi (mất mạng, Drive đầy)", "Thử lại lần sau, vẫn lỗi thì báo Owner.", D, ""),
  ]))

# ===== 4. Seller =====
feats, i = feat("4.1"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_ + " Chỉ Owner được tạo, khóa Seller, đặt lại mật khẩu, đổi vai trò và tạo tài khoản Admin.", cs_)
edit_case("4.1", "Đặt lại mật khẩu Seller",
    how="Chỉ Owner làm được. Seller bị đăng xuất khỏi mọi nơi và phải đổi sang mật khẩu mới của riêng mình ở lần đăng nhập tiếp theo.")
add_cases("4.1", [
  ("Admin (dev) hoặc Seller cố tạo, khóa Seller, đặt lại mật khẩu, đổi vai trò", "Máy chủ từ chối, ghi \"Bị từ chối quyền\" và cảnh báo Owner.", D, ""),
  ("Owner bật quyền bán hàng tạm thời cho Admin", "Admin mời, gia hạn, mua lại được để kiểm thử hoặc sửa lỗi. Quyền tự tắt sau 24 giờ (Owner tắt sớm được). Lượt tạo ra được đánh dấu \"Thử nghiệm\", không tính vào kết toán.", Z, ""),
])
insert_feat("4.1", ("4.2", "Chuyển quyền quản lý khách giữa các Seller",
  "Mục tiêu: khách của Seller này muốn Seller khác gia hạn hoặc mua lại thì chuyển được, nhưng chỉ khi Owner đồng ý.\n"
  "Quy tắc chung: Seller xin chuyển bằng cách nhập email khách; màn hình của Seller đó không hiện tên Seller đang quản lý hay thông tin khác của khách. "
  "Chưa được Owner duyệt thì Seller xin chuyển không gia hạn, mua lại hay mời lại email đó được. "
  "Lượt và số ngày Seller cũ đã bán trước đó GIỮ NGUYÊN cho Seller cũ, không chuyển theo. "
  "Mỗi email chỉ có 1 yêu cầu đang chờ tại một thời điểm. Mọi yêu cầu và lần duyệt đều ghi nhật ký.",
  [
   ("Khách của Seller 1 đang còn hạn, mua thêm 1 chỗ khác qua Seller 2", "Không cần chuyển quyền. Seller 2 mời vào Team khác như mời mới. Chỗ mới thuộc Seller 2, chỗ cũ vẫn thuộc Seller 1.", P1, "Lượt tính cho Seller 2."),
   ("Khách của Seller 1 còn hạn, nhờ Seller 2 gia hạn", "Seller 2 bấm \"Yêu cầu chuyển quyền quản lý\". Owner đồng ý thì member chuyển sang Seller 2, rồi Seller 2 gia hạn.", P1, "Lượt gia hạn tính cho Seller 2."),
   ("Khách của Seller 1 đã hết hạn, nhờ Seller 2 mua lại", "Cũng gửi yêu cầu chuyển quyền. Owner đồng ý thì Seller 2 Mua lại.", P1, "Lượt mua lại tính cho Seller 2."),
   ("Màn hình duyệt của Owner", "Hiện email khách, Seller đang quản lý, Seller xin chuyển, Team, hạn dùng hiện tại, ghi chú của Seller xin chuyển, thời điểm gửi. Owner bấm Đồng ý hoặc Từ chối.", D, ""),
   ("Owner từ chối", "Không thay đổi gì. Seller xin chuyển nhận thông báo bị từ chối.", D, ""),
   ("Owner đồng ý", "Member chuyển sang Seller mới. Seller mới nhận thông báo. Seller cũ nhận thông báo trên web và thấy trong Lịch sử bán hàng là member đã được chuyển đi.", K, "Lượt cũ vẫn của Seller cũ."),
   ("Email đó đã có một yêu cầu đang chờ", "Không cho gửi thêm yêu cầu, báo \"Email này đang chờ Owner duyệt\".", D, ""),
   ("Owner không duyệt trong 7 ngày", "Yêu cầu tự hủy, Seller xin chuyển nhận thông báo và có thể gửi lại.", D, ""),
   ("Owner tự chuyển trực tiếp (ví dụ Seller nghỉ bán)", "Owner chọn member (một hoặc nhiều) và Seller nhận, không cần yêu cầu. Ghi nhật ký và báo cho cả hai Seller.", D, ""),
   ("Seller cố gia hạn hoặc mua lại email chưa được chuyển cho mình", "Máy chủ từ chối, ghi \"Bị từ chối quyền\".", D, ""),
  ]))

# ===== 5. Kết toán theo NGÀY =====
set_desc("5.1",
  "Mục tiêu: đây là căn cứ tính tiền với Seller, phải chính xác tuyệt đối.\n"
  "Quy tắc chung: kết toán tính theo TỔNG SỐ NGÀY đã bán; số lượt vẫn hiện kèm để đối chiếu. "
  "Mỗi lần bán thành công tạo 1 lượt, gồm 3 loại: Mời mới, Gia hạn, Mua lại. "
  "Mỗi lượt là một bản ghi riêng, độc lập với member: mã lượt, loại lượt, người bán, Team, email lúc ADD, mã member trên ChatGPT (nếu có), thời điểm ADD thành công, SỐ NGÀY BÁN, trạng thái (chưa / đã kết toán), mã kỳ sau khi chốt, thông tin gỡ hoặc đổi email về sau. "
  "Số ngày bán ghi cố định lúc bấm, không ai sửa được; sai thì Owner tạo dòng điều chỉnh. "
  "Bản ghi không bao giờ bị xóa. Mỗi lượt chỉ thuộc tối đa một kỳ kết toán. "
  "Kết toán tính ngày ĐÃ BÁN, không tính số ngày khách thực dùng hay số ngày còn lại. "
  "Không bao giờ dùng số member hiện tại để tính kết toán.")
add_cases("5.1", [
  ("Số ngày của lượt Mời mới và Mua lại", "Bằng số ngày của gói đã chọn: 30, 365 hoặc số tự nhập.", D, ""),
  ("Số ngày của lượt Gia hạn", "Bằng số ngày cộng thêm.", D, ""),
  ("Đổi email, mời thất bại, hệ thống tự thử lại", "Không tạo lượt, không cộng ngày.", Z, ""),
  ("Khách bị gỡ sớm (ví dụ dùng 5 ngày của gói 30 ngày)", "Lượt vẫn giữ nguyên 30 ngày.", K, ""),
  ("Khách được chuyển sang Seller khác", "Số ngày đã bán trước đó vẫn tính cho Seller cũ.", K, ""),
  ("Nhập nhầm số ngày hoặc khách được hoàn tiền", "Dòng gốc giữ nguyên. Owner tạo một dòng điều chỉnh (ví dụ −3285 ngày), bắt buộc ghi lý do. Kỳ hiện cả dòng gốc lẫn dòng điều chỉnh, có ghi nhật ký. Seller không tự điều chỉnh được.", "Điều chỉnh ngày", ""),
  ("Tự nhập trên 365 ngày", "Hệ thống bắt xác nhận lại một lần trước khi mời hoặc gia hạn, để tránh gõ nhầm.", D, ""),
  ("Lượt \"Thử nghiệm\" của Admin", "Không tính vào kết toán.", Z, ""),
])
set_desc("5.2",
  "Mục tiêu: Owner nhìn một lần biết mỗi Seller đang có bao nhiêu ngày và bao nhiêu lượt chưa kết toán; Seller xem đúng số của mình.\n"
  "Quy tắc chung: Owner và Seller xem cùng một nguồn dữ liệu, nên số luôn khớp nhau. Chỉ Owner xem kết toán của mọi Seller.")
edit_case("5.2", "Owner xem",
  how="Mỗi Seller một dòng: tên, email quản lý, tổng số ngày chưa kết toán, số lượt chưa kết toán, số kỳ đã đóng, trạng thái kỳ hiện tại, nút Xem chi tiết và nút Đóng kỳ. "
      "Trang chi tiết liệt kê từng lượt chưa kết toán: mã lượt, loại lượt, email member, thông tin member (Team, hạn dùng, trạng thái hiện tại), thời điểm ADD, số ngày, trạng thái kết toán.")
edit_case("5.2", "Seller xem", how="Chỉ thấy tổng số ngày, số lượt chưa kết toán, danh sách chi tiết và lịch sử kỳ của chính mình. Không đóng kỳ được, không sửa được gì.")
edit_case("5.2", "Thống kê theo tháng",
  how="Xem mỗi người bán (Seller, Owner) bán được bao nhiêu ngày và bao nhiêu lượt trong từng tháng, và tổng cả hệ thống. Cả số ngày của một lượt tính vào tháng bán, không chia ra theo tháng sử dụng (bán gói 365 ngày trong tháng 12 thì cả 365 ngày tính vào tháng 12). Tháng tính theo giờ Việt Nam, độc lập với việc đóng kỳ.",
  note="Sau này nếu cần tính tiền: tổng số ngày × giá một ngày.")
edit_case("5.2", "Owner cũng bán hàng", how="Owner có dòng riêng trong bảng như một Seller, số ngày và lượt của Owner được thống kê riêng.")
set_desc("5.3",
  "Mục tiêu: chốt số ngày đã bán của một Seller để thanh toán.\n"
  "Quy tắc chung: đóng kỳ riêng cho từng Seller; chỉ Owner được đóng, quyền được kiểm tra ở máy chủ. "
  "Kỳ bắt đầu từ lúc đóng kỳ trước (kỳ đầu tiên bắt đầu từ lượt ADD đầu tiên) và kết thúc lúc đóng. "
  "Mỗi kỳ lưu: mã kỳ (KY0001, KY0002…), Seller, thời điểm bắt đầu và kết thúc, tổng số ngày, tổng số lượt, danh sách từng lượt và dòng điều chỉnh, người đóng kỳ, thời điểm đóng, trạng thái kỳ (Đã đóng / Đã thanh toán / Đã mở lại). "
  "Việc đóng kỳ làm trọn vẹn một lần: hoặc chốt đủ toàn bộ danh sách, hoặc không thay đổi gì, không bao giờ chốt dở dang. "
  "Đóng kỳ chỉ là ghi nhận trên web, không phải hệ thống chuyển tiền.")
edit_case("5.3", "Đóng kỳ bình thường",
  how="Màn hình xác nhận hiện tên Seller, email quản lý, tổng số ngày, tổng số lượt và danh sách lượt. Owner xác nhận thì các lượt đó chuyển sang \"Đã kết toán\" và gắn mã kỳ; số chưa kết toán về 0.")
edit_case("5.3", "2 Owner cùng đóng kỳ", sit="Bấm Đóng kỳ 2 lần (ví dụ mở 2 tab)")
edit_case("5.3", "Đóng nhầm kỳ",
  how="Owner được mở lại CHỈ kỳ đã đóng gần nhất của Seller đó, bắt buộc ghi lý do. Các lượt trong kỳ quay về \"Chưa kết toán\"; mã kỳ được giữ lại và đánh dấu \"Đã mở lại\". Việc mở lại được ghi nhật ký (ai, lúc nào, lý do).",
  note="Admin và Seller không mở lại được.")
add_cases("5.3", [
  ("Owner đánh dấu kỳ \"Đã thanh toán\"", "Kỳ chuyển sang \"Đã thanh toán\", ghi nhật ký. Chỉ Owner làm được.", D, ""),
  ("Đánh dấu \"Đã thanh toán\" nhầm", "Owner bỏ đánh dấu được, bắt buộc ghi lý do, có ghi nhật ký.", D, ""),
  ("Mở lại kỳ đã \"Đã thanh toán\"", "Không cho mở lại. Muốn sửa thì Owner bỏ đánh dấu thanh toán trước, hoặc tạo dòng điều chỉnh ở kỳ sau.", D, ""),
  ("Mở lại kỳ cũ hơn kỳ gần nhất", "Không có nút mở lại, để số liệu các kỳ không bị lẫn.", D, ""),
])
edit_case("5.4", "Xuất Excel kỳ đã đóng",
  how="File tên dạng Seller1_KetToan_KY0001.xlsx, gồm: mã kỳ, Seller, email quản lý, thời gian kỳ, từng lượt (mã lượt, loại lượt, email lúc ADD, thông tin member, Team, thời điểm ADD, số ngày, trạng thái kết toán), các dòng điều chỉnh, tổng số lượt và tổng số ngày. Dữ liệu là dữ liệu đã chốt; tổng trong file luôn khớp tổng của kỳ.")
edit_case("5.4", "Seller tự xuất file", how="Chỉ khi Owner bật tính năng này cho Seller đó. Seller chỉ xuất được những lượt do chính mình bán (theo kỳ hoặc theo tháng), không bao giờ thấy lượt của người khác.")
edit_case("5.4", "Xuất Excel thống kê tháng", how="File liệt kê từng người bán, số ngày và số lượt trong tháng, và danh sách từng lượt (email, Team, thời điểm ADD, số ngày).")

# ===== 6. Email nhắc hạn: Owner + Admin (kỹ thuật), mẫu nội dung chỉ Owner =====
feats, i = feat("6.1"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("Chỉ Owner thấy và quản lý; website Seller không có menu này.",
    "Owner và Admin quản lý phần kỹ thuật (kết nối Gmail, mốc nhắc, hàng chờ, gửi lại); riêng soạn mẫu email chỉ Owner. Website Seller không có menu này."), cs_)
edit_case("6.1", "Soạn mẫu email nhắc hạn", how="Chỉ Owner sửa tiêu đề và nội dung, dùng được các biến (email, ngày hết hạn, số ngày còn lại, email quản lý Seller) và xem trước với dữ liệu mẫu.")
edit_case("6.1", "Gửi lỗi", how="Thử lại sau 15 phút, tối đa 3 lần. Vẫn lỗi thì đánh dấu \"Thất bại\"; Owner hoặc Admin xem lý do và bấm gửi lại. Không bao giờ gửi trùng.")
edit_case("6.1", "Gmail mất kết nối", how="Tạm ngừng gửi, cảnh báo Owner và Admin. Email đang chờ được giữ lại, kết nối lại thì gửi tiếp.")

# ===== 7. Dọn tự động =====
feats, i = feat("7.1"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("Owner chọn bao lâu chạy một lượt", "Owner hoặc Admin chọn bao lâu chạy một lượt")
                      .replace("Mỗi lượt quét đều kiểm tra Team chỉ có đúng 1 owner (và quản trị) là Gmail đã chỉ định.",
                               "Mỗi lượt quét đều kiểm tra: chỉ Gmail owner chỉ định và email miễn trừ do Owner khai báo được giữ quyền owner hoặc quản trị Team."), cs_)
edit_case("7.1", "Member quá hạn nhưng chưa từng nhận lời mời",
  how="HỦY lời mời trên ChatGPT, rồi mới chuyển sang \"Đã gỡ\". Hủy lỗi thì giữ nguyên trạng thái, lượt sau thử lại.")
edit_case("7.1", "Bị ChatGPT/Cloudflare chặn", how="Tạm dừng dọn tự động 6 giờ và cảnh báo Owner và Admin.")
edit_case("7.1", "Team đang tạm dừng, hoặc tắt dọn tự động", how="Không chạy. Owner hoặc Admin vẫn có thể bấm \"Chạy ngay\" cho 1 Team, có bước xác nhận.")

# ===== 8. Nhật ký =====
feats, i = feat("8.1"); c_, n_, d_, cs_ = feats[i]
d_ = d_.replace("Thao tác và nhật ký được lưu cùng lúc: nếu không ghi được nhật ký thì thao tác bị hủy, không bao giờ có thao tác \"không dấu vết\".",
    "Hệ thống ghi \"đang làm\" vào nhật ký TRƯỚC khi gửi lệnh lên ChatGPT, rồi ghi kết quả sau. Không ghi được dòng \"đang làm\" thì không gửi lệnh. ChatGPT đã làm xong mà ghi kết quả bị lỗi thì vẫn lưu kết quả, ghi bù nhật ký và báo Owner (không thể hủy vì lời mời đã gửi đi).")
d_ = d_.replace("Không ai sửa hay xóa được nhật ký, kể cả Owner.",
    "Không ai sửa, xóa hay ẩn được nhật ký, kể cả Owner. Admin không sửa, xóa hay ẩn được nhật ký của chính mình.")
feats[i] = (c_, n_, d_, cs_)
edit_case("8.1", "Owner sửa Team, proxy, cài đặt",
  sit="Sửa Team, proxy, cài đặt, mẫu nội dung COPY, mốc nhắc hạn",
  how="Ghi giá trị trước và sau. Proxy, mẫu nội dung chỉ Owner sửa được; Admin chỉ sửa phần kỹ thuật (thông tin Team, token, dọn tự động, cấu hình email nhắc hạn). Riêng token Team, mật khẩu proxy, mật khẩu Gmail chỉ ghi \"đã thay đổi\", KHÔNG ghi giá trị.")
add_cases("8.1", [
  ("Mọi việc Admin (dev) làm, kể cả chỉ xem dữ liệu hoặc đăng nhập", "Đều được ghi. Owner có bộ lọc \"Hoạt động của Admin\" để xem Admin đã và đang làm gì.", D, ""),
  ("Thao tác trên ChatGPT thành công nhưng ghi kết quả vào nhật ký bị lỗi", "Vẫn lưu kết quả (member, lượt). Hệ thống ghi bù nhật ký ngay khi ghi được và báo Owner.", D, ""),
  ("Gửi yêu cầu chuyển quyền, duyệt, từ chối, Owner chuyển trực tiếp", "Ghi email khách, Seller cũ, Seller mới, người duyệt, lý do.", D, "Xem 4.2."),
  ("Owner tạo dòng điều chỉnh số ngày, đánh dấu / bỏ đánh dấu \"Đã thanh toán\"", "Ghi kỳ, Seller, số ngày điều chỉnh, lý do.", D, ""),
])
feats, i = feat("8.2"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_ + " Owner và Admin bắt buộc đăng nhập 2 bước bằng Google Authenticator; Seller tùy chọn.", cs_)
edit_case("8.2", "Sai mật khẩu 5 lần trong 15 phút",
  how="Khóa tạm 15 phút theo cả IP lẫn tài khoản, và cảnh báo Owner. Riêng Owner vẫn đăng nhập được từ IP khác nếu nhập đúng mật khẩu và mã Google Authenticator, để người ngoài không cố tình khóa được Owner.")
edit_case("8.2", "Xem các phiên đang đăng nhập",
  how="Owner xem được mỗi tài khoản (kể cả Admin) đang đăng nhập ở thiết bị nào, IP nào, từ lúc nào, và buộc đăng xuất từ xa được. Việc buộc đăng xuất cũng được ghi.")
add_cases("8.2", [
  ("Lần đầu bật Google Authenticator", "Quét mã QR bằng ứng dụng, nhập thử 1 mã để xác nhận. Hệ thống cấp 10 mã dự phòng dùng một lần.", D, ""),
  ("Nhập sai mã Google Authenticator", "Từ chối đăng nhập, ghi nhật ký; sai nhiều lần thì khóa tạm như sai mật khẩu.", D, ""),
  ("Owner mất điện thoại", "Đăng nhập bằng 1 mã dự phòng rồi cài lại Google Authenticator. Mất cả mã dự phòng thì khôi phục trên máy chủ theo hướng dẫn kỹ thuật.", D, ""),
  ("Admin hoặc Seller mất điện thoại", "Owner tắt 2 bước cho tài khoản đó để cài lại. Có ghi nhật ký.", D, ""),
])
feats, i = feat("8.4"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("Chỉ Owner xem được toàn bộ nhật ký.", "Owner và Admin xem được toàn bộ nhật ký; Admin không sửa, xóa hay ẩn được gì."), cs_)
edit_case("8.5", "Có người cố sửa hoặc xóa nhật ký",
  how="Mỗi dòng nhật ký có mã kiểm tra nối với dòng trước. Mỗi ngày mã kiểm tra mới nhất được gửi ra ngoài máy chủ (kèm bản sao lưu lên Drive và email cho Owner). Bị xóa hoặc sửa lén, kể cả bởi người có quyền vào cơ sở dữ liệu, là đối chiếu được và hệ thống báo \"Nhật ký bị can thiệp\".")
edit_case("8.5", "Ổ đĩa gần đầy", how="Cảnh báo Owner và Admin. Hệ thống KHÔNG tự xóa nhật ký thao tác để lấy chỗ.")

# ===== 9. Sao lưu =====
set_desc("9.1",
  "Mục tiêu: máy chủ hỏng, bị xóa hay bị chiếm quyền thì vẫn còn đủ dữ liệu để dựng lại hệ thống và đối chiếu.\n"
  "Quy tắc chung: mỗi ngày tự sao lưu TOÀN BỘ dữ liệu (Team, member, lượt, kỳ kết toán, nhật ký, cài đặt) thành 1 file nén, rồi tải lên một thư mục Google Drive riêng. "
  "File được mã hóa bằng khóa công khai: máy chủ chỉ giữ khóa để mã hóa, khóa để giải mã do Owner cất riêng, nên máy chủ bị chiếm cũng không mở được file sao lưu. "
  "Trên Drive giữ mọi bản, không tự xóa. Trên máy chủ chỉ giữ bản của 1 năm gần nhất. "
  "Chỉ Owner cấu hình, xem lịch sử sao lưu và bấm sao lưu ngay. Mọi lần sao lưu đều được ghi nhật ký.")
edit_case("9.1", "Lần đầu kết nối Google Drive",
  how="Owner đăng nhập Google và cấp quyền một lần. Hệ thống chỉ ghi vào thư mục sao lưu của chính nó, không đọc được file khác trên Drive. Có cho hệ thống quyền xóa trên Drive hay không do Owner quyết định khi cấp quyền.")
edit_case("9.1", "Giữ bao nhiêu bản",
  how="Trên Google Drive: giữ tất cả, hệ thống không bao giờ tự xóa. Trên máy chủ: giữ bản của 1 năm gần nhất, bản cũ hơn tự xóa (vẫn còn trên Drive).",
  note="Mỗi bản lớn dần theo dữ liệu; Drive miễn phí 15 GB có thể đầy sau khoảng 1 năm.")
edit_case("9.1", "Lộ tài khoản Google Drive", how="File đã mã hóa bằng khóa công khai nên người khác tải về cũng không đọc được (bên trong có token Team và thông tin khách).")
edit_case("9.1", "Cần khôi phục", how="Owner tải file từ Drive về, giải mã bằng khóa riêng của Owner và khôi phục lên máy chủ theo hướng dẫn kỹ thuật. Không có nút khôi phục trên web, để tránh ghi đè nhầm dữ liệu đang chạy.")
edit_case("9.1", "Quên mật khẩu mã hóa", sit="Mất khóa giải mã",
  how="Không khôi phục được các bản đã mã hóa bằng khóa đó. Owner phải cất khóa giải mã ở ít nhất 2 nơi an toàn, tách khỏi máy chủ.")
add_cases("9.1", [
  ("Máy chủ bị chiếm quyền", "Kẻ xâm nhập không giải mã được bản sao lưu vì máy chủ không có khóa giải mã. Nếu Owner không cấp quyền xóa trên Drive thì kẻ đó cũng không xóa được các bản đã tải lên.", D, ""),
  ("Google Drive dùng quá 80% dung lượng", "Cảnh báo Owner trên web và qua email. Hệ thống không tự xóa gì; Owner quyết định mua thêm dung lượng hoặc tự xóa bản cũ.", D, ""),
])
insert_feat("9.1", ("9.2", "Quyền truy cập máy chủ và cơ sở dữ liệu",
  "Mục tiêu: Owner luôn nắm quyền cao nhất trên máy chủ, và biết dev đã vào làm gì.\n"
  "Quy tắc chung: Owner giữ tài khoản gốc của máy chủ và cơ sở dữ liệu. Dev dùng tài khoản riêng, có ghi log truy cập; Owner thu hồi được bất cứ lúc nào.",
  [
   ("Dev đăng nhập máy chủ hoặc cơ sở dữ liệu", "Ghi lại ai, lúc nào, từ IP nào.", D, ""),
   ("Owner thu hồi quyền của dev", "Tài khoản dev bị khóa ngay, dev không vào được máy chủ và cơ sở dữ liệu nữa.", D, ""),
   ("Dev sửa dữ liệu trực tiếp trong cơ sở dữ liệu", "Không chặn được hoàn toàn khi dev có quyền vào cơ sở dữ liệu. Mã kiểm tra nhật ký gửi ra ngoài hằng ngày (mục 8.5) giúp phát hiện việc sửa nhật ký, nhưng không ngăn được.", D, "Nói rõ giới hạn để khách nắm."),
  ]))

# ===== 10. Phân quyền: viết lại theo phân vai mới =====
set_feat("10.1", "Quyền theo từng chức năng",
  "Mục tiêu: mỗi vai trò chỉ thấy và làm đúng phần việc của mình.\n"
  "Quy tắc chung: Owner là chủ hệ thống, quyền cao nhất, kết toán cho mọi Seller. "
  "Admin là tài khoản cho dev, chỉ để kiểm tra và vá lỗi: xem được mọi dữ liệu, sửa được phần kỹ thuật, không làm được việc kinh doanh. "
  "Seller chỉ làm việc với khách của mình. "
  "Seller dùng website riêng, giao diện giống website quản trị nhưng bỏ các menu không có quyền; hai website dùng chung máy chủ và dữ liệu nên số liệu luôn khớp. "
  "Quyền được kiểm tra ở máy chủ cho từng yêu cầu, không chỉ ẩn menu; ai gọi thẳng vào máy chủ cũng bị từ chối và ghi nhật ký (8.1).",
  [
   ("Mời, gia hạn, mua lại (1.1–1.3, 2.3)", "Owner, Seller: Có. Admin: chỉ khi Owner bật quyền tạm thời (tự tắt sau 24 giờ), lượt là \"Thử nghiệm\".", D, ""),
   ("Quản lý member (2.1–2.6)", "Owner: mọi member. Seller: chỉ member do mình bán. Admin: xem mọi member, không thao tác bán hàng.", D, ""),
   ("Quản lý Team, token, đối chiếu thành viên (3.1, 3.2)", "Owner, Admin: Có. Seller: Không. Đổi Gmail owner của Team: chỉ Owner.", D, ""),
   ("Proxy (3.3)", "Chỉ Owner. Admin chỉ xem trạng thái. Seller: Không thấy.", D, ""),
   ("Hóa đơn, biên lai Team (3.4)", "Chỉ Owner.", D, ""),
   ("Quản lý Seller, đặt lại mật khẩu, đổi vai trò, tạo Admin (4.1)", "Chỉ Owner.", D, ""),
   ("Chuyển quyền quản lý khách (4.2)", "Seller: gửi yêu cầu. Owner: duyệt, từ chối, chuyển trực tiếp. Admin: Không.", D, ""),
   ("Kết toán: xem, đóng kỳ, mở lại kỳ, đánh dấu đã thanh toán, điều chỉnh, xuất Excel (5.1–5.5)", "Chỉ Owner. Seller: chỉ xem của mình, xuất Excel khi Owner bật. Admin: Không.", D, ""),
   ("Email nhắc hạn (6.1)", "Owner, Admin: phần kỹ thuật. Soạn mẫu email: chỉ Owner. Seller: Không có menu.", D, ""),
   ("Mẫu COPY NỘI DUNG (2.2)", "Chỉ Owner sửa. Seller dùng, không sửa được.", D, ""),
   ("Cài đặt kỹ thuật (dọn tự động, mốc sắp hết hạn…) (7.1)", "Owner, Admin: Có. Seller: Không.", D, ""),
   ("Lịch sử hệ thống (8.1–8.5)", "Owner, Admin: xem toàn bộ, không ai sửa hay xóa được; mọi việc Admin làm đều hiện cho Owner. Seller: chỉ có Lịch sử bán hàng của chính mình.", D, ""),
   ("Phiên đăng nhập, buộc đăng xuất (8.2)", "Chỉ Owner (với mọi tài khoản, kể cả Admin).", D, ""),
   ("Sao lưu, quyền vào máy chủ (9.1, 9.2)", "Chỉ Owner.", D, ""),
   ("Thao tác ngoài quyền (Seller với dữ liệu Seller khác, Admin với việc kinh doanh)", "Máy chủ từ chối, ghi \"Bị từ chối quyền\" và cảnh báo Owner.", D, ""),
  ])

# ===== 11. Nghiệm thu: theo ngày + các mục khách thêm =====
edit_case("11.1", "ADD thành công 1 member", how="Tăng 1 lượt và đúng số ngày của gói.")
edit_case("11.1", "Gia hạn khách còn hạn", how="Tăng 1 lượt loại Gia hạn và đúng số ngày cộng thêm, kể cả khi phải mời lại.")
edit_case("11.1", "Mua lại khách đã hết hạn", how="Tăng 1 lượt và đúng số ngày của gói.")
edit_case("11.1", "So sánh trang kết toán", sit="So sánh trang kết toán của Owner và Seller", how="Số ngày, số lượt và danh sách lượt chưa kết toán giống hệt nhau.")
edit_case("11.1", "Đóng kỳ Seller 1", how="Số ngày và số lượt chưa kết toán của Seller 1 về 0 trên cả 2 website.")
edit_case("11.1", "Xuất Excel kỳ", how="Đủ từng lượt, đúng email lúc ADD, đúng số ngày từng lượt; tổng số lượt và tổng số ngày khớp với kỳ.")
edit_case("11.1", "Bấm COPY EMAIL", how="Hai nút chạy độc lập; nội dung lấy từ mẫu chung do Owner soạn.")
add_cases("11.1", [
  ("Kết toán theo ngày", "Tổng số ngày của kỳ đúng bằng tổng số ngày từng lượt cộng dòng điều chỉnh.", D, "Mục 5.1, 5.3"),
  ("Tìm đường mời với quyền owner hoặc quản trị Team", "Không còn đường nào, kể cả gọi thẳng máy chủ.", D, "Mục 1.1"),
  ("Admin làm việc ngoài quyền (kết toán, quản lý Seller, proxy, sao lưu…)", "Bị từ chối; mọi thao tác của Admin đều hiện trong nhật ký của Owner.", D, "Mục 8.1, 10.1"),
  ("Chuyển quyền quản lý khách", "Chỉ xảy ra khi Owner đồng ý; lượt cũ vẫn của Seller cũ.", D, "Mục 4.2"),
  ("Đổi email khi Team đầy / vượt số lần cho phép", "Team đầy thì từ chối; vượt số lần thì phải chờ Owner duyệt.", D, "Mục 2.4"),
])

# tên nhóm 6
for _k, (_g, _f) in enumerate(G):
    if _g.startswith("6. EMAIL NHẮC HẠN"): G[_k] = ("6. EMAIL NHẮC HẠN", _f)

# 07/12: bỏ 3.4 hóa đơn/biên lai (chủ dự án: không cần)
feats, i = feat("3.4"); del feats[i]
feats, i = feat("10.1"); feats[i][3][:] = [c for c in feats[i][3] if not c[0].startswith("Hóa đơn, biên lai")]

# 07/12: sửa các câu thay bị trượt do khác hoa/thường; báo lỗi nếu không khớp
def desc_sub(code, old, new):
    feats, i = feat(code); c_, n_, d_, cs_ = feats[i]
    d2, n = _re.subn(_re.escape(old), new, d_, count=1, flags=_re.IGNORECASE)
    if not n: raise KeyError(f"{code}: không thấy '{old}'")
    feats[i] = (c_, n_, d2, cs_)
desc_sub("1.1", "chỉ mời với quyền thành viên thường (không bao giờ cấp quyền quản trị Team).",
    "chỉ mời với quyền thành viên thường. Máy chủ chặn mọi yêu cầu mời với quyền owner hoặc quản trị Team, kể cả khi ai đó tự sửa yêu cầu gửi lên; giao diện không có ô chọn quyền.")
desc_sub("6.1", "chỉ Owner thấy và quản lý; website Seller không có menu này.",
    "Owner và Admin quản lý phần kỹ thuật (kết nối Gmail, mốc nhắc, hàng chờ, gửi lại); riêng soạn mẫu email chỉ Owner. Website Seller không có menu này.")
desc_sub("8.4", "chỉ Owner xem được toàn bộ nhật ký.",
    "Owner và Admin xem được toàn bộ nhật ký; Admin không sửa, xóa hay ẩn được gì.")
desc_sub("3.2", "Chỉ Owner dùng.", "Chỉ Owner và Admin dùng.")
# mốc "sắp hết hạn" là cài đặt kinh doanh -> chỉ Owner (khớp 2.1)
edit_case("10.1", "Cài đặt kỹ thuật", sit="Cài đặt kỹ thuật (dọn tự động) (7.1)",
    how="Owner, Admin: Có. Seller: Không. Mốc \"sắp hết hạn\" (2.1) là cài đặt kinh doanh: chỉ Owner.")
