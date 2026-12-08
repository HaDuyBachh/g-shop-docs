# Lịch sử bán hàng (`/history`)

- **Ai dùng:** Mọi vai trò. Seller chỉ thấy thao tác trên khách của mình; Owner, Admin thấy tất cả.
- **Đặc tả:** xlsx 8.4 #5; 2.5 #11. (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có.
- **Backend:** Module `logs` (đọc `audit_log`, lọc theo chủ khách ở backend).
- **Bảng DB:** `audit_log`, `member_stints`.

## Sẽ có

- Mọi thao tác trên khách: mời mới, mời lại, gia hạn, mua lại, đổi email, gỡ, bị dọn tự động gỡ, chuyển quyền
- Lọc theo ngày (giờ Việt Nam) và loại thao tác

Code: `frontend/modules/history/` (component, Server Action, gọi API). `frontend/app/(app)/history/page.tsx` chỉ ghép lại.
