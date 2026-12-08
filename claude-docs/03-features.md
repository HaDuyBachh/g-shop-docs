# 03 — Tính năng theo màn hình và quy tắc nghiệp vụ

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** dùng file này cho phần giao diện và hành vi không mâu thuẫn. Đã bị thay: phân quyền [SA]/[OWN] → `11` §1–2; gia hạn, mời lại, ngày bảo lưu → `11` §3; mục F Kỳ kết toán → `11` §4; đổi email, proxy, giới hạn gọi → `11` §5–6. Chi tiết từng trường hợp xem `Danh-sach-tinh-nang.xlsx`.

Ký hiệu: **[SA]** = chỉ super_admin. **[OWN]** = admin thường chỉ với member `added_by = mình`.

---

## A. Đăng nhập và tài khoản

- Đăng nhập bằng username/password và nhận **access token** (mặc định 1h) cùng **refresh token** (mặc định 7d), lưu ở localStorage.
- Gặp 401 thì frontend tự gọi `/api/auth/refresh` **một lần** rồi gửi lại request; refresh thất bại thì logout.
- Đổi mật khẩu (cần mật khẩu cũ) tăng `session_version`, nên **mọi phiên cũ bị thu hồi** và UI yêu cầu đăng nhập lại.
- [SA] Quản trị admin: tạo (username, password, role), sửa (username/role, password tùy chọn → tăng version), xóa (**không được tự xóa mình**).
- Tài khoản bị xóa thì token hiện có mất hiệu lực ngay (middleware đọc admin từ DB mỗi request).
- Tab `.super-admin-only` chỉ hiện với super_admin.

## B. Mời / Xóa thành viên (tab chính)

**Nhập email:** textarea (xuống dòng/dấu phẩy) → tách thành tag, lọc trùng và lỗi định dạng. Bắt buộc bấm **Phân tích** trước mỗi thao tác mời/xóa; đổi danh sách hoặc đổi farm thì kết quả phân tích cũ bị hủy.

**Chế độ Mời:**
- Chọn farm (tùy chọn) hoặc để trống = **Auto-assign** (farm active đầu tiên theo tên, còn chỗ, chưa có email này đang active).
- Gói: `month` = 30 ngày, `year` = 365, `custom` = 1–3650 ngày.
- Role cố định `standard-user`, UI không có ô chọn role.
- Phân tích (chỉ đọc DB, **không gọi ChatGPT**): với mỗi email trả `eligible` và lịch sử membership ở mọi farm. Email có thể vào farm khác, nhưng **không thể mời trùng vào cùng farm** khi bản ghi cũ chưa `removed`.
- Mời: tuần tự từng email, nghỉ 600ms giữa các email. Server kiểm tra lại trong khóa (farm, email) rồi gọi API invite. Thành công thì ghi `members` và mở allocation. Kết quả hiển thị từng email.

**Chế độ Xóa:**
- Phân tích (chỉ đọc DB): liệt kê **từng vị trí (farm) đang quản lý** của email, [OWN].
- Mỗi dòng có nút **"Xóa ở team này"**: chỉ xóa đúng cặp (email, farm), không bao giờ xóa nhầm farm khác. Có confirm.
- Server xác minh lại với ChatGPT trước khi xóa (xem `04` §4).

**Overview farm:** danh sách farm active với "đang quản lý / giới hạn" (không gọi là số đã vào).

**Feed hạn dùng** (dưới khu mời, chỉ đọc DB, [OWN], 100 mục/lần, có "xem thêm"):
- `⏳` member active có `expires_at` trong khoảng (bây giờ, 00:00 VN của ngày hôm nay+8): email, farm, ngày hết hạn, nút **Copy tin nhắn** (render `expiry_notification_template` với `{{email}}`, `{{expires_at}}`).
- `🚫` member bị auto-cleanup kick vì **hết hạn** trong hôm nay (giờ VN): email, farm, giờ kick.

## C. Quản lý Team (farm)

- Lưới thẻ farm: tên, trạng thái, account_id, token đã mask, build/version, thanh "Đang quản lý x/max".
- Thêm/Sửa farm (modal): name, account_id, bearer_token (bắt buộc khi tạo; khi sửa để trống = giữ), max_slots, status, build number, client version. account_id trùng thì báo lỗi.
- Xóa farm (confirm). ⚠️ Bản cũ xóa cứng và cascade mất members + allocations. Bản mới nên **soft-delete** (xem `09`).
- **Modal thành viên của farm:**
  - Danh sách member snapshot (active và removed), [OWN] ở backend.
  - Lọc: email, ngày thêm, admin mời (chỉ SA thấy bộ lọc này), trạng thái OpenAI.
  - Nút **Kiểm tra OpenAI**: quét đầy đủ `/users` của farm, đánh dấu từng dòng **Đã vào / Chưa vào**. Chưa quét hoặc quét lỗi thì hiện **Chưa kiểm tra**. Hiển thị "Đã vào farm: N email · Kiểm tra lúc …". Trạng thái OpenAI tách riêng khỏi trạng thái quản lý (kể cả dòng removed).
  - Kết quả async của farm cũ bị bỏ qua nếu người dùng đã đóng hoặc chuyển farm (dùng generation counter).
  - **Đổi email** [OWN]: giữ nguyên hạn dùng và người mời.
  - **Gia hạn** [OWN]: nhập số ngày.
  - Export CSV danh sách member đang xem (kèm cột trạng thái OpenAI).

## D. Quản lý member (tra cứu 1 email)

- Nhập chính xác 1 email, gọi `/api/members/profile`.
- Hiển thị:
  - **Farm hiện tại**: bản ghi active. Mỗi dòng có ô số ngày (1–3650, mặc định 30), nút **Gia hạn** và nút **Kick**. Dòng đã removed vẫn hiện nút Kick nhưng bị mờ và disabled để giữ bố cục.
  - **Lịch sử allocation** (sổ cái) của email.
  - **Audit log**: tối đa 100 log gần nhất có email này.
- [OWN]: admin thường chỉ thấy farm mà bản ghi member có `added_by = mình`, và allocation/log của các farm đó.
- Không tự quét ChatGPT; mọi dữ liệu là snapshot DB.

## E. Lịch sử (logs)

**Lịch sử hệ thống:** lọc theo farm, email (contains), action, event_code, ngày từ/đến; tối đa 500 dòng mới nhất. Admin thường: email không thuộc mình bị che `a***@***.***` (cả trong message). Export CSV theo bộ lọc (BOM UTF-8; cột `ID, Team, Email, Action, Status, EventCode, Actor, SubjectType, Message, Metadata, Timestamp`).

**Lịch sử thao tác member:** chỉ các event trong whitelist, phân trang 100. Bộ lọc category:

| category | điều kiện |
|---|---|
| (tất cả) | event_code ∈ {INVITE_SENT, MEMBER_RENEWED, MEMBER_EMAIL_CHANGED, MEMBER_EXPIRY_CORRECTED, MEMBER_REMOVED, MEMBER_REMOVED_RECONCILED, PENDING_INVITE_CANCELLED, PENDING_INVITE_DB_CLEANED, CLEANUP_MEMBER_REMOVED} |
| invite | INVITE_SENT |
| renew | MEMBER_RENEWED (*bản mới nên thêm MEMBER_RENEWED_REINVITED*) |
| admin_remove | action='remove' AND event_code ∈ {MEMBER_REMOVED, MEMBER_REMOVED_RECONCILED, PENDING_INVITE_CANCELLED, PENDING_INVITE_DB_CLEANED} |
| auto_expired | CLEANUP_MEMBER_REMOVED AND metadata.reason='expired' |
| auto_unauthorized | CLEANUP_MEMBER_REMOVED AND metadata.reason='unauthorized' |
| change_email | MEMBER_EMAIL_CHANGED |

Lọc ngày dùng input `date` native, quy đổi **ngày lịch Việt Nam** sang UTC: `[d 00:00 VN, d+1 00:00 VN)`.

## F. Kỳ kết toán [SA]

- **Danh sách kỳ**: kỳ đang mở trên cùng, sau đó lịch sử kỳ đóng, mỗi kỳ có số dòng allocation.
- **Mở kỳ mới** (tên tùy chọn): bị chặn nếu đang có kỳ mở.
- **Đóng kỳ**: gắn `period_id` cho mọi allocation chưa thuộc kỳ nào và có `started_at <= now`. Kỳ chuyển `closed`, `end_date = hôm nay`.
- **Mở lại kỳ**: gỡ `period_id` các dòng của kỳ, kỳ về `open` (chặn nếu đang có kỳ mở khác).
- **Xóa kỳ**: gỡ `period_id` rồi xóa kỳ (không xóa allocation).
- **Trang chi tiết `/revenue/:id`** (route riêng, F5 vẫn vào được):
  - Header kỳ; bảng nhập **giá / slot / tháng** và chọn **owner** (dropdown danh sách admin) cho từng farm có trong kỳ.
  - **Lưu / tính tiền** ghi `price_config`; giá cũng được nhớ ở localStorage theo kỳ.
  - Bảng tổng theo admin: Số dòng, Slot-days, Thành tiền (tính ở client từ summary admin×farm).
  - **Đối soát theo owner farm**: Net theo admin (được nhận, phải trả, net) và danh sách khoản phải trả (người trả → người nhận, farm, slot-days, tiền).
  - Danh sách allocation chi tiết **lazy-load phân trang** (email, farm, admin, bắt đầu/kết thúc tính, số ngày, loại giao dịch, trạng thái kết thúc).
  - **Xuất Excel** kết toán và **Xuất Excel so lệch logic cũ** (gửi bảng giá đang nhập).
- Công thức chi tiết xem `07-billing.md`.

## G. Email nhắc hạn [SA]

- Kết nối Gmail (popup OAuth) / Ngắt kết nối; hiển thị Gmail đã kết nối và trạng thái `MAIL_ENABLED` của server.
- Cấu hình: bật/tắt, mốc ngày (`7,5,3,1`; số nguyên 0–365, lọc trùng, sắp giảm dần), giới hạn/ngày (1–500), giãn cách (5–3600s), template active. **Lưu → nếu bật và có mốc thì quét ngay.**
- Template: chọn, sửa subject/HTML/text, preview với dữ liệu mẫu.
- Gửi test: tới email bất kỳ, **gửi thật ngay** nếu đã kết nối OAuth (kể cả MAIL_ENABLED=false).
- Quét thủ công (bỏ qua công tắc enabled).
- Thống kê: queued/reserved/sent hôm nay/failed/skipped/cancelled, quota còn lại.
- Hàng đợi: lọc status/email/farm/ngày (theo scheduled_at), phân trang 20–200, chọn nhiều → **Gửi ngay** (reschedule về now) hoặc **Hủy** (chỉ queued/failed).

## H. Cài đặt [SA]

- **Auto-cleanup:**
  - Công tắc bật/tắt lưu DB. Nếu env `DISABLE_AUTO_CLEANUP=true` thì không bật được (HTTP 409).
  - Chu kỳ 10–1440 phút, lưu và áp dụng runtime ngay.
  - Trạng thái: đang chạy?, farm đang quét, farm vừa quét (lúc nào), farm tiếp theo, thời điểm lượt kế tiếp, trạng thái bị chặn Cloudflare (đến khi nào, lý do).
  - **Quét ngay**: chọn 1 farm active, luôn có confirm (thao tác thật, có thể kick).
- **Thông báo hạn dùng**: sửa template tin nhắn copy ở feed hạn dùng.
