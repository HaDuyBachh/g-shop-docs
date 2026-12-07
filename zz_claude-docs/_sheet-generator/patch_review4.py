# --- 07/12: review trước triển khai (A1-A4, B1-B8, C, D1-D4 đã duyệt) ---
MOILAI = "Mời lại: không tính"

# ===== B1. Gỡ trước hạn = bảo lưu số ngày còn lại; mời lại không tính lượt =====
desc_sub("2.5", "Lượt ADD đã ghi luôn được giữ nguyên.",
  "Lượt ADD đã ghi luôn được giữ nguyên. 1 lượt = khách được dùng N ngày: khách bị gỡ trước hạn (gỡ nhầm, sai sót, đổi Team…) thì số ngày còn lại (hạn − thời điểm gỡ) được BẢO LƯU và không bị trừ trong lúc khách ở ngoài Team. "
  "Nút \"Mời lại\" đưa khách vào lại Team với số ngày bảo lưu, KHÔNG tính lượt mới. Chỉ chủ sở hữu member hoặc Owner được Mời lại.")
edit_case("2.5", "Gỡ rồi mời lại cùng email",
  how="Khách còn ngày bảo lưu: dùng \"Mời lại\", hạn mới = thời điểm mời lại + số ngày bảo lưu, không tạo lượt mới. Khách mua thêm thì là Gia hạn (mục 2.3, +1 lượt). Khách đã hết hạn thì là Mua lại (mục 1.3, +1 lượt). "
      "Ví dụ của khách \"ADD A, gỡ A, ADD lại A, ADD B\": nếu lần ADD lại A là khách mua thêm thì 3 lượt; nếu chỉ mời lại A vì bị gỡ nhầm thì 2 lượt.",
  add=MOILAI, note="Ví dụ: mua 30 ngày, dùng 3 ngày thì bị gỡ nhầm. Mời lại thì khách còn đúng 27 ngày, kể từ lúc mời lại.")
add_cases("2.5", [
  ("Mời lại khi Team cũ đã đầy", "Mời vào Team khác còn chỗ (tự chọn, hoặc người bán chọn), giữ nguyên số ngày bảo lưu. Ghi vào lịch sử sử dụng của khách.", MOILAI, ""),
  ("Mời lại thất bại hoặc mất kết nối", "Xử lý như mục 1.1. Thất bại thì số ngày bảo lưu giữ nguyên, khách vẫn ở trạng thái \"Đã gỡ\".", Z, ""),
  ("Bị dọn tự động gỡ do hết hạn", "Không có ngày bảo lưu. Muốn dùng tiếp thì Mua lại (mục 1.3).", K, ""),
  ("Owner hủy số ngày bảo lưu (ví dụ hoàn tiền, khách vi phạm)", "Chỉ Owner làm được, bắt buộc ghi lý do, có ghi nhật ký. Sau đó khách chỉ Mua lại được. Số ngày đã bán trong kết toán không tự đổi; muốn trừ thì Owner tạo dòng điều chỉnh (mục 5.1).", K, "Seller không hủy được ngày bảo lưu."),
], at=6)

desc_sub("2.3", "gia hạn chỉ dành cho member CÒN HẠN.",
  "gia hạn dành cho member CÒN HẠN, kể cả member đã bị gỡ trước hạn mà còn ngày bảo lưu (mục 2.5).")
edit_case("2.3", "Member còn hạn nhưng đã bị gỡ sớm",
  how="Kiểm tra Team cũ còn chỗ, mời lại vào đúng Team đó, rồi hạn mới = thời điểm mời lại + số ngày bảo lưu + số ngày gia hạn. Ghi là \"Gia hạn (có mời lại)\".",
  note="Lượt gia hạn chỉ tính số ngày gia hạn thêm; số ngày bảo lưu đã thuộc lượt cũ.")
edit_case("2.3", "Member còn hạn, đã bị gỡ và Team cũ đã đầy",
  how="Mời vào Team khác còn chỗ (tự chọn, hoặc người bán chọn), rồi hạn mới = thời điểm mời lại + số ngày bảo lưu + số ngày gia hạn, khách không mất ngày nào. Ghi là \"Gia hạn (mời sang Team khác)\".")
add_cases("2.3", [
  ("Member không thời hạn (dữ liệu cũ)", "Hạn mới = thời điểm bấm + số ngày gia hạn.", P1, ""),
])

edit_case("2.1", "Đã bị gỡ",
  how="Nhãn xám \"Đã gỡ\" kèm lý do: Seller gỡ / tự động gỡ do hết hạn / đổi email. Bị gỡ trước hạn thì hiện thêm số ngày còn lại được bảo lưu và nút \"Mời lại\" (mục 2.5).")
edit_case("2.1", "Member không có hạn dùng", how="Hiện \"Không thời hạn\". Không bao giờ bị gỡ vì hết hạn. Gia hạn thì hạn mới = thời điểm bấm + số ngày gia hạn.")
edit_case("2.4", "Member đã bị gỡ", how="Không cho đổi email. Phải Mời lại (nếu còn ngày bảo lưu) hoặc Mua lại (nếu đã hết hạn) trước.")

desc_sub("5.1", "Kết toán tính ngày ĐÃ BÁN, không tính số ngày khách thực dùng hay số ngày còn lại.",
  "Kết toán tính ngày ĐÃ BÁN, không tính số ngày khách thực dùng hay số ngày còn lại. Mời lại khách còn ngày bảo lưu không tạo lượt và không cộng ngày bán.")
edit_case("5.1", "Gỡ rồi mời lại cùng email",
  how="Mời lại khách còn ngày bảo lưu: không tạo lượt mới. Khách mua thêm (Gia hạn) hoặc đã hết hạn (Mua lại): tạo 1 lượt mới.", add=MOILAI)
edit_case("5.1", "Khách bị gỡ sớm",
  how="Lượt vẫn giữ nguyên 30 ngày. 25 ngày còn lại được bảo lưu cho khách để Mời lại, không tạo lượt mới.")
edit_case("5.1", "Số ngày của lượt Gia hạn", how="Bằng số ngày cộng thêm, không gồm số ngày bảo lưu.")
edit_case("11.1", "ADD lại cùng email sau khi gỡ", sit="Gỡ trước hạn rồi mời lại cùng email",
  how="Mời lại: không tăng lượt, hạn = lúc mời lại + số ngày bảo lưu. Khách mua thêm: tăng 1 lượt Gia hạn.", add=MOILAI, note="Mục 2.5, 5.1")
edit_case("8.1", "Seller mời, gia hạn, mua lại, đổi email, gỡ member", sit="Seller mời, mời lại, gia hạn, mua lại, đổi email, gỡ member",
  how="Ghi đầy đủ giá trị trước và sau, và phân biệt rõ Mời mới / Mời lại / Gia hạn / Mua lại. Ví dụ gia hạn: \"Seller1 gia hạn a@gmail.com ở Team 3: hạn 10/01 → 09/02 (+30 ngày)\". Mời lại: ghi số ngày bảo lưu được khôi phục. Đổi email: ghi email cũ và email mới.")
edit_case("10.1", "Mời, gia hạn, mua lại", sit="Mời, mời lại, gia hạn, mua lại (1.1–1.3, 2.3, 2.5)")

# ===== B2 (chốt 07/12). Owner cũng là một Seller: bán khách của người khác phải chuyển quyền =====
OWN = "Khách của ai thì người đó bán. Seller muốn bán khách của Seller khác hoặc của Owner phải xin chuyển quyền quản lý và được Owner duyệt (mục 4.2). Owner quyền cao hơn nên gia hạn, mua lại được mọi khách của Seller mà không cần duyệt; khách đó chuyển sang Owner, Seller cũ được báo."
desc_sub("1.1", "Seller bấm Mời là chủ sở hữu member đó.", "Seller bấm Mời là chủ sở hữu member đó. " + OWN)
edit_case("1.1", "Email từng ở Team này nhưng đã bị gỡ",
  how="Còn ngày bảo lưu (bị gỡ trước hạn): dùng \"Mời lại\" (mục 2.5), không tính lượt. Đã hết hạn: dùng Mua lại (mục 1.3), +1 lượt. "
      "Nếu khách thuộc người khác (Seller khác hoặc Owner): phải gửi \"Yêu cầu chuyển quyền quản lý\" và được Owner đồng ý trước (mục 4.2).",
  add="Mời lại: không tính / Mua lại: +1 lượt")
edit_case("1.1", "Email từng là khách của Seller khác", sit="Email từng là khách của người khác (Seller khác hoặc Owner) nhưng đã hết hạn hoặc đã bị gỡ")
desc_sub("1.3", "Chỉ chủ sở hữu member hoặc Owner thấy nút Mua lại.",
  "Chỉ chủ sở hữu member hoặc Owner thấy nút Mua lại. Owner Mua lại khách của Seller thì khách chuyển sang Owner, không cần duyệt; Seller muốn Mua lại khách của người khác (kể cả của Owner) phải xin chuyển quyền (mục 4.2).")
desc_sub("2.3", "Chỉ chủ sở hữu member hoặc Owner được gia hạn; gia hạn không đổi chủ sở hữu member.",
  "Chỉ chủ sở hữu member hoặc Owner được gia hạn. " + OWN)
edit_case("2.3", "Owner gia hạn member của Seller",
  how="Không cần duyệt. Gia hạn xong thì member chuyển sang Owner, lượt gia hạn tính cho Owner; lượt cũ vẫn của Seller cũ. Ghi nhật ký và báo Seller cũ.")
desc_sub("4.2", "Mỗi email chỉ có 1 yêu cầu đang chờ",
  "Seller muốn bán khách của Owner cũng phải xin chuyển như trên. Owner không cần xin: gia hạn hoặc mua lại khách của Seller là khách tự chuyển sang Owner. Mỗi email chỉ có 1 yêu cầu đang chờ")
edit_case("8.1", "Owner thao tác trên member của Seller", sit="Owner thao tác trên member của Seller (gia hạn, mua lại, gỡ, đổi email, mời lại, chuyển quyền)")

# ===== B5. Dòng điều chỉnh số ngày tính vào kỳ nào, tháng nào =====
edit_case("5.1", "Nhập nhầm số ngày hoặc khách được hoàn tiền",
  how="Dòng gốc giữ nguyên. Owner tạo một dòng điều chỉnh (ví dụ −3285 ngày), bắt buộc ghi lý do, có ghi nhật ký. Seller không tự điều chỉnh được. "
      "Lượt gốc chưa đóng kỳ: dòng điều chỉnh nằm luôn trong kỳ đang mở, đóng kỳ thì chốt cả hai. "
      "Lượt gốc đã đóng kỳ (kể cả đã thanh toán): kỳ cũ giữ nguyên, dòng điều chỉnh tính vào kỳ đóng kế tiếp của Seller đó. "
      "Trong thống kê tháng, dòng điều chỉnh tính vào tháng tạo dòng.")

# ===== B4. 1 email trong 1 Team = 1 khách =====
desc_sub("4.2", "Seller xin chuyển bằng cách nhập email khách;",
  "Mỗi khách = 1 email trong 1 Team; chuyển quyền là chuyển đúng chỗ đó. Seller xin chuyển bằng cách nhập email khách. Nếu email đó có ở nhiều Team của Seller cũ thì màn hình duyệt hiện từng chỗ để Owner chọn chỗ được chuyển. Số ngày bảo lưu (nếu có) chuyển theo member;")

# ===== D1 + A2. Số chỗ tối đa không tính owner; cập nhật số thật mỗi lần tải đủ danh sách =====
desc_sub("3.1", "số chỗ tối đa (mặc định 7)",
  "số chỗ tối đa cho khách (mặc định 7, KHÔNG tính Gmail owner chỉ định và email miễn trừ)")
desc_sub("3.1", "số thật trên ChatGPT được cập nhật mỗi lần dọn tự động quét Team đó.",
  "số thật trên ChatGPT được cập nhật mỗi lần hệ thống tải đủ danh sách thành viên của Team đó (dọn tự động, gỡ member, kiểm tra đã vào Team, đối chiếu).")
edit_case("3.1", "Số người thật trên ChatGPT",
  how="Lấy số lớn hơn để quyết định Team còn chỗ hay không (không tính Gmail owner chỉ định và email miễn trừ), và cảnh báo Owner kiểm tra. Team có thể hiện đầy sai cho tới lần tải danh sách kế tiếp; chấp nhận giới hạn này.",
  note="Xem mục 12.1.")

# ===== A3. Giới hạn số lần bấm của Seller, Owner không giới hạn =====
desc_sub("10.1", "Quyền được kiểm tra ở máy chủ cho từng yêu cầu,",
  "Các thao tác có gọi tới ChatGPT (mời, mời lại, gia hạn, mua lại, đổi email, gỡ, kiểm tra đã vào Team) của Seller và Admin bị giới hạn số lần trong một khoảng thời gian, Owner chỉnh mức giới hạn trong Cài đặt; Owner không bị giới hạn. Quyền được kiểm tra ở máy chủ cho từng yêu cầu,")
add_cases("2.6", [
  ("Seller bấm kiểm tra liên tục", "Mỗi Seller kiểm tra mỗi Team tối đa 1 lần trong 5 phút (Owner chỉnh được). Trong thời gian chờ thì hiện lại kết quả lần trước kèm giờ kiểm tra. Owner không bị giới hạn.", D, "Tránh bị OpenAI chặn vì gọi dồn dập."),
])
add_cases("10.1", [
  ("Bấm quá giới hạn số lần gọi ChatGPT", "Seller và Admin nhận thông báo \"Thao tác quá nhanh, thử lại sau X phút\"; ghi nhật ký. Owner không bị giới hạn.", D, ""),
])

# ===== B6. Admin không xem kết toán, trừ khi Owner duyệt yêu cầu =====
desc_sub("10.1", "xem được mọi dữ liệu, sửa được phần kỹ thuật,",
  "xem được mọi dữ liệu trừ trang kết toán (chỉ xem được khi Owner duyệt yêu cầu), sửa được phần kỹ thuật,")
edit_case("10.1", "Kết toán: xem",
  how="Chỉ Owner. Seller: chỉ xem của mình, xuất Excel khi Owner bật. Admin: không xem được; Admin gửi yêu cầu xem, Owner đồng ý thì Admin chỉ xem (không đóng kỳ, không điều chỉnh, không xuất) trong 24 giờ.")
add_cases("5.2", [
  ("Admin muốn xem kết toán", "Admin gửi yêu cầu xem. Owner Đồng ý thì Admin xem được trang kết toán trong 24 giờ, chỉ xem, không đóng kỳ, không điều chỉnh, không xuất file; hết giờ tự tắt, Owner tắt sớm được. Yêu cầu, lần duyệt và mọi lần xem đều ghi nhật ký.", D, ""),
])

# ===== B8. Giờ gửi email nhắc hạn =====
desc_sub("6.1", "Số ngày còn lại tính theo ngày lịch Việt Nam.",
  "Số ngày còn lại tính theo ngày lịch Việt Nam. Email được gửi từ 8 giờ sáng (Owner chỉnh giờ gửi trong Cài đặt).")
edit_case("6.1", "Quét hằng ngày lúc 0h",
  how="Tìm member chưa bị gỡ có số ngày còn lại trùng với một mốc, rồi đưa vào hàng chờ; bắt đầu gửi từ giờ gửi đã cài (mặc định 8 giờ sáng). Ví dụ: hạn 20/01, mốc 7 và 2 thì gửi sáng 13/01 và sáng 18/01.")

# ===== A1. Chế độ chỉ báo người lạ khi chuyển hệ thống / khôi phục =====
add_cases("7.1", [
  ("Chế độ \"Chỉ báo, không gỡ người lạ\"", "Dọn tự động vẫn gỡ khách hết hạn và người leo quyền, nhưng người lạ chỉ được liệt kê để Owner đối chiếu, không gỡ. Bắt buộc bật khi mới chuyển từ hệ thống cũ và sau mỗi lần khôi phục sao lưu. Chỉ Owner tắt được, sau khi đã đối chiếu xong.", D, "Xem mục 12.1."),
])
edit_case("9.1", "Cần khôi phục",
  how="Owner lấy file (trên máy chủ hoặc tải từ Drive), giải mã bằng khóa riêng của Owner và khôi phục lên máy chủ theo hướng dẫn kỹ thuật. Không có nút khôi phục trên web, để tránh ghi đè nhầm dữ liệu đang chạy. Sau khi khôi phục, dọn tự động chuyển sang chế độ \"Chỉ báo, không gỡ người lạ\" (mục 7.1) cho tới khi Owner đối chiếu xong.")

# ===== A4 + D3 + D4. Sao lưu: máy chủ giữ nguyên; đẩy lên Drive qua Apps Script, Drive giữ hết =====
set_desc("9.1",
  "Mục tiêu: máy chủ hỏng, bị xóa hay bị chiếm quyền thì vẫn còn đủ dữ liệu để dựng lại hệ thống và đối chiếu.\n"
  "Quy tắc chung: mỗi ngày tự sao lưu TOÀN BỘ dữ liệu (Team, member, lượt, kỳ kết toán, nhật ký, cài đặt) thành 1 file nén, lưu vào thư mục sao lưu trên máy chủ, rồi đẩy lên một thư mục Google Drive riêng. "
  "File được mã hóa bằng khóa công khai: máy chủ chỉ giữ khóa để mã hóa, khóa để giải mã do Owner cất riêng, nên máy chủ bị chiếm cũng không mở được file sao lưu. "
  "Đẩy lên Drive qua một Apps Script do Owner sở hữu: hệ thống CHỈ gửi được file mới, không xóa, không sửa được bản đã tải lên; chỉ Owner xóa được. "
  "Máy chủ giữ nguyên các bản sao lưu; Drive giữ tất cả, không tự xóa. "
  "Chỉ Owner cấu hình, xem lịch sử sao lưu và bấm sao lưu ngay. Mọi lần sao lưu đều được ghi nhật ký.")
edit_case("9.1", "Lần đầu kết nối Google Drive",
  how="Owner tạo thư mục sao lưu và một Apps Script do chính Owner sở hữu làm cổng nhận file. Hệ thống chỉ gửi file mới qua cổng này: không đọc file khác, không xóa hay sửa được file đã tải lên.",
  note="Cách làm chi tiết (file lớn phải chia nhỏ khi gửi) sẽ nghiên cứu khi triển khai.")
edit_case("9.1", "Giữ bao nhiêu bản",
  how="Trên Google Drive: giữ tất cả, hệ thống không bao giờ tự xóa (và cũng không có quyền xóa). Trên máy chủ: giữ nguyên các bản trong thư mục sao lưu; ổ đĩa gần đầy thì cảnh báo (mục 8.5), Owner quyết định xóa bớt.",
  note="Mỗi bản lớn dần theo dữ liệu; Drive miễn phí 15 GB có thể đầy sau khoảng 1 năm.")
edit_case("9.1", "Tải lên thất bại", how="Thử lại sau 15 phút, tối đa 3 lần. Vẫn lỗi thì cảnh báo Owner trên web và qua email. File vẫn còn trên máy chủ, lần sao lưu sau sẽ đẩy bù.")
edit_case("9.1", "Máy chủ bị chiếm quyền", how="Kẻ xâm nhập có thể xóa các bản trên máy chủ, nhưng không giải mã được (máy chủ không có khóa giải mã) và không xóa được các bản đã đẩy lên Drive (hệ thống chỉ gửi được file mới).")
edit_case("8.5", "Dung lượng dự kiến",
  how="Nhật ký khoảng 1–3 GB mỗi năm với 10–15 người dùng. Máy chủ còn giữ các bản sao lưu hằng ngày (mục 9.1), lớn dần theo dữ liệu, nên 20 GB không đủ lâu dài: theo dõi cảnh báo ổ đĩa và nâng dung lượng khi cần.")

# ===== Kiểm thử bổ sung =====
add_cases("11.1", [
  ("Gỡ nhầm khách (dùng 3 ngày của gói 30 ngày) rồi Mời lại", "Khách còn đúng 27 ngày tính từ lúc mời lại; không tăng lượt.", MOILAI, "Mục 2.5"),
  ("Chuyển hệ thống hoặc khôi phục sao lưu", "Dọn tự động ở chế độ chỉ báo người lạ, không gỡ ai ngoài khách hết hạn và người leo quyền.", D, "Mục 7.1, 12.1"),
  ("Seller bấm thao tác gọi ChatGPT liên tục", "Bị giới hạn và báo thử lại sau; Owner không bị giới hạn.", D, "Mục 10.1"),
])

# ===== C. Nhóm mới: lưu ý khi triển khai =====
G.append(("12. LƯU Ý KHI TRIỂN KHAI", [("12.1", "Việc phải làm và giới hạn cần biết",
  "Mục tiêu: những việc phải làm và giới hạn cần biết khi đưa hệ thống vào chạy thật.",
  [
   ("Chuyển từ hệ thống cũ sang", "Nhập đủ member (email, Team, Seller, hạn dùng). Đối chiếu từng Team: danh sách thành viên trên ChatGPT, dữ liệu hệ thống cũ và dữ liệu đã nhập phải khớp. Trong lúc này dọn tự động để chế độ \"Chỉ báo, không gỡ người lạ\" (mục 7.1). Owner kiểm tra kỹ, xác nhận đã nhập đủ thì mới tắt chế độ này để hệ thống gỡ người lạ.", D, "Nhập thiếu mà bật gỡ người lạ ngay thì khách thật sẽ bị gỡ nhầm."),
   ("Khôi phục từ bản sao lưu", "Khách thêm sau thời điểm sao lưu sẽ không có trong dữ liệu. Làm như khi chuyển hệ thống: chế độ chỉ báo, đối chiếu xong mới gỡ người lạ.", D, ""),
   ("Team hiện đầy hoặc còn chỗ sai", "Hệ thống đếm chỗ từ dữ liệu của mình và lần tải danh sách gần nhất (mục 3.1). Có người bị gỡ hoặc người lạ vào giữa hai lần tải danh sách thì số chỗ có thể sai cho tới lần tải kế tiếp. Chấp nhận giới hạn này; mời bị ChatGPT từ chối vì hết chỗ thì không tính lượt.", D, ""),
   ("Người lạ được add thẳng trên ChatGPT", "Hệ thống không chặn được việc add ngoài web, chỉ phát hiện khi quét tới Team đó (mục 7.1, 8.3). Người lạ chiếm chỗ có thể làm Team đầy trước khi bị gỡ. Owner nên hạn chế người có quyền quản trị Team trên ChatGPT.", D, "Chưa có cách xử lý triệt để."),
   ("Giới hạn gọi ChatGPT", "Mọi lệnh gửi lên ChatGPT (dọn tự động và thao tác bấm tay) đi chung một hàng chờ có giới hạn tốc độ. Seller và Admin bị giới hạn số lần bấm (mục 10.1); Owner không bị giới hạn.", D, ""),
   ("Thu hồi quyền dev", "Ngoài khóa tài khoản (mục 9.2), phải đổi toàn bộ khóa bí mật dev đã biết: mật khẩu cơ sở dữ liệu, khóa quản trị cơ sở dữ liệu, khóa mã hóa token, rồi nhập lại token các Team.", D, ""),
   ("Nhật ký ghi mọi yêu cầu (mục 8.1)", "Khi làm, tách 2 loại: nhật ký truy cập (xem, tra cứu) và nhật ký thao tác (có thay đổi dữ liệu). Chỉ nhật ký thao tác nối mã kiểm tra (mục 8.5), để web không bị chậm.", D, ""),
   ("Đổi email khi Team đầy", "Team bán thường đầy, nên Seller đổi email gần như luôn phải nhờ Owner (mục 2.4). Báo trước cho Owner khối lượng việc này.", D, ""),
   ("Token Team hết hạn khoảng 9 ngày", "Owner hoặc Admin phải dán token mới cho từng Team khoảng mỗi tuần (mục 3.1).", D, ""),
   ("Owner đổi email ở Team đầy", "Phải gỡ email cũ trước (mục 2.4). Khách bị gỡ rồi mời lại có thể mất các cuộc trò chuyện cũ trong Team (chưa kiểm chứng), nên báo khách trước.", D, ""),
   ("Sao lưu lên Google Drive", "Dùng Apps Script do Owner sở hữu làm cổng nhận file (mục 9.1). Cách làm chi tiết và việc chia nhỏ file lớn sẽ nghiên cứu khi triển khai.", D, ""),
   ("Dung lượng máy chủ", "Máy chủ giữ các bản sao lưu hằng ngày nên ổ đĩa đầy nhanh hơn nhiều so với chỉ chứa nhật ký. Theo dõi cảnh báo 80% (mục 8.5) và nâng dung lượng khi cần.", D, ""),
  ])]))
