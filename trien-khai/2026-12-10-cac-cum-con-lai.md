# Các cụm còn lại: cụm 3 → cụm 6 (thiết kế 2026-12-10)

> Kế hoạch, **chưa làm**. Làm tới cụm nào thì tách cụm đó ra file riêng `trien-khai/<ngày>-cum-N.md` giống cụm 2.
> **Phạm vi: chỉ những gì có trong `claude-docs/Danh-sach-tinh-nang.xlsx`.** Không thêm tính năng ngoài sheet. Việc nào sheet không nói rõ thì ghi vào mục "Cần Owner chốt" của cụm đó, không tự đặt ra.
> Nguồn: đã đọc lại sheet 3, 4, 5, 6, 8, 9, 10, 11, 12 và đối chiếu với `../tinh-nang.md` (cụm 1, cụm 2 đã xong).

## 1. Tổng quan

| Cụm | Nội dung | xlsx | Vì sao ở thứ tự này |
|---|---|---|---|
| 3 | **Kết toán** | 5.1 #16 #17, 5.2, 5.3, 5.4 | Lượt bán đã ghi đủ từ cụm 2; là căn cứ tính tiền, nhiều dòng nghiệm thu nhất (11 #2–15, #21) |
| 4 | **Tài khoản, Seller, Proxy** | 4.1, 2.2 #5, 8.2, 3.3 | Không cần dịch vụ ngoài. TOTP phải có trước đổi proxy (3.3 #1) |
| 5 | **Nhắc hạn, hàng chờ, Lịch sử hệ thống, bảo vệ nhật ký** | 6.1 (trừ kết nối Gmail), 8.1 (phần xem), 8.4, 8.5 | Chưa dùng Gmail: nhắc hạn làm đủ, chưa gửi thật. Trang nhật ký cần đủ các thao tác đã ghi từ cụm 1–4 |
| 6 | **Sao lưu, chuyển dữ liệu, chạy thật** | 9.1, 9.2, 5.5, 12, 11 | Làm cuối: cần server mới và mọi tính năng đã xong để nghiệm thu |

Việc ngoài sheet đã có trong ghi chú cũ, **bỏ khỏi kế hoạch**: số khách sắp hết hạn và số lượt chưa kết toán ở Tổng quan (`tinh-nang.md` §4.13). Tổng quan chỉ thêm các cảnh báo sheet có nói.

Luật chung của cụm 1, cụm 2 vẫn áp dụng: `cum-2.md` §2 (khóa, giới hạn bấm, quyền, nhật ký), `.standards/backend.md`. Mỗi module mới tự kiểm tra quyền theo 10.1; gọi ngoài quyền thì 403, ghi "Bị từ chối quyền", cảnh báo Owner (10.1 #14).

## 2. Cụm 3: Kết toán (`/settlements`)

Bảng đã có từ migration 0004: `sales` (chỉ thêm), `sale_adjustments` (chỉ thêm), `settlement_periods`, `settlement_period_items`. Số liệu **chỉ đọc từ `sales` và `sale_adjustments`**, không đếm từ `members`.

| Đợt | Nội dung | xlsx |
|---|---|---|
| 1 | Bảng kết toán theo người bán: mỗi Seller (và Owner) một dòng với tổng ngày, số lượt chưa kết toán, số kỳ đã đóng, trạng thái kỳ hiện tại. Trang chi tiết từng lượt chưa kết toán (mã lượt, loại, email lúc ADD, Team, hạn, trạng thái khách, ai gỡ / đổi email lấy từ `member_events`). Seller chỉ thấy của mình, cùng một nguồn số liệu. Lượt "Thử nghiệm" không tính | 5.1 #5 #9 #15 #18, 5.2 #1–3, #5, 10.1 #7 |
| 2 | Dòng điều chỉnh (chỉ Owner, bắt buộc lý do, ghi nhật ký; lượt đã đóng kỳ thì vào kỳ đóng kế tiếp). Xác nhận lại khi tự nhập trên 365 ngày ở Mời, Gia hạn, Mua lại | 5.1 #16 #17 |
| 3 | Đóng kỳ: màn hình xác nhận, chốt đúng danh sách đã hiện, mã `KY0001`, bấm 2 lần chỉ lần đầu được. Mở lại kỳ gần nhất (bắt buộc lý do, "Đã hủy do mở lại"), đánh dấu / bỏ đánh dấu "Đã thanh toán" | 5.3 #1–14 |
| 4 | Lịch sử kỳ, xuất Excel kỳ (`Seller1_KetToan_KY0001.xlsx`, kỳ đang mở ghi "TẠM TÍNH – chưa chốt", cột email hiện tại), thống kê theo tháng (giờ Việt Nam, cả số ngày tính vào tháng bán) và xuất Excel tháng. Seller tự xuất khi Owner bật (quyền `seller_export` đã có) | 5.2 #4, 5.4 #1–5 |
| 5 | Admin xin xem kết toán: gửi yêu cầu (`approval_requests` loại `admin_billing_view` đã có), Owner duyệt, xem 24 giờ, chỉ xem, không xuất; mọi lần xem ghi nhật ký | 5.2 #6 |

Migration dự kiến: chỉ nếu cần thêm cột cho kỳ hoặc chỉ mục; bảng chính đã có.

**Cần Owner chốt:**
- Xuất Excel dùng `.xlsx` thật (sheet ghi tên file `.xlsx`; trang Khách hàng ở cụm 2 đang xuất CSV).
- Owner bán hàng: kỳ của Owner có cần đóng không, hay chỉ để thống kê (5.2 #5 chỉ nói "dòng riêng").
- Ngày bắt đầu kỳ: lấy lúc đóng kỳ trước, hay lượt sớm nhất trong kỳ (5.3 nói thời điểm chỉ để hiển thị).

## 3. Cụm 4: Tài khoản, Seller, Proxy

Cột đã có trong `users`: `manage_email`, `session_version`, `must_change_password`, `totp_secret_enc`, `totp_enabled_at`, `locked_at`; bảng `user_backup_codes`, `login_events`, `sessions`.

| Đợt | Nội dung | xlsx |
|---|---|---|
| 1 | Đổi mật khẩu của chính mình (đăng xuất mọi phiên khác). Bắt đổi mật khẩu khi `must_change_password`. Owner xem phiên đang mở của mọi tài khoản và buộc đăng xuất | 8.2 #8 #9 |
| 2 | Quản lý Seller `/sellers`: tạo (trùng tên đăng nhập báo lỗi), sửa tên hiển thị / email quản lý, khóa / mở khóa (khóa thì đăng xuất mọi phiên, khách vẫn dùng bình thường), đặt lại mật khẩu (bắt đổi ở lần sau), đổi vai trò, tạo Admin. Không xóa người đã có dữ liệu. Cảnh báo Seller chưa có email quản lý. Thay lệnh `user:create` cho việc thường ngày | 4.1 #1–6, 2.2 #5, 10.1 #5 |
| 3 | Google Authenticator: bật bằng mã QR, nhập thử 1 mã, 10 mã dự phòng; bắt buộc với Owner và Admin, Seller tùy chọn; sai mã nhiều lần khóa tạm; Owner tắt 2 bước cho Admin / Seller mất điện thoại | 8.2 #10–13 |
| 4 | Đăng nhập bất thường: đánh dấu "Thiết bị mới" và cảnh báo trên web; một IP dò nhiều tài khoản thì chặn IP và gộp thành 1 dòng nhật ký; Owner bị khóa vẫn vào được từ IP khác với mật khẩu đúng và mã TOTP | 8.2 #2 #4 #5 #7 |
| 5 | Proxy (chỉ Owner, ở trang Cài đặt): đổi proxy phải nhập mã TOTP, thử kết nối tới ChatGPT trước khi áp dụng, không khởi động lại; thao tác đang chạy làm nốt bằng proxy cũ; sai mã nhiều lần khóa đổi proxy 15 phút; trạng thái "Lỗi" / "Bị chặn"; mật khẩu proxy che và mã hóa; Admin chỉ xem trạng thái | 3.3 #1–8, 10.1 #4 |

Cụm 4 chỉ cảnh báo trên web. Email báo Owner khi có thiết bị mới (8.2 #2) chưa xếp cụm, xem mục 6.
Migration dự kiến: chỗ lưu proxy đã mã hóa và trạng thái; thêm loại cảnh báo (`new_device`, `login_attack`, `proxy_error`).

**Owner đã chốt (2026-12-11)**, chi tiết triển khai ở `2026-12-11-cum-4.md`:
- Owner / Admin chưa cài TOTP: vẫn đăng nhập được, nhưng chỉ thấy màn hình quét QR cho tới khi cài xong. Không chặn hẳn.
- "Thiết bị mới" nhận theo trình duyệt (cookie ghi nhớ thiết bị), không theo IP.

## 4. Cụm 5: Nhắc hạn, hàng chờ, Lịch sử hệ thống, bảo vệ nhật ký

Chỉ gồm 4 phần này (Owner chốt 2026-12-10). **Chưa dùng Gmail** (Owner chốt 2026-12-10): nhắc hạn làm đủ, chỉ chưa gửi thật.

Bảng đã có từ migration 0006: `email_settings`, `email_templates`, `email_queue` (`dedupe_key`), `email_events`. Nhật ký: `audit_log` (hash chain), `access_log`, `login_events`, `stranger_sightings`.

**Cách làm khi chưa có Gmail:**
- Phần gửi nằm sau một lớp trung gian (giống adapter ChatGPT và `chatgpt-fake`). Có 2 bản: hộp thư giả cho local và test (lưu thư đã "gửi" để xem), và "chưa kết nối" cho server thật.
- "Chưa kết nối Gmail" xử lý **đúng như "Gmail mất kết nối"** (6.1 #9): tạm ngừng gửi, email chờ vẫn nằm trong hàng chờ, màn hình hiện "Chưa kết nối Gmail, đang tạm ngừng gửi". Không có cảnh báo mỗi ngày cho trạng thái này.
- Khi bật Gmail: chỉ gửi email trúng mốc hôm đó, không gửi dồn các mốc đã qua (6.1 #8). Email chờ của những ngày trước bị hủy với lý do "quá ngày gửi".
- Gửi thử (6.1 #11) chạy được với hộp thư giả; trên server thật thì báo chưa kết nối.
- Trong lúc chưa có Gmail, Seller nhắc khách bằng nút COPY NỘI DUNG (2.2).

| Đợt | Nội dung | xlsx |
|---|---|---|
| 1 | **Nhắc hạn**: lớp gửi thư (hộp thư giả, "chưa kết nối"). Mẫu email (chỉ Owner, có biến, xem trước), gửi thử. Quét 0h, gửi từ 8h, mốc mặc định 7 và 2 ngày; mỗi member × mốc × hạn chỉ 1 email; bỏ email chờ khi gia hạn, gỡ, đổi email (nối các chỗ cụm 2 đã để sẵn); thử lại 15 phút × 3; quá 500 email/ngày dời sang hôm sau; không gửi bù mốc đã qua; không gửi khách đã quá hạn; chưa kết nối thì tạm ngừng | 6.1 #1–11, #13 |
| 2 | **Hàng chờ**: lọc theo trạng thái, email, Team, ngày; chọn nhiều để gửi ngay / hủy (chỉ email chưa gửi hoặc gửi lỗi); xem lý do thất bại và gửi lại; thống kê; quét thủ công. Owner và Admin, Seller không có menu | 6.1 #6 #14–16, 10.1 #8 |
| 3 | **Lịch sử hệ thống** `/logs` (Owner, Admin): lọc theo ngày, người, loại, Team, email, kết quả, IP; xem 1 dòng tổng rồi mở từng bước con; truy vết theo email và theo người (cả lần đăng nhập); bộ lọc nhanh "bất thường"; bộ lọc "Hoạt động của Admin"; xuất Excel theo bộ lọc. Việc xem và xuất cũng được ghi | 8.1 #4 #5 #12, 8.4 #1–4, #6, 10.1 #11 |
| 4 | **Bảo vệ nhật ký**: mỗi ngày lưu mã kiểm tra mới nhất (để gửi ra ngoài khi có Gmail hoặc Drive ở cụm 6), kiểm tra lại chuỗi và phát hiện "Nhật ký bị can thiệp" trên web; chi tiết kết nối ChatGPT giữ 90 ngày, nhật ký thao tác giữ tối thiểu 2 năm; ổ đĩa trên 80% thì cảnh báo, không tự xóa | 8.5 #1 (phần trên máy chủ), #3, #4 |

Chi tiết triển khai ở `2026-12-11-cum-5.md` (tối đa 4 mốc: sheet 6.1 đã ghi, không cần hỏi).

## 5. Cụm 6: Sao lưu, chuyển dữ liệu, chạy thật

| Đợt | Nội dung | xlsx |
|---|---|---|
| 1 | Sao lưu toàn bộ DB lúc 3h sáng, nén, mã hóa bằng khóa công khai (Owner giữ khóa riêng), đẩy lên Drive qua Apps Script của Owner (chỉ thêm, không xóa được). "Sao lưu ngay". Kiểm tra dung lượng và mã kiểm tra sau khi tải lên; lỗi thì thử lại 15 phút × 3 và cảnh báo; quá 2 ngày không có bản thành công thì cảnh báo đỏ ở Tổng quan; Drive trên 80% thì cảnh báo. Không có nút khôi phục trên web, có hướng dẫn khôi phục. Mã kiểm tra nhật ký hằng ngày đi kèm bản sao lưu | 9.1 #1–12, 8.5 #1 #2, 10.1 #13 |
| 2 | Chuyển dữ liệu từ hệ thống cũ (DB cũ chỉ đọc): nhập member (email, Team, Seller, hạn); chỉ khôi phục lượt có lịch sử rõ ràng, kèm danh sách để kiểm tra; không tự tạo lượt cho dữ liệu không rõ. Đối chiếu từng Team với ChatGPT trước khi bật dọn tự động | 5.5 #1–2, 12 #1, 11 #27 |
| 3 | Lên server thật: HTTPS, 2 tên miền, backend không public, chặn gọi API từ ngoài (`.standards/server.md` §8), tài khoản dev riêng có log, Owner thu hồi được; tài liệu việc phải làm khi thu hồi quyền dev (đổi mọi khóa bí mật, nhập lại token Team) | 9.2 #1–3, 12 #2–12 |
| 4 | Nghiệm thu: chạy đủ 28 dòng của sheet 11 trên môi trường thử, có bản sao lưu và đường quay lại trước khi chạy chính thức | 11 #1–28 |

**Cần Owner chốt:**
- Đợt 3 phụ thuộc server mới (`tinh-nang.md` bảng "Chặn bởi": Server mới) và tên miền.
- Chia nhỏ file sao lưu lớn qua Apps Script: sheet 12 #11 ghi "nghiên cứu khi triển khai".

## 6. Có trong sheet, chưa xếp cụm (chờ Gmail)

Owner chưa muốn dùng Gmail (2026-12-10). Khi muốn dùng, làm 1 đợt nhỏ gồm cả các việc dưới đây; nhắc hạn ở cụm 5 không phải sửa.

- **Kết nối Gmail của shop** (6.1 #12): Owner cấp quyền một lần, nút ngắt kết nối, hiện Gmail đang dùng; mất kết nối thì cảnh báo Owner và Admin (6.1 #9). Thêm bản gửi thật vào lớp gửi thư của cụm 5.
- Email báo Owner khi token Team còn ≤ 2 ngày (3.1 #10). Hiện đã có cảnh báo trên web.
- Email báo Owner khi đăng nhập từ thiết bị mới (8.2 #2). Cụm 4 làm phần cảnh báo trên web.
- Email mã kiểm tra nhật ký hằng ngày cho Owner (8.5 #1). Bản đi kèm sao lưu lên Drive vẫn ở cụm 6.

Cần Owner chốt khi làm: Gmail API (OAuth2, phải tạo dự án Google Cloud) hay SMTP với mật khẩu ứng dụng. Sheet ghi "Owner đăng nhập Gmail và cấp quyền gửi thư một lần", nghiêng về OAuth2.
