# 06 — Tích hợp API nội bộ ChatGPT (phần quan trọng nhất)

> Đây là API **không chính thức** (`chatgpt.com/backend-api`), không có tài liệu, có thể đổi bất cứ lúc nào, có rate limit và Cloudflare. Gọi sai thì hậu quả là kick nhầm khách đang trả tiền, hoặc để lọt người không trả tiền.
> Mọi chi tiết dưới đây được đối chiếu trực tiếp với code cũ (`src/server.js`, `src/teams/invite-policy.js`, `src/db/database.js`, commit `eb3fad0`). Mục §9 liệt kê các bẫy, kể cả những chỗ code cũ làm **chưa đúng**.

## 0. Nguyên tắc không được vi phạm

1. **Chỉ danh sách `/users` quét đủ mới chứng minh một email đang ở trong farm.** `/invites`, response của lệnh mời và trạng thái DB đều không chứng minh điều đó.
2. **Lỗi không phải là "không có".** Request lỗi, timeout, response sai định dạng hoặc thiếu trang thì phải dừng thao tác và báo lỗi. Không bao giờ coi đó là danh sách rỗng hay "email không còn".
3. **Mọi request tới cùng một farm phải tuần tự** và có giãn cách. Các farm khác nhau được chạy song song.
4. **Mọi thao tác thay đổi một cặp (farm, email) phải nằm trong một khóa** bao trọn cả lúc gọi ChatGPT lẫn lúc ghi DB.
5. **Trước một lệnh phá hủy** (DELETE), phải đọc lại trạng thái DB bên trong khóa. Lượt quét có thể đã cũ vài phút.
6. **Timeout không có nghĩa là thất bại.** Request có thể đã chạy xong phía ChatGPT. Phải kiểm tra lại rồi mới kết luận.
7. **Chỉ mời với role `standard-user`.** Không bao giờ cấp admin hay owner qua app.
8. **Không bao giờ kick tài khoản quản trị của farm** (owner hay admin).
9. Token farm và proxy **không bao giờ được trả về frontend hoặc ghi vào log**.

## 1. Endpoint

Base URL: `https://chatgpt.com`. `{account_id}` = `teams.account_id`.

| # | Mục đích | Method + path | Query / body | Timeout |
|---|---|---|---|---|
| E1 | Liệt kê user | `GET /backend-api/accounts/{account_id}/users` | `?offset=<n>&limit=<n>&query=<chuỗi, thường rỗng>` | 15 s |
| E2 | Liệt kê invite đang chờ | `GET /backend-api/accounts/{account_id}/invites` | `?offset=<n>&limit=<n>` | 15 s |
| E3 | Mời | `POST /backend-api/accounts/{account_id}/invites` | `{"email_addresses":["<email>"],"role":"standard-user","seat_type":"default","resend_emails":true}` | 15 s |
| E4 | Xóa user | `DELETE /backend-api/accounts/{account_id}/users/{user_id}` | không có body | 30 s |
| E5 | Hủy invite | `DELETE /backend-api/accounts/{account_id}/invites` | `{"email_address":"<email>"}` (DELETE có body JSON) | 30 s |

- E3 mỗi lần chỉ gửi **một email**, dù payload cho phép một mảng. Như vậy mỗi email có kết quả, log và allocation riêng.
- E4 cần `user_id` của ChatGPT, không dùng email. ID này lấy từ E1 và được lưu vào `members.chatgpt_member_id` (§4).
- Không dùng tham số `query` của E1 để tìm email: với farm lớn, bộ lọc này không đáng tin. Hãy quét từng trang (§3).

## 2. Header

Tất cả request:

```
authorization:            Bearer <teams.bearer_token>
chatgpt-account-id:       <teams.account_id>
content-type:             application/json            ← BỎ khi GET
oai-client-build-number:  <teams.client_build_number> || '6075196'
oai-client-version:       <teams.client_version>      || 'prod-0501e92072076c1fc18a4b57ff5e37c15d00546f'
oai-device-id:            <UUID v4 ngẫu nhiên mỗi request>
oai-session-id:           <UUID v4 ngẫu nhiên mỗi request>
oai-language:             vi-VN
referer:                  https://chatgpt.com/
sec-ch-ua:                "Google Chrome";v="147", "Not.A/Brand";v="8", "Chromium";v="147"
sec-ch-ua-mobile:         ?0
sec-ch-ua-platform:       "Windows"
user-agent:               Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36
x-openai-target-path:     <path thật, vd /backend-api/accounts/abc/users/user-xyz>
x-openai-target-route:    <route dạng mẫu, vd /backend-api/accounts/{account_id}/users/{user_id}>
```

- `x-openai-target-route` phải khớp với endpoint: `/backend-api/accounts/{account_id}/users`, `/backend-api/accounts/{account_id}/invites` hoặc `/backend-api/accounts/{account_id}/users/{user_id}`. Code cũ dùng route `/invites` làm mặc định khi không truyền.
- `client_build_number` và `client_version` lưu **theo farm** và sửa được trên UI. Khi ChatGPT đổi phiên bản client mà farm bắt đầu lỗi lạ, việc đầu tiên là cập nhật hai giá trị này, lấy từ trình duyệt đang đăng nhập farm. Bản mới nên có giá trị mặc định cấu hình được qua env, không hardcode.
- `bearer_token` là access token phiên web của chủ farm, lấy thủ công từ trình duyệt và có hạn dùng. Khi nhận 401 (thường kèm `token_revoked` hoặc hết hạn), không retry và không đổi proxy. Phải báo admin cập nhật token cho farm đó.

## 3. Tầng vận chuyển (một hàm `request(farm, …)` duy nhất)

### 3.1 Hàng đợi theo farm và giãn cách
- Mỗi farm có một hàng đợi tuần tự. Request sau chỉ chạy khi request trước đã có response (hoặc lỗi).
- Giữa hai request cùng farm phải cách nhau ít nhất `TEAM_API_MIN_INTERVAL_MS` (mặc định 1200 ms, cho phép 250–60000). Mốc tính lại **trước mỗi lần thử**, kể cả lần retry.
- Hàng đợi này dùng chung cho mọi nguồn: thao tác trên UI, cleanup, kiểm tra OpenAI. Nhờ vậy cleanup không đập vào cùng farm với UI.
- ⚠️ Code cũ để hàng đợi trong RAM. Bản mới, nếu có nhiều process, phải đưa hàng đợi vào worker duy nhất hoặc dùng khóa phân tán (Redis hoặc `pg_advisory_lock` theo farm).

### 3.2 Retry
- **Chỉ retry khi nhận 429**, tối đa `TEAM_API_MAX_429_RETRIES` lần (mặc định 3, cho phép 0–10).
- Thời gian chờ: đọc header `Retry-After`. Nếu là số thì hiểu là giây; nếu là ngày giờ HTTP thì chờ đến lúc đó. Không có header thì chờ `min(30 s, 1 s × 2^attempt)`. Trước khi chờ phải đọc hết body của response 429.
- Hết số lần retry thì trả response 429 cho tầng trên, tầng trên coi đó là lỗi.
- **Không tự retry 5xx, lỗi mạng hay timeout.** Với POST mời và DELETE, retry mù có thể gây tác dụng kép. Tầng nghiệp vụ tự quyết (xem §5 và §9).

### 3.3 Timeout
- Dùng `AbortController`: 15 s cho mặc định (`TEAM_API_TIMEOUT_MS`, 1–120 s) và 30 s cho DELETE (`TEAM_API_DELETE_TIMEOUT_MS`), vì ChatGPT đôi khi xóa rất chậm.
- Timeout phải ném ra một **lỗi có loại riêng** (vd `ChatGptTimeoutError`) để tầng nghiệp vụ nhận ra và chạy luồng kiểm tra lại. Code cũ nhận ra timeout bằng cách tìm chuỗi `'quá thời gian chờ'` trong message, cách này rất dễ vỡ.

### 3.4 Proxy
- Env `CHATGPT_PROXY_URL` (dự phòng `TEAM_API_PROXY_URL`). Chấp nhận hai dạng: `http://user:pass@host:port` và `host:port:user:pass`. Dạng thứ hai được chuyển thành `http://<user đã URL-encode>:<pass đã URL-encode>@host:port`; nếu password có dấu `:` thì phần sau được ghép lại. Nếu chỉ có `host:port` thì thêm `http://` vào trước.
- Proxy chỉ áp dụng cho request ChatGPT, **không** áp dụng cho DB hay Google.
- Proxy lỗi thì request lỗi, **không tự chuyển sang kết nối trực tiếp**, vì IP server có thể đã bị Cloudflare chặn.
- Agent được tạo lúc khởi động, nên đổi env phải restart. Nếu URL proxy sai, code cũ chỉ ghi log rồi **chạy không qua proxy**. Bản mới nên dừng khởi động khi proxy đã cấu hình mà không hợp lệ.
- ⚠️ **Bẫy khi lên Node mới:** code cũ dùng `node-fetch@2` với tùy chọn `agent: new HttpsProxyAgent(url)`. Nếu bản mới dùng `fetch` có sẵn của Node 18+ (undici), tùy chọn `agent` bị **bỏ qua mà không báo lỗi**, nên request đi thẳng không qua proxy. Phải dùng `undici.ProxyAgent` qua `dispatcher`, hoặc dùng axios/got với agent. Cần có test kiểm tra request thật sự đi qua proxy.
- Phân loại lỗi proxy: 407 là proxy sai xác thực. Lỗi `CONNECT` hoặc timeout trước khi có response là mạng proxy hỏng. Trang HTML Cloudflare hoặc 403 là IP ra (của proxy) bị chặn. 401 là token farm hỏng, đổi proxy không giúp được.
- Không ghi user hay password của proxy vào docs, code, Git hoặc log.

### 3.5 Nhận diện Cloudflare chặn
- Response lỗi (hay message lỗi) chứa `Unable to load site`, `cf-mitigated` hoặc `cloudflare` (không phân biệt hoa thường) thì coi là **bị chặn**.
- Trích từ body để ghi log: `HTTP <status>`, `IP:<ip>`, `Ray ID:<id>`, nội dung `<p>…</p>` đầu tiên. Message lỗi lưu tối đa 1000 ký tự.
- Khi bị chặn: cleanup **tạm dừng** `CLEANUP_BLOCKED_COOLDOWN_SECONDS` (mặc định 6 h, cho phép 15 phút–24 h), mọi lượt chạy trong lúc này đều bị bỏ qua và ghi log `CLEANUP_SKIPPED_API_BLOCKED`. Bản mới nên áp trạng thái "bị chặn" theo **proxy/IP ra** và hiển thị trên UI, không chỉ cho cleanup.

## 4. Đọc response (đọc phòng thủ)

| Dữ liệu | Vị trí có thể có (thử theo thứ tự) |
|---|---|
| Danh sách users (E1) | body là mảng · `items` · `users` · `members` |
| Danh sách invites (E2) | `account_invites` · `items` |
| Tổng số | `total` · `total_count` · `count` (có thể thiếu hoặc không phải số) |
| Email của user | `item.email` · `item.user.email` → luôn `trim().toLowerCase()` |
| ID của user (cho E4) | `item.user_id` · `item.id` · `item.user.id` |
| Role | `item.role` · `item.user.role` (gặp: `account-owner`, `owner`, `account-admin`, `standard-user`) |
| Email của invite | `item.email_address` · `item.email` |
| Lỗi | body JSON thì đọc `detail`, không có thì stringify cả object; body không phải JSON thì giữ text |

- Body luôn đọc bằng `text()` trước, rồi mới thử `JSON.parse`. ChatGPT có thể trả về HTML (Cloudflare) hoặc text.
- Response thành công của E3 (mời) được lưu nguyên vào `members.api_response`, chỉ để tra cứu, không có logic nào dựa vào nó.
- Email so sánh **luôn** ở dạng `lower(trim())`, ở cả hai phía ChatGPT và DB.
- Mỗi trang E1 đọc được thì **đồng bộ `chatgpt_member_id`**: với từng cặp (email, id) trên trang, cập nhật vào member của farm đó có `status != 'removed'` nếu ID khác giá trị đang lưu; email trùng trong một trang thì chỉ lấy lần đầu. Nhờ vậy lần kick sau gọi E4 thẳng mà không phải quét.

## 5. Phân trang

Mỗi trang chọn `limit` ngẫu nhiên trong khoảng `[TEAM_API_PAGE_MIN_LIMIT=50, TEAM_API_PAGE_MAX_LIMIT=100]` (giới hạn cứng 25–100). Giữa hai trang nghỉ ngẫu nhiên `[TEAM_API_PAGE_REST_MIN_MS=8000, MAX_MS=15000]`. Mục đích là không gửi request theo nhịp đều như máy.

Có **hai kiểu quét**, khác nhau ở độ nghiêm ngặt:

### 5.1 Quét đầy đủ users (`fetchAllUsers`): dùng cho cleanup, kiểm tra OpenAI, danh sách thực tế
```
offset = 0
lặp:
  limit = random(50..100)
  trang = GET E1 (offset, limit)          ← lỗi HTTP: ném lỗi (kèm status + body)
  users = trích danh sách; KHÔNG phải mảng → ném lỗi "danh sách không hợp lệ"
  total = số(total|total_count|count)
  nếu users rỗng VÀ total hợp lệ VÀ offset < total → ném lỗi "chưa trả đủ"
  offset += len(users)
  còn nữa = len(users) > 0 VÀ (total hợp lệ ? offset < total : len(users) >= limit)
  còn nữa → nghỉ 8–15 s
```
Kết quả chỉ được dùng khi **quét xong không lỗi**. Farm 500 người cần khoảng 5–10 trang, tức 1–2 phút, nên luồng này phải chạy nền (job), không giữ một request HTTP chờ.

### 5.2 Quét invite (`fetchAllInvites`)
Giống 5.1 nhưng code cũ **không** kiểm tra mảng hợp lệ hay "thiếu trang". Bản mới nên kiểm tra nghiêm như 5.1.

### 5.3 Quét tìm email (`findUsers(emails)`): dùng khi cần `user_id` để xóa
Giống 5.1, nhưng **dừng sớm** ngay khi đã thấy đủ các email cần tìm (không nghỉ sau trang cuối).
⚠️ Code cũ ở chỗ này không ném lỗi khi trang sai định dạng (`|| []`) hoặc thiếu trang. Kết quả là "không tìm thấy" có thể chỉ là quét chưa đủ, dẫn đến đánh dấu removed sai (xem §9.2). Bản mới **phải** dùng cùng quy tắc nghiêm ngặt như 5.1, chỉ khác ở chỗ được dừng sớm.

## 6. Từng luồng nghiệp vụ gọi API như thế nào

Ký hiệu: 🔒 = chạy trong khóa (farm, email). Mọi request đều qua hàng đợi farm ở §3.1.

### 6.1 Mời (một hoặc nhiều email)
1. Validate: role chỉ được là `standard-user` (gửi role khác → 403); gói `month`=30, `year`=365, `custom`=1–3650 ngày. `started_at` = **lúc bấm mời**. Email chuẩn hóa và loại trùng.
2. Với từng email, chọn farm chỉ **dựa vào DB** (không gọi ChatGPT): farm chỉ định, hoặc farm active đầu tiên có `current_slots < max_slots` và chưa có email này (status != removed). Không có farm nào thì ghi `INVITE_NO_SLOT`.
3. 🔒 Kiểm tra lại trong DB rằng email chưa có trong farm (trạng thái có thể đã đổi trong lúc chờ khóa).
4. Gọi E3.
   - **2xx:** tạo member `status='invited'`, `expires_at = started_at + N×24h`, `added_by` = admin, lưu `api_response`, mở allocation; ghi `INVITE_SENT`.
   - **Không phải 2xx:** ghi `INVITE_API_ERROR` (kèm `api_status`, `detail`), DB không đổi gì.
   - **Exception (mạng hoặc timeout):** ghi `INVITE_NETWORK_ERROR`, DB không đổi gì. ⚠️ Xem §9.1.
5. Mời hàng loạt: nghỉ thêm 600 ms giữa các email, cộng với giãn cách của hàng đợi.
6. ⚠️ Kiểm tra slot (bước 2) không nằm trong khóa farm, nên hai lượt mời song song có thể vượt `max_slots`. Bản mới phải khóa theo farm khi giữ slot.

### 6.2 Gia hạn
1. 🔒 Đọc lại member. Chỉ người mời hoặc super_admin được gia hạn. Member có role đặc biệt (admin hay owner trong farm) thì từ chối (403).
2. Hạn mới = `max(hạn cũ, bây giờ) + N×24h`.
3. **Member còn `invited` hoặc `active`: KHÔNG gọi ChatGPT**, chỉ cập nhật DB (`expires_at`) và allocation.
4. **Member đã `removed`:** kiểm tra farm còn slot, gọi E3 mời lại.
   - 2xx thì trong một transaction: `status='invited'`, `expires_at` mới, `chatgpt_member_id=NULL`, `invited_at=now`, lưu `api_response`, cập nhật allocation. Ghi `MEMBER_RENEWED_REINVITED`.
   - Lỗi thì trả 400 kèm mã lỗi ChatGPT, DB không đổi.
5. `added_by` giữ nguyên người mời gốc.

### 6.3 Đổi email (cùng farm, giữ hạn và người mời)
Code cũ chạy luồng này **không có khóa** và theo thứ tự **xóa cũ → mời mới**:
1. Lấy `user_id` của email cũ: dùng `chatgpt_member_id` đã lưu, không có thì chạy §5.3. Lỗi quét chỉ được ghi log rồi chạy tiếp như "không có ID" ⚠️.
2. Có ID thì gọi E4. Không có ID thì gọi E5 với email cũ, và coi `2xx` hoặc `404` là đã xóa. **`400` không phải thành công.**
3. Xóa không thành công thì trả 400 và dừng.
4. Gọi E3 cho email mới. Lỗi thì trả 400 "Đã xóa email cũ, nhưng lỗi khi mời email mới…" ⚠️, lúc này email cũ đã mất trên ChatGPT nhưng DB vẫn giữ.
5. Thành công thì trong một transaction: xóa dòng member trùng email mới (nếu có), đổi email, `chatgpt_member_id=NULL`, đóng allocation cũ (`change_email`) và mở allocation mới với cùng hạn và `added_by`.

**Bản mới phải làm:** 🔒 khóa cả email cũ lẫn email mới. Thứ tự **mời mới → xóa cũ**. Nếu xóa cũ lỗi thì để trạng thái chờ và retry (hoặc cho kick tay), không mất khách. Nếu bước tìm ID bị lỗi quét thì dừng, không đoán.

### 6.4 Kick thủ công (chọn email + farm cụ thể)
1. Kiểm tra quyền: admin thường chỉ được kick member do mình mời và đang chưa removed.
2. Lấy `user_id`: dùng `chatgpt_member_id` (nguồn `database`). Không có thì chạy §5.3 (nguồn `scan`) rồi nghỉ 8–15 s trước khi xóa. Vẫn không có thì quét E2 tìm invite của email.
3. Thực hiện:
   - Có ID thì gọi E4. Thành công thì đánh dấu removed và đóng allocation (`removed`), ghi `MEMBER_REMOVED`.
   - Có invite (không có ID) thì nghỉ, gọi E5. Thành công thì như trên, ghi `PENDING_INVITE_CANCELLED`.
   - Không có cả hai mà email có trong DB thì đánh dấu removed luôn, ghi `MEMBER_REMOVED_RECONCILED` (`source: remote_absent_before_delete`). ⚠️ Chỉ đúng khi lượt quét đã đầy đủ (§5.3).
   - Không có cả hai và không có trong DB thì báo lỗi "Email không còn trong team này".
4. E4 hoặc E5 trả về không phải 2xx: ghi `REMOVE_API_ERROR`. Nếu dùng ID mà nhận **404** thì xóa `chatgpt_member_id` (ID đã cũ); lần sau sẽ quét lại. **Không** tự đánh dấu removed.
5. **Timeout:** quét lại cả users (§5.3) lẫn invites (E2). Nếu email không còn ở đâu thì đánh dấu removed, ghi `MEMBER_REMOVED_RECONCILED` (`source: remote_absent_after_delete_timeout`). Vẫn còn hoặc kiểm tra lại cũng lỗi thì ghi `REMOVE_NETWORK_ERROR`, DB không đổi.
6. ⚠️ Code cũ **không** chạy luồng kick thủ công trong khóa member. Bản mới phải 🔒.

### 6.5 Kiểm tra OpenAI ("Đã vào / Chưa vào")
- Chạy §5.1 cho một farm, trả về danh sách email đã có trong `/users` và thời điểm kiểm tra. Lỗi thì trả lỗi; **không** được trả danh sách rỗng.
- UI so với danh sách member trong DB: có trong `/users` là "Đã vào", không có là "Chưa vào" (vd mới mời và chưa chấp nhận). Chỉ kết luận được khi quét không lỗi.
- Không ghi DB gì ngoài việc đồng bộ `chatgpt_member_id`. Không đổi `status`.
- ⚠️ Admin thường chỉ được thấy email do mình mời. Code cũ trả cả danh sách farm cho mọi admin.

### 6.6 Danh sách thực tế (`members/real`, `team-users`)
Chạy §5.1, rồi ghép với DB: `both`, `api_only` (có trên ChatGPT mà không có trong DB) và `db_only`. Khi quét tất cả farm thì chạy lần lượt từng farm, nghỉ 500 ms giữa các farm; farm lỗi thì ghi lỗi cho farm đó và vẫn chạy tiếp các farm khác. Chỉ super_admin được dùng (code cũ để mở cho mọi admin ⚠️).

### 6.7 Auto-cleanup (worker)
Mỗi lượt quét **một farm**, xoay vòng (con trỏ `cleanup_last_team_id`); có thể chỉ định một farm để quét ngay. Chỉ một lượt được chạy tại một thời điểm; nếu đang bị chặn (§3.5) thì bỏ qua.
1. Đọc lại farm, không còn active thì bỏ qua. Chạy §5.1. **Lỗi quét thì không làm gì cả**: ghi `CLEANUP_TEAM_SCAN_ERROR` hoặc `CLEANUP_TEAM_SCAN_BLOCKED`, và vào chế độ tạm dừng nếu bị chặn.
2. Lấy member DB của farm có `status != 'removed'`.
3. Với mỗi user trên `/users`:
   - email rỗng → bỏ qua;
   - role `account-owner` hoặc `owner` → bỏ qua (**bản mới: bỏ qua mọi role quản trị**, gồm `account-admin`, và có danh sách email miễn trừ theo farm);
   - không có trong DB → `unauthorized`;
   - có trong DB, có `expires_at` và đã quá hạn → `expired`;
   - member **không có `expires_at`** thì không bao giờ bị coi là hết hạn.
4. Dọn DB: member quá hạn mà không còn trên `/users` thì 🔒 đọc lại; nếu vẫn quá hạn thì đánh dấu removed và đóng allocation. Nếu đã được gia hạn trong lúc đó thì ghi `CLEANUP_DB_MEMBER_SKIPPED_STALE`.
5. Không có vi phạm thì ghi `CLEANUP_TEAM_OK`. Có vi phạm thì ghi `CLEANUP_TEAM_VIOLATIONS_FOUND`, rồi với mỗi người 🔒:
   - Đọc lại DB. `expired` chỉ kick nếu **vẫn** quá hạn; `unauthorized` chỉ kick nếu **vẫn** không có trong DB hoặc đã removed. Trạng thái đã đổi thì ghi `CLEANUP_MEMBER_SKIPPED_STALE`.
   - Thiếu `user_id` thì ghi `CLEANUP_MISSING_USER_ID` và bỏ qua.
   - Gọi E4. Thành công thì ghi `CLEANUP_MEMBER_REMOVED`; nếu là `expired` thì đánh dấu removed và đóng allocation (`unauthorized` không có dòng DB). Lỗi thì ghi `CLEANUP_REMOVE_API_ERROR` hoặc `CLEANUP_REMOVE_NETWORK_ERROR`.
   - Nghỉ 8–15 s trước người tiếp theo.
6. Cleanup **không bao giờ** dùng `/invites` để kết luận ai đó đã vào hay đã rời, và không hủy invite.

## 7. Bảng xử lý theo mã trả về

| Kết quả | Ý nghĩa | Xử lý |
|---|---|---|
| 2xx | thành công | ghi DB + audit |
| 400 khi hủy invite | invite không bị hủy | **lỗi**, không coi là đã xóa |
| 401 | token farm hết hạn hoặc bị thu hồi | lỗi, không retry; báo admin cập nhật token; nên đánh dấu farm "token lỗi" |
| 403 + HTML Cloudflare | IP ra bị chặn | lỗi; tạm dừng (§3.5) |
| 403 khác | không đủ quyền trên farm (token không phải admin hay owner) | lỗi, báo admin |
| 404 khi DELETE user bằng ID đã lưu | ID cũ hoặc user đã rời | xóa `chatgpt_member_id`, báo lỗi, **không** tự đánh dấu removed |
| 404 khi hủy invite trong luồng đổi email | invite đã không còn | coi là đã xóa |
| 407 | proxy sai xác thực | lỗi cấu hình |
| 429 | rate limit | retry theo §3.2; hết lượt thì báo lỗi |
| 5xx | lỗi phía ChatGPT | lỗi, không tự retry thao tác ghi |
| timeout | không biết kết quả | DELETE: kiểm tra lại (§6.4.5). POST mời: xem §9.1 |
| lỗi mạng / proxy | không gửi được | lỗi |
| 2xx nhưng body sai định dạng (khi quét) | không tin được | **ném lỗi**, không coi là rỗng |

Mọi lỗi đều được ghi audit kèm `api_status`, thông điệp lỗi và `api_response` (nếu có), và trả cho UI theo từng email (`results[]`), không làm hỏng cả lô.

## 8. Thiết kế module gợi ý cho bản mới

```
integrations/chatgpt/
  client.ts        request(farm, method, path, route, body?, {timeout}) — hàng đợi farm, giãn cách,
                   429 retry, proxy (undici dispatcher), phân loại lỗi:
                   ChatGptHttpError{status, body} · ChatGptTimeoutError · ChatGptBlockedError
                   · ChatGptAuthError(401) · ChatGptNetworkError
  parse.ts         trích users/invites/total/email/id/role (bảng §4) + test với nhiều dạng response
  pagination.ts    scanAllUsers(farm) · scanAllInvites(farm) · findUsers(farm, emails) — cùng quy tắc nghiêm
  operations.ts    invite(farm, email) · deleteUser(farm, userId) · cancelInvite(farm, email)
  index.ts         interface ChatGptAdapter (để mock trong test)
```
Test bắt buộc dùng adapter giả: trang thiếu, body là HTML, 429 có và không có `Retry-After`, timeout ở DELETE, 404 với ID cũ, 401, Cloudflare, farm 0 user, user không có email, role owner hoặc admin.

## 9. Bẫy đã biết (code cũ làm sai hoặc chưa xử lý)

1. **Mời bị timeout hoặc lỗi mạng nhưng thực ra đã gửi.** Code cũ không ghi gì vào DB. Khi khách chấp nhận lời mời, họ xuất hiện trên `/users` mà không có trong DB, và **cleanup sẽ kick họ vì "unauthorized"**. Bản mới: trước khi gọi E3, ghi member ở trạng thái `inviting`. Nếu timeout hoặc lỗi mạng thì quét E2 và E1 để xác nhận: có thì chuyển sang `invited`, không có thì xóa trạng thái tạm. Cleanup không được kick email đang ở trạng thái `inviting`.
2. **"Không tìm thấy" do quét thiếu.** Quét tìm email (§5.3) của code cũ coi trang sai định dạng là trang rỗng, nên luồng kick thủ công có thể đánh dấu removed (`remote_absent_before_delete`) trong khi người đó vẫn ở trong farm.
3. **Kick thủ công và đổi email không có khóa member**, nên có thể chạy chồng với cleanup hoặc gia hạn.
4. **Đổi email xóa trước mời sau** (§6.3).
5. **Cleanup kick `account-admin`** không có trong DB.
6. **Vượt `max_slots`** khi mời song song (§6.1.6).
7. **Gia hạn member đang `invited`/`active` không gọi ChatGPT.** Nếu thực tế người đó đã rời farm (bị kick ở chỗ khác hoặc tự rời), gia hạn xong vẫn không vào được. Bản mới nên (tùy chọn) kiểm tra `/users` hoặc `/invites`, hoặc cho nút "mời lại" khi kiểm tra OpenAI báo "Chưa vào".
8. **Hàng đợi và khóa nằm trong RAM**, chỉ đúng khi có một process (§3.1).
9. **Proxy cấu hình sai thì chạy không proxy** (§3.4). Khi chuyển sang `fetch` có sẵn của Node, proxy bị bỏ qua mà không báo lỗi.
10. **Nhận ra timeout bằng chuỗi message** (§3.3).
11. **Lỗi quét trong lúc tìm ID khi đổi email bị nuốt** (§6.3.1).
12. Các API đọc trực tiếp từ ChatGPT (`check-openai`, `members/real`, `team-users`) **lộ email của admin khác** và có thể bị bấm liên tục làm tốn rate limit. Bản mới nên giới hạn quyền, có cache ngắn (vd 1–2 phút theo farm) và chống bấm lặp.
13. Device ID và session ID random mỗi request. Code cũ làm vậy và chạy được; chưa kiểm chứng việc giữ cố định theo farm có giảm bị chặn hay không. Nếu đổi thì cần thử trên một farm trước.
