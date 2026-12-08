# --- 05/12: Gia hạn cũng tính 1 lượt; Seller có Lịch sử bán hàng của mình ---
set_desc("2.3",
  "Mục tiêu: cộng thêm thời gian cho khách đang còn hạn mua tiếp.\n"
  "Quy tắc chung: gia hạn chỉ dành cho member CÒN HẠN. Mỗi lần gia hạn thành công = +1 lượt ADD, tính cho người bấm Gia hạn. "
  "Member đã hết hạn thì không gia hạn mà là Mua lại (mục 1.3), cũng +1 lượt. "
  "Gia hạn và Mua lại được ghi nhật ký và lưu thành 2 loại khác nhau, kể cả khi cả hai đều phải mời lại vào Team. Gia hạn 1–3650 ngày. "
  "Chỉ chủ sở hữu member hoặc Admin/Owner được gia hạn; gia hạn không đổi chủ sở hữu member.")
edit_case("2.3", "Member còn hạn, đang trong Team", add=P1)
edit_case("2.3", "Member còn hạn nhưng đã bị gỡ sớm", add=P1, note="Vẫn ghi là Gia hạn (không phải Mua lại), tính 1 lượt như gia hạn thường, không tính thêm lượt cho việc mời lại.")
edit_case("2.3", "Member còn hạn, đã bị gỡ và Team cũ đã đầy", add=Z)
edit_case("2.3", "Mời lại bị ChatGPT từ chối", add=Z, how="Không đổi hạn dùng, không tính lượt, báo lỗi. Trường hợp mất kết nối thì kiểm tra lại như mục 1.1; xác nhận mời được mới đổi hạn và tính lượt.")
add_cases("2.3", [
  ("Bấm Gia hạn 2 lần, hoặc hệ thống tự thử lại do lỗi mạng", "Chỉ cộng hạn 1 lần và tạo 1 lượt.", "Chỉ 1 lượt", ""),
  ("Admin/Owner gia hạn member của Seller", "Member vẫn thuộc Seller cũ, lượt gia hạn tính cho người bấm (Admin/Owner).", P1, ""),
])
feats, i = feat("1.3"); c_, n_, d_, cs_ = feats[i]
feats[i] = (c_, n_, d_.replace("Ghi nhật ký là \"Mua lại\", khác với \"Gia hạn\".", "Ghi nhật ký và lưu là \"Mua lại\", tách riêng với \"Gia hạn\" (cả hai đều +1 lượt)."), cs_)

feats, i = feat("5.1"); c_, n_, d_, cs_ = feats[i]
d_ = d_.replace("mỗi lần bán thành công (mời mới hoặc Mua lại) = 1 lượt; gia hạn không tính lượt.",
                "mỗi lần bán thành công = 1 lượt, gồm 3 loại: Mời mới, Gia hạn, Mua lại. Đổi email không tính lượt.")
d_ = d_.replace("mã lượt, Seller sở hữu,", "mã lượt, loại lượt (Mời mới / Gia hạn / Mua lại), người bán,")
feats[i] = (c_, n_, d_, cs_)
edit_case("5.1", "Gia hạn (khách còn hạn)", add=P1, how="Tạo 1 lượt loại \"Gia hạn\" cho người bấm, kể cả khi phải mời lại vào Team.")
edit_case("5.4", "Xuất Excel kỳ đã đóng", how=feat("5.4")[0][feat("5.4")[1]][3][0][1].replace("(mã lượt,", "(mã lượt, loại lượt,"))

edit_case("11.1", "Gia hạn khách còn hạn", how="Tăng 1 lượt loại Gia hạn, kể cả khi phải mời lại.", add=P1)

edit_case("8.4", "Seller xem", how="Seller không có menu Lịch sử hệ thống, nhưng có menu \"Lịch sử bán hàng\": xem mọi thao tác trên member do mình bán (mời mới, gia hạn, mua lại, đổi email, gỡ, bị dọn tự động gỡ), lọc theo ngày và loại. Không xem được của người khác.")
edit_case("10.1", "Lịch sử hệ thống", how="Owner, Admin: xem toàn bộ. Seller: không có Lịch sử hệ thống, chỉ có Lịch sử bán hàng của chính mình (8.4).")
