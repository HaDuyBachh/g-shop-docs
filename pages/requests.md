# Yêu cầu duyệt (`/requests`)

- **Ai dùng:** Owner: duyệt hoặc từ chối mọi yêu cầu. Admin: xem mọi yêu cầu, không duyệt (10.1 #6). Seller: gửi và theo dõi yêu cầu của mình (menu ghi "Yêu cầu của tôi").
- **Đặc tả:** xlsx 4.2 (chuyển quyền), 2.4 #12 (đổi email quá số lần), 5.2 #6 (Admin xin xem kết toán); 10.1 #6. Docs `11` §2. (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có. Tab trên URL: `?status=closed` (Đã xử lý), mặc định Đang chờ.
- **Backend:** Module `requests` (yêu cầu và chuyển quyền, gửi thông báo qua module `notifications`). Duyệt đổi email gọi job Đổi email của module `invites`.
- **Bảng DB:** `approval_requests` (một bảng cho cả 3 loại, migration 0012), `user_notifications`, `member_events` (`owner_changed` kèm `request_id`).

## Quyết định (2026-12-09, cụm 2 đợt 6)

- Admin xem **mọi** yêu cầu như Owner (kể cả các chỗ sẽ được chuyển), không có nút nào. Menu của Admin ghi "Yêu cầu duyệt" (trước ghi "Yêu cầu của tôi"). *Tự chốt, cần chủ dự án xem lại.*
- Owner duyệt thì chuyển cả các dòng cũ hơn của khách đó (dòng trước khi đổi Team hoặc đổi email), để Seller cũ không còn thấy khách trong danh sách Khách hàng và tra cứu không còn báo "có người quản lý". *Tự chốt.*
- Người gửi rút được yêu cầu đang chờ (trạng thái "Đã rút"), rồi gửi lại được. *Tự chốt, xlsx không nói.*
- Người xin bị khóa tài khoản sau khi gửi: Owner không đồng ý được, chỉ từ chối. *Tự chốt.*

## Đã có (cụm 2 đợt 6, 2026-12-09)

- **Seller:** ô gửi yêu cầu ở đầu trang (email khách + ghi chú). Cũng gửi được từ kết quả tra cứu và kết quả mời ở `/invite` (nút "Xin chuyển quyền"). Không ai khác quản lý email thì báo không cần xin; email đã có yêu cầu chờ thì báo "Email này đang chờ Owner duyệt" (4.2 #7). Seller không thấy tên người đang quản lý hay thông tin khác của khách.
- **Owner** (4.2 #4–#6): mỗi yêu cầu một thẻ: email, người xin, giờ gửi, giờ tự hủy, ghi chú; bảng các chỗ của email (Team, người đang quản lý, hạn dùng), mặc định chọn hết, bỏ chọn được. **Đồng ý chuyển N chỗ** (kèm ghi chú) hoặc **Từ chối** (lý do không bắt buộc). Không còn chỗ nào để chuyển thì chỉ có Từ chối.
- Lượt đã bán trước đó vẫn của người bán cũ (không đổi `sales`).
- Yêu cầu quá 7 ngày chưa duyệt thì tự hủy khi có người mở trang hoặc mở thông báo (không có job); người xin nhận thông báo và gửi lại được (4.2 #8).
- Tab **Đang chờ** (kèm số) và **Đã xử lý** (Đã đồng ý, Bị từ chối, Tự hủy, Đã rút; kèm người duyệt, giờ, lý do).
- Đang có Gỡ, Mời lại, Gia hạn, Mua lại của một chỗ được chọn thì báo chờ xong, không chuyển gì.
- Mọi lần gửi, duyệt, từ chối, rút, tự hủy đều ghi nhật ký.

## Đã có (cụm 2 đợt 7, 2026-12-10): yêu cầu đổi email quá số lần

- Seller gửi từ hộp thoại Đổi email ở `/customers` khi khách đã đổi hết số lần của chu kỳ (2.4 #12). Mỗi khách 1 yêu cầu chờ; tự hủy sau 7 ngày như yêu cầu chuyển quyền. *Tự chốt.*
- Thẻ yêu cầu: email cũ → email mới, Team, người bán (Owner, Admin), người xin, ghi chú.
- **Owner:** **Đồng ý đổi** thì hệ thống đổi ngay (chạy với quyền Owner, khách vẫn của Seller), thẻ hiện tiến độ rồi kết quả. Team đang đầy thì nút thành **Gỡ email cũ rồi đổi**. Khách đã thay đổi (gỡ, hết hạn, đã đổi) thì chỉ còn Từ chối.
- Yêu cầu chỉ thành "Đã đồng ý" khi đổi xong; đổi không được thì yêu cầu vẫn chờ, Owner bấm lại hoặc Từ chối. *Tự chốt.*
- Người xin nhận thông báo khi được đồng ý (bấm vào mở khách với email mới), bị từ chối (kèm lý do) hoặc tự hủy.
- Admin chỉ xem; Admin bán thử không gửi được yêu cầu này. *Tự chốt.*

## Chưa làm

- Yêu cầu xem kết toán của Admin (cùng kết toán).
- Số yêu cầu đang chờ trên menu cho Owner (hiện chỉ thấy khi mở trang).

Code: `frontend/modules/requests/` (component, Server Action, gọi API). `frontend/app/(app)/requests/page.tsx` chỉ ghép lại.
