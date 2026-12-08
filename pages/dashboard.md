# Tổng quan (`/dashboard`)

- **Ai dùng:** Mọi vai trò, nội dung theo vai trò.
- **Đặc tả:** xlsx 3.1 #10 (token sắp hết hạn), 3.3 #7–#8 (proxy), 7.1 #3–#5 (leo quyền, mất quyền Team), 8.5 #1 (nhật ký bị can thiệp), 9.1 #8 (quá 2 ngày không sao lưu). (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có.
- **Backend:** Module `alerts` (`GET /alerts/v1/alerts`, `POST /alerts/v1/alerts/:alertId/seen`).
- **Bảng DB:** `owner_alerts`.

## Đã có (cụm 1, 2026-12-08)

- Danh sách **Cảnh báo** cho Owner và Admin, khẩn (đỏ) trước: Leo quyền, Gỡ leo quyền thất bại, Mất quyền owner, ChatGPT chặn proxy, Người lạ, Lệch số chỗ (cam). Mỗi dòng: câu mô tả, Team (bấm để mở), giờ, số lần lặp lại. Phân trang ở backend, 50 cảnh báo một trang (mỗi người lạ một cảnh báo nên có thể rất nhiều). Bấm "Đã xem" thì ở lại trang đang xem. Cảnh báo của Team đã ngừng dùng không hiện. "Gỡ leo quyền thất bại" ghi rõ Team đã tự tạm dừng (ChatGPT từ chối) hay vẫn chạy (lỗi kết nối, lượt sau thử lại).
- Chỉ Owner bấm **Đã xem** để ẩn; lặp lại sau đó thì hiện dòng mới. Seller chỉ thấy lời chào.

## Sẽ có

- Cảnh báo khẩn cho Owner: nhật ký bị can thiệp, sao lưu quá hạn
- Cảnh báo kỹ thuật: token sắp hết hạn, proxy lỗi, Gmail mất kết nối
- Số liệu nhanh: khách sắp hết hạn, lượt chưa kết toán của mình

Code: `frontend/modules/dashboard/` (component, Server Action, gọi API). `frontend/app/(app)/dashboard/page.tsx` chỉ ghép lại.
