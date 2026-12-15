# Khách hàng (`/customers`)

- **Ai dùng:** Owner: mọi khách. Seller: chỉ khách của mình (lọc ở backend). Admin: xem mọi khách, không xuất; Gỡ, Mời lại, Gia hạn, Mua lại chỉ khách của mình khi được bật bán thử.
- **Đặc tả:** xlsx 2.1–2.6 (Đổi email: 2.4); 1.3 (Mua lại); 4.2 (nút xin chuyển quyền); 10.1 #2. Docs `11` §2, §3, §5. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/customers/[memberId]`: chi tiết 1 khách (1 email trong 1 Team). Lịch sử đầy đủ vẫn ở `/history/customers/[memberId]`.
- **Backend:** Module `customers` (danh sách, xuất, kiểm tra đã vào Team, Gỡ, Hủy bảo lưu); Mời lại, Gia hạn, Mua lại, Đổi email chạy ở module `invites` (dùng chung luồng Mời).
- **Bảng DB:** `members` (đổi email / đổi Team = member mới, `previous_member_id`), `member_stints`, `member_events`, `sales`, `audit_log`, `approval_requests`, `removed_reasons`; mẫu COPY NỘI DUNG ở `app_settings.copy_template`.

## Đã có (cụm 2 đợt 3, 2026-12-09)

- Danh sách phân trang ở backend (50 dòng mỗi trang). Mỗi dòng là một khách {email, Team}.
- **Nhãn hạn dùng** (2.1 #1–4, #6): Còn hạn (xanh), Sắp hết hạn (cam, số ngày còn lại in đậm; mốc lấy từ Cài đặt), Hết hạn (đỏ), Không thời hạn, Đã gỡ (kèm lý do và số ngày bảo lưu).
- **Cột "Email · Team"**: email trên một dòng, Team ở dòng phụ bên dưới. Email quá dài thì cắt bằng "…", rê chuột vào hiện đủ (sửa 2026-12-09: trước đây email bị ngắt giữa chữ ở màn 1366px).
- **Cột "Trên ChatGPT"** (2.1 #5): Đã vào / Đã mời, chưa vào / Chưa kiểm tra / Không thấy trên ChatGPT / Sai quyền / Gỡ chưa xong, kèm giờ kiểm tra gần nhất.
- **Lọc:** tìm email, Team, người bán (Owner, Admin), đã vào hay chưa, nhóm theo hạn dùng (Đang bán, Còn hạn, Sắp hết hạn, Hết hạn, Không thời hạn, Đã gỡ, Tất cả, Bị gỡ hôm nay do hết hạn). Bộ lọc nằm trên URL.
- **COPY EMAIL, COPY NỘI DUNG** (2.2 #1–4): nội dung lấy mẫu Owner soạn ở Cài đặt, tự điền email, Team, ngày giờ hết hạn, số ngày còn lại, email quản lý của người bán. Chưa có mẫu thì báo "Chưa có mẫu nội dung, liên hệ Owner". Cột Người bán hiện email quản lý (chưa khai thì ghi "chưa có email quản lý").
- **Kiểm tra đã vào Team** (2.6): nút Kiểm tra từng dòng, nằm trong cột "Trên ChatGPT" (gộp 2026-12-11 cho bảng vừa màn laptop; cột Thao tác ghim mép phải), chạy nền, hiện Đã vào / Chưa vào / Chưa kiểm tra được kèm giờ. Seller chỉ kiểm tra khách của mình; Seller và Admin bị giới hạn theo Cài đặt (Seller: mỗi Team 1 lần, bất kể email; Admin: mỗi email 1 lần), trong lúc chờ thì hiện lại kết quả lần trước.
- **Một lần kiểm tra cập nhật cả Team** (2026-12-13): lượt đọc ChatGPT của nút Kiểm tra cũng cập nhật mọi khách khác của Team đó đang bán mà chưa "Đã vào" (chờ nhận lời mời, chưa kiểm tra, mất chỗ, sai quyền), của mọi người bán. Dòng kết quả ghi thêm "Cũng cập nhật thêm N khách khác của Team này". Không tốn thêm lượt gọi ChatGPT: vẫn 1 lần đọc /invites và 1 lần đọc /users (đọc /users đến hết trang nếu còn khách chưa vào). Nhật ký ghi `othersUpdated`.
- **Danh sách tự cập nhật** (2026-12-13): khi tab đang mở, cứ 15 giây trang hỏi backend `GET /customers/v1/customers/stamp` (1 câu SQL: `max(updated_at)` và số dòng của các khách người đọc được xem, không gọi ChatGPT). Giá trị đổi (lượt dọn tự động quét xong, ai đó bấm kiểm tra, mời, gỡ…) thì trang đọc lại trang đang xem. Owner đang chọn dòng để chuyển người bán thì chờ chọn xong mới đọc lại.
- **Xuất Excel** (2.1 #8): file CSV mở bằng Excel, đúng danh sách đang lọc, tối đa 20.000 dòng. Owner luôn xuất được; Seller chỉ khi Owner bật ở `/sellers/setting`; Admin không.
- Seller gọi thẳng API với khách của người khác: 403, nhật ký "Bị từ chối quyền", cảnh báo Owner (10.1 #14).

## Đã có (cụm 2 đợt 4, 2026-12-09)

Cột **Thao tác** (Owner mọi dòng; Seller dòng của mình; Admin dòng của mình khi được bật bán thử):

- **Gỡ** (2.5 #1–#5): hộp xác nhận báo trước số ngày được bảo lưu. Chạy nền: gỡ khỏi Team, hoặc hủy lời mời nếu khách chưa nhận; không thấy trên ChatGPT thì chỉ ghi "Đã gỡ" sau khi đọc đủ danh sách. ChatGPT từ chối thì khách giữ nguyên. Không rõ kết quả (backend sập giữa chừng, ChatGPT không trả lời) thì dòng kết quả nói "Chưa rõ đã gỡ trên ChatGPT chưa", khách vẫn ghi đang bán, bấm Gỡ lại không bị trùng. Mất kết nối backend thì màn hình tự hỏi lại khoảng 2 phút. Gỡ trước hạn thì bảo lưu phần còn lại (hiện kiểu "9 ngày 23 giờ"). Khách hết hạn hoặc không thời hạn: không có bảo lưu.
- **Mời lại** (2.5 #6–#8):
  - Khách đã gỡ còn bảo lưu: hạn mới = lúc bấm + bảo lưu, không tính lượt. Chọn Team: Team cũ (đầy thì tự chọn Team khác) hoặc một Team khác.
  - Khách còn hạn mà lần kiểm tra gần nhất "Không thấy trên ChatGPT": gửi lại lời mời vào Team cũ, giữ hạn.
  - Thất bại thì bảo lưu giữ nguyên. Owner mời lại khách của Seller thì khách chuyển sang Owner.
- **Hủy bảo lưu** (2.5 #10, chỉ Owner): bắt buộc lý do; sau đó khách chỉ Mua lại được.
- Kết quả hiện ở dòng và ở khung trên bảng (tới khi bấm Đóng). Giới hạn 3 lần mỗi phút cho Seller, Admin.

## Đã có (cụm 2 đợt 5, 2026-12-09)

Thêm vào cột **Thao tác** (cùng quyền như Gỡ, Mời lại):

- **Gia hạn** (2.3): hiện khi khách chưa hết hạn (kể cả không thời hạn) hoặc đã gỡ còn bảo lưu.
- **Mua lại** (1.3): hiện khi khách hết hạn còn trong danh sách bán, hoặc đã gỡ không còn bảo lưu.
- Hộp xác nhận:
  - chọn 30 ngày, 365 ngày hoặc tự nhập 1–3650;
  - xem trước hạn mới;
  - khách đã gỡ thì chọn Team (Team cũ, đầy thì tự chọn Team khác; hoặc một Team khác);
  - Owner bán khách của người khác thì báo trước khách sẽ chuyển sang Owner.
- Khách còn trong Team: chỉ đổi hạn (Gia hạn: hạn cũ + số ngày; Mua lại: lúc bấm + số ngày), không gọi ChatGPT.
- Khách đã gỡ, hoặc còn bán mà "Không thấy trên ChatGPT": mời lại trước, mời được mới đổi hạn và tính lượt. Gia hạn khách đã gỡ: lúc bấm + bảo lưu + số ngày.
- Mỗi lần xong = 1 lượt cho người bấm. Bấm 2 lần chỉ 1 lượt. Thất bại hoặc chưa rõ kết quả: không tính lượt, hạn giữ nguyên.
- Khách vừa hết hạn đúng lúc bấm Gia hạn thì báo "Khách đã hết hạn: dùng Mua lại" và tải lại danh sách.
- Chỉ phần có mời lại mới tính giới hạn 3 lần mỗi phút.

## Đã có (cụm 2 đợt 6, 2026-12-09)

- **Owner chuyển trực tiếp** (4.2 #9): cột ô chọn ở đầu bảng (chọn từng dòng hoặc cả trang), khung "Đã chọn N khách" với nút **Chuyển cho người khác quản lý**: chọn người nhận (Seller đang hoạt động hoặc chính Owner) và ghi chú. Không cần yêu cầu. Người nhận và người bán cũ đều nhận thông báo; người bán cũ không thấy ai nhận. Dòng đã chuyển sang dòng mới (đổi Team) không chọn được. Chuyển trang hoặc đổi lọc thì bỏ chọn.
- Khách được chuyển đi không còn trong danh sách của Seller cũ (kể cả các dòng cũ hơn của khách đó).
- Owner Gia hạn, Mua lại hoặc Mời lại khách của Seller (kể cả sang Team khác) thì khách thành của Owner, cả dòng "Đã gỡ" ở Team cũ: Seller cũ không còn thấy khách đó.

## Đã có (cụm 2 đợt 7, 2026-12-10)

Nút **Đổi email** trong cột Thao tác (cùng quyền như Gỡ), chỉ hiện khi khách còn bán, chưa hết hạn và chưa chuyển sang dòng khác. Hộp thoại đọc trước số lần đã đổi trong chu kỳ (từ lần bán, gia hạn hoặc mua lại gần nhất) rồi hiện một trong các trường hợp:

- **Đổi ngay:** nhập email mới. Hệ thống mời email mới trước, mời được mới gỡ email cũ. Hạn dùng (đúng tới giờ) và người quản lý giữ nguyên, không tính lượt. Dòng cũ thành "Đã gỡ" lý do "đổi email"; dòng mới hiện ngay.
- **Hết số lần** (Cài đặt, mặc định 2): Seller gửi yêu cầu kèm ghi chú; Owner đồng ý ở `/requests` thì hệ thống tự đổi. Đã có yêu cầu chờ thì hiện email đang xin và giờ tự hủy. Admin bán thử hết số lần: chỉ Owner đổi tiếp. Owner không bị giới hạn.
- **Team đầy:** Seller thấy "Team đã đầy, liên hệ Owner". Owner có nút **Gỡ email cũ rồi đổi**: gỡ email cũ trước, mời email mới sau; mời không được thì mời lại email cũ, cả hai hỏng thì Owner nhận cảnh báo khẩn.
- Email mới trùng email cũ, đã là khách của Team, đang do người khác quản lý, hoặc là email chủ Team: báo ngay trong hộp thoại.
- Kết quả hiện ở dòng và ở khung trên bảng: đã đổi (kèm ChatGPT đã gỡ email cũ, hủy lời mời cũ, hay chưa gỡ được), chưa đổi (lý do), chưa rõ kết quả (bấm lại, không mời trùng).
- Gỡ email cũ trên ChatGPT lỗi: dòng cũ hiện "Gỡ chưa xong", Owner nhận cảnh báo, dọn tự động gỡ lại.
- Một khách đổi quá 3 lần (cả chuỗi) thì Owner nhận cảnh báo ở Tổng quan. Owner đổi email khách của Seller thì khách vẫn của Seller.
- Tính giới hạn 3 lần mỗi phút như các thao tác gọi ChatGPT khác.

## Đã có (cụm 2 đợt 8, 2026-12-10)

- Link **Lịch sử** dưới tên Team của mỗi dòng (bỏ 2026-12-12: nay ở trang chi tiết): mở lịch sử sử dụng của khách ở `/history/customers/[memberId]` (2.5 #11). Đặt ở trang Lịch sử bán hàng thay vì `/customers/[memberId]` như dự kiến cũ, để Seller cũ vẫn mở được khách đã chuyển đi. Chi tiết: `pages/history.md`.

## Bố cục (đợt giao diện, chủ dự án chốt 2026-12-12)

- Bảng gọn, 1 dòng mỗi khách: **Khách** (email, Team ở dòng phụ) · **Hạn dùng** · **Trên ChatGPT** · **Người bán** (Owner, Admin) · nút **⋯**.
- **Hạn dùng** viết theo thời gian còn lại: nhãn "Còn 9 ngày" / "Còn dưới 1 ngày" / "Hết hạn" / "Không thời hạn" / "Đã gỡ", dòng phụ "đến 22/12/2026" (hết hạn: "từ …"; đã gỡ: "gỡ … · bảo lưu …"). Giờ chính xác và lý do gỡ hiện khi rê chuột.
- **Trên ChatGPT** chỉ còn nhãn; giờ kiểm tra lần cuối hiện khi rê chuột. Nút Kiểm tra chuyển vào menu ⋯.
- Nút **⋯** mở menu có icon: Xem chi tiết, Sao chép email, Sao chép nội dung gửi khách, Kiểm tra trên ChatGPT; nhóm bán (Mời lại, Gia hạn, Mua lại, Đổi email); nhóm gỡ màu đỏ (Gỡ khỏi Team, Hủy bảo lưu). Chỉ hiện mục người đọc được làm. Bỏ cột "Liên hệ" (2 nút COPY) và link "Lịch sử" dưới Team. Danh sách dưới form Mời dùng cùng bảng (menu chỉ có xem và sao chép).
- Bấm email mở **trang chi tiết** `/customers/[memberId]`: Hạn dùng, Trên ChatGPT, Người bán (Owner, Admin), Mời lúc; mọi thao tác bày thẳng thành nút có icon, không gói vào menu (chủ dự án chốt 2026-12-12): Sao chép email, Sao chép nội dung, Kiểm tra trên ChatGPT, Mời lại / Gia hạn / Mua lại / Đổi email, và nút đỏ Gỡ khỏi Team / Hủy bảo lưu đẩy sang mép phải; chỉ hiện nút người đọc được làm; 5 hoạt động gần nhất và link "Xem toàn bộ lịch sử". Backend chưa có route đọc 1 khách nên trang đọc lịch sử của khách (kiểm tra quyền, lấy email) rồi lọc danh sách theo email đó.
- Phân trang: backend cố định 50 dòng mỗi trang (`PAGE_SIZE` trong contract).

## Sẽ có

- Cảnh báo Seller chưa khai email quản lý ở trang Người bán (2.2 #5)

Code: `frontend/modules/customers/` (component, Server Action, gọi API). `frontend/app/(app)/customers/page.tsx` chỉ ghép lại.
