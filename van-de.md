# Vấn đề cần xử lý sau

Những chỗ hệ thống đang chạy được nhưng chưa ổn, hoặc còn chờ Owner quyết. Mỗi vấn đề gồm: hiện tại hệ thống làm gì, vì sao chưa đủ, các hướng giải quyết. Xử lý xong thì xóa mục đó và ghi quyết định vào `tinh-nang.md`.

Các mục cũ §1–§4 và §6 đã xử lý 2026-12-09: quyết định ở `tinh-nang.md` ("Quyết định sau review đợt 4"), cách làm ở `trien-khai/2026-12-09-cum-2.md` mục 11. Mục "quét và dọn cùng một Team cùng lúc" (tìm ra ở mục 13) Owner chốt giữ nguyên: `tinh-nang.md` cùng bảng, #6.

## 1. Seller đổi email nhiều bất thường (xlsx 2.4 #13)

- **Yêu cầu:** cảnh báo Owner khi một khách bị đổi email nhiều bất thường.
- **Owner chốt 2026-12-09:** người ta nhầm thường chỉ 2–3 lần. **Một khách (cả chuỗi email của một chỗ) đổi quá 3 lần thì cảnh báo Owner ngay** (cảnh báo mức thường ở Tổng quan).
- **Hiện tại:** chưa làm, vì chức năng Đổi email chưa có. Làm cùng Đổi email. Giới hạn 2 lần mỗi chu kỳ hạn và yêu cầu duyệt khi vượt (2.4 #12) vẫn làm như đã chốt.
- **Tự chốt khi làm (cần Owner xem lại):** đếm theo cả chuỗi, không reset khi gia hạn; mỗi chuỗi chỉ một cảnh báo đang mở; cần thêm loại cảnh báo mới (migration cho `owner_alerts`).
