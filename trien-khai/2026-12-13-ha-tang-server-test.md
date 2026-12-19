# Triển khai hạ tầng: bản mới chạy thử trên server cũ (2026-12-13)

> Hiện trạng chi tiết của server, khóa bí mật và cách deploy app cũ: `claude-docs/12-ha-tang-va-deploy.md`.
> File này ghi việc đưa **bản mới** (Docker) lên cùng server để test, làm tới đâu ghi tới đó.

## 1. Mục tiêu

- Chạy bản mới ở `https://upcoming-devtesting.axionintellex.shop` để test.
- Chế độ `CHATGPT_MODE=fake`: không gọi ChatGPT thật, nên chạy chung với app cũ không ảnh hưởng gì.
- App cũ (`old.axionintellex.shop`, service `gpt-shop-bot`) vẫn chạy như cũ.

## 2. Server lúc bắt đầu

| Mục | Hiện trạng ngày 13/12 |
|---|---|
| Máy | VPS `45.124.95.122`, Ubuntu 24.04.2, 2 nhân, 1.9 GB RAM, swap 2 GB, ổ 38 GB (còn 33 GB) |
| Đang chạy | App cũ `gpt-shop-bot` (Node, `*:3500`, ~100 MB RAM), nginx 1.24 + certbot cho `old.axionintellex.shop` |
| Cổng mở từ ngoài | 22, 80, 443. Cổng 3500 bị chặn (có lẽ tường lửa nhà cung cấp; trên máy ufw đang tắt) |
| DNS | `upcoming-devtesting.axionintellex.shop` đã trỏ về `45.124.95.122` |

## 3. Đã làm

| Ngày | Việc | Kết quả |
|---|---|---|
| 13/12 | Cài Docker từ repo apt chính thức của Docker (`docker-ce`, `docker-compose-plugin`, `docker-buildx-plugin`) | Docker 29.10.2, Compose v5.8.1, bật tự khởi động. App cũ và nginx vẫn chạy bình thường |
| 13/12 | Sửa `claude-docs/12-ha-tang-va-deploy.md` theo thực tế | Thêm nginx, HTTPS, swap, Docker, tên miền test |
| 13/12 | Build image prod ở máy local, chuyển lên server, chạy cụm | **Chạy được** ở `https://upcoming-devtesting.axionintellex.shop` |
| 13/12 | Site nginx mới + chứng chỉ Let's Encrypt | Hết hạn 13/03/2027, `certbot.timer` tự gia hạn. HTTP tự chuyển sang HTTPS. Site `old.` không đổi |
| 13/12 | Dữ liệu ban đầu | 5 tài khoản test (`account.md`), 2 Team giả (`FAKE Team 01`, `FAKE Team 02`), không có khách, lượt bán hay log |
| 13/12 | Kiểm tra bằng Playwright trên tên miền thật | owner, admin, fakeseller03 đăng nhập được, `/teams` hiện 2 Team (0/25, 0/17), không có lỗi trang |
| 15/12 | Deploy bản nhật ký dạng cây (migration 0023), xóa sạch DB | Sao lưu DB cũ vào `backups/before-wipe-2026-12-15.dump`, xóa volume `gpt-shop-test_pgdata`, chạy lại từ migration 0001, nạp lại 5 tài khoản test và 2 Team giả (`backups/keep-users-teams.sql`). Không còn khách, lượt bán, log cũ. Playwright: owner đăng nhập được, `/teams` có 2 Team, `/logs` không lỗi |
| 15/12 | Thêm dịch vụ `backup` (image `gpt-shop-test-backup`) | Sao lưu mỗi ngày lúc 03:00 giờ Việt Nam vào `/opt/backup/gpt-shop-web/<DD-MM-YYYY>/` (bản DB, log từ 00:00 tới lúc lấy bản DB, log cả ngày hôm trước; `BACKUP_DIR` trong `.env` của server). Không mã hóa trên server (chốt 15/12), chỉ bản đẩy lên Drive mới mã hóa. Đã thử khôi phục vào DB `restore_check` rồi xóa: số dòng khớp DB gốc. Xem `2026-12-15-sao-luu-hang-ngay.md` |
| 17/12 | Deploy bản mẫu email 2 phần (migration 0026) và 2 trang công khai `/`, `/privacy` cho Google OAuth | Không chép `compose.yml` lên: bản local để mặc định `MAIL_MODE=gmail`, server giữ `off`. nginx: `/`, `/privacy`, `/_next/static/` không cần mật khẩu devtest (`auth_basic off`), mọi đường dẫn khác vẫn 401. Phần proxy chung tách ra `/etc/nginx/snippets/gpt-shop-test-proxy.conf`. Bản nginx cũ: `/root/nginx-upcoming-devtesting.bak-20261217` |

## 4. Bản đang chạy trên server

| Mục | Giá trị |
|---|---|
| Thư mục | `/opt/gpt-shop-test` |
| Chế độ | **Chỉ prod**: `APP_ENV=prod`, `CHATGPT_MODE=fake`, `TOTP_SETUP_REQUIRED=false`, `MAIL_MODE=off`. Server **không build và không chạy dev** |
| Project Docker | `gpt-shop-test` (image `gpt-shop-test-frontend`, `-backend`, `-migrate`, `-chatgpt-fake`; database dùng `postgres:16-bookworm`) |
| Cổng | Chỉ frontend, ở `127.0.0.1:3000`. nginx proxy vào đó |
| File trên server | `.env` (công tắc + `COMPOSE_FILE`, `COMPOSE_PROJECT_NAME`), `docker/.env` (secret, quyền `600`), `docker/compose.yml`, `compose.fake.yml`, `compose.prod.yml`, `docker/postgres/init.sh`, `database/scripts/setup.sql`, `chatgpt-fake/seed/default.json`. Các thư mục `backend/`, `frontend/` để trống, chỉ để compose không báo thiếu |
| Secret | Sinh mới trên server bằng `openssl rand -hex`, không ai in ra, không giống bản dev. Chỉ nằm trong `/opt/gpt-shop-test/docker/.env` |
| `APP_ORIGIN` | `https://upcoming-devtesting.axionintellex.shop` |
| Lớp mật khẩu nginx | Basic auth, user `devtest`, file `/etc/nginx/.htpasswd-devtest` (chặn cả trang, trừ `/.well-known/acme-challenge/` cho certbot và, từ 17/12, `/`, `/privacy`, `/_next/static/`). **Mật khẩu chỉ ghi ở `GPT-Shop-Web/README.md`** (không nằm trong git), không ghi vào repo này |
| nginx | `/etc/nginx/sites-available/upcoming-devtesting.axionintellex.shop` (certbot đã thêm phần HTTPS) |
| gpt-fake | Mời, gỡ, hủy lời mời chờ 3–8 giây như ChatGPT thật (`WRITE_LATENCY_*`). Khách tự chấp nhận lời mời mới sau 30–60 giây (`AUTO_ACCEPT_*`). Cả hai trong `compose.fake.yml`. Kịch bản mẫu (khách `t1-khach..`, người lạ) vẫn nằm trong gpt-fake, nên khi bật dọn tự động thì hệ thống gỡ họ như người lạ; mỗi lần khởi động lại gpt-fake họ lại xuất hiện |
| RAM lúc rảnh | Cả máy dùng ~770 MB / 1.9 GB, còn 1.2 GB. frontend ~150 MB, backend ~100 MB, chatgpt-fake ~45 MB, database ~45 MB. App cũ vẫn chạy |
| Ổ cứng | 8 GB / 38 GB |

## 5. Cập nhật bản mới (lặp lại mỗi lần)

Ở máy local, thư mục `GPT-Shop-Web/`:

```bash
# 1. Build image prod (tên project riêng, không đè image dev)
docker compose -p gpt-shop-test -f docker/compose.yml -f docker/compose.fake.yml -f docker/compose.prod.yml \
    --env-file .env --env-file docker/.env build migrate backend chatgpt-fake frontend backup

# 2. Chuyển image lên server (~1-2 phút)
docker save gpt-shop-test-frontend gpt-shop-test-backend gpt-shop-test-migrate gpt-shop-test-chatgpt-fake gpt-shop-test-backup \
    | gzip -1 | ssh -i <SSH_KEY> root@45.124.95.122 'gunzip | docker load'

# 3. Nếu file compose đổi: scp docker/compose*.yml lên /opt/gpt-shop-test/docker/
#    Giữ MAIL_MODE=off ở .env của server: mặc định trong compose.yml là gmail

# 3b. Chỉ lần đầu có bản sao lưu dùng role riêng (19/12): chép file tạo role, thêm mật khẩu (lệnh không in ra)
ssh -i <SSH_KEY> root@45.124.95.122 'mkdir -p /opt/gpt-shop-test/database/scripts'
scp -i <SSH_KEY> database/scripts/backup-role.sql root@45.124.95.122:/opt/gpt-shop-test/database/scripts/
ssh -i <SSH_KEY> root@45.124.95.122 'cd /opt/gpt-shop-test && grep -q "^BACKUP_DB_PASSWORD=." docker/.env \
    || printf "\nBACKUP_DB_PASSWORD=%s\n" "$(openssl rand -hex 24)" >> docker/.env'

# 4. Chạy lại trên server (migration tự chạy trước backend)
ssh -i <SSH_KEY> root@45.124.95.122 'cd /opt/gpt-shop-test && docker compose up -d --no-build && docker image prune -f'
```

`<SSH_KEY>`: xem `claude-docs/12-ha-tang-va-deploy.md` mục 2.

Khôi phục bản sao lưu vào DB mới trên server (server không có `stack.sh`):

```bash
cd /opt/gpt-shop-test
PW=$(grep "^POSTGRES_ADMIN_PASSWORD=" docker/.env | cut -d= -f2-)
docker compose up -d --wait database
docker compose run --rm --no-deps -e PGUSER=postgres -e PGPASSWORD="$PW" backup restore.sh <tên DB mới> [/backups/<DD-MM-YYYY>/db-<giờ>.dump.xz]
```

Lệnh hay dùng trên server (trong `/opt/gpt-shop-test`):

| Lệnh | Việc |
|---|---|
| `docker compose ps` | Xem container |
| `docker compose logs -f backend` | Xem log |
| `docker compose exec database psql -U gptshop -d gpt_shop` | Mở psql |
| `docker compose exec backend node_modules/.bin/tsx scripts/fake-scenario.ts /fake-seed/default.json --replace` rồi `docker compose restart chatgpt-fake` | Nạp lại kịch bản giả đầy đủ (40 khách) |
| `docker compose down` | Tắt cụm. Dữ liệu vẫn còn trong volume `gpt-shop-test_pgdata` |

Xóa sạch DB nhưng giữ tài khoản test và Team giả (đã làm 15/12):

```bash
mkdir -p -m 700 backups
docker compose exec -T database pg_dump -U gptshop -d gpt_shop -Fc > backups/before-wipe-<ngày>.dump
docker compose exec -T database pg_dump -U gptshop -d gpt_shop --data-only -t users -t teams > backups/keep-users-teams.sql
docker compose down && docker volume rm gpt-shop-test_pgdata && docker compose up -d --no-build
# đợi migrate xong, backend healthy
docker compose exec -T database psql -U gptshop -d gpt_shop -v ON_ERROR_STOP=1 -q < backups/keep-users-teams.sql
```

## 6. Còn phải làm

1. Nên bật ufw: chỉ mở 22, 80, 443.
2. ~~Chặn người lạ~~: đã thêm lớp mật khẩu nginx ngày 13/12 (xem mục 4). Tài khoản app vẫn là tài khoản test, chưa bắt Google Authenticator.
3. Trước khi chuyển sang `CHATGPT_MODE=real`: **dừng app cũ** (`systemctl stop gpt-shop-bot`, `systemctl disable gpt-shop-bot`). Nếu không, hai bên sẽ cùng dọn và cùng gỡ người trên các Team thật. Khi đó cũng đổi `TOTP_SETUP_REQUIRED=true` và tạo tài khoản thật.
