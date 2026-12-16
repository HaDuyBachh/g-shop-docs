# Vấn đề cần xử lý sau

Những chỗ hệ thống đang chạy được nhưng chưa ổn, hoặc còn chờ Owner quyết. Mỗi vấn đề gồm: hiện tại hệ thống làm gì, vì sao chưa đủ, các hướng giải quyết. Xử lý xong thì xóa mục đó và ghi quyết định vào `tinh-nang.md`.

Các mục cũ §1–§4 và §6 đã xử lý 2026-12-09: quyết định ở `tinh-nang.md` ("Quyết định sau review đợt 4"), cách làm ở `trien-khai/2026-12-09-cum-2.md` mục 2.2. Mục "quét và dọn cùng một Team cùng lúc" (tìm ra ở mục 2.3) Owner chốt giữ nguyên: `tinh-nang.md` cùng bảng, #6. Mục §1 cũ (đổi email nhiều bất thường, 2.4 #13) đã làm cùng Đổi email 2026-12-10: quyết định ở `tinh-nang.md` (dòng 2.4 #13), cách làm ở `trien-khai/2026-12-09-cum-2.md` mục 3.7.

## 1. Canh quyền quản trị trên ChatGPT còn hở (tìm ra 2026-12-16)

**Hiện tại:**
- Lời mời đã chặn chặt. `role: 'standard-user'` được ghi cứng ở một chỗ duy nhất gửi tới ChatGPT (`shared/chatgpt/transport.ts`). Yêu cầu mời có trường `role` hoặc `seat_type` thì bị từ chối, ghi `INVITE_ELEVATED_BLOCKED` và cảnh báo khẩn.
- Lượt dọn gỡ trước tiên mọi người có quyền `account-owner`, `owner`, `account-admin`, `admin` (trừ Gmail owner và email miễn trừ), kể cả ở chế độ chỉ báo cáo.

**Chưa đủ:**

| # | Vấn đề | Hướng sửa |
|---|---|---|
| 1 | Dọn tự động tắt (mặc định, và suốt thời gian hợp nhất dữ liệu cũ) thì không quét tự động (`seats.ts`, `tick`) | Tách lượt canh quyền ra, luôn chạy: `trien-khai/2026-12-15-dem-nhanh-thanh-vien.md` |
| 2 | Quét xoay vòng mỗi lần một Team, nên mỗi Team khoảng 1,5 giờ mới quét lại | Đếm nhanh mỗi 60–90 giây, lệch thì quét ngay (cùng file trên) |
| 3 | Chỉ chặn 4 tên quyền đã biết. Tên quyền lạ hoặc thiếu bị coi như khách thường | Chỉ `standard-user` là bình thường. Tên quyền khác hoặc thiếu thì cảnh báo khẩn |
| 4 | Admin cũng thêm được email miễn trừ (`teams.ts`, `assertManager`), và email miễn trừ có quyền quản trị bị bỏ qua, không báo | Chỉ Owner thêm hoặc bỏ miễn trừ, kèm mã Google Authenticator. Email miễn trừ mà có quyền owner thì vẫn cảnh báo |

Còn cần quyết: Team đang tạm dừng có được canh quyền (chỉ đọc) không. Hiện Team tạm dừng không gọi ChatGPT.
