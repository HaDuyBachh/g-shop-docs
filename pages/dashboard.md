# Tổng quan (`/dashboard`)

- **Ai dùng:** Mọi vai trò, nội dung theo vai trò.
- **Đặc tả:** xlsx 3.1 #10 (token sắp hết hạn), 3.3 #7–#8 (proxy), 7.1 #3–#5 (leo quyền, mất quyền Team), 8.5 #1 (nhật ký bị can thiệp), 9.1 #8 (quá 2 ngày không sao lưu). (`zz_bach_docs/claude-docs/`)
- **Route con:** Không có.
- **Backend:** Gom cảnh báo từ các module; không có bảng riêng.
- **Bảng DB:** —

## Sẽ có

- Cảnh báo khẩn cho Owner: leo quyền trong Team, mất quyền Team, nhật ký bị can thiệp, sao lưu quá hạn
- Cảnh báo kỹ thuật: token sắp hết hạn, proxy lỗi hoặc bị chặn, Gmail mất kết nối
- Số liệu nhanh: khách sắp hết hạn, lượt chưa kết toán của mình

Code: `frontend/modules/dashboard/` (component, Server Action, gọi API). `frontend/app/(app)/dashboard/page.tsx` chỉ ghép lại.
