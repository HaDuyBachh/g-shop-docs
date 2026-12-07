# 05 — Danh sách API (bản cũ)

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** API bản cũ, chỉ tham khảo. Bản mới tự thiết kế theo `11-yeu-cau-moi.md` và `Danh-sach-tinh-nang.xlsx`; mọi quyền kiểm tra ở backend theo vai trò Owner/Admin/Seller.

Mọi response JSON có dạng `{ success: boolean, error?: string, ... }`. Mọi `/api/*` cần Bearer access token, **trừ** `POST /api/auth/login`, `POST /api/auth/refresh`, `GET /api/email/oauth/callback`. Token cũng nhận qua `?token=` (dùng cho tải file).

Quyền: **SA** = super_admin; **OWN** = admin thường bị lọc theo `added_by`; **ALL** = mọi admin.

## Auth

| Method & path | Quyền | Body / Query | Trả về |
|---|---|---|---|
| POST /api/auth/login | public | `{username,password}` | `{accessToken, refreshToken, user}` |
| POST /api/auth/refresh | public | `{token}` (refresh) | `{accessToken}`; 403 nếu hết hạn/thu hồi |
| GET /api/auth/me | ALL | | `{user}` |
| POST /api/auth/change-password | ALL | `{oldPassword,newPassword}` | thu hồi mọi phiên |
| GET /api/auth/admins | SA | | `{admins:[{id,username,role,created_at}]}` |
| POST /api/auth/admins | SA | `{username,password,role}` | |
| PUT /api/auth/admins/:id | SA | `{username,password?,role}` | tăng session_version |
| DELETE /api/auth/admins/:id | SA | | không xóa chính mình |

## Farm

| Method & path | Quyền | Ghi chú |
|---|---|---|
| GET /api/teams | ALL | kèm `current_slots`, token đã mask |
| POST /api/teams | ALL ⚠️ | `{name, account_id, bearer_token, max_slots, client_build_number, client_version}` |
| PUT /api/teams/:id | ALL ⚠️ | trường trống = giữ cũ; status ∈ active/inactive |
| DELETE /api/teams/:id | ALL ⚠️ | xóa cứng (cascade) |

## Mời / xóa

| Method & path | Quyền | Body | Ghi chú |
|---|---|---|---|
| POST /api/invite/lookup | ALL | `{emails[], teamId?}` | chỉ DB → `results[{email, eligible, history[]}]` |
| POST /api/invite | ALL | `{emails[], plan:'month'\|'year'\|'custom', days?, teamId?}` | `role` khác standard-user → 403 |
| POST /api/remove-users/lookup | OWN | `{emails[]}` | chỉ DB → `results[{email, candidates[{email,team_id,team_name}]}]` |
| POST /api/remove-users | OWN | `{targets:[{email,teamId}]}` | `results[{email,success,team_name,message|error}]` |

## Member

| Method & path | Quyền | Ghi chú |
|---|---|---|
| GET /api/members?team_id= | OWN | snapshot (kèm team_name) |
| GET /api/members/profile?email= | OWN | `{current_teams, history:{members, allocations, logs}}` |
| GET /api/members/expiry-feed?offset= | OWN | `{items[{type:'expiring'\|'kicked', email, team_name, expires_at, kicked_at}], hasMore, next_offset, notification_template}` |
| GET /api/members/check-openai/:teamId | ALL ⚠️ | `{team_id, active_emails, joined_count, checked_at}` |
| POST /api/members/renew | OWN | `{memberId, days}` |
| POST /api/members/change-email | OWN | `{memberId, newEmail}` |
| GET /api/members/real/:teamId, GET /api/members/real, GET /api/team-users/:teamId | ALL ⚠️ | debug: so sánh API ↔ DB. UI hiện không dùng; bản mới bỏ hoặc giới hạn SA |
| DELETE /api/members/:id | ALL ⚠️ | chỉ đánh dấu removed trong DB, không gọi ChatGPT; UI không dùng |

## Logs

| Method & path | Quyền | Query |
|---|---|---|
| GET /api/logs | ALL (che email người khác) | `team_id, email, action, event_code, actor, date_from, date_to, limit` (mặc định 500) |
| GET /api/member-activity-logs | ALL (che) | `team_id, email, category, date_from, date_to, page, page_size≤100` → `{logs,total,page,page_size,page_count}` |
| GET /api/logs/export | ALL ⚠️ (không che) | như /api/logs → CSV |

## Kết toán (tất cả SA)

| Method & path | Ghi chú |
|---|---|
| GET /api/periods | `{periods[...slot_count], open}` |
| POST /api/periods/open | `{name?, note?}` |
| POST /api/periods/:id/close | `{period, stamped}` |
| POST /api/periods/:id/reopen | `{period, unstamped}` |
| DELETE /api/periods/:id | `{unstamped}` |
| GET /api/periods/:id/report | full JSON aggregate theo admin |
| GET /api/periods/:id/report-summary | `{period, total_slots, total_slot_days, summary[admin], team_summary[], admin_team_summary[]}` |
| GET /api/periods/:id/report-page?page=&limit= | `{rows[], page, limit, total, total_pages}` |
| POST /api/periods/:id/prices | `{team_prices:{id:price}, team_owners:{id:username}}` |
| GET/POST /api/periods/:id/export.xlsx | body `{team_prices, team_owners}` hoặc `{price_per_slot}` |
| GET/POST /api/periods/:id/diff-report | JSON so lệch logic cũ |
| GET/POST /api/periods/:id/diff-export.xlsx | Excel so lệch |
| GET/POST/PUT/DELETE /api/ownerships | CRUD farm_ownerships (logic nền) |
| GET /api/revenue?from=&to= | `computeRevenue` → `{detail, settlement, summary}` |

## Email (tất cả SA, trừ callback)

| Method & path | Ghi chú |
|---|---|
| GET /api/email/oauth/url | `{url}` |
| GET /api/email/oauth/callback | public; trả trang HTML tự đóng |
| POST /api/email/oauth/disconnect | |
| GET /api/email/settings | `{settings, provider_enabled}` |
| PUT /api/email/settings | `{enabled, reminder_days, daily_limit, send_interval_seconds, active_template_id}` → `{settings, scan}` |
| GET/POST /api/email/templates, PUT /api/email/templates/:id | `{name, subject, html_body, text_body}` |
| POST /api/email/templates/:id/preview | `{preview:{subject,html,text}}` |
| GET /api/email/queue | `status, email, team_id, date, page, limit` |
| POST /api/email/scan | `{scan:{queued,duplicated,scanned,skipped}}` |
| POST /api/email/test | `{email, template_id?, days_left?, team_name?}` |
| POST /api/email/send-now | `{queue_ids[]}` |
| POST /api/email/queue/:id/cancel | |
| GET /api/email/stats | `{stats, quota:{daily_limit,sent_today,remaining_today}, provider_enabled, settings}` |

## Cài đặt / cleanup / health

| Method & path | Quyền | Ghi chú |
|---|---|---|
| GET /api/settings | SA | `{settings, cleanup: runtimeStatus}` |
| PUT /api/settings/cleanup | SA | `{cleanup_interval_seconds: 600..86400}` |
| PUT /api/settings/cleanup-enabled | SA | `{enabled: boolean}`; 409 nếu env khóa |
| PUT /api/settings/expiry-notification | SA | `{template}` |
| POST /api/cleanup/run | SA | `{team_id?}` → chạy nền, trả ngay `{team, next_team}` |
| GET /api/cleanup/status | ALL | runtimeStatus |
| GET /api/health | ALL | `{status:'ok', timestamp, cleanup_running}` |

`runtimeStatus` = `{running, scheduler_enabled, enabled_in_settings, disabled_by_env, interval_seconds, min_interval_seconds, max_interval_seconds, last_team{id,name,scanned_at}, current_team{id,name,started_at}, next_team, active_teams[], next_run_at, blocked_until, blocked_reason}`.

Route frontend: `GET /revenue/:id` trả `index.html` (SPA).
