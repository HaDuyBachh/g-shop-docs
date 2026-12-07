# --- Áp câu trả lời của chủ dự án (05/12) ---
def feat(code):
    for gname, feats in G:
        for i, f in enumerate(feats):
            if f[0] == code: return feats, i
def set_feat(code, name, desc, cases):
    feats, i = feat(code); feats[i] = (code, name, desc, cases)
def edit_case(code, prefix, how=None, add=None, note=None, sit=None):
    feats, i = feat(code); cases = feats[i][3]
    for j, c in enumerate(cases):
        if c[0].startswith(prefix):
            cases[j] = (sit or c[0], c[1] if how is None else how, c[2] if add is None else add, c[3] if note is None else note); return
    raise KeyError(code + prefix)
def drop_case(code, prefix):
    feats, i = feat(code); feats[i][3][:] = [c for c in feats[i][3] if not c[0].startswith(prefix)]

# 1. Admin tự mời => lượt của Admin
edit_case("1.1", "Admin/Owner mời thay", sit="Admin/Owner tự mời",
          how="Admin/Owner có đầy đủ quyền của Seller nên cũng bán được. Người bấm Mời là chủ sở hữu member, lượt ADD tính cho chính người đó.", add=P1, note="")
# 2. Tính lúc gửi lời mời thành công
edit_case("5.1", "Khách được mời nhưng không bao giờ", sit="Khách nhận lời mời muộn, hoặc không bao giờ nhận",
          how="Lượt đã tính từ lúc gửi lời mời thành công. Khách vào lúc nào hay không vào cũng không ảnh hưởng.", add="Giữ nguyên lượt đã tính", note="")
edit_case("1.1", "Không chọn Team", how="Hệ thống chọn Team đang hoạt động đầu tiên còn chỗ trống và chưa có email này, rồi gửi lời mời. Thành công thì member ở trạng thái \"Đã mời\" kèm hạn dùng. Lượt ADD tính ngay lúc gửi lời mời thành công, không chờ khách nhận lời mời.")

# 3. Gia hạn (còn hạn) khác Mua lại (đã hết hạn)
set_feat("2.3", "Gia hạn (khách còn hạn)",
  "Mục tiêu: cộng thêm thời gian cho khách đang còn hạn mua tiếp.\n"
  "Quy tắc chung: gia hạn chỉ dành cho member CÒN HẠN; gia hạn không tính lượt ADD. Member đã hết hạn thì không gia hạn mà là Mua lại (mục 1.3), tính là một lượt bán mới. "
  "Gia hạn và Mua lại được ghi nhật ký và lưu thành 2 loại khác nhau, kể cả khi cả hai đều phải mời lại vào Team. Gia hạn 1–3650 ngày. Chỉ chủ sở hữu member hoặc Admin/Owner được gia hạn; gia hạn không đổi chủ sở hữu.",
  [
   ("Member còn hạn, đang trong Team (đã mời hoặc đang dùng)", "Hạn mới = hạn cũ + số ngày. Ví dụ: hạn 10/01, gia hạn 30 ngày thì hạn mới là 09/02. Không cần thao tác gì trên ChatGPT.", Z, ""),
   ("Member còn hạn nhưng đã bị gỡ sớm", "Kiểm tra Team cũ còn chỗ, mời lại vào đúng Team đó, rồi hạn mới = hạn cũ + số ngày. Ghi là \"Gia hạn (có mời lại)\".", Z, "Mời lại ở đây vẫn là gia hạn, không phải lượt bán mới."),
   ("Member còn hạn, đã bị gỡ và Team cũ đã đầy", "Báo \"Team đã đầy, không thể gia hạn\", không thay đổi gì.", Z, ""),
   ("Member đã hết hạn", "Nút Gia hạn không hiện. Thay vào đó là nút \"Mua lại\" (mục 1.3).", D, ""),
   ("Mời lại bị ChatGPT từ chối hoặc mất kết nối", "Không đổi hạn dùng, báo lỗi. Trường hợp mất kết nối thì kiểm tra lại như mục 1.1.", Z, ""),
   ("Gia hạn đúng lúc dọn tự động đang chạy", "Hệ thống xử lý lần lượt từng thao tác. Gia hạn xong trước thì dọn tự động thấy hạn mới và bỏ qua.", D, ""),
   ("Gia hạn đúng lúc member vừa hết hạn", "Hệ thống xét hạn tại thời điểm bấm. Đã quá hạn thì báo \"Member đã hết hạn, dùng Mua lại\".", D, ""),
   ("Seller gia hạn member của Seller khác", "Từ chối và ghi nhật ký \"Bị từ chối quyền\".", D, ""),
   ("Đã có email nhắc hạn đang chờ gửi theo hạn cũ", "Email đó tự hủy. Lịch nhắc mới tính theo hạn mới.", D, ""),
  ])
feats, i = feat("1.2")
feats.insert(i, ("1.3", "Mua lại (khách đã hết hạn)",
  "Mục tiêu: khách cũ đã hết hạn mua gói mới.\n"
  "Quy tắc chung: Mua lại được tính như một lần bán mới: +1 lượt ADD cho người bấm, hạn mới = thời điểm bấm + số ngày của gói. Ghi nhật ký là \"Mua lại\", khác với \"Gia hạn\". Chỉ chủ sở hữu member hoặc Admin/Owner thấy nút Mua lại.",
  [
   ("Đã hết hạn nhưng vẫn còn trong Team (dọn tự động chưa gỡ)", "Không cần mời lại. Cập nhật hạn mới.", P1, ""),
   ("Đã hết hạn và đã bị gỡ, Team cũ còn chỗ", "Mời lại vào Team cũ, rồi cập nhật hạn mới.", P1, ""),
   ("Đã hết hạn, đã bị gỡ và Team cũ đã đầy", "Tự chọn Team khác còn chỗ (hoặc để người bán chọn), mời vào đó.", P1, ""),
   ("Mời lại thất bại hoặc mất kết nối", "Xử lý như mục 1.1. Thất bại thì không tính lượt và không đổi hạn.", "+1 chỉ khi thành công", ""),
   ("Bấm 2 lần", "Chỉ tạo 1 lượt.", "Chỉ 1 lượt", ""),
   ("Bấm Mua lại đúng lúc dọn tự động đang gỡ member này", "Hệ thống xử lý lần lượt. Dọn tự động gỡ trước thì Mua lại sẽ mời lại; Mua lại xong trước thì dọn tự động thấy hạn mới và bỏ qua.", D, ""),
   ("Seller khác muốn bán cho khách này", "Seller khác không thấy member này. Họ chỉ mời mới được (mục 1.1) sau khi member đã bị gỡ khỏi Team.", D, ""),
  ]))
feats[i], feats[i + 1] = feats[i + 1], feats[i]  # 1.2 trước 1.3
for code, prefix in [("5.1", "Gia hạn khi member chưa bị gỡ"), ("5.1", "Gia hạn khi member đã bị gỡ")]: drop_case(code, prefix)
feats5, k = feat("5.1")
feats5[k][3][6:6] = [("Gia hạn (khách còn hạn), kể cả khi phải mời lại", "Không tạo lượt. Chỉ ghi nhật ký \"Gia hạn\".", Z, ""),
                     ("Mua lại (khách đã hết hạn)", "Tạo 1 lượt mới cho người bấm.", P1, "")]
edit_case("2.1", "Đã quá hạn nhưng chưa bị gỡ", how="Nhãn đỏ \"Hết hạn\", hiện nút \"Mua lại\". Member sẽ bị dọn tự động gỡ ở lượt kiểm tra kế tiếp của Team đó, trừ khi khách mua lại trước.")
feats5, k = feat("5.1")
code_, name_, desc_, cases_ = feats5[k]
feats5[k] = (code_, name_, desc_.replace("mỗi lần ADD thành công = 1 lượt", "mỗi lần bán thành công (mời mới hoặc Mua lại) = 1 lượt; gia hạn không tính lượt"), cases_)

# 4. Proxy: công cụ riêng, bình thường tắt
set_feat("3.3", "Proxy (công cụ đổi proxy riêng)",
  "Mục tiêu: giữ kết nối tới ChatGPT ổn định, không lộ IP máy chủ, và việc đổi proxy không thể bị làm từ bên ngoài.\n"
  "Quy tắc chung: mọi kết nối tới ChatGPT đều đi qua proxy. Proxy lỗi thì dừng thao tác, KHÔNG tự kết nối thẳng. Việc đổi proxy làm trên một công cụ riêng, rất nhẹ, tách khỏi web chính. "
  "Công cụ này bình thường TẮT, chỉ Owner bật khi cần, và chỉ vào được qua kết nối bảo mật tới máy chủ (không mở cổng ra Internet). Trên web chính chỉ xem được trạng thái proxy, không sửa được.",
  [
   ("Owner cần đổi proxy", "Owner bật công cụ, chạy lệnh \"Đổi proxy\" với proxy mới. Công cụ kiểm tra kết nối tới ChatGPT qua proxy mới; được thì áp dụng ngay, web chính không cần khởi động lại.", D, ""),
   ("Proxy mới không kết nối được hoặc sai tài khoản proxy", "Không áp dụng, giữ nguyên proxy cũ, báo lỗi trong công cụ.", D, ""),
   ("Đang có thao tác chạy đúng lúc đổi proxy", "Thao tác đang chạy làm nốt bằng proxy cũ. Thao tác mới dùng proxy mới.", D, ""),
   ("Quên tắt công cụ", "Công cụ tự tắt sau 30 phút kể từ lúc bật.", D, ""),
   ("Có người lạ cố truy cập công cụ", "Không truy cập được vì công cụ không mở cổng ra Internet; phải có quyền đăng nhập máy chủ mới dùng được.", D, ""),
   ("Mỗi lần bật, tắt, đổi proxy", "Ghi nhật ký: ai, lúc nào, proxy cũ → proxy mới (che mật khẩu proxy).", D, ""),
   ("Proxy lỗi kết nối", "Thao tác trên web báo lỗi, trang Team hiện proxy trạng thái \"Lỗi\" và cảnh báo Admin/Owner.", D, ""),
   ("Bị ChatGPT/Cloudflare chặn", "Proxy hiện trạng thái \"Bị chặn\". Dọn tự động tạm dừng 6 giờ, Owner được cảnh báo để bật công cụ đổi proxy.", D, ""),
  ])

# 5. Kết toán: đếm lượt, xem theo tháng
feats5, k = feat("5.2")
feats5[k][3].extend([
   ("Thống kê theo tháng", "Xem mỗi người bán (Seller, Admin, Owner) bán được bao nhiêu lượt trong từng tháng, và tổng cả hệ thống. Tháng tính theo giờ Việt Nam. Thống kê theo tháng độc lập với việc đóng kỳ.", D, "Hiện bán 1 giá nên chỉ cần đếm lượt. Sau này nếu cần tính tiền: số lượt × giá."),
   ("Admin/Owner cũng bán hàng", "Admin/Owner có dòng riêng trong bảng như một Seller, lượt của họ được thống kê riêng.", D, ""),
])
feats5, k = feat("5.4")
feats5[k][3].append(("Xuất Excel thống kê tháng", "File liệt kê từng người bán, số lượt trong tháng và danh sách từng lượt (email, Team, thời điểm ADD).", D, ""))
edit_case("8.1", "Thao tác của Admin làm thay", sit="Admin/Owner thao tác trên member của Seller (gia hạn, gỡ, đổi email)")
edit_case("8.1", "Seller mời, gia hạn", sit="Seller mời, gia hạn, mua lại, đổi email, gỡ member",
          how="Ghi đầy đủ giá trị trước và sau, và phân biệt rõ Mời mới / Gia hạn / Mua lại. Ví dụ gia hạn: \"Seller1 gia hạn a@gmail.com ở Team 3: hạn 10/01 → 09/02 (+30 ngày)\". Đổi email: ghi email cũ và email mới.")

# --- Câu 6–11 ---
edit_case("5.3", "Đóng nhầm kỳ", how="Owner được mở lại kỳ đã đóng gần nhất của Seller đó. Các lượt trong kỳ quay về \"Chưa kết toán\"; mã kỳ được giữ lại và đánh dấu \"Đã mở lại\". Việc mở lại được ghi nhật ký (ai, lúc nào, lý do).", note="Admin và Seller không mở lại được.")
edit_case("5.4", "Seller tự xuất file", how="Chỉ khi Admin/Owner bật tính năng này. Seller chỉ xuất được những lượt do chính mình bán (theo kỳ hoặc theo tháng), không bao giờ thấy lượt của người khác.", note="")
edit_case("2.1", "Còn hạn từ 7 ngày trở xuống", sit="Còn hạn từ 7 ngày trở xuống (mặc định)", how="Nhãn cam \"Sắp hết hạn\", chữ to, hiện số ngày còn lại. Admin/Owner đổi được mốc 7 ngày trong Cài đặt.", note="")
edit_case("2.1", "Còn hạn trên 7 ngày", sit="Còn hạn trên mốc \"sắp hết hạn\"")
edit_case("8.1", "Tra cứu email", sit="Mọi lệnh gửi lên máy chủ (bấm nút, tra cứu, xem danh sách, xuất file)",
          how="Mỗi lần trang web gửi yêu cầu lên máy chủ đều được ghi: tài khoản nào (Owner, Admin hay Seller nào), IP, thiết bị, yêu cầu gì, kết quả. Chỉ mở hoặc chuyển trang mà không gửi yêu cầu lên máy chủ thì không ghi.", note="")
edit_case("8.2", "Đăng nhập từ IP hoặc thiết bị", how="Vẫn cho vào nhưng đánh dấu \"Thiết bị mới\", cảnh báo trên web và gửi email báo Owner, kèm IP và thiết bị (trình duyệt, hệ điều hành).",
          note="Thiết bị chỉ nhận diện được ở mức trình duyệt + hệ điều hành (ví dụ Chrome trên Windows), không biết tên máy cụ thể.")
edit_case("8.5", "Máy chủ bị chiếm quyền", how="Mỗi ngày dữ liệu và nhật ký được sao lưu lên Google Drive (mục 9.1). Mất máy chủ vẫn còn bằng chứng.")
edit_case("8.5", "Thời gian lưu", how="Trên máy chủ: nhật ký thao tác, đăng nhập, người ngoài hệ thống giữ tối thiểu 2 năm; chi tiết kỹ thuật từng lần kết nối ChatGPT giữ 90 ngày. Dữ liệu cũ hơn vẫn còn trong các bản sao lưu trên Google Drive.", note="")

G.append(("9. SAO LƯU DỮ LIỆU", [
 ("9.1", "Sao lưu tự động lên Google Drive",
  "Mục tiêu: máy chủ hỏng, bị xóa hay bị chiếm quyền thì vẫn còn đủ dữ liệu để dựng lại hệ thống và đối chiếu.\n"
  "Quy tắc chung: mỗi ngày tự sao lưu TOÀN BỘ dữ liệu (Team, member, lượt ADD, kỳ kết toán, nhật ký, cài đặt) thành 1 file nén, mã hóa bằng mật khẩu chỉ Owner giữ, rồi tải lên một thư mục Google Drive riêng. "
  "Chỉ Owner cấu hình, xem lịch sử sao lưu và bấm sao lưu ngay. Mọi lần sao lưu đều được ghi nhật ký.",
  [
   ("Sao lưu hằng ngày", "Chạy lúc 3 giờ sáng (giờ Việt Nam), khi ít người dùng. Xong thì ghi thời điểm, dung lượng file, kết quả.", D, ""),
   ("Owner bấm \"Sao lưu ngay\"", "Chạy ngay một bản, không ảnh hưởng lịch hằng ngày. Dùng trước khi nâng cấp hoặc chuyển máy chủ.", D, ""),
   ("Lần đầu kết nối Google Drive", "Owner đăng nhập Google và cấp quyền một lần. Hệ thống chỉ có quyền ghi vào thư mục sao lưu của chính nó, không đọc được file khác trên Drive.", D, ""),
   ("Giữ bao nhiêu bản", "Giữ 30 bản gần nhất (mỗi ngày 1 bản) và 1 bản mỗi tháng trong 24 tháng. Bản cũ hơn tự xóa trên Drive.", D, "Ước tính mỗi bản nén chỉ vài chục MB, Drive miễn phí 15 GB đủ dùng."),
   ("Tải lên thất bại (mất mạng, Drive đầy, bị thu hồi quyền)", "Thử lại sau 15 phút, tối đa 3 lần. Vẫn lỗi thì cảnh báo Owner trên web và qua email. File chờ trên máy chủ để lần sau tải tiếp.", D, ""),
   ("Kiểm tra bản sao lưu", "Sau khi tải lên, hệ thống so dung lượng và mã kiểm tra của file trên Drive với file gốc. Không khớp thì coi là thất bại.", D, ""),
   ("Lộ tài khoản Google Drive", "File đã mã hóa nên người khác tải về cũng không đọc được (bên trong có token Team và thông tin khách).", D, ""),
   ("Quá 2 ngày không có bản sao lưu thành công", "Cảnh báo đỏ trên trang chủ của Owner cho đến khi sao lưu thành công.", D, ""),
   ("Cần khôi phục", "Owner tải file từ Drive về, giải mã bằng mật khẩu và khôi phục lên máy chủ theo hướng dẫn kỹ thuật. Không có nút khôi phục trên web, để tránh ghi đè nhầm dữ liệu đang chạy.", D, ""),
   ("Quên mật khẩu mã hóa", "Không khôi phục được các bản đã mã hóa bằng mật khẩu đó. Owner phải cất mật khẩu ở nơi an toàn, tách khỏi máy chủ.", D, ""),
  ]),
]))

# --- Owner chỉ định cho mỗi Team, chống leo quyền ---
feats, i = feat("3.1"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("số chỗ tối đa (mặc định 7) và trạng thái.", "số chỗ tối đa (mặc định 7), trạng thái và 1 Gmail owner được chỉ định (bắt buộc khi thêm Team)."), cs_)
cs_.extend([
 ("Thêm Team mà chưa nhập Gmail owner", "Báo lỗi, không cho lưu.", D, ""),
 ("Đổi Gmail owner của Team", "Chỉ Owner hệ thống được đổi. Ghi nhật ký Gmail cũ → Gmail mới.", D, ""),
])
feats, i = feat("7.1"); c_, n_, d_, cs_ = feats[i]
d_ = d_.replace("KHÔNG BAO GIỜ gỡ chủ Team hay quản trị Team.", "KHÔNG BAO GIỜ gỡ Gmail owner được chỉ định của Team. Mỗi lượt quét đều kiểm tra Team chỉ có đúng 1 owner (và quản trị) là Gmail đã chỉ định.")
cs_[:] = [c for c in cs_ if not c[0].startswith("Chủ Team hoặc quản trị Team")]
cs_[1:1] = [
 ("Gmail owner được chỉ định", "Không bao giờ gỡ. Có thêm danh sách email miễn trừ cho từng Team (do Owner hệ thống khai báo).", D, ""),
 ("Có người khác đang giữ quyền owner hoặc quản trị Team (leo quyền)", "Gỡ ngay khỏi Team, ưu tiên trước mọi việc khác của lượt quét. Ghi nhật ký và gửi cảnh báo khẩn cho Owner hệ thống (trên web và email).", D, "Hiếm nhưng rất nguy hiểm: kẻ leo quyền owner có thể đá owner thật ra và chiếm luôn cả Team."),
 ("Gỡ người leo quyền thất bại (ví dụ người đó có quyền cao hơn)", "Tạm dừng Team đó (không mời mới), cảnh báo đỏ cho Owner hệ thống để xử lý tay ngay trên ChatGPT.", D, ""),
 ("Gmail owner được chỉ định không còn là owner hoặc không còn trong Team", "Cảnh báo khẩn \"Có thể đã mất quyền Team\", tạm dừng Team, không tự gỡ ai khác để tránh làm sai thêm.", D, ""),
]
feats[i] = (c_, n_, d_, cs_)
edit_case("8.3", "Có người được nâng lên quản trị Team", sit="Có người được nâng lên owner hoặc quản trị Team mà không phải Gmail owner được chỉ định",
          how="Lưu lại, gỡ ngay (xem 7.1) và cảnh báo khẩn cho Owner hệ thống.")
