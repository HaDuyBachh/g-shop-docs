# Email nhắc hạn (`/email-reminders`, các trang con, `/email-reminders/queue`)

- **Ai dùng:** Owner và Admin. Chỉ Owner sửa mẫu email, đổi giờ gửi và gửi thử. Seller không có menu này; gọi thẳng API thì nhận 403.
- **Đặc tả:** xlsx 6.1. Kế hoạch và quyết định: `trien-khai/2026-12-11-cum-5.md` (đợt 1, 2).
- **Backend:** module `emailReminders`. Quét lúc 00:00 giờ Việt Nam, gửi từ giờ đã đặt, tối đa 500 email mỗi ngày, nghỉ giữa 2 email.
- **Bảng DB:** `email_settings`, `email_templates`, `email_queue` (migration 0021). Gmail của shop: các cột `gmail_*` của `email_settings` (migration 0025).
- **Code giao diện:** `frontend/modules/email-reminders/`, `frontend/api/email-reminders/`. `page.tsx` chỉ ghép lại.
- **Bố cục (2026-12-16, giống `/settings`):** `/email-reminders` là lưới thẻ, mỗi thẻ ghi giá trị đang dùng. Bấm thẻ mở trang riêng để sửa, có link "← Email nhắc hạn" để quay lại.
  - Thẻ "Kết nối Gmail" → `/email-reminders/gmail`: trạng thái, Gmail, người kết nối.
  - Thẻ "Cài đặt gửi" → `/email-reminders/sending`: gửi tự động, mốc nhắc, giờ bắt đầu gửi, tối đa mỗi ngày.
  - Thẻ "Mẫu email" → `/email-reminders/template`: sửa mẫu, xem trước, và ô gửi thử (chỉ Owner).
    Khung xem trước hiện đúng email HTML sẽ gửi, đổi ngay khi gõ: frontend và backend cùng dùng `buildEmail`
    trong contract (`contract/emailReminders/emailHtml.ts`).
  - Thẻ "Hàng chờ" → `/email-reminders/queue`: đang chờ, đã gửi hôm nay, lỗi, còn gửi được hôm nay.
    Không còn 2 tab "Cài đặt / Hàng chờ" (bỏ 2026-12-16).
  - Thẻ dùng chung `SummaryCard`, đầu trang con dùng `BackPageHeader` (cả hai ở `frontend/modules/ui/components/`), giống `/settings`.

## Đã có (cụm 5 đợt 1, 2)

- Bật/tắt gửi tự động, mốc nhắc (mặc định 7 và 2 ngày, tối đa 4 mốc), giờ bắt đầu gửi.
- Mẫu email (chỉ Owner sửa), xem trước với biến `{email}`, `{ngay_het_han}`, `{so_ngay_con_lai}`, `{team}`. Gửi thử tới địa chỉ Owner nhập.
  Từ 2026-12-16 bỏ `{email_quan_ly}`: email chỉ ghi chung là liên hệ người bán (migration 0026).
- Quét thủ công: xếp email nhắc của hôm nay ngay, kể cả khi đang tắt gửi tự động.
- Hàng chờ (`/email-reminders/queue`): lọc, chọn nhiều dòng để Gửi ngay hoặc Hủy (chỉ dòng đang chờ hoặc lỗi), thống kê trong ngày. Trước khi gửi, hệ thống kiểm tra lại khách: đã gia hạn, bị gỡ hoặc đổi email thì tự hủy, kèm lý do.
- Không gửi trùng khi quét 2 lần; khởi động lại giữa lúc gửi thì dòng dở dang thành lỗi, không gửi lại.
- Lần quét hằng ngày bị lỗi (ví dụ DB chập chờn) thì trả lại ngày, lần nhìn sau quét lại; không mất email của ngày đó.
- Email gửi trễ hơn ngày xếp (dời sang hôm sau vì đủ 500, thử lại, "Gửi lại") được dựng lại từ mẫu đang dùng với số ngày còn lại thật. Nội dung trong hàng chờ là nội dung đã gửi.
- Sửa 2026-12-12 (đợt giao diện): chữ "Đã lưu." ở Cài đặt gửi và Mẫu email không còn biến mất ngay sau khi lưu. Hộp "Gửi ngay" ghi số email còn gửi được hôm nay, lấy từ thống kê, thay cho con số 500 ghi cứng.

## Gửi thật qua Gmail (2026-12-16)

- **Cách gửi:** SMTP `smtp.gmail.com:465` với **mật khẩu ứng dụng** của Gmail shop, không dùng đăng nhập Google (OAuth). Chốt 2026-12-16 để làm nhanh. Thư viện `nodemailer`.
- **Kết nối (6.1 #12):** Owner hoặc Admin nhập địa chỉ Gmail và mật khẩu ứng dụng 16 chữ cái ở trang "Kết nối Gmail". Backend đăng nhập thử với Gmail trước, đúng mới lưu.
  - Mật khẩu được mã hóa bằng `TOKEN_ENCRYPTION_KEY`, không hiện lại.
  - Nhật ký chỉ ghi "đã thay đổi" (8.1 #6).
  - Trang hiện Gmail đang dùng, ai kết nối và lúc nào. Có nút đổi Gmail hoặc mật khẩu, và nút ngắt kết nối.
- **Mất kết nối (6.1 #9):** Gmail từ chối đăng nhập khi đang gửi, ví dụ mật khẩu ứng dụng bị xóa hoặc tắt xác minh 2 bước. Khi đó:
  - Email đó trở lại hàng chờ, không tính là một lần thử.
  - Hệ thống ngừng gửi và báo cảnh báo khẩn "Gmail mất kết nối" cho Owner và Admin.
  - Nhập lại mật khẩu thì gửi tiếp.
  - Lỗi khác như mạng hay hết thời gian chờ thì tính là gửi lỗi bình thường: thử lại sau 15 phút, tối đa 3 lần.
- **Nội dung email:** HTML theo kiểu mẫu email của hệ thống cũ, không logo, không tên hệ thống, không tên Owner (chốt 2026-12-16):
  - Nền xám nhạt, thẻ trắng viền xám bo góc.
  - Dải màu chàm (#4f46e5) ở trên cùng, chứa tiêu đề email.
  - Các đoạn văn của mẫu nội dung.
  - Owner viết 2 phần riêng: **phần trên bảng** và **phần dưới bảng** (phần dưới có thể để trống).
  - Giữa 2 phần là bảng hệ thống tự điền, 3 dòng: Email, Ngày hết hạn, Còn lại (số ngày).
  - Trang sửa mẫu ghi rõ mỗi chỗ tự điền và mỗi dòng của bảng kèm ví dụ giá trị (dữ liệu mẫu).
  - DB: `email_templates.text_body` là phần trên, `text_body_below` là phần dưới (migration 0026).
    Mẫu đã lưu trước đó được tách ở chỗ bảng đứng trước đây: 2 đoạn đầu lên trên, phần còn lại xuống dưới.
  - Bản chữ thường (cho hộp thư không hiện HTML): phần trên, rồi "Email: …", "Ngày hết hạn: …", "Còn lại: … ngày", rồi phần dưới.
  - Dòng nhỏ dưới thẻ: "Email này được gửi tự động để nhắc hạn sử dụng."
  - Người gửi chỉ là địa chỉ Gmail, không có tên hiển thị.
  - Dòng trống trong mẫu thành đoạn mới.
- **`MAIL_MODE`** (file `.env` ở gốc workspace):
  - `gmail`: gửi thật, là mặc định của backend và Docker.
  - `fake`: hộp thư giả, chỉ dùng ở dev.
  - `off`: không gửi gì.
  - Production từ chối `fake`.
- **Đã thử ở máy dev 2026-12-16:** sai mật khẩu thì báo lỗi và không lưu; đúng mật khẩu thì kết nối được; gửi thử tới Gmail của shop thì Gmail nhận (có mã thư); nhật ký không chứa mật khẩu.

## Chưa có

- Email báo Owner cho các việc ngoài nhắc hạn (3.1 #10 token sắp hết hạn, 8.2 #2 thiết bị mới, 8.5 #1 mã kiểm tra nhật ký). Hiện chỉ có cảnh báo trên web.
