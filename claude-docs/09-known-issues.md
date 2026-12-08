# 09 — Lỗi và điểm yếu đã biết của bản cũ (không lặp lại khi viết lại)

Kết quả rà soát toàn bộ code ngày 2026-12-04. Mức độ: 🔴 nghiêm trọng, 🟠 trung bình, 🟡 nhỏ.

## Tiền / dữ liệu

1. 🔴 **Kỳ đã đóng không được đóng băng.** Báo cáo kỳ đóng được tính lại từ `slot_allocations` hiện tại. Khi đóng kỳ, allocation được tính trọn đến `expires_at` (cả phần tương lai). Sau đó nếu gia hạn, dòng cũ bị cắt `ended_at=now` và dòng mới chứa luôn phần ngày còn lại. Hệ quả: Excel kỳ cũ đã xuất không còn khớp, và phần ngày còn lại bị tính ở kỳ mới thêm một lần. Kick sau khi đóng cũng làm số kỳ cũ đổi. Code có hàm đọc `settled_days/settled_started_at/settled_ended_at` nhưng schema không có các cột này. → Xem `07` §6.
2. 🔴 **Xóa farm xóa luôn lịch sử kết toán** (`slot_allocations ON DELETE CASCADE`; members cũng cascade). Code có chỗ tham chiếu `team_deleted_at` nhưng cột này chưa từng tồn tại. → Bản mới: soft-delete (`deleted_at`), FK `RESTRICT`.
3. 🟠 **Không chống trùng allocation khi tính tiền** (docs cũ nói "đếm email distinct" nhưng code không làm). → Ràng buộc DB: không có 2 allocation chồng lấn cho cùng (farm, email), hoặc dùng exclusion constraint `tstzrange`.
4. 🟠 Chạy lại import `--commit` sau khi đã đóng kỳ thì dòng imported bị xóa và chèn lại với `period_id=NULL`, nên rơi sang kỳ đang mở.
5. 🟠 Export Excel dùng giá **đang nhập trên màn hình** (có thể chưa lưu), không dùng `price_config` đã lưu. → Bản mới: export đọc snapshot đã lưu.
6. 🟡 Làm tròn khác nhau giữa tổng theo admin (theo farm) và đối soát (theo dòng).
7. 🟡 Allocation không có cả `expires_at` lẫn `ended_at` dùng `now`, nên kỳ đóng vẫn trôi số. Nên dùng `period.end_date`.

## Phân quyền / bảo mật

8. 🔴 `POST/PUT/DELETE /api/teams` không yêu cầu super_admin: admin thường tạo, sửa (kể cả token) và xóa được farm.
9. 🔴 `GET /api/logs/export` không che email cho admin thường (khác `/api/logs`), lộ toàn bộ log.
10. 🟠 `/api/members/check-openai/:id`, `/api/members/real*`, `/api/team-users/:id` trả toàn bộ email farm cho mọi admin.
11. 🟠 `DELETE /api/members/:id` cho mọi admin đánh dấu removed member của người khác (không gọi ChatGPT, không kiểm tra quyền).
12. 🟠 `POST /api/invite/lookup` trả lịch sử (farm, added_by) của email thuộc admin khác.
13. 🟠 `create-admin.js --force` không tăng `session_version`, nên phiên cũ còn sống sau khi reset mật khẩu.
14. 🟠 JWT secret có fallback hardcode; `?token=` trên URL làm lộ token vào log/history. → Bản mới: cookie httpOnly hoặc link tải ký ngắn hạn.
15. 🟡 Tạo admin trùng username trả 500 (kiểm tra `'UNIQUE'` viết hoa trong khi message pg viết thường). Role khi tạo/sửa admin không được validate. Sửa admin mà không gửi username thì ghi NULL.

## Luồng nghiệp vụ

16. 🟠 **Đổi email không atomic với ChatGPT:** xóa email cũ trước, mời email mới sau. Nếu mời lỗi, email cũ đã mất trên ChatGPT nhưng DB vẫn ghi active. Luồng này cũng không chạy trong khóa member. → Mời email mới trước rồi mới xóa cũ (hoặc có bước bù trừ), và chạy trong khóa.
17. 🟠 Cleanup chỉ bỏ qua `account-owner`/`owner`; tài khoản `account-admin` không có trong DB bị kick là "unauthorized". → Whitelist mọi role quản trị và cho cấu hình email miễn trừ theo farm.
18. 🟠 Kiểm tra slot còn trống không nằm trong khóa, nên mời song song có thể vượt `max_slots`. → Dùng `SELECT … FOR UPDATE` trên farm hoặc khóa theo farm khi mời.
19. 🟠 Khóa thao tác và hàng đợi theo farm nằm trong RAM, chỉ đúng với 1 process.
20. 🟡 Job email `reserved` bị kẹt vĩnh viễn nếu process chết giữa chừng. → Thêm `reserved_at` và thu hồi job quá hạn.
21. 🟡 Lọc ngày ở "Lịch sử hệ thống" so trực tiếp với UTC (lệch 7h); tab member thì đúng giờ VN.
22. 🟡 Bộ lọc "Gia hạn" ở lịch sử thao tác member bỏ sót `MEMBER_RENEWED_REINVITED`.
23. 🟡 Server `listen` trước khi `initDb()` xong; `PORT` hardcode 3500.
24. 🟡 `backup-db.js` dump `slot_allocations` trước `settlement_periods` (và email_* có thứ tự ngẫu nhiên), nên SQL khôi phục lỗi FK.
25. 🟡 Khởi động thì lượt cleanup đầu chạy sau 1 chu kỳ (docs cũ ghi 10s).

## Gọi API ChatGPT (chi tiết ở `06` §9)

26. 🔴 Mời bị timeout hoặc lỗi mạng nhưng ChatGPT thực ra đã gửi lời mời. DB không có dòng nào, nên khi khách vào farm thì cleanup kick họ vì "unauthorized".
27. 🔴 Quét tìm email để kick coi trang sai định dạng là rỗng, nên có thể đánh dấu removed (`MEMBER_REMOVED_RECONCILED`) trong khi người đó vẫn ở trong farm.
28. 🟠 Kick thủ công không chạy trong khóa member, nên có thể chạy chồng với cleanup hoặc gia hạn.
29. 🟠 Proxy cấu hình sai thì app chạy thẳng không qua proxy. Nếu bản mới dùng `fetch` có sẵn của Node, tùy chọn `agent` bị bỏ qua mà không báo lỗi.
30. 🟡 Gia hạn member chưa bị removed không kiểm tra người đó còn trong farm không.
31. 🟡 Timeout được nhận ra bằng cách tìm chuỗi trong message lỗi, cách này dễ vỡ.

## Tài liệu cũ lệch code

- `package.json` có `test:team-history`, `test:settlement` nhưng file không tồn tại. Docs cũ nói có unit-test NET=0, nhưng không có.
- LOGGING.md cũ liệt kê các code không bao giờ được ghi (`REMOVE_FETCH_TEAM_DIRECTORY_ERROR`, `REMOVE_MISSING_USER_ID`, `REMOVE_EMAIL_NOT_FOUND`, `PENDING_INVITE_CANCEL_ERROR`, `PENDING_INVITE_NETWORK_ERROR`, `PENDING_INVITE_DB_CLEANED`) và thiếu nhiều code thật. Danh mục đúng ở `04` §10.
