# --- 07/12: rà soát lần cuối trước khi gửi khách ---
def fsub(code, old, new):
    """Thay chuỗi trong tên, mô tả và mọi ô trường hợp của 1 chức năng; báo lỗi nếu không thấy."""
    for _g, fs in G:
        for i, (c_, n_, d_, cs) in enumerate(fs):
            if c_ != code: continue
            hit = old in n_ or old in d_ or any(old in x for row in cs for x in row if isinstance(x, str))
            if not hit: raise KeyError(f"{code}: {old!r}")
            fs[i] = (c_, n_.replace(old, new), d_.replace(old, new),
                     [tuple(x.replace(old, new) if isinstance(x, str) else x for x in row) for row in cs])
            return
    raise KeyError(code)

# 1.1: Owner không cần xin chuyển quyền
fsub("1.1", "Nếu khách thuộc người khác (Seller khác hoặc Owner): phải gửi \"Yêu cầu chuyển quyền quản lý\" và được Owner đồng ý trước.",
     "Seller mời khách của người khác (Seller khác hoặc Owner) thì phải gửi \"Yêu cầu chuyển quyền quản lý\" và được Owner đồng ý trước. Owner không cần xin.")
fsub("1.1", "Phải gửi \"Yêu cầu chuyển quyền quản lý\", Owner đồng ý rồi mới mời hoặc Mua lại được.",
     "Seller phải gửi \"Yêu cầu chuyển quyền quản lý\", Owner đồng ý rồi mới mời hoặc Mua lại được. Owner thì Mua lại được ngay, khách chuyển sang Owner, Seller cũ được báo.")

# 1.2: "Team của Seller" -> khách của Seller; thêm khách cũ đã hết hạn
fsub("1.2", "Email đang dùng ở Team của chính Seller đó", "Email đang là khách của chính Seller đó")
fsub("1.2", "Email đang dùng ở Team của Seller khác", "Email đang là khách còn hạn của Seller khác (hoặc của Owner)")
fsub("1.2", "Kèm nút \"Yêu cầu chuyển quyền quản lý\". Owner thấy đầy đủ.",
     "Kèm nút \"Yêu cầu chuyển quyền quản lý\". Seller vẫn mời được email này vào Team khác để bán thêm 1 chỗ. Owner thấy đầy đủ.")
add_cases("1.2", [("Email từng là khách của Seller khác (hoặc của Owner), đã hết hạn hoặc đã bị gỡ",
  "Seller thấy \"Email đang có người quản lý\" kèm nút \"Yêu cầu chuyển quyền quản lý\". Không mời được, kể cả vào Team khác, cho tới khi Owner đồng ý. Owner thấy đầy đủ.", D, "")])

# 1.3: khách đã hết hạn của Seller khác thì KHÔNG được mời mới vào Team khác
fsub("1.3", " Muốn bán thêm 1 chỗ ở Team khác thì mời mới bình thường.",
     " Khách đã hết hạn nên Seller khác cũng không mời mới vào Team khác được khi chưa được chuyển quyền.")

# 2.1: lý do gỡ
fsub("2.1", "Seller gỡ / tự động gỡ do hết hạn / đổi email", "người bán gỡ / tự động gỡ do hết hạn / đổi email")
# 2.3: bỏ câu lặp
fsub("2.3", " Seller khác muốn gia hạn phải được chuyển quyền quản lý trước.", "")
# 2.6: Admin cũng bị giới hạn
fsub("2.6", "Seller bấm kiểm tra liên tục", "Seller hoặc Admin bấm kiểm tra liên tục")
fsub("2.6", "Mỗi Seller kiểm tra mỗi Team", "Mỗi Seller (và Admin) kiểm tra mỗi Team")

# 3.2 / 7.1: chế độ chỉ báo
fsub("7.1", "(ví dụ 20 Team, chu kỳ 10 phút thì mỗi Team được kiểm tra khoảng 3 giờ một lần)",
     "(ví dụ 20 Team, chu kỳ 10 phút thì mỗi Team được kiểm tra khoảng 3 giờ 20 phút một lần)")
# 4.2: tách câu gộp
fsub("4.2", "chuyển theo member; màn hình của Seller đó không hiện",
     "chuyển theo member. Màn hình của Seller xin chuyển không hiện")

# 5.1: ví dụ dòng điều chỉnh rõ hơn
fsub("5.1", "(ví dụ −3285 ngày)", "(ví dụ gõ nhầm 3650 thay vì 365 ngày thì tạo dòng −3285 ngày)")
# 5.4: dòng điều chỉnh trong file
fsub("5.4", "Mỗi lượt ADD là một dòng trong file, tổng số dòng khớp với tổng số lượt của kỳ.",
     "Mỗi lượt ADD là một dòng trong file, số dòng lượt khớp với tổng số lượt của kỳ. Dòng điều chỉnh ghi riêng bên dưới.")

# 6.1: Admin cũng quét thủ công được (phần kỹ thuật)
fsub("6.1", "Owner bấm quét ngay", "Owner hoặc Admin bấm quét ngay")
# 8.1: Gmail kết nối bằng cấp quyền, không có mật khẩu
fsub("8.1", "mật khẩu Gmail", "mã kết nối Gmail")
# 8.4: Seller xem cả mời lại
fsub("8.4", "(mời mới, gia hạn, mua lại, đổi email, gỡ, bị dọn tự động gỡ)",
     "(mời mới, mời lại, gia hạn, mua lại, đổi email, gỡ, bị dọn tự động gỡ, chuyển quyền)")

# 10.1
fsub("10.1", "Admin: xem mọi member, không thao tác bán hàng.",
     "Admin: xem mọi member, không thao tác bán hàng (trừ khi Owner bật quyền bán tạm thời).")

# --- vòng 2 (07/12) ---
# Team tạm dừng = Team hỏng / không dùng nữa: không gọi ChatGPT
fsub("3.1", "Member hiện có vẫn dùng bình thường. Dọn tự động bỏ qua Team này.",
     "Dùng cho Team đã hỏng hoặc không dùng được nữa. Hệ thống không gọi ChatGPT cho Team này: dọn tự động bỏ qua, không kiểm tra hay gỡ gì. Member hiện có vẫn giữ nguyên trong hệ thống.")
fsub("7.1", "Không chạy. Owner hoặc Admin vẫn có thể bấm", "Không quét, không gọi ChatGPT. Owner hoặc Admin vẫn có thể bấm")

# Dọn tự động gỡ người lạ là mặc định; "Chỉ báo" chỉ là tùy chọn. Trước khi chạy thật phải đảm bảo dữ liệu chính xác.
fsub("7.1", "Dọn tự động vẫn gỡ khách hết hạn và người leo quyền, nhưng người lạ chỉ được liệt kê để Owner đối chiếu, không gỡ. Bắt buộc bật khi mới chuyển từ hệ thống cũ và sau mỗi lần khôi phục sao lưu. Chỉ Owner tắt được, sau khi đã đối chiếu xong.",
     "Tùy chọn, mặc định TẮT: bình thường dọn tự động luôn gỡ người lạ. Khi bật thì vẫn gỡ khách hết hạn và người leo quyền, còn người lạ chỉ được liệt kê để đối chiếu. Owner hoặc Admin bật khi cần kiểm tra lại dữ liệu.")
fsub("9.1", "Sau khi khôi phục, dọn tự động chuyển sang chế độ \"Chỉ báo, không gỡ người lạ\" cho tới khi Owner đối chiếu xong.",
     "Sau khi khôi phục phải đối chiếu lại dữ liệu với ChatGPT (khách thêm sau thời điểm sao lưu chưa có trong dữ liệu) rồi mới bật lại dọn tự động, để không gỡ nhầm khách thật.")
fsub("11.1", "Chuyển hệ thống hoặc khôi phục sao lưu", "Trước khi chạy chính thức")
fsub("11.1", "Dọn tự động ở chế độ chỉ báo người lạ, không gỡ ai ngoài khách hết hạn và người leo quyền.",
     "Dữ liệu member trong hệ thống khớp với danh sách thành viên trên ChatGPT ở mọi Team; bật dọn tự động không gỡ nhầm khách thật nào.")
fsub("12.1", "Trong lúc này dọn tự động để chế độ \"Chỉ báo, không gỡ người lạ\". Owner kiểm tra kỹ, xác nhận đã nhập đủ thì mới tắt chế độ này để hệ thống gỡ người lạ.",
     "Chỉ đưa hệ thống lên chạy thật và bật dọn tự động khi dữ liệu đã chính xác; từ lúc đó dọn tự động gỡ người lạ như bình thường.")
fsub("12.1", "Làm như khi chuyển hệ thống: chế độ chỉ báo, đối chiếu xong mới gỡ người lạ.",
     "Đối chiếu lại với ChatGPT, bổ sung khách còn thiếu rồi mới bật lại dọn tự động.")

# --- vòng 3: Team bị chiếm thì hệ thống cũng không thao tác được nữa -> cảnh báo thường, không cần đỏ/khẩn ---
fsub("7.1", "cảnh báo đỏ cho Owner hệ thống để xử lý tay ngay trên ChatGPT.", "cảnh báo Owner để xử lý tay trên ChatGPT.")
fsub("7.1", "Cảnh báo khẩn \"Có thể đã mất quyền Team\"", "Cảnh báo Owner \"Có thể đã mất quyền Team\"")
