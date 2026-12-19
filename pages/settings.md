# Cài đặt (`/settings`)

- **Ai dùng:** Owner, Admin: phần kỹ thuật. Phần kinh doanh, proxy, sao lưu: chỉ Owner.
- **Đặc tả:** xlsx 7.1; 2.1 #2; 2.2; 2.4; 3.3; 9.1; 10.1. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/settings/proxy` (Kết nối ChatGPT; chỉ Owner đổi proxy, cần mã Google Authenticator), `/settings/cleanup`, `/settings/limits`, `/settings/sales`, `/settings/copy-template`, `/settings/backup` (chỉ Owner: tình trạng, lịch sử, "Sao lưu ngay", khóa sao lưu).
- **Backend:** Module `settings`; proxy ở module `proxy`; dọn tự động ở module `seats`, chạy trong cùng process với API (chỉ một process).
- **Bảng DB:** `app_settings` (cột `cleanup_*`, `chatgpt_blocked_*`, `max_email_changes`; giới hạn kiểm tra trong `rate_limits`); `chatgpt_proxy` (0020); `backup_keys` (0027).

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

## Đã có (cụm 4, 2026-12-11)

- **`/settings/proxy`** (nút "Proxy" ở trang Cài đặt): proxy đang dùng (chỉ host:port, không bao giờ hiện mật khẩu), trạng thái Hoạt động / Lỗi / Bị chặn và từ lúc nào, ai đổi gần nhất. Owner và Admin xem; Seller không vào được.
- **Đổi proxy** (chỉ Owner): nhập proxy mới và mã Google Authenticator. Hệ thống thử kết nối qua proxy mới trước, không được thì giữ proxy cũ. Sai mã nhiều lần thì khóa đổi proxy 15 phút và báo Owner. Áp dụng ngay, không cần khởi động lại. Ở máy dev (chế độ fake) chỉ thử tới `chatgpt-fake`, lời gọi ChatGPT giả không đi qua proxy.
- Proxy lỗi khi đang chạy thì trạng thái thành "Lỗi" và có cảnh báo trên Tổng quan; gọi được lại thì về "Hoạt động".

## Bố cục (đợt giao diện, chủ dự án chốt 2026-12-12)

- `/settings` chỉ để xem: mỗi khối là một thẻ, hiện giá trị đang dùng. Bấm thẻ thì mở màn riêng để sửa. Thẻ của mục chỉ Owner đổi thì Admin thấy chữ "Xem", vào màn riêng thấy ô bị khóa.
- Các thẻ:
  - Kết nối ChatGPT (`/settings/proxy`): trạng thái chặn, server đang gọi, proxy.
  - Dọn tự động (`/settings/cleanup`).
  - Giới hạn thao tác (`/settings/limits`).
  - Bán hàng (`/settings/sales`): mốc sắp hết hạn, số lần đổi email.
  - Mẫu COPY NỘI DUNG (`/settings/copy-template`).
  - Sao lưu (`/settings/backup`, chỉ Owner thấy): bản gần nhất, Google Drive, khóa mã hóa.
- Mỗi màn chỉ gửi các trường của nó (PATCH từng phần). Các trường còn lại không bị đổi.

## Sao lưu `/settings/backup`: tình trạng, lịch sử (2026-12-19)

- **Tình trạng:** bản tốt gần nhất (nhãn đỏ khi quá 2 ngày), kết quả gửi Drive, số file chưa gửi, số file mất trên Drive, dung lượng Drive.
- **Sao lưu ngay:** backend ghi một dòng `requested` vào `backup_runs`; dịch vụ `backup` xem mỗi 10 giây rồi chạy.
  Đang có lần chạy thì nút tắt (API trả `BACKUP_ALREADY_RUNNING`); trang tự tải lại mỗi 3 giây. Quá 1 phút chưa nhận lệnh thì báo kiểm tra dịch vụ. Nhật ký `BACKUP_REQUESTED`.
- **Lịch sử:** mọi lần chạy, mới nhất trước, trang ở `?page=`.
- **Cảnh báo** (trang Tổng quan, Owner và Admin; backend kiểm mỗi phút): `backup_failed`, `backup_upload_failed`, `backup_overdue` (quá 2 ngày), `backup_drive_almost_full` (trên 80%), `backup_no_key` (đã gửi lên Drive nhưng chưa mã hóa), `backup_files_missing`, `backup_log_damaged` (file log ngày bị hỏng, nêu tên file). Bấm "Đã xem" thì cùng một sự việc không báo lại (bảng `backup_alert_state`).

## Khóa sao lưu `/settings/backup` (2026-12-17)

- Chỉ Owner. Admin mở link thì về `/dashboard`.
- **Khóa mã hóa:** mỗi lúc một khóa, không có khóa dự phòng (2026-12-19). Mỗi khóa một thư mục trên Drive
  (`khoa-<số>-<ngày tạo>`); chưa có khóa thì `chua-ma-hoa`, file không mã hóa.
- Lưu khóa mới thì hệ thống tự chạy sao lưu và gửi lại toàn bộ vào thư mục mới.
- **Thư mục cũ trên Drive** (chỉ hiện khi có): "Xóa được" khi mọi file đã có ở thư mục của khóa đang dùng. Hệ thống
  không tự xóa gì trên Drive.
- Tạo khóa: trình duyệt tự tạo cặp khóa age, hiện khóa riêng một lần, bắt tải file
  `khoa-sao-luu-<ngày>.txt`, tích ô "đã cất 2 nơi", gõ lại 6 ký tự cuối.
  Server chỉ nhận khóa công khai.
- "Dùng khóa có sẵn": dán khóa `age1...` tự tạo bằng `age-keygen`.
- Đổi khóa: cần mã Google Authenticator. Owner chưa bật thì trang báo và ẩn nút.
  Tạm thời: khi `.env` có `TOTP_SETUP_REQUIRED=false` mà Owner chưa bật Google Authenticator thì không hỏi mã
  (nhật ký ghi `codeChecked: false`). Owner đã bật thì vẫn hỏi mã.
- Sai mã 5 lần trong 15 phút thì khóa thao tác, cảnh báo đỏ `backup_key_change_locked`.
- Mỗi lần đổi: nhật ký `BACKUP_KEY_CHANGED`, cảnh báo `backup_key_changed`.
- Chi tiết thiết kế: `trien-khai/2026-12-15-sao-luu-hang-ngay.md` mục 4.

Code: `frontend/modules/settings/` (component), `frontend/api/settings/` (Server Action, gọi API). `frontend/app/(app)/settings/page.tsx` chỉ ghép lại.
