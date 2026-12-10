# Lịch sử bán hàng (`/history`)

- **Ai dùng:** Mọi vai trò. Owner, Admin thấy tất cả (Admin chỉ xem). Seller chỉ thấy việc xảy ra **lúc khách còn do mình quản lý**.
- **Đặc tả:** xlsx 8.4 #5 (lịch sử bán hàng), 2.5 #11 (lịch sử sử dụng), 4.2 #6 (Seller cũ thấy khách đã chuyển đi). `tinh-nang.md` §2.1, bảng "Quyết định cho cụm 2".
- **Route con:** `/history/customers/[memberId]`: lịch sử sử dụng của một khách.
- **Backend:** module `history` (chỉ đọc). `GET /history/v1/events`, `GET /history/v1/customers/:memberId`.
- **Bảng DB:** `member_events`, `member_stints`, `members` (chuỗi `previous_member_id`), `sales` (số ngày, bán thử).

## Đã có (cụm 2 đợt 8, 2026-12-10)

- Danh sách mọi thao tác trên khách, mới nhất trước, 50 dòng một trang: Mời mới, Mời lại, Gia hạn, Mua lại, Đổi email, Chuyển Team, Gỡ, Dọn tự động gỡ, Chuyển quyền, Hủy bảo lưu.
- Cột: thời gian (giờ Việt Nam), thao tác, khách (email, Team), chi tiết (số ngày, hạn cũ → hạn mới, bảo lưu, email cũ → mới, Team cũ → mới…), người làm (Hệ thống / Bạn / tên), người bán lúc đó (Owner, Admin).
- Lọc trên URL: loại thao tác, email (khớp cả email cũ và mới của lần đổi), Team (cả Team cũ và mới của lần chuyển), người bán (Owner, Admin), từ ngày đến ngày (giờ Việt Nam, tính cả ngày cuối).
- Bấm email mở lịch sử sử dụng của khách: các email và Team của khách (chuỗi đổi email / đổi Team), mỗi lần ở trong một Team một dòng (vào lúc, rời lúc, đã ở bao lâu, ai gỡ, lý do), và mọi thao tác của khách.
- Trang Khách hàng có link "Lịch sử" dưới tên Team của mỗi dòng.

## Quyết định (tự chốt khi làm 2026-12-10, chờ Owner xem lại)

1. **Seller thấy gì:** dòng `member_events` có `owner_user_id` là mình (chủ lúc xảy ra). Khách bị chuyển đi: dòng cuối là "Đã chuyển cho người khác", **không có tên người nhận, không có ghi chú** của lần chuyển. Seller nhận khách chỉ thấy từ lúc nhận.
2. **Lịch sử sử dụng của Seller** bị cắt theo khoảng thời gian khách là của mình: lần ở Team còn tiếp sau lúc chuyển thì dừng ở lúc chuyển, ghi "Đã chuyển cho người khác", không hiện ai gỡ sau đó. Seller chưa từng quản lý khách mà mở link thì bị từ chối (403, nhật ký, cảnh báo Owner như các chỗ khác).
3. **Người làm:** Seller chỉ thấy tên của chính mình ("Bạn"); người khác chỉ hiện vai trò (Owner, Admin). Owner, Admin thấy tên.
4. **Một việc một dòng:** đổi email và chuyển Team ghi 2 dòng trong `member_events` (`_out` và `_in`), trang chỉ hiện dòng `_out` kèm cả hai phía. Một lần chuyển quyền kéo theo các dòng cũ của chuỗi chỉ hiện 1 dòng (dòng mới nhất).
5. **Gỡ và Dọn tự động gỡ là 2 loại riêng:** "Gỡ" là người bấm, "Dọn tự động gỡ" là hệ thống gỡ khách hết hạn (8.4 #5 nêu riêng "bị dọn tự động gỡ").
6. **Hủy bảo lưu:** Seller thấy lý do Owner ghi (về khách của chính Seller).
7. **Không có nút xuất Excel** ở trang này (8.4 #5 không yêu cầu). Xuất nhật ký đầy đủ để cho trang `/logs` (8.4).
8. Lần thử thất bại không hiện ở đây (chỉ nằm trong `audit_log`, xem ở `/logs` sau).

## Chưa làm

- Dữ liệu giả (`fake:scenario`) chưa sinh `member_events`: local sau khi reset thì trang trống, phải bấm vài thao tác ở `/invite`, `/customers` để có dữ liệu.
- Xuất Excel lịch sử (nếu Owner muốn).
- Khách từ hệ thống cũ chưa có `member_events` / `member_stints`: trang của khách đó trống cho tới thao tác đầu tiên trên hệ thống mới (chờ bước chuyển dữ liệu).

Code: `frontend/modules/history/` (component, bộ lọc, chữ hiển thị), lời gọi backend ở `frontend/api/history/`. `frontend/app/(app)/history/page.tsx` và `history/customers/[memberId]/page.tsx` chỉ ghép lại.
