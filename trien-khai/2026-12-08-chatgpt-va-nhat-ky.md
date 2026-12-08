# Đợt triển khai 2026-12-08: nối ChatGPT và ghi nhật ký

> Ghi lại đợt làm phần nền: adapter ChatGPT, job chạy nền, nhật ký thao tác. Trạng thái chung của mọi tính năng vẫn xem ở `../tinh-nang.md`; file này giữ chi tiết và lưu ý riêng của đợt này.
>
> **Chưa commit** ở repo nào. Migration 0008, 0009, 0010 **mới chạy trên DB local**, chưa chạy ở production.

## 1. Tóm tắt

| Phần | Trạng thái | Ở đâu |
|---|---|---|
| Adapter ChatGPT (bước 1: cấu hình, proxy, lỗi, transport) | Xong | `backend/src/shared/chatgpt/` |
| Adapter ChatGPT (bước 2: quét đủ trang, hàng chờ theo Team, khóa) | Xong | `backend/src/shared/chatgpt/` |
| Adapter ChatGPT (bước 3: mời, gỡ, hủy invite, tra email, kiểm tra lại sau timeout) | Xong | `backend/src/shared/chatgpt/operations.ts` |
| Job chạy nền cho thao tác ChatGPT lâu | Xong | bảng `chatgpt_jobs` (0008), `backend/src/modules/jobs/` |
| Ghi nhật ký thao tác (`audit_log`, hash chain) | Xong phần ghi | `backend/src/shared/audit/`, migration 0009 |
| Nhật ký truy cập (`access_log`, mọi request) | Xong | `backend/src/shared/audit/http.ts` |
| Ghi nhật ký cho module Team (việc nợ cũ) | Xong | `backend/src/modules/teams/usecases/teams.ts` |

**Chưa nối vào app:** chưa có màn hình hay API nào gọi tới adapter ChatGPT và job nền. Tính năng đầu tiên dùng tới (dự kiến "Kiểm tra email này", xlsx 2.6) sẽ tạo client và job runner trong `main.ts`.

Nhật ký thì **đã chạy trong app**: mọi request đều ghi `access_log`, các thao tác Team đều ghi `audit_log`.

## 2. Adapter ChatGPT

Đặc tả: `claude-docs/06-chatgpt-integration.md`, `chatgpt-fake/README.md`.

### 2.1 Cấu trúc

| File | Việc |
|---|---|
| `index.ts` | Cửa duy nhất. Module khác chỉ import file này |
| `client.ts` | `makeChatGpt({ settings: chatGptSettings(config), box, getProxyUrl })`: ghép tất cả. Mỗi process **một** client |
| `transport.ts` | Hàm gửi request duy nhất: header giống client cũ, timeout, retry 429, proxy, phân loại lỗi |
| `queue.ts` | Hàng chờ theo Team: tuần tự trong một Team, song song giữa các Team, giãn cách trước mỗi lần thử |
| `scan.ts` | `scanUsers`, `scanInvites`, `findUsers`: quét đủ trang hoặc báo lỗi, không bao giờ trả danh sách thiếu |
| `parse.ts` | Đọc users, invites, tổng số theo nhiều dạng response (06 §4) |
| `operations.ts` | `lookupEmail`, `invite`, `confirmInvite`, `removeMember`: lệnh nghiệp vụ, kết quả có kiểu |
| `locks.ts` | Khóa theo (Team, email) và khóa giữ chỗ theo Team |
| `errors.ts` | `ChatGptError` với `kind` |
| `proxy.ts` | Đọc 3 dạng proxy, `proxyLabel()` để ghi log không lộ mật khẩu |

### 2.2 Kết quả các lệnh

| Lệnh | Kết quả trả về |
|---|---|
| `lookupEmail` | `joined` (đã vào, quyền thường) · `elevated` (owner/admin) · `pending` (có lời mời) · `absent` (không có ở đâu, sau khi quét đủ cả 2 danh sách) |
| `invite` | `sent` · `already_member` · `refused` (`seat_limit`, `invalid_email`, `workspace_unpaid`, `errored_email`, `other`) · `not_sent` |
| `confirmInvite` | Như `invite`, dùng khi kết quả lần mời bị mất |
| `removeMember` | `removed_user` · `cancelled_invite` · `absent` · `refused_admin` |

Có `verifiedBy: 'reply'` (ChatGPT trả lời rõ) hoặc `'scan'` (mất câu trả lời, đã đọc lại danh sách để biết).

Lỗi ở mức Team (token hết hạn, bị chặn, quá giới hạn, proxy hỏng) được **ném ra** dưới dạng `ChatGptError`, không trả về như kết quả.

### 2.3 Loại lỗi (`ChatGptError.kind`)

| kind | Khi nào | Nơi gọi nên làm |
|---|---|---|
| `auth` | 401: token hết hạn, bị vô hiệu, bị thu hồi | Báo Owner dán token mới. Không thử lại |
| `workspace_deactivated` | 402 | Báo Owner |
| `blocked` | Trang chặn Cloudflare | Dừng dọn tự động 6 giờ, cảnh báo (hook `onBlocked`) |
| `forbidden` | 403 khác | Token không có quyền trên Team |
| `not_found` | 404 | Thường đã được `operations.ts` xử lý |
| `rejected` | 4xx khác (Team đầy, email sai, 409…) | Báo lỗi cho người bấm |
| `rate_limited` | 429 sau khi đã thử lại hết | "Thử lại sau", có `retryAfterMs` nếu ChatGPT báo |
| `upstream` | 5xx | Lỗi phía ChatGPT |
| `timeout`, `network` | Hết giờ, mất kết nối | Nếu `outcomeUnknown = true`: chưa biết đã làm hay chưa, **không được đoán** |
| `proxy`, `proxy_auth` | Proxy chết, sai mật khẩu (407), thiếu proxy | Kiểm tra proxy. Không bao giờ gọi thẳng |
| `malformed` | 2xx nhưng body sai định dạng | Coi là lỗi, không coi là rỗng |
| `incomplete` | Quét thiếu trang | Không kết luận gì, thử lại sau |
| `token_unreadable` | Không giải mã được token đã lưu (sai `TOKEN_ENCRYPTION_KEY` hoặc dữ liệu hỏng) | Chưa gửi gì đi. Kiểm tra khóa hoặc dán lại token. Không coi là token hết hạn |

### 2.4 Cấu hình mới (`backend/.env`, xem `.env.example`)

| Biến | Mặc định | Ghi chú |
|---|---|---|
| `CHATGPT_MIN_INTERVAL_MS` | 1200 | Chế độ `real` bắt buộc ≥ 250 |
| `CHATGPT_MAX_429_RETRIES` | 3 | |
| `CHATGPT_TIMEOUT_MS` | 15000 | |
| `CHATGPT_DELETE_TIMEOUT_MS` | 30000 | Lệnh xóa của ChatGPT đôi khi rất chậm |
| `CHATGPT_PAGE_MIN_LIMIT` / `MAX_LIMIT` | 50 / 100 | Số dòng mỗi trang, chọn ngẫu nhiên trong khoảng |
| `CHATGPT_PAGE_REST_MIN_MS` / `MAX_MS` | 8000 / 15000 | Nghỉ giữa 2 trang. Chế độ `real` bắt buộc ≥ 8000. Local hạ xuống được để quét nhanh |
| `CHATGPT_CLIENT_BUILD_NUMBER` / `CLIENT_VERSION` | giá trị trong 06 §2 | Dùng khi Team không có giá trị riêng |

`.env` local không cần sửa: thiếu thì dùng mặc định. `CHATGPT_PROXY_URL` giờ nhận cả dạng `host:port:user:pass`; ở chế độ `real` mà sai định dạng thì backend không khởi động.

Dependency mới: `undici` (^7.30).

## 3. Job chạy nền (`chatgpt_jobs`)

Lý do: quét một Team 200 người mất 30–60 giây vì phải nghỉ giữa các trang, không giữ một request HTTP chờ được. API trả `jobId` ngay, frontend hỏi lại tới khi xong.

- Bảng `chatgpt_jobs` (migration 0008): loại (`team_scan`, `email_check`), Team, người bấm, trạng thái (`queued`, `running`, `succeeded`, `failed`, `interrupted`), tiến độ, kết quả, lỗi.
- **Bấm lặp không tạo job mới:** cùng Team + loại + `dedupe_key` (rỗng cho quét cả Team, email cho kiểm tra email) khi đang chạy thì trả lại job cũ (index unique có điều kiện).
- Module `jobs`: `register(kind, handler)`, `submit(...)`, `find(id)`, `recover()`, `idle()`.
- Handler ném `ChatGptError` thì job lưu đúng `kind`. Lỗi khác lưu `internal`; chi tiết chỉ nằm trong log, không lộ ra màn hình.
- Khởi động backend phải gọi `recover()` trước mọi `submit`: job dở từ lần chạy trước thành `interrupted`.

## 4. Nhật ký

Đặc tả: xlsx 8.1, 8.5, sheet 12 #7; `11-yeu-cau-moi.md` §8.

### 4.1 Hai bảng

| Bảng | Ghi gì | Ai ghi |
|---|---|---|
| `access_log` | **Mọi** request tới backend (trừ `/health`), kể cả chưa đăng nhập: người gọi, vai trò, IP, thiết bị, route, mã kết quả, thời gian xử lý | Tự động (hook `onResponse`) |
| `audit_log` | Thao tác có thay đổi dữ liệu, thao tác thất bại, thao tác bị từ chối quyền | Từng module gọi `audit.record` / `audit.begin`; riêng "bị từ chối quyền" thì tự động |

### 4.2 Cách ghi

```ts
// Chỉ đổi DB: ghi một dòng sau khi làm. Không bao giờ ném lỗi.
await audit.record(actor, { event: 'TEAM_UPDATED', subject: { type: 'team', id }, teamId: id, before, after });

// Có gọi ChatGPT: ghi "đang làm" TRƯỚC. begin() ném lỗi thì KHÔNG được gọi ChatGPT.
const op = await audit.begin(actor, { event: 'MEMBER_INVITED', teamId, email });
await op.step({ event: 'MEMBER_INVITE_EMAIL', email, status: 'success' });   // bước con, hàng loạt
await op.finish({ status: 'success', after });                               // kết quả
```

- `actor` lấy bằng `auditActorOf(request)`: id người dùng, vai trò, IP, thiết bị, trace id. Việc hệ thống tự làm dùng `AUDIT_SYSTEM`.
- `audit_log` chỉ thêm, không sửa được, nên một thao tác nhiều bước là **nhiều dòng chung `operation_id`**: dòng `pending` → các dòng con → dòng kết quả, đều trỏ `parent_id` về dòng `pending`. Đúng yêu cầu "1 dòng tổng, bấm vào xem từng bước" (8.1 #4, #5).
- Route ném `AppError('FORBIDDEN')` thì tự có dòng `PERMISSION_DENIED`, trạng thái `denied` (đánh dấu đỏ, 8.1 #3).

### 4.3 Hash chain

- **Do trigger trong DB tính** (`audit_log_chain`, migration 0009), app không tính. Mọi đường ghi đều có hash, không ai quên được.
- Thứ tự nối là cột `chain_seq`, gán sau khi lấy khóa, **không phải `id`**: 2 lần ghi cùng lúc có thể lấy id theo thứ tự khác với thứ tự lấy khóa. Thiếu một số `chain_seq` = có dòng bị xóa.
- Trigger chỉ nhận dòng ghi trong transaction READ COMMITTED (migration 0010). Ở REPEATABLE READ hay SERIALIZABLE, nó có thể đọc cuối chuỗi cũ nên bị từ chối với mã 25000; backend giữ dòng đó lại và ghi bù sau. **Không ghi nhật ký bên trong transaction REPEATABLE READ/SERIALIZABLE.**
- `created_at` là lúc dòng được nối vào chuỗi (`clock_timestamp()`, từ 0010), nên sắp theo `created_at` cũng ra đúng thứ tự `chain_seq`.
- Kiểm tra: `makeAuditStore(db).verify(latest)`. Bắt được dòng bị sửa và dòng bị xóa ở giữa. **Dòng mới nhất bị xóa chỉ bắt được khi so với hash đã gửi ra ngoài** (`latest`); việc gửi hash ra ngoài hằng ngày chưa làm (mục 8).
- UPDATE và DELETE trên `audit_log` bị trigger cũ (`forbid_change`) chặn.

### 4.4 Ghi bù khi DB lỗi (8.1 #13)

- Dòng kết quả hay dòng con không ghi được: giữ trong bộ nhớ, ghi đầy đủ vào log process (bản sao phòng khi process chết), thử lại mỗi 30 giây, **đúng thứ tự**. Thao tác đã làm trên ChatGPT không bị hủy.
- Trong lúc còn dòng chờ, `begin` không cho bắt đầu thao tác ChatGPT mới (vì ghi "đang làm" có thể thất bại).
- Hook `onBacklog(count)` đã có để báo Owner, chưa nối vào đâu.
- Tối đa 10.000 dòng chờ trong bộ nhớ.
- **Dòng mà DB từ chối vì dữ liệu sai** (mã Postgres nhóm 22 và 23, trừ 23505) không được để nằm mãi ở đầu hàng chờ. Nếu không, nó sẽ chặn mọi dòng phía sau và chặn mọi `begin`. Cách xử lý, lần lượt:
  1. Ghi lại một lần nữa sau khi làm sạch: bỏ ký tự NUL, sửa UTF-16 hỏng, cắt độ dài, chuyển các khóa ngoại và IP vào `metadata.unlinked`, ghi kèm mã lỗi (`refusedWith`).
  2. Nếu vẫn bị từ chối: ghi bản tối thiểu, chỉ gồm sự kiện, trạng thái, vai trò và `metadata.unstorable = true`.
  3. Nếu vẫn bị từ chối: bỏ dòng khỏi hàng chờ. Bản đầy đủ chỉ còn trong log process (`Audit row dropped…`).
- 23505 (trùng `chain_seq`, tức hai dòng ghi đua nhau) và lỗi mất kết nối thì vẫn chờ ghi bù như cũ.

### 4.5 Che bí mật

- Token, mật khẩu, mã Gmail: nơi gọi ghi `SECRET_SET` (`[set]`) hoặc `SECRET_CHANGED` (`[changed]`), không ghi giá trị (8.1 #6).
- `redact()` che thêm lần nữa mọi khóa có tên giống bí mật (`token`, `password`, `proxyPassword`, `totpCode`…) và chuỗi `Bearer …` trong văn bản.
- `diff(before, after, ['token'])` cho ra đúng các trường đã đổi, cũ → mới.

### 4.6 Module Team đã ghi

`TEAM_CREATED`, `TEAM_UPDATED` (cũ → mới; token chỉ `[changed]`; đổi Gmail owner nằm trong đây), `TEAM_PAUSED`, `TEAM_RESUMED`, `TEAM_RETIRED`, `TEAM_EXEMPTION_ADDED`, `TEAM_EXEMPTION_REMOVED`. Thất bại ghi trạng thái `error` kèm mã lỗi.

## 5. Thay đổi DB

| Migration | Nội dung | Local | Production |
|---|---|---|---|
| `0008_chatgpt_jobs.sql` | Bảng `chatgpt_jobs` | Đã chạy | Chưa |
| `0009_audit_chain_and_access_log.sql` | `audit_log.chain_seq`, hàm `audit_log_hash`, trigger `audit_log_chain`, 2 index; `access_log` thêm `actor_role`, `user_agent`, `status_code`, `trace_id`, `duration_ms` | Đã chạy | Chưa |
| `0010_audit_chain_read_committed.sql` | Thay trigger `audit_log_chain`: từ chối ghi ở REPEATABLE READ/SERIALIZABLE; `created_at = clock_timestamp()` | Đã chạy | Chưa |

**Lưu ý 0009:** migration dừng lại nếu `audit_log` đã có dòng (không tính lại hash cho dòng cũ được, vì bảng không cho sửa). Hiện local và production đều chưa có dòng nào. **Phải chạy 0009 trước khi có bất kỳ dòng nhật ký nào.**

## 6. Quyết định

### 6.1 Chủ dự án đã chốt

- Job chạy nền lưu trong bảng `chatgpt_jobs` (không giữ trong RAM).
- Frontend chỉ gọi backend; chỉ backend gọi ChatGPT.

### 6.2 Tự chốt khi làm: cần chủ dự án xem lại

| # | Quyết định | Lý do | Khác gì so với tài liệu cũ |
|---|---|---|---|
| 1 | **Gỡ không dùng `chatgpt_member_id` đã lưu**: luôn tra lại email trước khi gỡ | Biết quyền hiện tại (không gỡ owner/admin mới được nâng), không xóa nhầm bằng id cũ | 06 §6.4 dùng id đã lưu. Gỡ tay tốn thêm 1–2 request đọc. Dọn tự động không bị ảnh hưởng (truyền user vừa quét) |
| 2 | Dọn tự động chạy **cùng process** với API; chỉ chạy **một** process backend | Hàng chờ và khóa nằm trong RAM, phải dùng chung | 06 §3.1 nêu rủi ro này |
| 3 | Quét chặt hơn: `total` đổi giữa các trang, cùng id 2 lần, số dòng ≠ `total` đều là lỗi `incomplete` | "Lỗi không phải là rỗng" (06 §0.2) | Thêm 3 kiểm tra so với 06 §5.1 |
| 4 | Tra email: quét invites **trước**, users **sau** | Lời mời được chấp nhận giữa 2 lần đọc sẽ hiện "Đã vào", không thành "Không có" | — |
| 5 | Sau lệnh ghi, gặp timeout, mất kết nối **và cả 5xx** đều đọc lại rồi mới kết luận | 503 "removal queued" là gỡ xong một nửa | 06 §7 chỉ nói timeout |
| 6 | Lệnh mời không bao giờ tự gửi lại; lệnh gỡ gửi lại tối đa 2 vòng, chỉ khi đọc lại vẫn thấy người đó | Tránh tác dụng kép | — |
| 7 | Gỡ nhận 404 mà đọc lại không thấy: kết quả `absent` (người đó tự rời, lời mời hết hạn), không ghi là "do mình gỡ" | Phân biệt rõ trong nhật ký | — |
| 8 | `Retry-After` dài hơn 60 giây thì không chờ, báo lỗi kèm thời gian | Không giữ hàng chờ của Team quá lâu | — |
| 9 | Thời gian nghỉ giữa 2 trang không giữ hàng chờ | Thao tác bấm tay chen vào được giữa một lượt quét dài | — |
| 10 | Hash chain do trigger DB tính, thứ tự theo `chain_seq` | Không đường ghi nào thiếu hash; đúng khi ghi đồng thời | `11` §8 chỉ nói "hash chain" |
| 11 | `access_log` ghi **mọi** request, kể cả chưa đăng nhập và các lệnh có thay đổi | 8.1 #9 nói "mỗi lần trang web gửi yêu cầu" | sheet 12 #7 tách "xem / tra cứu" |
| 12 | Id lấy từ URL chưa kiểm tra chỉ ghi vào `metadata`, không ghi cột `team_id`; dòng bị DB từ chối vì dữ liệu được ghi lại một lần, chuyển các id vào `metadata.unlinked` | `team_id` có khóa ngoại: một id lạ sẽ làm kẹt hàng chờ ghi bù | — |
| 13 | Gmail owner và email miễn trừ do nơi gọi chặn; adapter chỉ tự chặn quyền owner/admin trên ChatGPT | Adapter không đọc DB | — |

## 7. Lưu ý cho người làm tiếp

**Gọi ChatGPT**
- Chỉ import `backend/src/shared/chatgpt/index.ts`. Không tự gọi `fetch` tới ChatGPT ở chỗ khác.
- Mỗi process **một** `makeChatGpt(...)`. Tạo 2 client = 2 hàng chờ = mất tác dụng giãn cách.
- `operations.ts` **không tự khóa**. Nơi gọi bọc cả lệnh lẫn việc ghi DB trong `client.locks.withLocks([emailLockKey(team, email)], ...)`. Khi mời, thêm `seatLockKey(team)` lúc chọn Team và giữ chỗ.
- Khóa **không gọi lồng được**: đang giữ một khóa mà xin lại chính khóa đó sẽ kẹt mãi.
- `outcomeUnknown = true` nghĩa là **không biết** đã làm hay chưa. Phải lưu trạng thái "đang xác nhận" và gọi `confirmInvite` sau; không được coi là thất bại.
- Đồng bộ `chatgpt_member_id` làm qua `onPage` của lượt quét, ở module members (adapter không ghi DB).
- Chặn Gmail owner và email miễn trừ **trước khi** gọi `removeMember`.

**Nhật ký**
- Thao tác có gọi ChatGPT: `audit.begin` trước. `begin` ném lỗi thì dừng, trả lỗi cho người bấm.
- `teamId` chỉ đưa vào khi Team đã chắc chắn tồn tại.
- Không đưa giá trị bí mật vào `before`, `after`, `metadata`: dùng `SECRET_CHANGED` / `SECRET_SET`.
- Không UPDATE, DELETE `audit_log`, không tự tính hash. Muốn thử trên DB thật thì làm trong transaction rồi rollback.
- Quy tắc này đã thêm vào `.standards/backend.md` §6.

**Job nền**
- Gọi `recover()` lúc khởi động, trước mọi `submit`.
- `result` của job lưu đầy đủ (có thể có email của khách của người khác). Route xem job phải **lọc theo vai trò** trước khi trả: Seller chỉ thấy khách của mình.

**Server giả `chatgpt-fake`**
- Hẹn `drop` mà không kèm preset thì server giả vẫn thay đổi dữ liệu, bỏ qua `applyChange: false` (`chatgpt-fake/src/chatgpt/routes.ts` dòng 110). Muốn "mất kết nối mà chưa làm gì" thì kèm một preset, ví dụ `{ drop: true, preset: 'internal_error', applyChange: false }`. Chưa sửa repo `chatgpt-fake`.
- Tắt server giả theo PID, đừng dùng `pkill -f` với mẫu rộng: mẫu đó có thể khớp chính dòng lệnh shell đang chạy.

## 8. Kiểm thử

| Lệnh (trong `backend/`) | Chạy gì | Kết quả 2026-12-08 |
|---|---|---|
| `npm test` | Test thường | 168 đạt, 21 bỏ qua |
| `TEST_DATABASE_URL=<DATABASE_URL> npm test` | Thêm 7 test hash chain trên DB thật (transaction, rollback) | 175 đạt, 14 bỏ qua |
| `CHATGPT_FAKE_URL=http://127.0.0.1:4010 npx vitest run src/shared/chatgpt/chatgpt-fake.test.ts` | 14 kịch bản với `chatgpt-fake` (bật `STRICT_HEADERS=true`) | 14 đạt |
| `npm run typecheck` | | Sạch |

Đã kiểm tra trên server giả: quét 150 người đủ và đúng; 429 giữa lượt quét được thử lại; trang thiếu, list sai định dạng báo lỗi; mời bị timeout nhưng đã gửi được xác nhận bằng đọc lại và chỉ gửi 1 lần; Team đầy; gỡ user, hủy invite, người lạ báo `absent`; không gỡ owner/admin (không có request xóa nào); 503 gỡ dở; xóa bị timeout; mất kết nối khi xóa; token bị vô hiệu; Cloudflare chặn; không request nào bị báo thiếu header.

Đã kiểm tra trên DB thật: DB tự nối hash, bỏ qua hash app gửi lên; chặn UPDATE/DELETE; bắt được dòng bị sửa, bị xóa ở giữa, bị xóa ở cuối (so với hash đã gửi ra ngoài); ghi `access_log` với IPv6. Job quét Team giả 01 chạy hết vòng với DB local. Backend thật khởi động được, request thử được ghi vào `access_log` (dòng này còn trong DB local, vô hại).

### 8.1 Sửa sau /code-review (2026-12-08)

| # | Lỗi | Đã sửa |
|---|---|---|
| 1 | Một dòng nhật ký bị DB từ chối vì dữ liệu sai (ví dụ `%00` trong URL, mã 22P05) chặn toàn bộ nhật ký và mọi `begin` cho tới khi khởi động lại | Coi mọi mã nhóm 22/23 (trừ 23505) là dữ liệu sai. Làm sạch rồi ghi lại, sau đó ghi bản tối thiểu, cuối cùng bỏ dòng (mục 4.4). `audit.ts` |
| 2 | `TEAM_UPDATED` mất `metadata.fields` | `audited()` gộp `metadata` chứ không ghi đè. `teams.ts` |
| 3 | Token không giải mã được bị báo là lỗi mạng kèm `outcomeUnknown`, dẫn tới đọc lại 2 lần vô ích và kết quả "không rõ" | Giải mã trước khi gửi; loại lỗi mới `token_unreadable`, `outcomeUnknown = false`, không giữ `cause`. `transport.ts`, `errors.ts` |
| 4 | Proxy `http://…:80` / `https://…:443` bị báo thiếu cổng, ở chế độ real thì backend không khởi động được | Nhận cổng mặc định khi đã ghi rõ trong dòng proxy; `proxyLabel` hiện cổng mặc định. `proxy.ts` |
| 5 | Trigger nối chuỗi sai nếu ghi trong REPEATABLE READ; `created_at = now()` lệch thứ tự | Migration 0010 |
| 6 | `dedupe_key` của `email_check` chưa chuẩn hóa: `A@x.com` và `a@x.com` thành 2 job | `submit` chuẩn hóa bằng `dedupeKeyFor()`; email rỗng thì báo lỗi. `jobRunner.ts` |

Hai lỗi nhỏ chưa sửa: (a) vài dòng `access_log` có thể mất khi tắt server lúc đang nhiều request; (b) nếu một bản `audit.record` khác tự ném lỗi ở nhánh thành công thì `audited()` ghi thêm dòng lỗi.

Kết quả test sau khi sửa: `npm test` 176 đạt, 23 bỏ qua; có DB 185 đạt, 14 bỏ qua; với server giả 112/112 test adapter đạt; typecheck sạch. Đã thử trên Postgres local: NUL trong jsonb là 22P05, NUL trong text là 22021, email quá 254 ký tự là 22001, UTF-16 hỏng là 22P02, cả bốn đều thuộc nhóm đã xử lý.

## 9. Chưa làm

| Việc | Làm khi nào |
|---|---|
| Tạo client ChatGPT và job runner trong `main.ts`, gọi `recover()` | Tính năng đầu tiên dùng ChatGPT (2.6) |
| Route xem job, lọc theo vai trò | Như trên |
| Khóa `pg_try_advisory_lock` lúc khởi động để chặn chạy 2 process backend | Như trên |
| ~~Trạng thái "Đang xác nhận" khi mời bị timeout~~: đã bỏ, đọc lại cũng lỗi thì lưu như đã mời (`tinh-nang.md` §2.1) | Đã chốt 2026-12-08 |
| Trang xem / lọc / truy vết / xuất nhật ký | 8.4 |
| Hằng ngày gửi `chain_seq` + `hash` mới nhất ra ngoài và chạy `verify` | 8.5, cùng sao lưu 9.1 |
| Báo Owner khi còn dòng chờ ghi bù (`onBacklog`), khi có `denied`, khi bị chặn (`onBlocked`) | Tổng quan / cảnh báo |
| Chạy migration 0008, 0009, 0010 ở production (đúng thứ tự) | Lần deploy tới |

## 10. Cần chủ dự án chốt

1. Đồng ý cách gỡ ở mục 6.2 #1 (không dùng id đã lưu) không?
2. Giữ `chatgpt_jobs` bao lâu? (Hiện chưa dọn.)
3. Giữ `access_log` bao lâu? Bảng này lớn nhanh (mỗi request một dòng). xlsx 8.5 #3 chỉ nói nhật ký thao tác giữ tối thiểu 2 năm.
4. ~~Cách lưu trạng thái "Đang xác nhận"~~: đã chốt bỏ trạng thái này (`tinh-nang.md` §2.1, quyết định 1).
5. Có sửa lỗi `drop` của `chatgpt-fake` (mục 7) không?

## 11. File đã đổi (chưa commit)

**backend**
- Mới: `src/shared/chatgpt/` (10 file + 7 file test), `src/shared/audit/` (7 file + 3 file test), `src/modules/jobs/` (4 file + 1 test), `src/modules/teams/usecases/teams.audit.test.ts`
- Sửa: `src/shared/config.ts` (+ test), `src/shared/http/boundary.ts` (thêm `request.errorCode`), `src/app.ts` (nối nhật ký), `src/modules/teams/` (`usecases/teams.ts`, `http/routes.ts`, `index.ts`, test cũ), `package.json`, `package-lock.json` (`undici`), `.env.example`, `README.md`

**database**
- Mới: `migrations/0008_chatgpt_jobs.sql`, `migrations/0009_audit_chain_and_access_log.sql`, `migrations/0010_audit_chain_read_committed.sql`
- Sửa: `README.md`

**zz_bach_docs**
- Mới: file này
- Sửa: `tinh-nang.md`, `README.md`

**`.standards/`** (không phải repo): `backend.md` thêm §6 "Nhật ký thao tác"; `README.md` thêm thư mục `trien-khai/`
