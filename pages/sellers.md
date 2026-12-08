# Người bán (`/sellers`)

- **Ai dùng:** Chỉ Owner.
- **Đặc tả:** xlsx 4.1; 8.2 #8, #9, #13; 10.1 #5, #12. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/sellers/[userId]`: thông tin, quyền, phiên đăng nhập.
- **Backend:** Module `users`; khóa, đổi mật khẩu, đổi vai trò thì gọi `logoutAll` (tăng `session_version`).
- **Bảng DB:** `users`, `sessions`, `user_backup_codes`.

## Sẽ có

- Tạo Seller, Admin; khóa, mở khóa; đặt lại mật khẩu; đổi vai trò
- Tên hiển thị, email quản lý, quyền xuất Excel
- Bật quyền bán thử 24 giờ cho Admin
- Phiên đăng nhập đang mở và buộc đăng xuất từ xa
- Tắt 2 bước cho người mất điện thoại

Code: `frontend/modules/sellers/` (component, Server Action, gọi API). `frontend/app/(app)/sellers/page.tsx` chỉ ghép lại.
