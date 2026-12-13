# Người bán (`/sellers`)

- **Ai dùng:** Chỉ Owner.
- **Đặc tả:** xlsx 4.1; 2.2 #5; 8.2 #8, #9, #13; 10.1 #5, #12. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/sellers/setting`: quyền bán thử của Admin, quyền xuất Excel của Seller. `/sellers/[userId]`: thông tin, nút khóa / đặt lại mật khẩu / tắt 2 bước, phiên đang mở.
- **Backend:** Module `users` (`/users/v1/users`); khóa, đặt lại mật khẩu, tắt 2 bước thì đăng xuất mọi phiên của người đó.
- **Bảng DB:** `users`, `sessions`, `user_backup_codes`, `user_grants`.

## Đã có (cụm 2 đợt 2, 2026-12-09)

- `/sellers/setting`: Owner bật bán thử cho Admin (24 giờ, "Gia hạn 24 giờ" tính lại từ lúc bấm, tắt sớm được) và quyền xuất Excel cho Seller (không hạn). Dữ liệu ở bảng `user_grants`, backend kiểm tra ngay lúc thao tác. Mỗi lần đổi ghi nhật ký `GRANT_GIVEN` / `GRANT_REVOKED`.

## Đã có (cụm 4, 2026-12-11)

- **Danh sách mọi tài khoản:** tài khoản, tên hiển thị, vai trò, email quản lý (Seller chưa có thì hiện "Chưa có", vì cột email quản lý ở danh sách khách sẽ trống), đăng nhập 2 bước, trạng thái (Hoạt động / Đã khóa / Chờ đổi mật khẩu / Chờ cài 2 bước), số phiên đang mở, lần đăng nhập gần nhất.
- **Tạo tài khoản** Seller hoặc Admin: Owner gõ mật khẩu ban đầu (hai lần) và gửi cho người đó; lần đăng nhập đầu họ phải đổi mật khẩu, Admin còn phải cài Google Authenticator. Không tạo được Owner khác.
- **`/sellers/[userId]`:** sửa tên hiển thị và email quản lý (tên đăng nhập không đổi), khóa / mở khóa (khóa thì đăng xuất ngay), đặt lại mật khẩu (Owner gõ mật khẩu mới; người đó bị đăng xuất và phải đổi lại), tắt đăng nhập 2 bước cho người mất điện thoại, danh sách phiên đang mở (thiết bị, IP, "Thiết bị mới") với nút đăng xuất từng phiên hoặc mọi phiên. Trên trang của chính Owner, phiên đang dùng có nhãn "Máy này", không có nút đăng xuất; đăng xuất mọi nơi thì làm ở `/account`.
- Tài khoản Owner chỉ xem, không có nút. Owner không tự khóa mình.
- **Không có đổi vai trò** (Owner chốt 2026-12-11): cần vai trò khác thì tạo tài khoản mới.

Code: `frontend/modules/sellers/` (component), `frontend/api/sellers/` (Server Action, gọi API). `frontend/app/(app)/sellers/page.tsx` và `[userId]/page.tsx` chỉ ghép lại.

## Bố cục (đợt giao diện, 2026-12-12)

- `/sellers/[userId]`: khung Tài khoản và Hồ sơ nằm cạnh nhau (một cột khi ≤1100px), Phiên đang mở rộng hết bên dưới.
- Không khung nào giới hạn chiều rộng nữa.
