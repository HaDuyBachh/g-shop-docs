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
  - Backend lọc, đếm và trả từng trang 50 dòng (`GET /teams/v1/teams/:teamId/members`), nút Trang trước / Trang sau; gõ tìm kiếm thì chờ 250 ms mới hỏi backend. Xuất Excel lấy đủ mọi dòng đang lọc từ `…/members/export` (chỉ Owner, tối đa 20.000 dòng). Đã thử với 2.020 thành viên: trang Team tải khoảng 0,3 giây, mỗi lần đổi trang hoặc lọc khoảng 0,5 giây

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

Cập nhật `seat_state`: ngay sau lệnh mời và lệnh gỡ của mình (không chờ lượt quét), sau mỗi lượt quét đầy đủ, và khi bấm "Kiểm tra email này" (chỉ kết luận khi tìm thấy). Chỗ đã dùng chỉ tính chỗ hợp lệ: khách hệ thống đã mời (`sale_status = 'invited'`) và không ở trạng thái sai quyền. Khách gỡ chưa xong, khách đang leo quyền và người lạ không được tính, vì đó là chỗ không hợp lệ (quyết định của Owner 2026-12-08). Khách "Mất chỗ" vẫn được tính, vì shop còn nợ khách chỗ đó. Số chỗ trống = tối đa trừ số chỗ hợp lệ; ChatGPT có nhiều người hơn thì hiện thêm "ChatGPT: N".

Dữ liệu fake (`npm run fake:import` ở backend) cho mỗi Team đủ 8 nhãn, giờ kiểm tra trộn mới (dưới 1 giờ), cũ (1–3 giờ) và không rõ.

## Đối chiếu ChatGPT và người ngoài hệ thống (cụm 1, 2026-12-08)

Tab **Đối chiếu ChatGPT** (Owner, Admin):
- **Đối chiếu ngay** (3.2): quét đủ thành viên và lời mời, cập nhật `seat_state` của mọi khách, ghi người lạ. Kết quả chia nhóm: Leo quyền, Người lạ, Hết hạn chưa gỡ, Gỡ chưa xong, Mất chỗ, Chờ chấp nhận. Chỉ gỡ người leo quyền.
- **Dọn ngay** (7.1 #14): hỏi xác nhận rồi chạy một lượt dọn cho Team này, kể cả khi Team tạm dừng hoặc dọn tự động đang tắt.
- **Kiểm tra email** (2.6): một email đang ở đâu trên ChatGPT; nếu là khách của Team thì cập nhật luôn nhãn.
- Job chạy nền; màn hình hỏi lại mỗi 1,5 giây, hiện tiến độ đọc danh sách, xong thì tải lại số liệu của trang. Mất kết nối backend (ví dụ đang khởi động lại) thì báo "Đang thử lại…" và hỏi tiếp khoảng 2 phút rồi mới dừng.
- Team tạm dừng: tắt Đối chiếu và Kiểm tra email. Admin bị giới hạn bấm (mặc định 5 phút mỗi Team): hiện lại kết quả lần trước kèm giờ.

Tab **Người ngoài hệ thống** (8.3): đọc `stranger_sightings`, mỗi dòng một nhãn: Đang trong Team / Lời mời còn đó / Gỡ thất bại (đỏ) hoặc Đã gỡ / Đã hủy lời mời / Đã tự rời / Đã thành khách hoặc miễn trừ (xám). Ghi chú: từng có quyền quản trị, số lần quay lại. Phân trang ở backend, 50 dòng một trang (nút Trang trước / Trang sau); người còn trong Team xếp trước, mới nhất trước. Sau mỗi lần đối chiếu hoặc dọn, bảng về trang 1.

Team bị hệ thống tự tạm dừng (gỡ leo quyền thất bại, Gmail owner mất quyền) hiện nhãn đỏ **Tự tạm dừng**; rê chuột xem lý do.

## Chưa làm

- Cập nhật `seat_state` ngay sau lệnh mời và gỡ của mình: cụm 2
- Nút Đổi proxy: ở màn Cài đặt, chờ TOTP
- Gửi email cho Owner khi token còn từ 2 ngày trở xuống

Code: `frontend/modules/teams/` (component, Server Action, gọi API); `frontend/app/(app)/teams/page.tsx` và `frontend/app/(app)/teams/[teamId]/page.tsx` chỉ ghép lại.
