# Tài khoản của tôi (`/account`)

- **Ai dùng:** Mọi vai trò. Mở từ menu người dùng, không nằm ở thanh bên.
- **Đặc tả:** xlsx 8.2 #9–#12; 4.1 #5. Bước nhập mã khi đăng nhập và bắt đổi mật khẩu nằm ở `frontend/modules/auth`. (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có.
- **Backend:** Module `auth` (đã có `logoutAll`); thêm đổi mật khẩu, TOTP, mã dự phòng.
- **Bảng DB:** `users`, `user_backup_codes`, `sessions`.

## Sẽ có

- Đổi mật khẩu (mọi phiên cũ bị đăng xuất)
- Bật Google Authenticator và 10 mã dự phòng (bắt buộc với Owner, Admin)
- Đăng xuất khỏi mọi thiết bị

Code: `frontend/modules/account/` (component, Server Action, gọi API). `frontend/app/(app)/account/page.tsx` chỉ ghép lại.
