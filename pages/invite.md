# Mời khách (`/invite`)

- **Ai dùng:** Owner, Seller. Admin chỉ khi Owner bật bán thử (tự tắt sau 24 giờ), lượt gắn cờ "Thử nghiệm".
- **Đặc tả:** xlsx 1.1, 1.2, 1.3; 2.1 #7; 2.2. Docs `11` §2–3, `06` (§0, §3, §5, §7, §9). (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có.
- **Backend:** Module `invites` (mời, mua lại), `members` (tra cứu email); gọi ChatGPT qua adapter có proxy và hàng chờ theo Team.
- **Bảng DB:** `members`, `member_stints`, `sales`, `audit_log`, `teams`.

## Sẽ có

- Mời 1 hoặc nhiều email, chọn Team hoặc để hệ thống tự chọn
- Gói 30 ngày, 365 ngày hoặc tự nhập 1–3650 ngày
- Tra cứu email trước khi mời (chỉ đọc dữ liệu, có kết quả ngay)
- Kết quả riêng cho từng email
- Danh sách khách sắp hết hạn và khách vừa bị dọn tự động gỡ hôm nay, kèm nút COPY EMAIL / COPY NỘI DUNG

Code: `frontend/modules/invite/` (component, Server Action, gọi API). `frontend/app/(app)/invite/page.tsx` chỉ ghép lại.
