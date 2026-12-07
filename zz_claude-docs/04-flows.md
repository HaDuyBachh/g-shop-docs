# 04 — Luồng xử lý chi tiết

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** khóa, hàng đợi và cách gọi ChatGPT vẫn dùng được. Đã bị thay: §3 Gia hạn/mời lại (giữ `added_by`, cộng từ now khi hết hạn) → `11` §3; §5 đổi email khi Team đầy → `11` §5; §7 thêm chế độ chỉ báo người lạ và ưu tiên gỡ leo quyền → `11` §7; §8 Kỳ kết toán → `11` §4.

Ký hiệu khóa:
- `lockMember(teamId,email)`: hàng đợi tuần tự theo khóa `teamId:email`. Mọi thao tác thay đổi member (mời, gia hạn, cleanup) chạy trong khóa này để cleanup không kick người vừa gia hạn.
- `teamApi(...)`: mọi request ChatGPT của một farm đi qua hàng đợi tuần tự theo farm, có giãn cách tối thiểu và retry 429 (xem `06`).

Bản cũ dùng `Map` trong RAM nên chỉ đúng khi chạy **1 process**. Bản mới chạy nhiều instance thì cần lock phân tán (Postgres advisory lock hoặc Redis).

---

## 1. Xác thực

```
POST /api/auth/login {username,password}
  → admin = SELECT by username; bcrypt.compare
  → access  = JWT{id,username,role,session_version,type:'access'}  (JWT_SECRET, 1h)
  → refresh = JWT{...,type:'refresh'}                              (JWT_REFRESH_SECRET, 7d)
Middleware mọi /api/* (trừ login, refresh, oauth callback):
  token = header Bearer || query ?token=   (query dùng cho tải CSV bằng window.open)
  verify HS256 → type đúng → id & session_version là số nguyên
  → admin = SELECT by id; tồn tại và session_version khớp → req.user = claims mới từ DB
  sai → 401; lỗi DB → 503
```

## 2. Mời thành viên

```
POST /api/invite {emails[], plan, days?, teamId?}   role trong body ≠ standard-user → 403
1. planDays = year?365 : custom?days : 30; kiểm tra số nguyên 1..3650
2. inviteStartedAt = now  (mốc tính hạn cho cả lô)
3. với mỗi email (chuẩn hóa, unique):
   a. Chọn farm:
      - teamId: farm phải active, current_slots < max_slots, email chưa active trong farm
      - auto: duyệt farm active (ORDER BY name), lấy farm đầu tiên còn chỗ và chưa có email
        không có → log INVITE_NO_SLOT{reason:'no_available_team'}
   b. lockMember(team,email):
      - kiểm tra lại isEmailInTeam (chống race) → có thì báo lỗi
      - POST chatgpt /accounts/{account_id}/invites
            {email_addresses:[email], role:'standard-user', seat_type:'default', resend_emails:true}
      - OK:
          expires_at = inviteStartedAt + planDays*24h
          TRANSACTION: UPSERT members(status='invited', added_by=user, expires_at, chatgpt_member_id=NULL, invited_at=now)
                       + openAllocation(action='invite')
          kiểm tra DB đúng email/status/expires_at (không khớp → lỗi "ChatGPT đã xử lý nhưng DB không xác nhận")
          log INVITE_SENT{plan, role, expires_at, slot_after:"n/max"}
      - API lỗi → log INVITE_API_ERROR{api_status,error}
      - lỗi mạng/timeout → log INVITE_NETWORK_ERROR{error}
      - nghỉ 600ms nếu nhiều email
4. trả results[] {email, success, team_name, error?}
```

## 3. Gia hạn / mời lại

```
POST /api/members/renew {memberId, days 1..3650}
1. đọc (team_id,email) → lockMember; trong khóa đọc lại member
2. quyền: SA hoặc member.added_by = user → không thì 403
3. member.role ≠ standard-user → 403
4. member removed và farm đầy → 400
5. base = (expires_at > now) ? expires_at : now        ← còn hạn cộng tiếp, kể cả đã removed
   newExpires = base + days*24h
6a. member removed (MỜI LẠI):
    POST invite (payload chuẩn); lỗi → 400
    TX: UPDATE members SET status='invited', expires_at, chatgpt_member_id=NULL, invited_at=now
        + extendAllocation (đóng dòng mở 'renewed' nếu có, INSERT action='renew', started_at=now)
    log MEMBER_RENEWED_REINVITED{days, expires_at, previous_status}
6b. member active:
    TX: UPDATE members SET expires_at + extendAllocation
    log MEMBER_RENEWED{days, expires_at, previous_status}
    (không gọi ChatGPT)
```

Lưu ý: gia hạn **giữ nguyên `added_by` gốc**. Muốn "admin khác mua lại" thì phải đợi member removed rồi mời mới qua luồng Mời (luồng này ghi added_by mới).

## 4. Xóa / Kick theo farm

```
POST /api/remove-users/lookup {emails[]}  → chỉ đọc DB: mọi bản ghi status≠removed, [OWN]
POST /api/remove-users {targets:[{email, teamId}]}
với mỗi target:
 1. farm phải tồn tại và active
 2. trackedMember = members active của (farm,email); admin thường phải là added_by → không: lỗi quyền
 3. tìm cách xóa trên ChatGPT:
    a. có chatgpt_member_id trong DB → dùng luôn (source='database')
    b. không có → quét /users phân trang, dừng khi thấy email (source='scan')
       không thấy user → quét toàn bộ /invites tìm pending invite của email
 4. thực hiện:
    - có userId → (nghỉ ngẫu nhiên nếu vừa scan) DELETE /users/{userId}      code MEMBER_REMOVED
    - có invite → (nghỉ) DELETE /invites body {email_address}              code PENDING_INVITE_CANCELLED
    - không có cả hai:
        trackedMember tồn tại → DB removed + log MEMBER_REMOVED_RECONCILED{source:'remote_absent_before_delete'}
        không → lỗi "Email không còn trong team này"
 5. API trả !ok → nếu 404 và đã dùng userId thì xóa chatgpt_member_id; log REMOVE_API_ERROR; báo lỗi (DB không đổi)
 6. OK → TX: members.status='removed', chatgpt_member_id=NULL + closeAllocation('removed'); log code
 7. Timeout (DELETE chờ 30s): kiểm tra lại /users + /invites
        không còn cả hai → DB removed + MEMBER_REMOVED_RECONCILED{source:'remote_absent_after_delete_timeout'}
        còn hoặc kiểm tra lỗi → REMOVE_NETWORK_ERROR
```

## 5. Đổi email

```
POST /api/members/change-email {memberId, newEmail}
1. newEmail hợp lệ, khác email cũ; member tồn tại, không removed; quyền [OWN]; role standard-user
2. newEmail chưa active trong cùng farm
3. userId = chatgpt_member_id || quét /users (không quét invites)
4. có userId → DELETE /users/{id}; không → DELETE invite (ok hoặc 404 coi là thành công)
   lỗi → 400 (dừng, chưa đổi gì)
5. POST invite newEmail; lỗi → 400 "Đã xóa email cũ, nhưng lỗi khi mời email mới…"  ⚠️ (xem 09)
6. TX: DELETE members (farm,newEmail) [xóa bản ghi removed cũ nếu có]
       UPDATE members SET email=new, api_response, chatgpt_member_id=NULL  (giữ expires_at, added_by, status)
       closeAllocation(old,'change_email') + openAllocation(new, added_by cũ, expires_at cũ, action='change_email')
7. log MEMBER_EMAIL_CHANGED{old_email,new_email,expires_at,owner_admin} (email=new)
   log MEMBER_REMOVED_FOR_EMAIL_CHANGE{old_email,new_email} (email=old, action='remove')
```

## 6. Kiểm tra trạng thái thực tế (Đã vào / Chưa vào)

```
GET /api/members/check-openai/:teamId
 → fetchAllTeamUsers(team): phân trang ngẫu nhiên 50–100, nghỉ 8–15s giữa trang,
   mỗi trang đồng bộ chatgpt_member_id cho member active (theo farm+email)
   dữ liệu trang không phải mảng / trang rỗng khi offset < total → THROW (không trả danh sách thiếu)
 → {team_id, active_emails[], joined_count, checked_at}
UI: email ∈ active_emails → Đã vào; ngược lại → Chưa vào; lỗi → Chưa kiểm tra
```

## 7. Auto-cleanup (mỗi lượt quét đúng 1 farm)

```
Scheduler: khi start, nếu DISABLE_AUTO_CLEANUP≠true và app_settings.cleanup_enabled
  → lượt đầu sau 1 chu kỳ; sau mỗi lượt hẹn lượt kế sau cleanup_interval_seconds
Chọn farm: farm active kế tiếp sau cleanup_last_team_id (vòng tròn, thứ tự theo tên); quét ngay thì chọn farm chỉ định
autoCleanupTeams:
 0. đang chạy → bỏ; đang trong thời gian "bị Cloudflare chặn" (mặc định 6h) → log CLEANUP_SKIPPED_API_BLOCKED, bỏ
 1. ghi con trỏ (team, now)
 2. apiUsers = fetchAllTeamUsers (lỗi → nhảy bước 7)
 3. dbMembers = members status≠removed của farm
 4. với mỗi apiUser (bỏ qua user không email, bỏ qua role account-owner/owner):
      không có trong dbMembers → vi phạm 'unauthorized'
      có và now > expires_at  → vi phạm 'expired'
 5. Đồng bộ DB: member DB đã hết hạn và KHÔNG có trong /users
      → lockMember: đọc lại; vẫn active và vẫn hết hạn → DB removed + closeAllocation
        (đã đổi → log CLEANUP_DB_MEMBER_SKIPPED_STALE)
    (không đụng /invites: invite không chứng minh membership; nếu khách nhận invite sau đó,
     lượt sau sẽ thấy họ trong /users với status removed → kick 'unauthorized')
 6. không vi phạm → CLEANUP_TEAM_OK{api_count, db_count, remove_count:0}
    có → CLEANUP_TEAM_VIOLATIONS_FOUND{remove_count}; với từng vi phạm, trong lockMember:
      đọc lại member: expired cần vẫn active và vẫn hết hạn; unauthorized cần vẫn không có hoặc đã removed
        không còn đúng → CLEANUP_MEMBER_SKIPPED_STALE
      thiếu userId → CLEANUP_MISSING_USER_ID
      DELETE /users/{userId}
        ok → (expired: DB removed + closeAllocation) log CLEANUP_MEMBER_REMOVED{reason,source:'api_user',user_id,role}
        !ok → CLEANUP_REMOVE_API_ERROR; exception → CLEANUP_REMOVE_NETWORK_ERROR
      nghỉ ngẫu nhiên 8–15s giữa các lần xóa
 7. lỗi quét: nhận diện Cloudflare ("Unable to load site", cf-mitigated…) → đặt blocked 6h,
    log CLEANUP_TEAM_SCAN_BLOCKED; lỗi khác → CLEANUP_TEAM_SCAN_ERROR
 8. CLEANUP_RUN_FINISHED{team_count, removed_count, error_count, elapsed_seconds}; exception ngoài → CLEANUP_RUN_FATAL
```

## 8. Kỳ kết toán

```
Mở:   chặn nếu có kỳ open; start_date = MAX(end_date kỳ closed) || MIN(started_at::date allocation chưa gắn kỳ)
      INSERT (status open, end_date NULL)
Xem:  kỳ open → allocation period_id IS NULL; kỳ closed → period_id = id
      summary SQL (theo admin, farm, admin×farm): count + SUM slot_days
      trang chi tiết: ORDER BY added_by, farm, email, started_at; limit 10..200
Lưu giá: POST prices → price_config = {team_prices, team_owners}
Đóng (TX, FOR UPDATE): UPDATE allocation SET period_id=id WHERE period_id IS NULL AND started_at<=now
      → kỳ closed, end_date=CURRENT_DATE, closed_at=now
Mở lại (TX): chặn nếu có kỳ open khác; gỡ period_id; kỳ open, end_date/closed_at NULL
Xóa (TX): gỡ period_id; DELETE kỳ
Export: nhận team_prices (+team_owners) hoặc price_per_slot; thiếu giá một farm → 400
```

## 9. Email nhắc hạn

```
Quét (scanEmailReminders) — tự động 00:00:05 VN mỗi ngày (chỉ khi MAIL_ENABLED=true và settings.enabled),
                            hoặc thủ công / sau khi lưu settings (force, bỏ qua enabled):
 1. cần reminder_days không rỗng và template hợp lệ
 2. log EMAIL_SCAN_STARTED
 3. members status≠removed AND expires_at NOT NULL, ORDER BY expires_at
 4. days_left = (ngày VN của expires_at) − (ngày VN hôm nay)
    không thuộc mốc hoặc đã quá hạn → skipped
 5. render template (HTML escape biến), scheduled_at = planner.next()
 6. INSERT queue ON CONFLICT(dedupe_key) DO NOTHING → queued hoặc duplicated; log EMAIL_QUEUED
 7. log EMAIL_SCAN_FINISHED{scanned,queued,duplicated,skipped}; đánh thức worker
Planner (theo ngày VN, tối đa 365 ngày tới):
  used = sent trong ngày + queued/reserved có scheduled trong ngày
  cursor = max(now (nếu hôm nay) hoặc 00:00, last_scheduled + interval)
  còn quota và cursor < cuối ngày → cấp cursor, cursor += interval; hết → sang ngày sau
Worker (vòng lặp, mỗi lần 1 job, rồi chờ send_interval_seconds):
 1. MAIL_ENABLED=true và settings.enabled; sent hôm nay < daily_limit
 2. reserve 1 job queued có scheduled_at<=now (FOR UPDATE SKIP LOCKED), attempt_count+1
 3. reminder: member còn tồn tại, chưa removed, email chưa đổi, expires_at chưa đổi (±1s), chưa hết hạn
    không → skipped + EMAIL_SKIPPED_MEMBER_CHANGED
 4. EMAIL_SEND_STARTED → refresh access token → Gmail users/me/messages/send (MIME multipart text+html, base64url)
    ok → sent, provider_message_id, EMAIL_SENT
    lỗi → attempt_count >= MAIL_MAX_RETRIES ? failed : queued lại sau 15 phút; EMAIL_SEND_FAILED{attempt_count,final,retry_at}
Test: tạo job type 'test' (dedupe có timestamp), gửi đồng bộ ngay, ghi sent/failed (final)
OAuth: GET oauth/url → state = JWT{...claims, type:'gmail_oauth'} 10 phút; prompt=consent, access_type=offline
       callback: verify state (session_version khớp, role SA) → đổi code → bắt buộc có refresh_token
       → lấy email từ userinfo → lưu; log EMAIL_OAUTH_CONNECTED
```

## 10. Danh mục event_code (đang thực sự được ghi)

| Nhóm | event_code |
|---|---|
| Team | TEAM_CREATED, TEAM_UPDATED, TEAM_DELETED |
| Mời | INVITE_SENT, INVITE_NO_SLOT, INVITE_API_ERROR, INVITE_NETWORK_ERROR |
| Xóa | MEMBER_REMOVED (action `remove`, hoặc `member_removed` khi xóa chỉ DB), MEMBER_REMOVED_RECONCILED, PENDING_INVITE_CANCELLED, REMOVE_API_ERROR, REMOVE_NETWORK_ERROR, MEMBER_REMOVED_FOR_EMAIL_CHANGE |
| Đổi email / gia hạn | MEMBER_EMAIL_CHANGED, MEMBER_RENEWED, MEMBER_RENEWED_REINVITED, MEMBER_EXPIRY_CORRECTED (script sửa dữ liệu) |
| Cleanup | CLEANUP_TEAM_OK, CLEANUP_TEAM_VIOLATIONS_FOUND, CLEANUP_MISSING_USER_ID, CLEANUP_MEMBER_REMOVED, CLEANUP_REMOVE_API_ERROR, CLEANUP_REMOVE_NETWORK_ERROR, CLEANUP_TEAM_SCAN_ERROR, CLEANUP_TEAM_SCAN_BLOCKED, CLEANUP_SKIPPED_API_BLOCKED, CLEANUP_MEMBER_SKIPPED_STALE, CLEANUP_DB_MEMBER_SKIPPED_STALE, CLEANUP_RUN_FINISHED, CLEANUP_RUN_FATAL |
| Settings | SETTINGS_CLEANUP_INTERVAL_UPDATED, SETTINGS_AUTO_CLEANUP_ENABLED, SETTINGS_AUTO_CLEANUP_DISABLED, SETTINGS_EXPIRY_NOTIFICATION_UPDATED |
| Email | EMAIL_OAUTH_CONNECTED, EMAIL_OAUTH_DISCONNECTED, EMAIL_SETTINGS_UPDATED, EMAIL_TEMPLATE_CREATED, EMAIL_TEMPLATE_UPDATED, EMAIL_SCAN_STARTED, EMAIL_QUEUED, EMAIL_SCAN_FINISHED, EMAIL_TEST_QUEUED, EMAIL_SEND_NOW_REQUESTED, EMAIL_SEND_STARTED, EMAIL_SENT, EMAIL_SEND_FAILED, EMAIL_SKIPPED_MEMBER_CHANGED, EMAIL_CANCELLED |

Định dạng `message`: `CODE | key=value | …` (bỏ giá trị rỗng, gộp khoảng trắng). Log cũ có thể là văn xuôi và thiếu event_code. Khi migrate cần giữ nguyên các log cũ này.
