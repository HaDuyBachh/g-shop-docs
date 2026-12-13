# 12 — Hạ tầng, khóa bí mật và cách deploy (để chuyển sang dự án mới)

> Kiểm tra thực tế trên server ngày **2026-12-07**, kiểm tra lại ngày **2026-12-13** (nginx, HTTPS, swap, cài Docker). Nếu khác với `08-ops-config.md` thì **file này đúng hơn**.
>
> **Không ghi giá trị bí mật vào file này** (mật khẩu DB, JWT secret, tài khoản proxy, OAuth secret, token Team). File chỉ ghi *tên* key, ý nghĩa, giá trị không nhạy cảm và **chỗ đang cất giá trị thật** (mục 2).

## 1. Hạ tầng đang chạy

| Thành phần | Hiện trạng |
|---|---|
| Server | VPS `45.124.95.122` (hostname `shop-bot-server`), Ubuntu 24.04.2, 2 nhân Xeon Silver 4210R, 1.9 GB RAM (lúc rảnh dùng ~450 MB), **swap 2 GB** (`/swapfile`), ổ 38 GB (dùng 5.5 GB, 15%) |
| Đăng nhập server | `root` qua SSH key (file key: mục 2) |
| App | 1 process Node `v20.20.2` (npm `10.8.2`, `/usr/bin/node`), chạy `node src/server.js`, ~100 MB RAM. Nghe `*:3500` trên mọi địa chỉ, nhưng từ Internet vào `:3500` bị chặn (ngày 13/12), có lẽ do tường lửa của nhà cung cấp VPS. Người dùng vào qua nginx |
| Thư mục app | `/opt/gpt_shop_bot` |
| Service | systemd `gpt-shop-bot` (`Restart=always`, `RestartSec=5`) |
| Database | Postgres trên **Supabase**, vùng Singapore, kết nối qua **Session Pooler IPv4** `aws-1-ap-southeast-1.pooler.supabase.com:5432` |
| Proxy ChatGPT | HTTP có xác thực `14.190.20.94:57882` (tài khoản proxy chỉ nằm trong `.env` server) |
| HTTPS / reverse proxy | **nginx 1.24** (chạy từ 08/12), site `old.axionintellex.shop` → `127.0.0.1:3500`. Chứng chỉ Let's Encrypt qua certbot (plugin nginx, `certbot.timer` tự gia hạn). Cổng 80 chuyển sang HTTPS. Trang web có thêm lớp mật khẩu (Basic auth `Restricted`); `/api/` không có lớp này; `/api/auth/login` giới hạn 10 lần/phút mỗi IP (`conf.d/old-ratelimit.conf`). Gõ thẳng IP thì nhận 404 / 401 |
| Docker | **Cài ngày 13/12**: Docker Engine 29.10 + Compose v5.8 (repo apt chính thức của Docker), bật tự khởi động. Chạy bản mới (project `gpt-shop-test`) |
| Tên miền | `old.axionintellex.shop` (app cũ). `upcoming-devtesting.axionintellex.shop` → bản mới (Docker, `127.0.0.1:3000`), có HTTPS từ 13/12 |
| Tường lửa | Trên máy **không có**: `ufw` inactive, iptables `INPUT ACCEPT`. Từ ngoài chỉ thấy mở 22, 80, 443 (3500, 8501, 8506 bị chặn), nên nhiều khả năng có tường lửa ở phía nhà cung cấp. Lưu ý: cổng Docker publish ra `0.0.0.0` sẽ đi vòng qua ufw, nên container chỉ publish `127.0.0.1:<cổng>` |
| Cron | Không có cron của app (chỉ cron hệ thống). Mọi tác vụ nền chạy trong process Node |
| Log | journald (`journalctl -u gpt-shop-bot`) + file `logs/YYYY-MM-DD.log` (~10 MB), tự xóa file cũ hơn 30 ngày |
| Sao lưu | **Không có sao lưu tự động.** `backups/` trên server gần như rỗng; chỉ có bản chạy tay ở máy local |

### Dịch vụ khác chạy chung server (dự án `claude_slot_bot`, không thuộc app này)

**Đã dừng và tắt tự khởi động cả 5 service ngày 2026-12-07** (dự án không dùng nữa). Cổng 8501, 8506 đã đóng. Thư mục `/opt/claude_slot_bot` vẫn còn trên server, chưa xóa. Bảng dưới chỉ để tham khảo.

| Service | Chạy gì | Cổng |
|---|---|---|
| `admin-bot`, `seller-bot`, `shop-bot` | bot Python trong `/opt/claude_slot_bot/venv` | không nghe cổng |
| `admin-web` | Streamlit `admin_web/app.py` | **`0.0.0.0:8501` mở ra Internet** |
| `adminer` | Adminer (trang quản trị DB bằng PHP) | **`0.0.0.0:8506` mở ra Internet** |

## 2. Giá trị bí mật đang cất ở đâu

| Bí mật | Chỗ cất hiện tại | Ghi chú khi chuyển |
|---|---|---|
| `.env` production | `/opt/gpt_shop_bot/.env` trên server (quyền `600`) | Bản chuẩn. Copy bằng `scp` sang server mới, **không** commit Git |
| `.env` local | `SourceGPT/.env` trên máy dev | Trỏ **cùng DB production**. `CHATGPT_PROXY_URL` ở local là proxy cũ, đã chết |
| Cấu hình deploy | `SourceGPT/.deploy_config` (gitignore) | Không chứa mật khẩu, chỉ IP, user, đường dẫn, file key |
| SSH private key | `/home/bach/cloud-server/shop-bot-server_rootdisk/ssh-5-9-18-26-4-2026-private.pem` (quyền `400`) | Cất thêm 1 bản ngoài máy dev. Mất là không vào được server |
| Mật khẩu DB, project ref | Supabase Dashboard → Project → Connect → Session pooler | Đổi mật khẩu DB ở đây khi thu hồi quyền dev |
| Tài khoản proxy | `.env` server + nhà cung cấp proxy | |
| Google OAuth (gửi Gmail) | Google Cloud Console → APIs & Services → Credentials | Server **chưa cấu hình** (mục 3.5) |
| Token từng Team ChatGPT | Bảng `teams` trong DB (bản cũ lưu **chưa mã hóa**) | Hết hạn khoảng 9 ngày, phải dán lại |
| Tài khoản đăng nhập web | Bảng `admins` (bcrypt) | Tạo hoặc reset bằng `scripts/create-admin.js` |

Muốn lấy bản `.env` production về máy (khi chuyển server):

```bash
scp -i <SSH_KEY> root@45.124.95.122:/opt/gpt_shop_bot/.env ./env.production   # cất nơi an toàn, xóa sau khi dùng
```

## 3. Toàn bộ biến môi trường (`.env`)

Cột "Server" là giá trị đang chạy thật; `(bí mật)` là có đặt nhưng không ghi ra; `—` là không đặt, dùng mặc định trong code.

### 3.1 Bắt buộc

| Key | Server | Ý nghĩa |
|---|---|---|
| `DATABASE_URL` | (bí mật) | `postgresql://postgres.<ref>:<password>@aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres`. Phải dùng **pooler IPv4**; host `db.<ref>.supabase.co` chỉ có IPv6 nên lỗi `ENETUNREACH`. Code bật SSL `rejectUnauthorized:false` |
| `JWT_SECRET` | (bí mật) | Ký access token. Sinh: `node -e "console.log(require('crypto').randomBytes(48).toString('hex'))"`. Đổi thì mọi người bị đăng xuất |
| `JWT_REFRESH_SECRET` | (bí mật) | Ký refresh token, phải khác `JWT_SECRET` |
| `CHATGPT_PROXY_URL` | (bí mật) dạng `http://user:pass@14.190.20.94:57882` | Proxy cho mọi request tới `chatgpt.com/backend-api`. Nhận cả dạng `host:port:user:pass`. Tên cũ: `TEAM_API_PROXY_URL` |

### 3.2 Phiên đăng nhập

| Key | Server | Mặc định code | Ý nghĩa |
|---|---|---|---|
| `JWT_ACCESS_EXPIRES` | `1h` | `1h` | Thời hạn access token |
| `JWT_REFRESH_EXPIRES` | `7d` | `7d` | Thời hạn refresh token |

### 3.3 Team và dọn tự động

| Key | Server | Mặc định code | Ý nghĩa |
|---|---|---|---|
| `DEFAULT_MAX_SLOTS` | `7` | `7` | Số chỗ gán sẵn khi tạo Team mới. Team thật đang để số riêng trong DB (130–693 người) |
| `CLEANUP_INTERVAL_SECONDS` | `600` | `600` | Chu kỳ quét (mỗi chu kỳ 1 Team). Chỉ dùng để tạo setting lần đầu; sau đó đọc từ DB `app_settings` |
| `DISABLE_AUTO_CLEANUP` | `.env`: `true`, **nhưng unit systemd đặt `false`** | — | Công tắc khẩn cấp. dotenv không ghi đè biến đã có sẵn, nên **unit systemd thắng `.env`**: trên server dọn tự động **đang chạy** |
| `CLEANUP_BLOCKED_COOLDOWN_SECONDS` | — | `21600` (6 giờ, cho phép 15 phút–24 giờ) | Tạm dừng dọn khi bị Cloudflare chặn |

### 3.4 Gọi API ChatGPT

| Key | Server | Mặc định code / `.env.example` | Ý nghĩa |
|---|---|---|---|
| `TEAM_API_MIN_INTERVAL_MS` | `1200` | `1200` | Khoảng cách tối thiểu giữa 2 request tới cùng 1 Team |
| `TEAM_API_MAX_429_RETRIES` | — | `3` | Số lần thử lại khi bị 429 |
| `TEAM_API_PAGE_MIN_LIMIT` | `50` | `50` | Số bản ghi tối thiểu mỗi trang khi lấy danh sách |
| `TEAM_API_PAGE_MAX_LIMIT` | `100` | `100` | Tối đa mỗi trang. Tên cũ: `TEAM_API_PAGE_LIMIT` (server còn đặt `100`, thừa) |
| `TEAM_API_PAGE_REST_MIN_MS` | `8000` | `8000` | Nghỉ ngẫu nhiên giữa các trang, cận dưới |
| `TEAM_API_PAGE_REST_MAX_MS` | `15000` | `15000` | Cận trên |
| `TEAM_API_TIMEOUT_MS` | `60000` | `15000` | Timeout mỗi request. Server để 60 giây |
| `TEAM_API_DELETE_TIMEOUT_MS` | — | `30000` | Timeout riêng cho lệnh xóa member |

### 3.5 Email nhắc hạn (Gmail OAuth2)

Server **chưa đặt nhóm key này**, nên email nhắc hạn đang tắt trên production.

| Key | Local | Ý nghĩa |
|---|---|---|
| `MAIL_ENABLED` | `false` | `true` mới chạy quét 00:00 và worker gửi; setting trên web cũng phải bật |
| `MAIL_FROM_NAME` | `ChatGPT Team Manager` | Tên người gửi |
| `MAIL_SUPPORT_CONTACT` | trống | Biến `{{support_contact}}` trong mẫu |
| `MAIL_MAX_RETRIES` | `3` | Số lần gửi lại |
| `MAIL_FROM` | — | Email gửi, dự phòng khi chưa có email OAuth. Tên cũ: `GMAIL_FROM` |
| `GOOGLE_OAUTH_CLIENT_ID` | (bí mật) | OAuth Client loại Web, bật Gmail API, scope `openid email gmail.send`. Tên cũ: `GMAIL_CLIENT_ID` |
| `GOOGLE_OAUTH_CLIENT_SECRET` | (bí mật) | Tên cũ: `GMAIL_CLIENT_SECRET` |
| `GOOGLE_OAUTH_REDIRECT_URI` | `http://localhost:3500/api/email/oauth/callback` | Production phải là `https://<domain>/api/email/oauth/callback` và khai báo y hệt trong Google Cloud. Tên cũ: `GMAIL_REDIRECT_URI` |

### 3.6 Không phải biến môi trường

- Cổng `3500` viết cứng trong `src/server.js`. `server_bots.sh` có biến `PORT`, nhưng chỉ dùng để in trạng thái.
- `NODE_ENV=production` do unit systemd đặt.

## 4. Cấu hình deploy (`.deploy_config`)

| Key | Giá trị hiện tại | Ý nghĩa |
|---|---|---|
| `SERVER_IP` | `45.124.95.122` | IP server |
| `SERVER_USER` | `root` | User SSH |
| `SERVER_PATH` | `/opt/gpt_shop_bot` | Thư mục cài |
| `SVC_NAME` | `gpt-shop-bot` | Tên service systemd |
| `SSH_KEY` | đường dẫn file `.pem` (mục 2) | Private key |
| `REMOTE_NODE_BIN` | không đặt | Chỉ cần khi node cài bằng nvm, ví dụ `/root/.nvm/versions/node/v20.20.2/bin/node` |

Mẫu: `.deploy_config.example`, tạo bằng `cp .deploy_config.example .deploy_config`.

## 5. Cách deploy hiện tại

### 5.1 Deploy bản cập nhật (chạy ở máy local, thư mục gốc repo)

```bash
./deploy.sh --dry-run     # xem kế hoạch, không làm gì
./deploy.sh               # sync code + npm install nếu đổi package + restart
./deploy.sh --refactor    # như trên nhưng XÓA file code cũ trên server không còn ở local, rồi cài lại unit
./deploy.sh --env <file>  # dùng file cấu hình khác .deploy_config
```

`deploy.sh` làm lần lượt:

1. Đọc `.deploy_config`. SSH với `StrictHostKeyChecking=no`, `ConnectTimeout=10`.
2. `rsync -az` toàn bộ repo lên `SERVER_PATH`. **Không gửi:** `.git/`, `node_modules/`, `.pids/`, `.logs/`, `logs/`, `backups/`, `/data/`, `.sync_exports/`, `.env`, `.deploy_config*`, `.deploy_tmp.*`, `*.xlsx`, `.last_pkg_md5`. Với `--refactor` thì thêm `--delete --delete-delay`, nhưng các file trong danh sách loại trừ vẫn được giữ.
3. So md5 của `package.json` + `package-lock.json` với file `.last_pkg_md5` trên server. Khác thì chạy `npm ci --omit=dev` (lỗi thì `npm install --omit=dev`) rồi ghi md5 mới.
4. Chạy `bash server_bots.sh restart` trên server; nếu `--refactor` thì chạy `reinstall`.

**`.env` không bao giờ được sync**: sửa `.env` production thì SSH vào server, sửa tay, rồi `server_bots.sh restart`.

### 5.2 Cài lần đầu trên server mới

```bash
# trên server (Ubuntu)
curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y nodejs rsync
mkdir -p /opt/gpt_shop_bot
# từ máy local
scp -i <SSH_KEY> ./env.production root@<IP_MOI>:/opt/gpt_shop_bot/.env
ssh -i <SSH_KEY> root@<IP_MOI> 'chmod 600 /opt/gpt_shop_bot/.env'
# sửa SERVER_IP trong .deploy_config rồi:
./deploy.sh setup         # sync + npm install + ghi unit systemd + start
```

Unit mà `server_bots.sh` ghi ra `/etc/systemd/system/gpt-shop-bot.service`:

```ini
[Unit]
Description=ChatGPT Team Manager (SourceGPT)
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/gpt_shop_bot
ExecStart=/usr/bin/node /opt/gpt_shop_bot/src/server.js
Restart=always
RestartSec=5
Environment=DISABLE_AUTO_CLEANUP=false
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
```

⚠️ Hai server cùng trỏ một DB thì **cả hai cùng dọn tự động** và cùng gỡ người trên ChatGPT. Khi chuyển server phải `server_bots.sh stop` server cũ **trước khi** start server mới.

### 5.3 Lệnh vận hành trên server

```bash
cd /opt/gpt_shop_bot
./server_bots.sh status | start | stop | restart | reinstall | logs | logs50
journalctl -u gpt-shop-bot --since "24 hours ago" --no-pager | grep -E "\[ERROR\]|\[WARN\]"
```

- Dấu hiệu token Team hết hạn: log `List users API lỗi 401`. Ngày 07/12, Team "FAM 1" đang bị lỗi này.
- Dấu hiệu bị chặn: log có `Cloudflare` hoặc `blocked`.

### 5.4 Script khác

| Script | Chạy ở | Việc |
|---|---|---|
| `bots.sh` | local | Chạy app local với `DISABLE_AUTO_CLEANUP=true`. Vẫn **ghi vào DB thật** |
| `sync_from_server.sh` | local | Kéo code, log về máy. ⚠️ Script này của dự án cũ: mặc định `SERVER_PATH=/opt/claude_slot_bot` và đồng bộ `slots.db`. Muốn dùng phải đặt `SERVER_HOST` và `SERVER_PATH=/opt/gpt_shop_bot` |
| `node scripts/backup-db.js` | local hoặc server | Đọc toàn bộ DB ra `backups/backup-<thời điểm>.json` (đủ dữ liệu) và `.sql`. File **có token Team** |
| `node scripts/create-admin.js --username= --password= [--role=] [--force]` | server | Tạo hoặc reset tài khoản web |

## 6. Vấn đề phát hiện ngày 07/12, cần xử lý

| Mức | Vấn đề | Nên làm |
|---|---|---|
| Trung bình | Trên máy **không bật tường lửa**, đang trông vào tường lửa của nhà cung cấp | `ufw allow OpenSSH; ufw allow 80,443/tcp; ufw enable`. App cũ vẫn nên đổi sang nghe `127.0.0.1:3500` |
| ~~Cao~~ Đã xử lý | Adminer (`:8506`) và Streamlit (`:8501`) của `claude_slot_bot` mở ra Internet | **Đã tắt 07/12** (stop + disable cả 5 service) |
| ~~Cao~~ Đã xử lý | Web chạy HTTP thường trên `:3500` | **Từ 08/12** có nginx + HTTPS cho `old.axionintellex.shop`, cổng 3500 không vào được từ ngoài |
| Cao | **Không có sao lưu tự động** | Bản mới: sao lưu hằng ngày theo `11` §9. Trước mắt chạy `backup-db.js` định kỳ |
| Trung bình | Local và production **dùng chung DB** | Bản mới: tạo DB riêng cho dev/mô phỏng |
| Trung bình | Đăng nhập server bằng `root` (dự án khác trên server đã tắt) | Server riêng hoặc user riêng cho app; SSH chỉ cho phép dùng key |
| Thấp | `.env` trên server ghi `DISABLE_AUTO_CLEANUP=true` nhưng không có tác dụng, dễ hiểu nhầm | Bỏ dòng đó; bản mới chỉ để **một** chỗ bật/tắt (setting trong DB) |
| Thấp | `.env` local còn proxy cũ đã chết | Cập nhật hoặc xóa |
| Thấp | `08-ops-config.md` ghi đã có Caddy + ufw | Không đúng thực tế: là nginx (không phải Caddy) và chưa có ufw; file này thay phần đó |

## 7. Key và cấu hình cần thêm cho bản mới (React + Node)

Theo yêu cầu đã chốt trong `11-yeu-cau-moi.md` và sheet:

| Key / cấu hình | Dùng cho |
|---|---|
| `DATABASE_URL` (DB mới hoặc giữ Supabase) + DB riêng cho môi trường thử | Dữ liệu |
| `JWT_SECRET`, `JWT_REFRESH_SECRET` (sinh mới, **bắt buộc**, không có giá trị dự phòng) | Phiên đăng nhập |
| `TOKEN_ENCRYPTION_KEY` (32 byte) | Mã hóa token Team, mật khẩu proxy, mã TOTP trong DB |
| `CHATGPT_PROXY_URL` (giá trị khởi tạo; sau đó Owner đổi trên web) | Proxy |
| `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `GOOGLE_OAUTH_REDIRECT_URI` (https) | Gửi email nhắc hạn và cảnh báo |
| `BACKUP_PUBLIC_KEY` (age hoặc GPG; khóa riêng chỉ Owner giữ) | Mã hóa bản sao lưu |
| `BACKUP_APPS_SCRIPT_URL` + `BACKUP_APPS_SCRIPT_SECRET` | Đẩy bản sao lưu lên Drive (cách làm nghiên cứu sau) |
| `ADMIN_HOST`, `SELLER_HOST` (dự kiến `admin.axionintellex.shop`, `seller.axionintellex.shop`) | Hai website, cookie theo từng host |
| `APP_TIMEZONE=Asia/Ho_Chi_Minh` | Cắt ngày, email, thống kê tháng |
| Các mức giới hạn: chu kỳ dọn, giới hạn bấm của Seller/Admin, giờ gửi email | Nên để setting trong DB, `.env` chỉ là giá trị khởi tạo |
| DNS: bản ghi A cho 2 tên miền trỏ IP server | HTTPS |

## 8. Các bước chuyển sang hệ thống mới

1. Lấy `.env` production (mục 2) và chạy `node scripts/backup-db.js` để có bản dữ liệu đầy đủ.
2. Dựng server hoặc thư mục mới: Docker (đã cài), nginx + certbot (đã có), ufw. Không cài chung với dự án khác nếu được.
3. Tạo `.env` mới theo mục 7. Sinh lại toàn bộ secret, không dùng lại secret cũ dev đã biết.
4. Nhập dữ liệu, rồi đối chiếu từng Team với ChatGPT cho tới khi khớp (sheet **12. Lưu ý khi triển khai**).
5. **Dừng service cũ** (`server_bots.sh stop`, `systemctl disable gpt-shop-bot`) rồi mới bật dọn tự động ở bản mới.
6. Trỏ DNS, kiểm tra HTTPS và redirect OAuth, chạy hết sheet **11. Tiêu chí nghiệm thu**.
7. Giữ server cũ ở trạng thái dừng một thời gian để quay lại nếu cần.

## 9. Bản mới chạy thử trên server này

**Đã chạy từ 2026-12-13** ở `https://upcoming-devtesting.axionintellex.shop`, thư mục `/opt/gpt-shop-test`, chỉ chế độ prod. Chi tiết và cách cập nhật: `trien-khai/2026-12-13-ha-tang-server-test.md`.

| Việc | Cách làm |
|---|---|
| Tên miền | `upcoming-devtesting.axionintellex.shop` (đã trỏ về `45.124.95.122`) |
| Build | **Build image ở máy local** rồi chuyển lên (`docker save` / `docker load` hoặc registry). Không build trên server: 1.9 GB RAM không đủ cho Next.js build |
| Chạy | Docker Compose (`docker/compose.prod.yml`) với `CHATGPT_MODE=fake`. Container chỉ publish `127.0.0.1:<cổng>` |
| Cổng vào | Thêm site nginx mới proxy vào frontend, lấy chứng chỉ bằng `certbot --nginx -d upcoming-devtesting.axionintellex.shop`. Site `old.` giữ nguyên |
| RAM | Cụm mới khoảng 600–900 MB, cộng app cũ ~100 MB: vừa 1.9 GB, có swap 2 GB đỡ |
| Chạy chung app cũ | An toàn khi bản mới ở chế độ **fake** (không gọi ChatGPT thật). Trước khi chuyển sang `CHATGPT_MODE=real` **phải dừng app cũ**, nếu không hai bên cùng dọn và cùng gỡ người trên Team thật |
