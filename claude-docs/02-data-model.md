# 02 — Mô hình dữ liệu

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** schema dưới đây là của bản cũ. Gợi ý dữ liệu cho bản mới (users có vai trò owner/admin/seller, sổ cái lượt `sales`, ngày bảo lưu, kỳ theo Seller, hash chain nhật ký…) xem `11-yeu-cau-moi.md` §11.

Schema của bản cũ (PostgreSQL), tạo bằng `CREATE TABLE IF NOT EXISTS` khi server khởi động. Mọi `TIMESTAMP` lưu **UTC** (không timezone).

## Sơ đồ quan hệ

```
admins                         (username được dùng làm added_by / owner / actor — liên kết bằng TEXT, không FK)
teams (1) ──< members          (snapshot hiện tại, UNIQUE(team_id,email))
teams (1) ──< slot_allocations (sổ cái append-only) ──> settlement_periods (period_id, nullable)
teams (1) ──< farm_ownerships  (owner + giá theo khoảng ngày — logic nền, UI không dùng)
teams (1) ──< logs             (audit; team_id ON DELETE SET NULL)
members (1) ──< email_queue    (member_id ON DELETE SET NULL)
email_templates (1) ──< email_queue ──< email_events
email_settings, app_settings   (singleton id=1)
```

## 1. `admins`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | SERIAL PK | |
| username | TEXT UNIQUE NOT NULL | Dùng làm khóa nghiệp vụ ở nhiều bảng khác (added_by, owner, actor). |
| password | TEXT | bcrypt (cost 10) |
| role | TEXT | `admin` \| `super_admin` |
| session_version | INT NOT NULL DEFAULT 0 | Tăng khi đổi/reset mật khẩu hoặc sửa tài khoản, làm mọi JWT cũ mất hiệu lực. |
| created_at | TIMESTAMP | |

Seed `admin`/`admin` (super_admin) **chỉ khi bảng trống**.

> Rewrite: đổi username sẽ làm "đứt" liên kết với `members.added_by` và dữ liệu kết toán cũ. Nên cấm đổi username, hoặc chuyển sang FK `admin_id` và giữ `username` để hiển thị.

## 2. `teams` (farm)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | SERIAL PK | |
| name | TEXT | |
| account_id | TEXT UNIQUE | Account ID workspace ChatGPT |
| bearer_token | TEXT | **Nhạy cảm**. API list chỉ trả `'***' + 8 ký tự cuối`. Sửa farm mà để trống token thì giữ token cũ. |
| max_slots | INT DEFAULT 7 | Giới hạn số member hệ thống được mời (có farm tới vài trăm). |
| client_build_number, client_version | TEXT | Header `oai-client-*` tùy chỉnh, rỗng thì dùng mặc định. |
| status | TEXT | `active` \| `inactive`. Farm inactive không được mời và không bị cleanup. |
| created_at, updated_at | TIMESTAMP | |

**Số đang quản lý (`current_slots`)** = `COUNT(members WHERE team_id=… AND status != 'removed')`. Số này dùng để giữ chỗ và chặn mời quá `max_slots`. Nó **không phải** số người đã vào thật.

## 3. `members` — SNAPSHOT trạng thái hiện tại

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | SERIAL PK | |
| team_id | FK teams ON DELETE CASCADE | |
| email | TEXT lowercase | |
| role | TEXT DEFAULT 'standard-user' | Chỉ hỗ trợ `standard-user`. Bản ghi role khác thì bị chặn gia hạn/đổi email. |
| status | TEXT | `invited` (đang quản lý) \| `removed` |
| invited_at | TIMESTAMP | Lần mời/mời lại gần nhất |
| expires_at | TIMESTAMP | Hạn dùng |
| added_by | TEXT | username admin mời |
| chatgpt_member_id | TEXT nullable | ID user phía ChatGPT, học dần khi quét `/users`. Xóa về NULL khi removed, đổi email hoặc mời lại. |
| api_response | JSONB | Response invite |
| | | **UNIQUE(team_id, email)** |

Index: `team_id`, `email`, `status`, partial `(expires_at) WHERE status!='removed'`, `(team_id, chatgpt_member_id) WHERE NOT NULL`.

Hành vi quan trọng:
- Mời lại cùng (farm, email) dùng `ON CONFLICT DO UPDATE` để **ghi đè** role, status, added_by, expires_at, invited_at. Vì vậy **mất lịch sử**, không dùng bảng này để tính tiền.
- Một email có thể có ở **nhiều farm** khác nhau, nhưng không được có 2 bản ghi active trong **cùng** farm.

## 4. `slot_allocations` — SỔ CÁI cấp slot (nguồn kết toán)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | SERIAL PK | |
| team_id | FK teams (ON DELETE CASCADE ⚠️) | |
| email | TEXT | |
| added_by | TEXT | admin chịu chi phí |
| role | TEXT | |
| action | TEXT | Nguồn tạo dòng: `invite` \| `renew` \| `change_email` (import cũng ghi `invite`) |
| started_at | TIMESTAMP DEFAULT now | Bắt đầu chiếm slot |
| expires_at | TIMESTAMP | Hạn dự kiến |
| ended_at | TIMESTAMP nullable | Thời điểm dòng bị đóng; NULL = đang mở |
| end_reason | TEXT | `removed` \| `renewed` \| `change_email` \| `reopened` \| `imported` |
| period_id | FK settlement_periods nullable | Kỳ đã khóa dòng này; NULL = thuộc kỳ đang mở |

Index: `team_id`, `email`, `period_id`, partial `(team_id, email) WHERE ended_at IS NULL`.

**Bất biến:** với mỗi (team_id, email) có **tối đa 1 dòng mở** (`ended_at IS NULL`). Mọi hàm mở dòng mới đều đóng dòng đang mở trước.

**Vòng đời:**

| Sự kiện | Thao tác trên sổ cái |
|---|---|
| Mời mới | đóng dòng mở (nếu có, reason `reopened`), INSERT `action='invite'`, `expires_at` = hạn mới |
| Gia hạn (còn active) | đóng dòng mở (reason `renewed`, ended_at=now), INSERT `action='renew'`, started_at=now, expires_at = hạn mới |
| Gia hạn member đã removed (mời lại) | như trên (không có dòng mở thì chỉ INSERT `renew`) |
| Đổi email | đóng dòng email cũ (reason `change_email`), INSERT dòng email mới `action='change_email'`, **giữ expires_at cũ**, added_by cũ |
| Xóa/kick/cleanup hết hạn | đóng dòng mở (reason `removed`, ended_at=now) |
| Import lịch sử | INSERT `action='invite'`, `end_reason='imported'` (đóng hoặc mở) |

## 5. `settlement_periods`

| Cột | Ghi chú |
|---|---|
| id | PK |
| name | tùy chọn |
| start_date DATE | Lúc mở kỳ = `MAX(end_date)` các kỳ đã đóng, hoặc ngày `started_at` nhỏ nhất của allocation chưa thuộc kỳ |
| end_date DATE | NULL khi đang mở; = `CURRENT_DATE` khi đóng |
| status | `open` \| `closed` (tối đa 1 kỳ open) |
| opened_at, closed_at, created_at | |
| note | |
| price_config JSONB | `{ "team_prices": { "<team_id>": <giá/slot/tháng> }, "team_owners": { "<team_id>": "<username>" } }` |

## 6. `farm_ownerships` (logic nền, UI hiện không dùng)

`id, team_id, start_date DATE, end_date DATE, owner_admin TEXT, price_per_slot INT, note, created_at`. Dùng cho API `/api/revenue` (xem `07`).

## 7. `logs` (audit, append-only)

| Cột | Ghi chú |
|---|---|
| id, created_at | |
| team_id (ON DELETE SET NULL), team_name | lưu cả tên để còn đọc được khi farm bị xóa |
| email | email chính |
| action | nhóm rộng: `invite`, `remove`, `member_removed`, `renew`, `change_email`, `auto_cleanup`, `team_created/updated/deleted`, `email`, `settings` |
| status | `success` \| `warning` \| `error` |
| event_code | mã cố định (danh mục ở `04` §10) |
| actor | username hoặc `system` |
| subject_type | `member` \| `team` \| `system` |
| message | `EVENT_CODE \| key=value \| key=value` (sinh từ metadata) |
| metadata JSONB | chi tiết có cấu trúc |
| api_response JSONB | response ChatGPT để debug |

Index: `team_id`, `created_at`, `event_code`, `actor`, `LOWER(email)`, partial `(created_at) WHERE event_code='CLEANUP_MEMBER_REMOVED' AND status='success'`.

## 8. Email

**`email_settings`** (singleton id=1): `enabled BOOL`, `reminder_days JSONB` (vd `[7,5,3,1]`), `daily_limit INT ≤500`, `send_interval_seconds INT (≥5, mặc định 20)`, `active_template_id`, `google_email`, `oauth_refresh_token` (**nhạy cảm**), timestamps.

**`email_templates`**: `id, name, subject, html_body, text_body, status ('active'|'archived'), created_by, updated_by, timestamps`. Biến: `{{email}} {{team_name}} {{expires_at}} {{days_left}} {{added_by}} {{support_contact}}`. Seed template "Nhắc gia hạn GPT".

**`email_queue`**: `id, type ('reminder'|'test'), member_id, team_id, email, added_by, expires_at, days_left, template_id, subject_snapshot, html_snapshot, text_snapshot, scheduled_at, status, attempt_count, last_error, provider_message_id, dedupe_key UNIQUE, created_by, created_at, updated_at, sent_at`.
Status: `queued` → `reserved` → `sent` | `failed` | `skipped`; `cancelled` (admin hủy). Lỗi tạm thời đưa job về `queued` với `scheduled_at` mới.
`dedupe_key = type:member_id:email:expires_at_iso:days_left:template_id` (email test thêm `:timestamp`).

**`email_events`**: `id, queue_id (CASCADE), event_code, status, message, metadata, created_at`.

## 9. `app_settings` (singleton id=1)

| Cột | Ghi chú |
|---|---|
| cleanup_enabled BOOL DEFAULT false | bật scheduler |
| cleanup_interval_seconds INT 600–86400 | khoảng cách giữa 2 lượt (mỗi lượt quét 1 farm) |
| cleanup_last_team_id, cleanup_last_team_name, cleanup_last_run_at | con trỏ vòng xoay, sống qua restart |
| expiry_notification_template TEXT | mặc định `Email {{email}} sắp hết hạn vào ngày {{expires_at}}. Xin mời quý khách gia hạn!` (bắt buộc chứa `{{email}}` và `{{expires_at}}`, ≤2000 ký tự) |
| updated_by, created_at, updated_at | |
