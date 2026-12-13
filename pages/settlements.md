# Kết toán (`/settlements`)

- **Ai dùng:** Owner: mọi người bán, đóng kỳ, mở lại, đánh dấu thanh toán, dòng điều chỉnh, xuất Excel. Seller: chỉ xem của mình, xuất Excel khi Owner bật quyền xuất. Admin: gửi yêu cầu, Owner duyệt thì chỉ xem trong 24 giờ, không xuất.
- **Đặc tả:** xlsx 5.1 #16 #17, 5.2–5.4. Docs `11` §4 (thay toàn bộ `07`) ở `zz_bach_docs/claude-docs/`. Quyết định: `trien-khai/2026-12-10-cum-3.md`.
- **Route con:** `/settlements/[sellerId]` (lượt chưa kết toán, đóng kỳ, lịch sử kỳ; `?dong-ky=1` mở luôn màn hình xác nhận), `/settlements/periods/[code]` (một kỳ KY0001…), `/settlements/monthly?month=YYYY-MM` (thống kê tháng).
- **Backend:** module `settlements` (`backend/README.md`, mục Kết toán).
- **Bảng DB:** `sales`, `sale_adjustments`, `settlement_periods`, `settlement_period_items` (migration 0018), `approval_requests` và `user_grants` cho Admin xin xem, `member_events` cho cột "Về sau".

## Đã có (cụm 3, 2026-12-10)

- Bảng theo người bán (Owner một dòng riêng): số ngày và số lượt chưa kết toán, số kỳ đã đóng, kỳ gần nhất, tổng cả hệ thống. Seller chỉ thấy dòng của mình.
- Chi tiết lượt: mã lượt, loại, email lúc ADD, Team, thời điểm, số ngày, đã điều chỉnh bao nhiêu, khách hiện tại (email và Team hiện tại nếu đã đổi, trạng thái, hạn, ai gỡ và lý do), "Về sau" (gỡ, mời lại, đổi email, chuyển Team, gia hạn…), thuộc kỳ nào.
- Dòng điều chỉnh (chỉ Owner, bắt buộc lý do): lượt chưa kết toán thì nằm trong kỳ đang mở; lượt đã đóng kỳ thì vào kỳ đóng kế tiếp. Không cho lượt về dưới 0 ngày.
- Đóng kỳ: màn hình xác nhận (người bán, email quản lý, tổng lượt, tổng ngày, danh sách), chốt đúng danh sách đã hiện, mã `KY0001` tăng dần cho cả shop. Bấm 2 lần hoặc 2 tab: chỉ lần đầu được, lần sau báo "Kỳ đã được đóng" và tải lại số.
- Mở lại kỳ gần nhất của người bán (bắt buộc lý do): kỳ thành "Đã hủy do mở lại", tổng về 0, lượt trả về danh sách chưa kết toán, mã kỳ giữ để tra cứu. Kỳ đã thanh toán phải bỏ đánh dấu trước.
- Đánh dấu / bỏ đánh dấu "Đã thanh toán" (bỏ đánh dấu bắt buộc lý do). Chỉ ghi nhận trên web.
- Lịch sử kỳ, xuất Excel `.xlsx` thật: kỳ (`<user>_KetToan_KY0001.xlsx`), tạm tính (`<user>_KetToan_TamTinh_YYYYMMDD.xlsx`, ghi "TẠM TÍNH – chưa chốt"), tháng (`ThongKe_YYYY-MM.xlsx` cả shop, hoặc `<user>_ThongKe_…` một người).
- Thống kê theo tháng (giờ Việt Nam): lượt tính toàn bộ số ngày vào tháng bán, dòng điều chỉnh vào tháng tạo; không phụ thuộc kỳ.
- Admin xin xem: nút gửi yêu cầu ở trang này, Owner duyệt ở Yêu cầu duyệt ("Đồng ý cho xem 24 giờ"), Owner tắt sớm ở bảng kết toán. Mọi lần xem, xuất, đóng, mở lại, điều chỉnh đều ghi nhật ký.
- Mời, Gia hạn, Mua lại: tự nhập trên 365 ngày phải tích "đã kiểm tra lại" mới bấm được (5.1 #17).

## Chưa làm

- Tính tiền (tổng ngày × giá một ngày): sheet ghi "sau này nếu cần", chưa làm.

Code: `frontend/modules/settlements/` (component, chữ, dựng file Excel ở `xlsx/`), `frontend/api/settlements/` (đọc và Server Action). `frontend/app/(app)/settlements/` chỉ ghép lại.

## Bố cục (đợt giao diện, chủ dự án chốt 2026-12-12)

- Bảng kết toán chỉ còn nút "Xem chi tiết". Nút "Đóng kỳ" chỉ có ở trang `/settlements/[sellerId]`, nơi liệt kê các lượt sẽ chốt.
- Trang chi tiết vẫn nhận `?dong-ky=1` (mở ngay màn xác nhận), nhưng bảng không còn tạo link này.
- Các bảng Kết toán căn giữa theo chiều dọc. Tiêu đề cột số được xuống 2 dòng.
- Di chuột vào hàng thì hàng sáng lên. Bấm chỗ nào trên hàng cũng mở trang chi tiết, Ctrl/Cmd + bấm thì mở tab mới (`modules/ui/components/LinkRow`).
