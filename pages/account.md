# Tài khoản của tôi (`/account`)

- **Ai dùng:** Mọi vai trò. Mở từ menu người dùng, không nằm ở thanh bên.
- **Đặc tả:** xlsx 8.2 #9–#12; 4.1 #5. Bước nhập mã khi đăng nhập ở `frontend/modules/auth`; màn hình bắt đổi mật khẩu và cài 2 bước ở `/setup`. (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có. `/setup` (ngoài khung trang) dùng chung component với trang này.
- **Backend:** Module `auth`: `/auth/v1/account`, đổi mật khẩu, TOTP, mã dự phòng, `logoutAll`.
- **Bảng DB:** `users`, `user_backup_codes`, `sessions`, `security_failures`.

## Đã có (cụm 4, 2026-12-11)

- **Đổi mật khẩu:** nhập mật khẩu cũ, mật khẩu mới hai lần. Mọi nơi khác đang đăng nhập bị đăng xuất, máy này giữ phiên. Sai mật khẩu cũ nhiều lần thì khóa đổi mật khẩu 15 phút.
- **Đăng nhập 2 bước (Google Authenticator):** quét mã QR hoặc gõ secret, nhập mã 6 số để bật. Owner và Admin bật xong thì nhận 10 mã dự phòng, chỉ hiện **một lần** (chép hoặc ghi lại). Tạo bộ mã mới thì bộ cũ hết hiệu lực. Seller **không có mã dự phòng** (Owner chốt 2026-12-11): mất điện thoại thì nhờ Owner tắt 2 bước ở `/sellers`. Owner và Admin không tắt được; Seller tự tắt được (cần mã).
- **Đăng xuất khỏi mọi nơi**, kể cả máy này.
- **`/setup`:** tài khoản mới hoặc vừa bị Owner đặt lại mật khẩu phải đổi mật khẩu trước; Owner, Admin chưa cài 2 bước phải cài trước. Chưa xong thì mọi trang khác đưa về đây.

Code: `frontend/modules/account/` (component), `frontend/api/account/` (Server Action, gọi API). `frontend/app/(app)/account/page.tsx` và `frontend/app/setup/page.tsx` chỉ ghép lại.
