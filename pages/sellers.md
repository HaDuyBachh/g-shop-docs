# Người bán (`/sellers`)

- **Ai dùng:** Chỉ Owner.
- **Đặc tả:** xlsx 4.1; 8.2 #8, #9, #13; 10.1 #5, #12. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/sellers/setting`: quyền bán thử của Admin, quyền xuất Excel của Seller (đã có). `/sellers/[userId]`: thông tin, phiên đăng nhập (chưa làm).
- **Backend:** Module `users`; khóa, đổi mật khẩu, đổi vai trò thì gọi `logoutAll` (tăng `session_version`).
- **Bảng DB:** `users`, `sessions`, `user_backup_codes`.

## Đã có (cụm 2 đợt 2, 2026-12-09)

- `/sellers/setting`: Owner bật bán thử cho Admin (24 giờ, "Gia hạn 24 giờ" tính lại từ lúc bấm, tắt sớm được) và quyền xuất Excel cho Seller (không hạn). Dữ liệu ở bảng `user_grants`, backend kiểm tra ngay lúc thao tác. Mỗi lần đổi ghi nhật ký `GRANT_GIVEN` / `GRANT_REVOKED`.

## Sẽ có

- Tạo Seller, Admin; khóa, mở khóa; đặt lại mật khẩu; đổi vai trò
- Tên hiển thị, email quản lý
- Phiên đăng nhập đang mở và buộc đăng xuất từ xa
- Tắt 2 bước cho người mất điện thoại

Code: `frontend/modules/sellers/` (component, Server Action, gọi API). `frontend/app/(app)/sellers/page.tsx` chỉ ghép lại.
