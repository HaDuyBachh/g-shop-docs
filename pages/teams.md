# Team (`/teams`)

- **Ai dùng:** Owner, Admin. Đổi Gmail owner của Team: chỉ Owner.
- **Đặc tả:** xlsx 3.1, 3.2; 2.1 #8; 2.6; 8.3. Docs `06`, `11` §5. (`zz_bach_docs/claude-docs/`)
- **Route con:** `/teams/[teamId]`: thành viên của Team, đối chiếu với ChatGPT, email miễn trừ, người ngoài hệ thống.
- **Backend:** Module `teams`; adapter ChatGPT (`/users`, `/invites`) qua proxy; token mã hóa bằng TOKEN_ENCRYPTION_KEY.
- **Bảng DB:** `teams`, `team_exemptions`, `members`; chưa có migration: `stranger_sightings`.

## Đã có (bản đầu)

- Danh sách Team: chỗ đã dùng / tối đa, trạng thái (Hoạt động, Đã đầy, Tạm dừng), số ngày còn lại của token, 4 số tổng; cột Xem, Sửa, Tạm dừng, Ngừng dùng
- Cảnh báo token hết hạn hoặc còn từ 2 ngày trở xuống
- Thêm, sửa, tạm dừng / bật lại, ngừng dùng Team. Token mã hóa AES-256-GCM, chỉ hiện 6 ký tự cuối; để trống khi sửa thì giữ token cũ
- Đổi Gmail owner: chỉ Owner (backend chặn Admin)
- Trang Team: thông tin, email miễn trừ (thêm, bỏ), thành viên:
  - Một nhãn Tình trạng cho mỗi người, cột Kiểm tra ghi lần cuối kiểm tra trên ChatGPT ("12 phút trước"), quá 1 giờ thì chữ màu cam; rê chuột xem giờ chính xác
  - Lọc: tìm email hoặc người bán; Đã mời / Đã gỡ / Tất cả; nút nhãn có số lượng; "Cần xử lý"; ngày hết hạn; ngày thêm; Owner lọc thêm theo người bán và xuất CSV
  - Bộ lọc nằm trên URL, gửi link là người khác thấy đúng danh sách đang lọc

## Quyết định 2026-12-08: trạng thái thành viên

Khác xlsx 3.1 (5 trạng thái). Thay bằng 2 cột trong `members` (migration `0007_member_seat_state`):

- `sale_status`: phía bán hàng, chỉ `invited` hoặc `removed`
- `seat_state`: ChatGPT thấy gì ở lần kiểm tra gần nhất: `unverified`, `pending`, `joined`, `elevated`, `absent` (nhãn tiếng Việt trong bảng `seat_states`). Kèm `seat_checked_at`, `seat_joined_at`, `seat_role`

Màn hình ghép 2 cột thành 1 nhãn, mã `<sale_status>_<kết quả>` (`frontend/modules/teams/memberState.ts`):

| sale_status | seat_state | Mã nhãn | Nhãn |
|---|---|---|---|
| invited | joined | `invited_active` | Đang dùng |
| invited | pending | `invited_pending` | Chờ chấp nhận |
| invited | unverified | `invited_unverified` | Chưa xác minh |
| invited | absent | `invited_missing` | Mất chỗ (cần xử lý) |
| invited | elevated | `invited_elevated` | Sai quyền (cần xử lý) |
| removed | absent | `removed_confirmed` | Đã gỡ |
| removed | unverified | `removed_unverified` | Chưa xác minh |
| removed | joined, pending, elevated | `removed_lingering` | Gỡ chưa xong (cần xử lý) |

Khi xem "Tất cả", hai nhãn "Chưa xác minh" có thêm chữ đứng trước: "Mời ·" và "Gỡ ·".

Cập nhật `seat_state`: ngay sau lệnh mời và lệnh gỡ của mình (không chờ lượt quét), sau mỗi lượt quét đầy đủ, và khi bấm "Kiểm tra email này" (chỉ kết luận khi tìm thấy). Chỗ đã dùng = `sale_status = 'invited'` cộng người đã gỡ mà ChatGPT vẫn thấy.

Dữ liệu fake (`npm run fake:import` ở backend) cho mỗi Team đủ 8 nhãn, giờ kiểm tra trộn mới (dưới 1 giờ), cũ (1–3 giờ) và không rõ.

## Chưa làm

- Nút "Kiểm tra email này" và cập nhật `seat_state` sau mời, gỡ, quét: cần adapter ChatGPT
- Đối chiếu với ChatGPT, "Kiểm tra khách đã vào Team chưa": đang hiện giao diện, nút tắt. Cần adapter ChatGPT qua proxy
- Trạng thái proxy và nút Đổi proxy: chuyển sang màn Cài đặt (`frontend/modules/settings`)
- Người ngoài hệ thống: chưa có migration `stranger_sightings`
- Ghi nhật ký (`audit_log`) cho thêm, sửa, đổi Gmail owner, tạm dừng, ngừng dùng
- Gửi email cho Owner khi token còn từ 2 ngày trở xuống

Code: `frontend/modules/teams/` (component, Server Action, gọi API); `frontend/app/(app)/teams/page.tsx` và `frontend/app/(app)/teams/[teamId]/page.tsx` chỉ ghép lại.
