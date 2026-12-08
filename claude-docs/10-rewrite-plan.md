# 10 — Kế hoạch viết lại: React + Node.js

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** kiến trúc ở §1 vẫn là gợi ý dùng được. §2–3 phần kết toán (`settlement_lines`, owner farm) và checklist §5 đã bị thay: xem `11-yeu-cau-moi.md` §4, §11 và sheet **11. Tiêu chí nghiệm thu**.

Đây là đề xuất, chưa phải quyết định đã chốt. Mục tiêu: giữ nguyên nghiệp vụ trong `03`, `04`, `07`, sửa các lỗi trong `09`, tách code rõ ràng và có test.

## 1. Kiến trúc đề xuất

```
apps/
  web/        React + Vite + TypeScript
              React Router (/, /teams, /members, /logs, /revenue, /revenue/:id, /email, /settings, /admins)
              TanStack Query (cache, refetch), form: react-hook-form + zod
              UI: tùy chọn (shadcn/ui, Ant Design…) — giữ tiếng Việt, giờ VN
  api/        Node.js + TypeScript, Express hoặc Fastify
              modules/ auth, teams, members, invites, cleanup, billing, email, logs, settings
              integrations/chatgpt  (adapter + rate limiter + proxy, xem 06)
              integrations/gmail
              db/ (Prisma hoặc Drizzle hoặc Kysely) + migrations có version
  worker/     process riêng: cleanup scheduler, email scan/worker (pg-boss hoặc BullMQ)
packages/
  shared/     zod schema + type dùng chung web/api (DTO, enum status, event_code)
  billing/    hàm thuần tính slot-day, aggregate, settlement, diff (unit test kỹ)
```

Phân lớp trong mỗi module: `routes` (validate bằng zod, kiểm tra quyền) → `service` (nghiệp vụ, transaction, lock) → `repository` (SQL). Không để logic nghiệp vụ trong route như bản cũ.

## 2. Thay đổi bắt buộc so với bản cũ

| Vấn đề cũ | Bản mới |
|---|---|
| Lock RAM | `pg_advisory_xact_lock(hash(team_id,email))` cho thao tác member; hàng đợi request theo farm trong worker hoặc Redis |
| Scheduler chạy trong web process | worker riêng, chỉ 1 instance giữ lịch (leader lock) |
| Quyền rải rác | middleware `requireRole('super_admin')` và `scopeByOwner(user)` ở tầng repository; test quyền cho từng route |
| Farm xóa cứng | soft-delete `teams.deleted_at`; FK `RESTRICT` |
| Kỳ đóng không đóng băng | bảng `settlement_lines` snapshot lúc đóng (xem `07` §6) |
| `username` làm khóa | FK `admin_id` (giữ `username` để hiển thị và cho log cũ) |
| Token qua `?token=` | cookie httpOnly + CSRF, hoặc access token trong RAM + refresh qua cookie; tải file bằng fetch blob |
| Excel tự sinh XML | `exceljs` |
| Đổi email xóa trước mời sau | mời trước, xóa sau, có trạng thái trung gian và retry |
| Cleanup kick `account-admin` | whitelist role quản trị + danh sách miễn trừ |
| Không có test nghiệp vụ | unit test billing, integration test với Postgres (testcontainers/PGlite), mock adapter ChatGPT |

## 3. Bảng mới / thay đổi schema gợi ý

- `teams.deleted_at TIMESTAMPTZ`.
- Dùng `TIMESTAMPTZ` thay `TIMESTAMP` để tránh lỗi parse timezone.
- `slot_allocations`: thêm `member_id`, `created_by_admin_id`; ràng buộc tối đa 1 dòng mở `UNIQUE (team_id, lower(email)) WHERE ended_at IS NULL`.
- `settlement_lines(period_id, allocation_id, admin, team_id, start, end, days, price, amount, kind['charge','adjustment'])`.
- `email_queue.reserved_at` + job thu hồi.
- `cleanup_exemptions(team_id, email)`.

## 4. Thứ tự làm (đề xuất)

1. **Nền tảng:** monorepo, DB + migration nhập schema cũ (giữ tên bảng), auth (login, refresh, session_version), layout React và route.
2. **Farm + member read-only:** list farm, modal member, tra cứu email, logs (đọc DB cũ). Có thể chạy song song với app cũ trên cùng DB, chỉ đọc.
3. **Adapter ChatGPT** + test mock: list users/invites, invite, delete, rate limit, proxy, nhận diện Cloudflare.
4. **Mời / gia hạn / đổi email / kick** (có lock + audit). Lúc này **tắt thao tác tương ứng ở app cũ** để tránh hai hệ thống cùng ghi.
5. **Worker cleanup** (tắt cleanup app cũ bằng `cleanup_enabled=false` trước khi bật worker mới).
6. **Kết toán** (package billing + snapshot + Excel), đối chiếu số với app cũ trên cùng kỳ đang mở.
7. **Email nhắc hạn** (OAuth, queue, worker).
8. **Cài đặt, quản trị admin, feed hạn dùng**, rồi gỡ app cũ.

## 5. Checklist nghiệm thu (so với bản cũ)

- [ ] Mời: auto-assign chọn đúng farm; không mời trùng cùng farm; hạn = bấm + N×24h; role luôn standard-user (gửi role khác → 403).
- [ ] Gia hạn còn hạn cộng từ hạn cũ; hết hạn cộng từ now; removed thì mời lại; giữ added_by.
- [ ] Đổi email giữ hạn và added_by; allocation cũ đóng `change_email`, mới mở.
- [ ] Kick đúng (email, farm); dùng ID đã lưu; 404 thì xóa ID; timeout thì kiểm tra lại.
- [ ] Adapter ChatGPT qua đủ các test ở `06` §8 (trang thiếu, HTML, 429, timeout DELETE, 404 ID cũ, 401, Cloudflare); request thật sự đi qua proxy.
- [ ] Mời bị timeout không tạo "khách ma" bị cleanup kick (`06` §9.1).
- [ ] Cleanup: chỉ `/users`; lỗi quét thì không làm gì; kiểm tra lại trong khóa; không kick owner/admin; Cloudflare thì tạm dừng.
- [ ] Đã vào/Chưa vào chỉ theo `/users` quét đủ.
- [ ] Admin thường không đọc được dữ liệu người khác qua **bất kỳ** API nào (kể cả export).
- [ ] Đổi/reset mật khẩu (UI và CLI) thu hồi phiên.
- [ ] Kỳ kết toán: mở/đóng/mở lại/xóa; số liệu kỳ đóng không đổi sau gia hạn/kick; tổng net = 0 khi đủ owner.
- [ ] Email: dedupe, quota 500/ngày theo ngày VN, giãn cách, validate lại trước khi gửi, retry 15 phút, test gửi ngay.
- [ ] Mọi thao tác ghi audit `event_code` trong danh mục `04` §10.
- [ ] Log cũ (văn xuôi) vẫn hiển thị được.
