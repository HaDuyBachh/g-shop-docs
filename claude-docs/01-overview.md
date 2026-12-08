# 01 — Tổng quan hệ thống

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** vai trò, kết toán và danh sách màn hình ở đây là của bản cũ. Bản mới dùng Owner / Admin (dev) / Seller và kết toán theo số ngày đã bán, xem `11-yeu-cau-moi.md` §1, §4 và `Danh-sach-tinh-nang.xlsx`.

## 1. Hệ thống làm gì

Web app nội bộ để một nhóm admin **bán/cho thuê chỗ trong nhiều tài khoản ChatGPT Team ("farm")**:

- Quản lý nhiều farm. Mỗi farm có bearer token để gọi **API nội bộ không chính thức** của `chatgpt.com/backend-api`.
- Mời email vào farm với một gói thời hạn (30 ngày, 365 ngày hoặc tùy chọn 1–3650 ngày), tự chọn farm còn chỗ.
- Gia hạn, đổi email (giữ hạn), kick member theo đúng farm.
- **Auto-cleanup**: định kỳ quét từng farm, kick member hết hạn và người lạ không do hệ thống mời.
- **Kết toán doanh thu giữa các admin**: ai dùng slot của farm nào, bao nhiêu slot-day, phải trả owner farm bao nhiêu. Xuất Excel.
- **Email nhắc hạn** qua Gmail OAuth2 (queue, quota 500/ngày).
- Feed cảnh báo sắp hết hạn, có nút copy tin nhắn nhắc khách.
- Audit log đầy đủ, lọc và export CSV.

> ⚠️ Dùng API nội bộ ChatGPT bằng bearer token (vùng xám ToS). Endpoint và header có thể đổi bất cứ lúc nào, nên phần này cần tách module riêng (xem `06`).

## 2. Vai trò và phân quyền

| Vai trò | Quyền |
|---|---|
| `super_admin` | Mọi thứ: quản lý admin, kỳ kết toán, email nhắc hạn, cài đặt, chạy cleanup, xem và thao tác mọi member. |
| `admin` | Mời member; xem, gia hạn, đổi email, kick **chỉ member có `added_by = username` của mình**; xem log (email của người khác bị che `a***@***.***`); xem các farm. |

Chú ý: ở bản cũ, CRUD farm **không** bị giới hạn super_admin (một lỗ hổng, xem `09`). Bản mới nên cho CRUD farm là `super_admin` only.

Tab chỉ dành cho super_admin: Kỳ kết toán, Email nhắc hạn, Cài đặt, Quản trị admin.

## 3. Danh sách màn hình (tab)

| Tab | Mục đích |
|---|---|
| 📨 Mời thành viên | Nhập email → Phân tích → Mời (auto-assign/chọn farm) hoặc Xóa (chọn đúng farm). Overview slot các farm. Feed hạn dùng. |
| 👥 Quản lý Team | CRUD farm; modal danh sách member của farm, lọc, kiểm tra OpenAI (Đã vào/Chưa vào), đổi email, gia hạn, export CSV. |
| 👤 Quản lý member | Tra cứu 1 email: farm đang có, lịch sử allocation, 100 audit log gần nhất; gia hạn/kick theo farm. |
| 📋 Lịch sử | Log hệ thống (lọc, export CSV) và "Lịch sử thao tác member" (phân trang 100). |
| 🧾 Kỳ kết toán | Mở/đóng/mở lại/xóa kỳ; trang chi tiết `/revenue/:id`: bảng giá + owner theo farm, tổng theo admin, đối soát owner/guest, xuất Excel, Excel so lệch logic cũ. |
| ✉️ Email nhắc hạn | Kết nối Gmail, cấu hình mốc ngày/quota/giãn cách, template, gửi test, quét, hàng đợi. |
| ⚙️ Cài đặt | Bật/tắt auto-cleanup, chu kỳ, quét ngay 1 farm, template tin nhắn copy hạn dùng. |
| 👑 Quản trị | CRUD tài khoản admin. |

Ngoài tab: overlay đăng nhập, modal đổi mật khẩu.

## 4. Quy ước chung

- Ngôn ngữ UI và log: **tiếng Việt**. Múi giờ nghiệp vụ: **Asia/Ho_Chi_Minh (UTC+7)**.
- DB lưu `TIMESTAMP` (không timezone) **theo UTC**. Khi đọc phải parse thành UTC (bản cũ ép parser `pg` type 1114 → `new Date(value + 'Z')`).
- Email luôn chuẩn hóa `trim().toLowerCase()`. Regex hợp lệ: `^[^\s@]+@[^\s@]+\.[^\s@]+$`.
- Hạn dùng: `expires_at = mốc + days × 86 400 000 ms`. Mốc là lúc admin bấm, **không phải** lúc khách chấp nhận invite.
- Mọi script ghi dữ liệu mặc định là **dry-run**, chỉ ghi khi có `--commit` (hoặc `--apply`).
- Port app: 3500. Production chạy sau reverse proxy Caddy (HTTPS).

## 5. Phụ thuộc bên ngoài

| Hệ thống | Dùng để | Ghi chú |
|---|---|---|
| ChatGPT backend-api | list users/invites, mời, xóa user, hủy invite | bearer token theo farm, có thể đi qua proxy HTTP |
| PostgreSQL (Supabase) | toàn bộ dữ liệu | direct host chỉ IPv6 → dùng **Session Pooler** IPv4 |
| Google OAuth2 + Gmail API | gửi email nhắc hạn | scope `openid email https://www.googleapis.com/auth/gmail.send` |

## 6. Số liệu tham khảo production (tại thời điểm viết docs cũ)

- 2 admin chính: `minhanhhocgioi`, `admin`. Nhiều farm (team id 1, 3, 9…), farm lớn có tới vài trăm member (max_slots 290, 470…).
- Bảng `logs` lớn (>276k dòng) → cần index và phân trang, không tải toàn bộ.
