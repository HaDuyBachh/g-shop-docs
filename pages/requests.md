# Yêu cầu duyệt (`/requests`)

- **Ai dùng:** Owner: duyệt hoặc từ chối mọi yêu cầu, chuyển quyền trực tiếp. Seller, Admin: xem yêu cầu của mình (menu ghi "Yêu cầu của tôi").
- **Đặc tả:** xlsx 4.2 (chuyển quyền), 2.4 #12 (đổi email quá số lần), 5.2 #6 (Admin xin xem kết toán). (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có.
- **Backend:** Module `requests`; duyệt chuyển quyền thì gọi sang `members`.
- **Bảng DB:** `approval_requests` (một bảng cho cả 3 loại, migration 0012), `user_notifications`, `member_events` (đổi chủ), `user_grants` (`admin_billing_view`).

## Sẽ có

- Yêu cầu chuyển quyền quản lý khách (tự hủy sau 7 ngày)
- Yêu cầu đổi email khi đã đổi quá số lần cho phép
- Yêu cầu xem kết toán của Admin (xem được 24 giờ)
- Owner bấm Đồng ý hoặc Từ chối; người gửi nhận thông báo

Code: `frontend/modules/requests/` (component, Server Action, gọi API). `frontend/app/(app)/requests/page.tsx` chỉ ghép lại.
