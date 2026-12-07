# 08 — Vận hành, cấu hình, script

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** sao lưu, quyền vào máy chủ và các bước chuyển hệ thống bản mới xem `11-yeu-cau-moi.md` §9, §12 và sheet **12. Lưu ý khi triển khai**. **Hạ tầng thật, toàn bộ key và cách deploy: xem `12-ha-tang-va-deploy.md`.** Mục §4 dưới đây ghi có Caddy + ufw, nhưng kiểm tra ngày 07/12 thì **không có**.

## 1. Biến môi trường

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| DATABASE_URL | — (bắt buộc) | Postgres. Supabase: dùng **Session Pooler IPv4** `postgresql://postgres.<ref>:<pass>@aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres` (host direct `db.*.supabase.co` chỉ IPv6 nên lỗi `ENETUNREACH`). SSL `rejectUnauthorized:false`. |
| JWT_SECRET / JWT_REFRESH_SECRET | fallback dev ⚠️ | Bản mới: **bắt buộc**, không có fallback. |
| JWT_ACCESS_EXPIRES / JWT_REFRESH_EXPIRES | 1h / 7d | |
| DEFAULT_MAX_SLOTS | 7 | max_slots mặc định khi tạo farm |
| CLEANUP_INTERVAL_SECONDS | 600 | chỉ dùng để seed app_settings lần đầu |
| DISABLE_AUTO_CLEANUP | — | `true` là công tắc khẩn cấp, không cho scheduler chạy (manual run vẫn được) |
| CLEANUP_BLOCKED_COOLDOWN_SECONDS | 21600 | tạm dừng cleanup khi bị Cloudflare chặn |
| TEAM_API_* | xem `06` | rate limit, timeout, phân trang |
| CHATGPT_PROXY_URL / TEAM_API_PROXY_URL | — | proxy cho request ChatGPT |
| MAIL_ENABLED | false | `true` mới cho quét tự động 00:00 và worker gửi hàng loạt |
| MAIL_FROM_NAME | ChatGPT Team Manager | |
| MAIL_SUPPORT_CONTACT | '' | biến `{{support_contact}}` |
| MAIL_MAX_RETRIES | 3 | |
| GOOGLE_OAUTH_CLIENT_ID / _SECRET / _REDIRECT_URI | — | redirect: `<origin>/api/email/oauth/callback` (alias cũ `GMAIL_*`) |

## 2. Tác vụ nền trong process

| Tác vụ | Lịch | Điều kiện chạy |
|---|---|---|
| Auto-cleanup | mỗi `cleanup_interval_seconds` quét 1 farm (vòng tròn) | `cleanup_enabled` (DB) và env không khóa |
| Quét email nhắc hạn | 00:00:05 giờ VN hằng ngày | `MAIL_ENABLED=true` và settings.enabled |
| Worker gửi email | vòng lặp, 1 job mỗi `send_interval_seconds` | `MAIL_ENABLED=true` và settings.enabled |
| Dọn file log | lúc khởi động và mỗi 24h | xóa `logs/YYYY-MM-DD.log` cũ hơn 30 ngày |

Bản mới: tách thành **worker process** riêng (hoặc job queue như BullMQ/pg-boss) để chạy nhiều web instance mà không chạy trùng scheduler.

## 3. Log file

Ngoài audit DB, mọi `log(level, context, message, data)` còn in ra console và ghi `logs/<YYYY-MM-DD theo giờ VN>.log`, dạng `[time VN] [LEVEL] [CONTEXT] message | DATA: {...}`. File log không thay thế audit DB.

## 4. Hạ tầng production hiện tại

- Server `45.124.95.122`, thư mục `/opt/gpt_shop_bot`, systemd service `gpt-shop-bot`, chạy `node src/server.js`.
- Unit đặt `Environment=DISABLE_AUTO_CLEANUP=false` và `NODE_ENV=production`; `.env` (quyền 0600) nạp qua dotenv.
- HTTPS: Caddy reverse proxy `domain { reverse_proxy 127.0.0.1:3500 }`, tự lấy Let's Encrypt; ufw mở 80/443/OpenSSH, chặn 3500 từ ngoài.
- Proxy ChatGPT đang dùng: HTTP có xác thực `14.190.20.94:57882` (credential chỉ nằm trong `.env` server, **không ghi vào docs**).
- Deploy: `./deploy.sh` rsync code (loại trừ `.env`, `node_modules`, `logs`, `backups`, `data`, `*.xlsx`, `.deploy_config*`), chạy `npm install` nếu package.json đổi, rồi restart. `--refactor` xóa file cũ trên server, `--dry-run` chỉ xem kế hoạch. Cấu hình SSH ở `.deploy_config` (mẫu `.deploy_config.example`: SERVER_IP, SERVER_USER, SERVER_PATH, SVC_NAME, SSH_KEY, REMOTE_NODE_BIN).
- `server_bots.sh start|stop|restart|reinstall|status|logs|logs50` chạy trên server; `bots.sh` chạy local với `DISABLE_AUTO_CLEANUP=true`.
- Local và production **dùng chung Supabase**, nên chạy local cũng chạm dữ liệu thật. Không start server local khi chưa chắc `.env`.

## 5. Script vận hành (bản cũ, `scripts/`)

| Script | Việc | An toàn |
|---|---|---|
| `create-admin.js --username= --password= [--role=admin\|super_admin] [--force]` | tạo hoặc reset admin | ⚠️ `--force` không tăng session_version |
| `backup-db.js` | dump mọi bảng ra `backups/backup-<ts>.json` + `.sql` (INSERT) | chỉ đọc; file chứa token nên `backups/` gitignore. ⚠️ thứ tự bảng chưa đúng FK |
| `xlsx-to-csv.py GPT_TEAM.xlsx import-data` | sheet 1 → `farm1.csv`, sheet 2 → `farm2.csv` (`farm,email,started_at,expires_at,added_by`). Ngày: serial Excel (epoch 1899-12-30, hiểu là giờ VN) hoặc ISO → UTC | không chạm DB |
| `import-history.js --team1=ID --team2=ID [--commit]` | CSV → slot_allocations: gộp email trùng (giữ đợt mới nhất), bỏ nếu chồng lấn allocation thật, email đang active trong members thì OPEN (expires = hạn hiện tại), ngược lại CLOSED (ended = expires) | dry-run mặc định; commit xóa `end_reason='imported'` của team đích rồi chèn lại trong 1 TX |
| `import-slots.js [--commit]` | biến thể members-first cho team 1/3: member active → OPEN từ members; CSV bổ sung CLOSED cho email không active hoặc đợt cũ cách >2 ngày | như trên |
| `revenue-report.py` | báo cáo slot theo admin từ CSV + `import-data/period.json` → xlsx | không chạm DB |
| `reconcile-monthly-expiry-2026-09-19-20.js [--apply]` | sửa lỗi cũ: gói tháng 19–20/09/2026 bị làm tròn 23:59:59 VN, đặt lại `started_at + 30 ngày`, log `MEMBER_EXPIRY_CORRECTED` | chỉ ghi khi `--apply` |
| `test-*.js` | `npm run test:invite-policy / test:session-security / test:membership / test:member-id` (PGlite, vm sandbox, không chạm DB thật) | |

## 6. Migrate dữ liệu sang hệ thống mới

1. `node scripts/backup-db.js` (bản JSON là lossless).
2. Hệ thống mới giữ **nguyên tên bảng và cột** ở phase 1 (hoặc viết script ETL từ JSON).
3. Giữ `logs` cũ nguyên trạng (có dòng văn xuôi, không event_code).
4. Kiểm tra sau migrate: số member active mỗi farm, số allocation mở bằng số member active, tổng slot-days kỳ đang mở bằng nhau giữa hai hệ thống.
