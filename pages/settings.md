# Cài đặt (`/settings`)

- **Ai dùng:** Owner, Admin: phần kỹ thuật. Phần kinh doanh, proxy, sao lưu: chỉ Owner.
- **Đặc tả:** xlsx 7.1; 2.1 #2; 2.2; 2.4; 3.3; 9.1; 10.1. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/settings/proxy` (chỉ Owner đổi, cần mã Google Authenticator), `/settings/backups` (chỉ Owner).
- **Backend:** Module `settings`; dọn tự động ở module `seats`, chạy trong cùng process với API (chỉ một process).
- **Bảng DB:** `app_settings` (cột `cleanup_*`, `chatgpt_blocked_*`, `max_email_changes`; giới hạn kiểm tra trong `rate_limits`); chưa có migration: `backups`.

## Đã có (cụm 1, 2026-12-08)

- **Kết nối ChatGPT**: Không bị chặn / Bị chặn đến giờ nào (7.1 #12, 3.3 #8), đang dùng server giả hay ChatGPT thật, proxy (chỉ host:port).
- **Dọn tự động**: bật/tắt (mặc định tắt; trên server thật chỉ bật khi khách thật đã có trong hệ thống), "Chỉ báo, không gỡ người lạ", chu kỳ 10–1440 phút, lượt gần nhất. Chạy ngay cho 1 Team: nút "Dọn ngay" ở trang Team.
- **Giới hạn kiểm tra của Admin** (2.6 #6): phút, 0 = không giới hạn. Chỉ Owner đổi; Admin thấy ô bị khóa.
- Mỗi lần lưu ghi nhật ký `SETTINGS_UPDATED` (cũ → mới).

## Đã có (cụm 2 đợt 1, 2026-12-09)

- **Giới hạn thao tác gọi ChatGPT** của Seller/Admin (10.1 #15): lần mỗi phút, mặc định 3, 0 = không giới hạn. Chỉ Owner đổi. Owner không bị giới hạn.
- **Mục "Kinh doanh"**: mốc "Sắp hết hạn" (2.1 #2), mặc định 7 ngày, 1–90. Chỉ Owner đổi; Admin thấy ô bị khóa.

## Đã có (cụm 2 đợt 3, 2026-12-09)

- **Mẫu COPY NỘI DUNG** (2.2, 10.1 #9) trong mục "Kinh doanh": tối đa 5.000 ký tự, chỉ Owner sửa, mọi người bán dùng ngay sau khi lưu. Chỗ tự điền: `{email}`, `{team}`, `{ngay_het_han}`, `{so_ngay_con_lai}`, `{email_quan_ly}`. Để trống = chưa có mẫu.

## Đã có (cụm 2 đợt 7, 2026-12-10)

- **Số lần đổi email mỗi khách trong một chu kỳ** (2.4 #12) trong mục "Kinh doanh": mặc định 2, từ 0 đến 20. Chu kỳ tính lại từ lần bán, gia hạn hoặc mua lại gần nhất. Quá số này Seller phải gửi yêu cầu cho Owner duyệt; 0 = lần nào cũng cần duyệt. Owner không bị giới hạn. Chỉ Owner đổi; Admin thấy ô bị khóa.

## Sẽ có

- Proxy kết nối ChatGPT: trạng thái (Hoạt động, Lỗi, Bị chặn) cho Owner và Admin xem; đổi proxy chỉ Owner, cần mã Google Authenticator
- Sao lưu lên Google Drive (chỉ Owner)

Code: `frontend/modules/settings/` (component, Server Action, gọi API). `frontend/app/(app)/settings/page.tsx` chỉ ghép lại.
