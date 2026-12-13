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
| 13/12 | Cài Docker từ repo apt chính thức của Docker (`docker-ce`, `docker-compose-plugin`, `docker-buildx-plugin`) | Docker 29.10.2, Compose v5.8.1, bật tự khởi động. Chạy thử `hello-world` được, đã xóa image thử. App cũ và nginx vẫn chạy bình thường |
| 13/12 | Sửa `claude-docs/12-ha-tang-va-deploy.md` theo thực tế | Thêm nginx, HTTPS, swap, Docker, tên miền test; bỏ các mục đã xử lý |

## 4. Cách làm đã chốt

- **Build image ở máy local**, rồi mới chuyển lên server. Không build trên server, vì Next.js build cần nhiều RAM hơn 1.9 GB.
- Chuyển image bằng `docker save | gzip` → `scp` → `docker load` (chưa có registry riêng).
- Chạy bằng `docker/compose.yml` + `compose.prod.yml` + `compose.fake.yml`. Chỉ frontend có cổng trên máy chủ, và chỉ ở `127.0.0.1:3000`. Không publish cổng ra `0.0.0.0`, vì cổng Docker publish sẽ đi vòng qua ufw.
- nginx thêm một site mới `upcoming-devtesting.axionintellex.shop` → `127.0.0.1:3000`, lấy chứng chỉ bằng `certbot --nginx`. Không sửa site `old.`.

## 5. Còn phải làm

1. Trên server: tạo thư mục cho bản mới, chép các file compose và `.env` prod (secret sinh mới, không dùng lại secret dev).
2. Ở local: build image (frontend, backend, database/migrate, chatgpt-fake) với cấu hình prod, rồi `docker save`.
3. Chuyển image lên server, `docker load`, chạy compose. Chạy migration, tạo tài khoản test.
4. Thêm site nginx, chạy certbot, kiểm tra HTTPS.
5. Kiểm tra RAM khi cả cụm chạy cùng app cũ (dự kiến 600–900 MB cho cụm mới).
6. Nên bật ufw: chỉ mở 22, 80, 443.
7. Trước khi chuyển sang `CHATGPT_MODE=real`: **dừng app cũ** (`systemctl stop gpt-shop-bot`, `systemctl disable gpt-shop-bot`). Nếu không, hai bên sẽ cùng dọn và cùng gỡ người trên các Team thật.
