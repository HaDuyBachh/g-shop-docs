# Khách hàng (`/customers`)

- **Ai dùng:** Owner: mọi khách. Seller: chỉ khách của mình. Admin: chỉ xem.
- **Đặc tả:** xlsx 2.1–2.6; 1.3 (Mua lại); 4.2 (nút xin chuyển quyền). Docs `11` §2, §3, §5. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/customers/[memberId]`: chi tiết 1 chỗ (1 email trong 1 Team), lịch sử sử dụng, lượt bán.
- **Backend:** Module `members` (gia hạn, mua lại, mời lại, đổi email, gỡ, kiểm tra đã vào Team).
- **Bảng DB:** `members`, `member_stints`, `sales`, `audit_log`; chưa có migration: `transfer_requests`, `email_change_requests`.

## Sẽ có

- Danh sách khách với nhãn Còn hạn / Sắp hết hạn / Hết hạn / Đã gỡ / Đã mời
- Lọc theo email, Team, trạng thái; Owner lọc thêm theo Seller
- Gia hạn, Mua lại, Mời lại, Đổi email, Gỡ
- Kiểm tra khách đã vào Team chưa
- Lịch sử sử dụng của từng khách
- Gửi yêu cầu chuyển quyền quản lý

Code: `frontend/modules/customers/` (component, Server Action, gọi API). `frontend/app/(app)/customers/page.tsx` chỉ ghép lại.
