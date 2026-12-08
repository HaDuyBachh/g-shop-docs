# Email nhắc hạn (`/email-reminders`)

- **Ai dùng:** Owner, Admin: phần kỹ thuật. Soạn mẫu email: chỉ Owner. Seller không có menu này.
- **Đặc tả:** xlsx 6.1. Docs `11` §10, `04` §9. (`zz_bach_docs/claude-docs/`)
- **Route con:** Có thể tách tab: cấu hình, mẫu email, hàng chờ.
- **Backend:** Module `email`; worker quét lúc 0h, gửi từ 8h, tối đa 500 email/ngày.
- **Bảng DB:** `email_settings`, `email_templates`, `email_queue`, `email_events`.

## Sẽ có

- Kết nối Gmail của shop
- Mốc nhắc (mặc định 7 và 2 ngày, tối đa 4 mốc) và giờ gửi
- Mẫu email (chỉ Owner sửa), xem trước, gửi thử
- Hàng chờ: lọc, Gửi ngay, Hủy; thống kê trong ngày
- Quét thủ công

Code: `frontend/modules/email-reminders/` (component, Server Action, gọi API). `frontend/app/(app)/email-reminders/page.tsx` chỉ ghép lại.
