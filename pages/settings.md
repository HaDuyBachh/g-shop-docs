# Cài đặt (`/settings`)

- **Ai dùng:** Owner, Admin: phần kỹ thuật. Phần kinh doanh, proxy, sao lưu: chỉ Owner.
- **Đặc tả:** xlsx 7.1; 2.1 #2; 2.2; 2.4; 3.3; 9.1; 10.1. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/settings/proxy` (chỉ Owner đổi, cần mã Google Authenticator), `/settings/backups` (chỉ Owner).
- **Backend:** Module `settings`; dọn tự động ở module `seats`, chạy trong cùng process với API (chỉ một process).
- **Bảng DB:** `app_settings` (cột `cleanup_*`, `chatgpt_blocked_*`; giới hạn kiểm tra trong `rate_limits`); chưa có migration: `backups`.

## Đã có (cụm 1, 2026-12-08)

- **Kết nối ChatGPT**: Không bị chặn / Bị chặn đến giờ nào (7.1 #12, 3.3 #8), đang dùng server giả hay ChatGPT thật, proxy (chỉ host:port).
- **Dọn tự động**: bật/tắt (mặc định tắt; trên server thật chỉ bật khi khách thật đã có trong hệ thống), "Chỉ báo, không gỡ người lạ", chu kỳ 10–1440 phút, lượt gần nhất. Chạy ngay cho 1 Team: nút "Dọn ngay" ở trang Team.
- **Giới hạn kiểm tra của Admin** (2.6 #6): phút, 0 = không giới hạn. Chỉ Owner đổi; Admin thấy ô bị khóa.
- Mỗi lần lưu ghi nhật ký `SETTINGS_UPDATED` (cũ → mới).

## Sẽ có

- Mốc "sắp hết hạn" và mẫu COPY NỘI DUNG (chỉ Owner)
- Giới hạn số lần thao tác của Seller, Admin; số lần đổi email mỗi chu kỳ
- Proxy kết nối ChatGPT: trạng thái (Hoạt động, Lỗi, Bị chặn) cho Owner và Admin xem; đổi proxy chỉ Owner, cần mã Google Authenticator
- Sao lưu lên Google Drive (chỉ Owner)

Code: `frontend/modules/settings/` (component, Server Action, gọi API). `frontend/app/(app)/settings/page.tsx` chỉ ghép lại.
