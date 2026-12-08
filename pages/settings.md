# Cài đặt (`/settings`)

- **Ai dùng:** Owner, Admin: phần kỹ thuật. Phần kinh doanh, proxy, sao lưu: chỉ Owner.
- **Đặc tả:** xlsx 7.1; 2.1 #2; 2.2; 2.4; 3.3; 9.1; 10.1. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/settings/proxy` (chỉ Owner đổi, cần mã Google Authenticator), `/settings/backups` (chỉ Owner).
- **Backend:** Module `settings`; dọn tự động chạy ở worker riêng.
- **Bảng DB:** `app_settings`; chưa có migration: `backups`.

## Sẽ có

- Dọn tự động: bật/tắt, chu kỳ, chế độ "Chỉ báo, không gỡ người lạ", chạy ngay cho 1 Team
- Mốc "sắp hết hạn" và mẫu COPY NỘI DUNG (chỉ Owner)
- Giới hạn số lần thao tác của Seller, Admin; số lần đổi email mỗi chu kỳ
- Proxy kết nối ChatGPT: trạng thái (Hoạt động, Lỗi, Bị chặn) cho Owner và Admin xem; đổi proxy chỉ Owner, cần mã Google Authenticator
- Sao lưu lên Google Drive (chỉ Owner)

Code: `frontend/modules/settings/` (component, Server Action, gọi API). `frontend/app/(app)/settings/page.tsx` chỉ ghép lại.
