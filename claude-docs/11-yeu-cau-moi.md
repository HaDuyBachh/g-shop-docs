# 11 — Yêu cầu mới đã chốt với khách (thay thế phần nghiệp vụ của bản cũ)

Chốt ngày 2026-12-07 sau 2 vòng review của khách (`GÓP Ý SỬA ĐỔI BOT (1).docx`) và các quyết định của chủ dự án.

- **Nguồn nghiệp vụ chính:** `Danh-sach-tinh-nang.xlsx` (12 nhóm, 31 tính năng, liệt kê từng trường hợp). File này tóm tắt các điểm khác bản cũ để dev nắm nhanh, kèm gợi ý dữ liệu.
- **Khi mâu thuẫn:** `Danh-sach-tinh-nang.xlsx` > file này > `03`, `04`, `07` (mô tả bản cũ).
- File sheet được sinh bằng script trong `_sheet-generator/` (chạy `make_features5.py`, các `patch_*.py` áp lần lượt). Sửa sheet thì sửa script rồi chạy lại, không sửa tay file xlsx.
- Phần kỹ thuật gọi ChatGPT (`06`) và danh sách lỗi cần tránh (`09`) **vẫn giữ nguyên giá trị**.

## 1. Vai trò (thay `super_admin` / `admin`)

| Vai trò | Là ai | Quyền chính |
|---|---|---|
| **Owner** | Khách (chủ hệ thống) | Cao nhất. Kết toán mọi Seller, quản lý Seller, proxy, sao lưu, mẫu nội dung. Cũng bán hàng như một Seller (có dòng riêng trong kết toán). Không bị giới hạn tốc độ thao tác. |
| **Admin** | Dev | Xem mọi dữ liệu **trừ trang kết toán** (chỉ xem được 24 giờ khi Owner duyệt yêu cầu). Sửa phần kỹ thuật: Team, token, dọn tự động, cấu hình kỹ thuật email nhắc hạn. Không làm việc kinh doanh. Bán thử chỉ khi Owner bật (tự tắt sau 24 giờ), chỉ với khách do chính Admin mời (không đụng khách của Seller hay Owner), lượt gắn cờ "Thử nghiệm" và không tính kết toán. |
| **Seller** | Người bán | Chỉ khách của mình. Không có Lịch sử hệ thống, chỉ có "Lịch sử bán hàng" của mình. Xuất Excel chỉ khi Owner bật riêng. |

- Owner và Admin **bắt buộc** đăng nhập 2 bước bằng Google Authenticator (TOTP + 10 mã dự phòng). Seller tùy chọn.
- Hai website (dự kiến `admin.<domain>` và `seller.<domain>`) dùng chung API và DB. Mọi quyền kiểm tra ở backend; gọi ngoài quyền thì trả 403, ghi "Bị từ chối quyền" và cảnh báo Owner.
- Chỉ Owner tạo, khóa Seller, đặt lại mật khẩu, đổi vai trò, tạo Admin. Đặt lại mật khẩu thì bắt buộc đổi ở lần đăng nhập sau.

## 2. Khách, chỗ và quyền sở hữu

- **1 khách = 1 email trong 1 Team** (1 bản ghi member). Một email có thể ở nhiều Team, mỗi chỗ có chủ và hạn riêng.
- Chủ sở hữu member = người bấm Mời. Khách của ai thì người đó bán.
- **Seller** muốn gia hạn, mua lại hoặc mời lại khách của người khác (Seller khác **hoặc Owner**), kể cả khách đã hết hạn hoặc đã bị gỡ, thì phải gửi **yêu cầu chuyển quyền**. Owner duyệt; yêu cầu tự hủy sau 7 ngày; mỗi email chỉ có 1 yêu cầu chờ.
  - Ngoại lệ: email đó đang có chỗ **còn hạn** của Seller khác thì Seller mới vẫn được mời vào **Team khác** để bán thêm 1 chỗ, không cần chuyển.
- **Owner** gia hạn hoặc mua lại được mọi khách của Seller mà không cần duyệt; khách chuyển sang Owner, Seller cũ được báo. Owner cũng chuyển trực tiếp được (ví dụ khi Seller nghỉ).
- Chuyển quyền không chuyển lượt cũ: lượt và số ngày đã bán vẫn của Seller cũ.
- Tra cứu email (chỉ đọc DB): Seller thấy "Email đang có người quản lý" kèm nút xin chuyển, không thấy Team, tên Seller hay thông tin khác. Khách đó đã hết hạn hoặc đã bị gỡ thì Seller không mời được, kể cả vào Team khác, khi chưa được chuyển quyền.
- Không có khái niệm "Team thử nghiệm" trong hệ thống: Team dùng để test trên production là Team thật như mọi Team, ai cũng chọn được. Môi trường mô phỏng (không đụng ChatGPT) do dev tự dựng riêng.

## 3. Hạn dùng và ngày bảo lưu (mới)

1 lượt bán = khách được dùng N ngày.

| Tình huống | Hạn mới | Lượt |
|---|---|---|
| Mời mới / Mua lại (đã hết hạn) | lúc bấm + số ngày gói | +1 (số ngày = số ngày gói) |
| Gia hạn, khách đang trong Team | hạn cũ + số ngày | +1 (số ngày = số ngày thêm) |
| **Bị gỡ trước hạn** (Seller/Owner gỡ, gỡ nhầm…) | ngừng đếm; lưu `ngày bảo lưu = hạn − lúc gỡ` | không đổi |
| **Mời lại** khách còn ngày bảo lưu | lúc mời lại + ngày bảo lưu | **không tính** |
| Gia hạn khách đã bị gỡ còn ngày bảo lưu | lúc mời lại + ngày bảo lưu + số ngày gia hạn | +1 (chỉ số ngày thêm) |
| Gỡ do dọn tự động vì hết hạn | không có bảo lưu | không đổi |
| Member "Không thời hạn" (dữ liệu cũ) gia hạn | lúc bấm + số ngày | +1 |

- Mời lại hoặc gia hạn khi Team cũ đầy thì mời sang Team khác còn chỗ, giữ số ngày.
- Chỉ Owner hủy được ngày bảo lưu (bắt buộc lý do), ví dụ khi hoàn tiền; sau đó khách chỉ Mua lại được.
- Nhập tay 1–3650 ngày; trên 365 ngày thì bắt xác nhận lại.
- Lưu **lịch sử sử dụng**: mỗi lần khách ở một Team là 1 dòng (Team, vào lúc, gỡ lúc, ai gỡ, lý do, số ngày đã ở).
- Mời, Mời lại, Gia hạn, Mua lại là 4 loại thao tác tách biệt trong nhật ký.

## 4. Kết toán (thay toàn bộ `07`)

Không còn owner farm, bảng giá theo farm hay slot-day. Kết toán = **tổng số ngày đã bán** theo người bán.

- Mỗi lần bán thành công tạo 1 **lượt** (Mời mới / Gia hạn / Mua lại) trong sổ cái append-only, độc lập với member. Lượt gồm: mã, loại, người bán, Team, email lúc bán, mã member ChatGPT, thời điểm thành công, **số ngày bán (bất biến)**, mã kỳ, cờ thử nghiệm, thông tin gỡ hoặc đổi email về sau.
- Tính lượt ngay khi **gửi lời mời thành công**, không chờ khách nhận. Lời mời mất kết nối thì chỉ tạo lượt khi xác nhận được trên ChatGPT.
- Không tạo lượt: mời thất bại, đổi email, mời lại, bấm 2 lần hoặc tự thử lại (cần idempotency key). Gỡ hoặc chuyển quyền không làm đổi lượt đã có.
- Cả số ngày của một lượt tính vào **tháng bán** (giờ VN); thống kê tháng độc lập với kỳ.
- **Dòng điều chỉnh** (sai số ngày, hoàn tiền): chỉ Owner tạo, bắt buộc lý do, không sửa dòng gốc. Lượt gốc chưa đóng kỳ thì dòng điều chỉnh vào kỳ đang mở; lượt gốc đã đóng (kể cả đã thanh toán) thì vào kỳ đóng kế tiếp, kỳ cũ giữ nguyên. Trong thống kê tháng, tính vào tháng tạo dòng.
- **Kỳ** riêng cho từng Seller, chỉ Owner đóng:
  - Kỳ chứa đúng danh sách lượt đã hiện trên màn hình xác nhận (truyền danh sách ID lên server, lượt mới phát sinh vào kỳ sau).
  - Đóng kỳ làm trong 1 transaction; bấm 2 lần thì lần sau nhận "Kỳ đã được đóng". Mã kỳ `KY0001`…
  - Trạng thái: Đã đóng → Đã thanh toán (bỏ đánh dấu được, có lý do) / Đã hủy do mở lại.
  - Chỉ mở lại được **kỳ gần nhất còn hiệu lực**, không mở được kỳ "Đã thanh toán", không mở ngược dây chuyền. Kỳ mở lại chuyển "Đã hủy do mở lại", không còn lượt; lần đóng sau tạo mã mới. Nhờ vậy **mỗi lượt chỉ thuộc 1 kỳ còn hiệu lực**.
- Xuất Excel theo kỳ hoặc tháng, mỗi lượt 1 dòng, có email lúc bán và email hiện tại.
- Dữ liệu cũ: chỉ khôi phục lượt có lịch sử rõ ràng; không tự tạo lượt từ dữ liệu mơ hồ.

## 5. Team, chỗ trống, đổi email

- Team có Gmail owner chỉ định (bắt buộc; chỉ Owner đổi) và danh sách email miễn trừ. **Số chỗ tối đa (mặc định 7) không tính Gmail owner và email miễn trừ.**
- Token mã hóa trong DB. Hiện số ngày còn lại (đọc `exp` của token, thường khoảng 9 ngày); còn ≤ 2 ngày thì cảnh báo web và email.
- **Chỗ đã dùng** = đã mời + đang dùng + "Đang xác nhận" + email cũ "Chờ gỡ", đếm trong DB, **không gọi ChatGPT mỗi lần mời**. Mỗi khi tải đủ danh sách thành viên (dọn tự động, gỡ, kiểm tra đã vào, đối chiếu) thì lưu số thật. Dùng max(số DB, số thật) và cảnh báo nếu lệch; chấp nhận hiện đầy sai cho tới lần tải kế tiếp.
- Đổi email: chỉ trong cùng Team, mời mới trước rồi gỡ cũ sau, không vượt số chỗ.
  - Team đầy: Seller nhận "Team đã đầy, liên hệ Owner".
  - Owner có thao tác riêng: gỡ cũ trước rồi mời mới; lỗi thì mời lại email cũ, vẫn lỗi thì cảnh báo đỏ.
  - Mỗi chỗ đổi tối đa 2 lần mỗi chu kỳ hạn (Owner chỉnh); quá thì Seller gửi yêu cầu để Owner duyệt. Cảnh báo khi Seller đổi nhiều bất thường. Gia hạn hoặc mua lại thì đếm lại từ 0.
- Proxy: một nút đổi proxy trên web, chỉ Owner, xác nhận bằng mã TOTP, thử kết nối trước khi áp dụng, không cần khởi động lại. Bỏ công cụ proxy riêng. Proxy lỗi thì dừng, **không bao giờ kết nối thẳng**.

## 6. Giới hạn gọi ChatGPT

- Mọi request ChatGPT (dọn tự động và thao tác bấm tay) đi chung **một hàng chờ có giới hạn tốc độ** theo Team (xem `06`).
- Dọn tự động **bắt buộc** xoay vòng 1 Team mỗi lượt. Độ trễ phát hiện = số Team × chu kỳ (ví dụ 20 Team × 10 phút ≈ 3 giờ 20 phút). Mỗi lần gỡ cách nhau 8–15 giây.
- Seller và Admin bị giới hạn số lần bấm các thao tác gọi ChatGPT (mời, mời lại, gia hạn, mua lại, đổi email, gỡ, kiểm tra đã vào); "Kiểm tra đã vào" mặc định 1 lần mỗi 5 phút cho mỗi Team, trong lúc chờ thì trả kết quả cũ. Owner không bị giới hạn. Mức giới hạn chỉnh trong Cài đặt.

## 7. Dọn tự động

- Chỉ căn cứ `/users` quét đủ; lỗi quét thì không làm gì.
- Không bao giờ gỡ Gmail owner chỉ định. Ai khác giữ quyền owner hoặc quản trị Team (trừ email miễn trừ) thì **gỡ ngay, làm trước mọi việc khác** của lượt quét, và cảnh báo khẩn qua web và email.
  - Gỡ thất bại: tạm dừng Team và cảnh báo Owner (mức thường, vì Team bị chiếm thì hệ thống cũng không thao tác được nữa).
  - Gmail owner mất quyền: tạm dừng Team, cảnh báo Owner, không gỡ thêm ai.
- Team **tạm dừng** = Team hỏng hoặc không dùng nữa: không mời mới, dọn tự động bỏ qua, **không gọi ChatGPT** cho Team đó.
- Khách hết hạn chưa nhận lời mời thì **hủy lời mời**. Email "Đang xác nhận" thì không gỡ.
- Dọn tự động **luôn gỡ người lạ**. Chế độ "Chỉ báo, không gỡ người lạ" chỉ là tùy chọn (mặc định tắt, Owner hoặc Admin bật khi cần kiểm tra lại dữ liệu): vẫn gỡ khách hết hạn và người leo quyền, người lạ chỉ liệt kê.
- Vì vậy **dữ liệu phải chính xác trước khi chạy thật**: đối chiếu đủ member với ChatGPT ở mọi Team rồi mới bật dọn tự động.
- Người lạ: chỉ lưu email không có trong hệ thống (lần đầu thấy, lần cuối thấy, đã gỡ, quay lại nhiều lần).

## 8. Nhật ký và bảo mật

- Ghi mọi thao tác của mọi vai trò, kể cả thất bại hoặc bị từ chối: tài khoản, vai trò, IP, thiết bị, thao tác, đối tượng, giá trị trước và sau, kết quả. Thao tác nhiều bước gom 1 mã; thao tác hàng loạt có dòng tổng và dòng con.
- Ghi "đang làm" **trước** khi gửi lệnh ChatGPT; không ghi được thì không gửi. ChatGPT đã làm xong mà ghi kết quả lỗi thì vẫn lưu kết quả, ghi bù và báo Owner.
- Không ai sửa hay xóa nhật ký. Nhật ký **thao tác** có mã kiểm tra nối dòng trước (hash chain); mã mới nhất hằng ngày được gửi ra ngoài (Drive + email Owner) để phát hiện can thiệp. Tách nhật ký **truy cập** (xem, tra cứu) thành bảng riêng, không nối hash, để không làm chậm.
- Không bao giờ ghi mật khẩu, token, mật khẩu proxy (chỉ ghi "đã thay đổi").
- Đăng nhập:
  - Cảnh báo khi đăng nhập từ thiết bị mới (mức trình duyệt + hệ điều hành).
  - Sai 5 lần trong 15 phút thì khóa 15 phút theo IP và tài khoản. Owner vẫn vào được từ IP khác nếu nhập đúng mật khẩu và TOTP.
  - Chặn IP dò nhiều tài khoản, gộp dòng log.
  - Owner xem phiên đang mở và buộc đăng xuất được.
- Lưu trên máy chủ: nhật ký ít nhất 2 năm; chi tiết request ChatGPT 90 ngày. Ổ đĩa > 80% thì cảnh báo, không tự xóa nhật ký thao tác.

## 9. Sao lưu

- Hằng ngày lúc 3h (giờ VN) sao lưu toàn bộ DB, nén. Owner bấm "Sao lưu ngay" được.
- **Bản trên Drive mã hóa bằng khóa công khai** (khóa giải mã chỉ Owner giữ, cất ở ít nhất 2 nơi). **Bản trên máy chủ không mã hóa** (chốt 2026-12-15): máy chủ bị chiếm thì DB đang chạy cũng lộ, còn dev cần khôi phục nhanh khi sửa lỗi. Chi tiết: `trien-khai/2026-12-15-sao-luu-hang-ngay.md`.
- **Máy chủ giữ nguyên** các bản trong thư mục sao lưu. Mỗi bản được mã hóa rồi đẩy lên Google Drive bằng **rclone** (dự định, thay cho Apps Script): chỉ `copy`, không `sync` hay xóa, không ghi đè. Drive giữ tất cả.
  - Token rclone trên máy chủ xóa được file nó đã tạo. Giảm rủi ro: tài khoản Google riêng, `scope = drive.file`, Thùng rác 30 ngày. Chi tiết: `trien-khai/2026-12-15-sao-luu-hang-ngay.md` mục 4.3.
- Kiểm tra dung lượng và checksum sau khi tải lên. Lỗi thì thử lại 3 lần cách 15 phút rồi cảnh báo. Quá 2 ngày không có bản thành công thì cảnh báo đỏ. Drive > 80% thì cảnh báo.
- Không có nút khôi phục trên web. Khôi phục theo hướng dẫn kỹ thuật, xong thì đối chiếu lại với ChatGPT (khách thêm sau thời điểm sao lưu chưa có) rồi mới bật lại dọn tự động.
- Owner giữ tài khoản gốc của máy chủ và DB. **Thu hồi quyền dev** phải đổi toàn bộ khóa bí mật dev đã biết (mật khẩu DB, khóa quản trị Supabase, khóa mã hóa token) rồi nhập lại token Team.

## 10. Email nhắc hạn

Giữ logic bản cũ (`03` G, `04` §9), cộng thêm:
- Owner và Admin quản lý phần kỹ thuật; chỉ Owner soạn mẫu email.
- Quét lúc 0h, **gửi từ 8h sáng** (chỉnh được).
- Mặc định 2 mốc (7 và 2 ngày), tối đa 4 mốc.
- Không gửi cho member đã bị gỡ (kể cả đang có ngày bảo lưu) hoặc đã quá hạn.

## 11. Gợi ý dữ liệu (tự do thiết kế lại)

| Bảng | Ý chính |
|---|---|
| `users` | role `owner`/`admin`/`seller`, display_name, manage_email, password_hash, session_version, totp_secret (mã hóa), backup_codes (hash), must_change_password, locked_at, can_export, admin_sell_until, admin_billing_view_until |
| `teams` | owner_gmail, token (mã hóa), token_expires_at, max_slots, status, deleted_at, last_full_scan_at, last_seen_seat_count |
| `team_exemptions` | (team_id, email) |
| `members` | team_id, email, owner_user_id, status (`confirming`/`invited`/`active`/`pending_remove`/`removed`), expires_at (null = không thời hạn), reserved_seconds, removed_at, removed_reason, chatgpt_user_id, email_changes_in_cycle. Partial unique (team_id, email) khi chưa removed. |
| `member_stints` | lịch sử sử dụng theo Team |
| `sales` | sổ cái lượt (append-only): kind, seller_id, team_id, member_id, email_at_sale, days, created_at, is_test, period_id, idempotency_key UNIQUE |
| `sale_adjustments` | seller_id, sale_id, days (âm/dương), reason, created_by, period_id |
| `settlement_periods` | code, seller_id, started_at, ended_at, total_days, total_sales, status (`closed`/`paid`/`cancelled_reopen`), closed_by, reopen_reason; kèm bảng snapshot dòng của kỳ |
| `transfer_requests`, `email_change_requests` | pending/approved/rejected/expired, người duyệt, lý do |
| `audit_log` (prev_hash, hash), `access_log`, `login_events`, `sessions` | xem §8 |
| `stranger_sightings`, `backups`, `settings` | |

Vẫn giữ các nguyên tắc ở `README`: chỉ `/users` chứng minh "đã vào"; lỗi API ≠ danh sách rỗng; khóa tuần tự theo (Team, email) và theo Team; lọc quyền ở backend; lưu UTC, hiển thị giờ VN.

## 12. Nghiệm thu và triển khai

- Checklist nghiệm thu: sheet **11. Tiêu chí nghiệm thu** trong xlsx (thay `10` §5).
- Lưu ý triển khai: sheet **12. Lưu ý khi triển khai**. Quan trọng nhất là khi chuyển từ hệ thống cũ:
  1. Nhập đủ member.
  2. Đối chiếu từng Team với ChatGPT và dữ liệu cũ.
  3. Chỉ bật dọn tự động (gỡ người lạ) khi dữ liệu đã khớp.
