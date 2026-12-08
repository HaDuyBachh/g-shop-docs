# Kết toán (`/settlements`)

- **Ai dùng:** Owner: mọi người bán, đóng kỳ, mở lại, điều chỉnh, xuất Excel. Seller: chỉ xem của mình, xuất khi Owner bật. Admin: chỉ xem 24 giờ khi Owner duyệt.
- **Đặc tả:** xlsx 5.1–5.5. Docs `11` §4 (thay toàn bộ `07`). (`zz_bach_docs/claude-docs/`)
- **Route con:** `/settlements/[sellerId]` (chi tiết lượt, đóng kỳ), `/settlements/periods/[code]` (kỳ KY0001…), `/settlements/monthly` (thống kê tháng).
- **Backend:** Module `billing`; đóng kỳ trong 1 transaction, nhận đúng danh sách id lượt đã hiện.
- **Bảng DB:** `sales`, `sale_adjustments`, `settlement_periods`, `settlement_period_items`.

## Sẽ có

- Bảng theo người bán: tổng số ngày và số lượt chưa kết toán
- Chi tiết từng lượt; Owner đóng kỳ, mở lại kỳ gần nhất, đánh dấu đã thanh toán
- Dòng điều chỉnh số ngày (chỉ Owner, bắt buộc lý do)
- Lịch sử kỳ, thống kê theo tháng, xuất Excel

Code: `frontend/modules/settlements/` (component, Server Action, gọi API). `frontend/app/(app)/settlements/page.tsx` chỉ ghép lại.
