# Trạng thái hệ thống trước đợt tinh chỉnh giao diện (2026-12-12)

> Tính năng đã có: `2026-12-12-tom-tat-5-cum.md`. Việc chưa làm và câu hỏi còn chờ: `2026-12-12-chua-lam.md`.
> Đợt tới chỉ sửa **giao diện (frontend)**. Backend giữ nguyên.

## 1. Code và repo

Mọi thay đổi đều đã commit và push lên nhánh `main`:

| Repo | Commit mới nhất | Ghi chú |
|---|---|---|
| backend | `8dc47b5` | Production chấp nhận `TOTP_SETUP_REQUIRED=false`, khởi động có cảnh báo |
| frontend | `cdd6d3f` | Cụm 5 giao diện |
| database | `8060d39` | Migration 0001–0022 |
| chatgpt-fake | không đổi | |
| docker (`g-shop-docker`) | `0e9c606` | Docker cho toàn hệ thống |
| zz_bach_docs | `84ab8a8` + file này | |

File `.env` không bao giờ được commit.

## 2. Docker (xong)

- Cả hệ thống chạy bằng Docker: frontend, backend, database (Postgres, có Adminer), chatgpt-fake.
- Có hai chế độ dev và prod. Bản prod cũng gọi được ChatGPT giả.
- File `.env` ở thư mục gốc là bảng công tắc:
  - `APP_ENV`: `dev` hoặc `prod`
  - `CHATGPT_MODE`: `fake` hoặc `real`. Tổ hợp `dev` + `real` bị từ chối.
  - `TOTP_SETUP_REQUIRED`: hiện là `false`, kể cả ở prod
  - `MAIL_MODE`: `fake` hoặc `off`. Prod bắt buộc `off`.
- Cách chạy:
  - `docker-compose up -d --build`: bật toàn bộ. Bản prod chép code vào image, nên sửa code xong phải `--build`.
  - `./docker/stack.sh down`: tắt mọi thứ, giữ database chạy.
  - `./docker/stack.sh down database`: tắt luôn database.
  - Lệnh gốc `docker-compose down` tắt cả database, nhưng dữ liệu vẫn còn trong volume `pgdata`. Chỉ mất khi thêm `-v`.
- Hướng dẫn chi tiết: README gốc và `docker/README.md`.

Lỗi đã gặp:
- `APP_ENV=production` làm compose báo thiếu file. Giá trị đúng là `prod`.
- Backend prod báo unhealthy vì image cũ và `MAIL_MODE=fake`. Sửa bằng `MAIL_MODE=off` và `up -d --build --remove-orphans`.

## 3. Thử tải (bản prod, ChatGPT giả)

Dùng Playwright mở 4 phiên cùng lúc: 2 tài khoản seller, mỗi tài khoản 2 phiên. Mỗi phiên đăng nhập rồi bấm ngẫu nhiên link và nút "Kiểm tra" trong 90 giây. Mỗi phiên bấm 74–81 lần, không có lỗi.

| RAM (MB) | frontend | backend | database | chatgpt-fake | Tổng |
|---|---|---|---|---|---|
| Lúc rảnh | 48 | 85 | 30 | 61 | ~225 |
| Cao nhất khi tải | 147 | 111 | 92 | 61 | ~410 |

Hết tải thì database về khoảng 35MB. Frontend và backend giữ mức cao nhất, vì Node giữ bộ nhớ đã cấp; đây là chuyện bình thường.
Kết luận: server 1GB đủ chạy, 2GB thì thoải mái.

## 4. Để sau

- **Reverse proxy (nginx hoặc Caddy):** đã thống nhất hướng làm, chưa làm. Dự định:
  - Proxy là một stack riêng, dùng chung cho mọi dự án trên server. Nó giữ cổng 80/443, mỗi dự án có một file conf.
  - Các dự án nối với proxy qua Docker network chung `proxy`. Ở prod, frontend GPT-Shop tham gia network này và bỏ cổng 3000.
  - Backend, database và chatgpt-fake vẫn nằm trong network riêng.
  - Khi làm cần chốt: dùng nginx hay Caddy, và tên miền là gì.
- **Đổi proxy ChatGPT cần mã Google Authenticator** (đặc tả 3.3 #1). Vì `TOTP_SETUP_REQUIRED=false`, Owner có thể chưa cài Google Authenticator. Khi đó mã luôn bị coi là sai, và nhập sai vài lần thì chức năng đổi proxy bị khóa 15 phút. Có hai hướng:
  1. Giữ yêu cầu mã, nhưng báo rõ "cần cài Google Authenticator trước". Đây là hướng nên chọn.
  2. Bỏ yêu cầu mã khi TOTP tắt.

  Chưa chọn. Trước khi đổi proxy, Owner cài Google Authenticator là dùng được ngay.
- **Gửi mail thật:** `MAIL_MODE=fake` đang bị cấm ở prod. Có thể nới luật này. Chưa chốt.

## 5. Ghi chú cho đợt giao diện

Những việc giao diện còn treo, lấy từ `2026-12-12-chua-lam.md` §2.3:
- Trên điện thoại, các bảng lớn vẫn cuộn ngang. Đổi sang dạng thẻ là việc thiết kế lại.
- Bảng `/customers` ở màn 1366px vẫn cuộn ngang.
- Chữ "Đã lưu." biến mất ngay sau khi lưu mốc nhắc.
- Hộp "Gửi ngay" ghi cứng con số 500.
- `QueuePanel` và `LogPanel` mỗi file chứa 2 component.

Cách chạy khi sửa giao diện:
- Dùng `APP_ENV=dev`: code được mount thẳng vào container, sửa là thấy ngay.
- Bản prod phải `--build` lại mới thấy thay đổi.

Tài liệu từng trang: `zz_bach_docs/pages/`.
