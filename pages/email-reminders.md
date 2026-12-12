# Email nhắc hạn (`/email-reminders`, `/email-reminders/queue`)

- **Ai dùng:** Owner và Admin. Chỉ Owner sửa mẫu email, đổi giờ gửi và gửi thử. Seller không có menu này; gọi thẳng API thì nhận 403.
- **Đặc tả:** xlsx 6.1. Kế hoạch và quyết định: `trien-khai/2026-12-11-cum-5.md` (đợt 1, 2).
- **Backend:** module `emailReminders`. Quét lúc 00:00 giờ Việt Nam, gửi từ giờ đã đặt, tối đa 500 email mỗi ngày, nghỉ giữa 2 email.
- **Bảng DB:** `email_settings`, `email_templates`, `email_queue` (migration 0021).
- **Code giao diện:** `frontend/modules/email-reminders/`, `frontend/api/email-reminders/`. `page.tsx` chỉ ghép lại.

## Đã có (cụm 5 đợt 1, 2)

- Bật/tắt gửi tự động, mốc nhắc (mặc định 7 và 2 ngày, tối đa 4 mốc), giờ bắt đầu gửi.
- Mẫu email (chỉ Owner sửa), xem trước với biến `{email}`, `{ngay_het_han}`, `{so_ngay_con_lai}`, `{email_quan_ly}`, `{team}`. Gửi thử tới địa chỉ Owner nhập.
- Quét thủ công: xếp email nhắc của hôm nay ngay, kể cả khi đang tắt gửi tự động.
- Hàng chờ (`/email-reminders/queue`): lọc, chọn nhiều dòng để Gửi ngay hoặc Hủy (chỉ dòng đang chờ hoặc lỗi), thống kê trong ngày. Trước khi gửi, hệ thống kiểm tra lại khách: đã gia hạn, bị gỡ hoặc đổi email thì tự hủy, kèm lý do.
- Không gửi trùng khi quét 2 lần; khởi động lại giữa lúc gửi thì dòng dở dang thành lỗi, không gửi lại.
- Lần quét hằng ngày bị lỗi (ví dụ DB chập chờn) thì trả lại ngày, lần nhìn sau quét lại; không mất email của ngày đó.
- Email gửi trễ hơn ngày xếp (dời sang hôm sau vì đủ 500, thử lại, "Gửi lại") được dựng lại từ mẫu đang dùng với số ngày còn lại thật. Nội dung trong hàng chờ là nội dung đã gửi.
- Sửa 2026-12-12 (đợt giao diện): chữ "Đã lưu." ở Cài đặt gửi và Mẫu email không còn biến mất ngay sau khi lưu. Hộp "Gửi ngay" ghi số email còn gửi được hôm nay, lấy từ thống kê, thay cho con số 500 ghi cứng.

## Chưa có

- Kết nối Gmail của shop: hiện gửi bằng hộp thư giả (`MAIL_MODE=fake`, không có gì ra ngoài). Production để `MAIL_MODE=off`, email nằm chờ đến khi có Gmail.
