# Nhật ký hệ thống (`/logs`)

- **Ai dùng:** Owner, Admin (chỉ xem, không ai sửa hay xóa được).
- **Đặc tả:** xlsx 8.1–8.5. Docs `11` §8. (`zz_bach_docs/claude-docs/`)
- **Route con:** Có thể tách tab: thao tác, đăng nhập, người ngoài hệ thống.
- **Backend:** Module `logs`; nhật ký thao tác có hash chain, nhật ký truy cập để bảng riêng.
- **Bảng DB:** `audit_log`, `access_log`, `login_events`; chưa có migration: `stranger_sightings`.

## Sẽ có

- Nhật ký thao tác: lọc theo ngày, người làm, loại, Team, email, kết quả, IP
- Truy vết theo email hoặc theo tài khoản
- Nhật ký đăng nhập, thiết bị mới, sai mật khẩu
- Bộ lọc nhanh dấu hiệu bất thường; bộ lọc hoạt động của Admin
- Xuất Excel theo bộ lọc

Code: `frontend/modules/logs/` (component, Server Action, gọi API). `frontend/app/(app)/logs/page.tsx` chỉ ghép lại.
