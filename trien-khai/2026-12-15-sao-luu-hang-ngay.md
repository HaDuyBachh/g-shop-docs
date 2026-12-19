# Sao lưu DB hằng ngày lúc 3h sáng (2026-12-15)

> Yêu cầu gốc: `claude-docs/11-yeu-cau-moi.md` §9, `tinh-nang.md` §4.11, xlsx sheet 9. File này ghi cách đã làm, thiết kế khóa của Owner và phần còn thiếu.
> Code: repo `docker/`: `backup.Dockerfile`, `backup/backup.sh`, `backup/restore.sh`, dịch vụ `backup` trong `compose.yml`, lệnh `./stack.sh backup|restore`.

## 1. Cách chia bản sao lưu

Chỉ có log là lớn dần theo thời gian, nên chia làm 2 phần:

| Phần | Gồm | Mỗi lần chạy |
|---|---|---|
| Bản DB | Mọi bảng, **trừ dữ liệu** của 5 bảng log (cấu trúc của chúng vẫn có) | Lấy toàn bộ |
| Log theo ngày | Dòng của 5 bảng log tạo trong một ngày (giờ Việt Nam, 00:00 → 00:00) | Mỗi ngày đã qua một file |
| Log từ 00:00 tới lúc lấy bản DB | Dòng log của ngày chạy, từ 00:00 tới ngay sau bản DB | Một file, chỉ dùng khi khôi phục đúng bản DB đó |

Mỗi lần chạy tạo một thư mục theo ngày chạy (chốt 15/12). Trên server: `/opt/backup/gpt-shop-web/`; máy dev: `GPT-Shop-Web/backups/` (đổi bằng `BACKUP_DIR`).

```
gpt-shop-web/
  16-12-2026/
    db-03h00m00.dump.xz            bản DB (không có dòng log)
    partial-log-03h00m00.sql.xz    log ngày 16/12 từ 00:00 tới 03:00, đi cặp với bản DB cùng giờ
    log-15-12-2026.sql.xz          log cả ngày 15/12, ngày vừa hết
  17-12-2026/
    db-03h00m00.dump.xz
    partial-log-03h00m00.sql.xz
    log-16-12-2026.sql.xz
  index.txt                        mỗi file một dòng: thời điểm, loại (db, partial, log), số dòng, kích thước, sha256
```

- Thư mục ngày D chứa log cả ngày D-1, vì lúc 3h ngày D thì ngày D-1 mới hết.
- Ngày bị lỡ thì file log bù nằm trong thư mục của lần chạy bù.
- Chạy tay trong ngày thì thêm một cặp `db-<giờ>` + `partial-log-<giờ>` vào thư mục hôm đó.
- **Vì sao cần `partial-log`:** bản DB lúc 3h có `audit_checkpoints` (mã kiểm tra chuỗi nhật ký). Nếu backend lưu checkpoint lúc 0h–3h (ví dụ khởi động lại lúc 1h30), checkpoint đó trỏ tới dòng audit sau 00:00. Thiếu các dòng này thì DB khôi phục tự báo "nhật ký bị can thiệp". `partial-log` giữ cho bản DB và log khớp tới cùng một lúc.

5 bảng log: `audit_log`, `access_log`, `login_events`, `member_events`, `email_events`.

- Đã kiểm tra trong code (15/12): cả 5 chỉ được thêm dòng, không có chỗ nào sửa hay xóa. `audit_log` và `member_events` còn có trigger chặn sửa, xóa.
- `created_at` của cả 5 do DB đặt (`now()`), không ghi trễ. Riêng `audit_log` có trigger luôn đặt `created_at = now()`, kể cả khi truyền giờ cũ vào.
- Nhờ vậy mỗi dòng log chỉ cần lưu một lần, và không dòng nào rơi vào một ngày đã sao lưu xong.

Các bảng bị sửa thì nằm trong bản DB, dù có tên giống log:

- `chatgpt_jobs`: đổi trạng thái, xóa chi tiết sau 90 ngày.
- `owner_alerts`: đánh dấu đã xem.
- `stranger_sightings`, `member_stints`.
- `audit_checks`, `audit_checkpoints`: mỗi ngày chỉ thêm 1 dòng.

**Thêm bảng log mới** (chỉ thêm dòng, có `created_at`) thì thêm tên vào `LOG_TABLES` ở cả `backup.sh` và `restore.sh`. Nếu bảng đó có lúc bị sửa hay xóa thì không được thêm.

## 2. Cách chạy

- Dịch vụ `backup` (image `postgres:16-bookworm` + `age`) chờ tới **03:00 giờ Việt Nam** rồi chạy.
  - Lúc 3h thì dòng log của ngày hôm trước đã ghi xong hết.
  - Mỗi lần chạy, script rà từ file log cũ nhất tới hôm qua và lấp mọi ngày chưa có file, kể cả ngày bị thiếu ở giữa.
  - Bật container sau 3h mà hôm đó chưa có bản DB thì chạy bù ngay. Khởi động lại khi hôm đó đã có bản thì không chạy lại.
- **Nén:** `xz -6`, một luồng, `nice`. Mỗi ngày chỉ nén một lần nên chọn cách nén nhỏ nhất. Đo ngày 15/12:
  - Nhỏ hơn `zstd -10` khoảng 15–20%.
  - Vừa nhỏ hơn vừa nhanh hơn `zstd -19` khoảng 3 lần.
- **Không mã hóa trên server** (chốt 15/12):
  - Ai chiếm được server thì đã có DB đang chạy và `docker/.env`, nên mã hóa file trên server không bảo vệ thêm bao nhiêu.
  - Dev khôi phục ngay được khi sửa lỗi, không phải chờ khóa của Owner.
  - Chỉ bản đẩy lên Google Drive mới được mã hóa (mục 4).
- **Chủ file:** `BACKUP_UID`/`BACKUP_GID`. Server để trống, file thuộc root. Máy dev đặt user của mình trong `GPT-Shop-Web/.env` để đọc được file.
- **Lỗi:** thử lại 3 lần, cách nhau 15 phút. Vẫn lỗi thì chờ 3h hôm sau, ngày nào thiếu thì lần sau tự lấy bù.
- **Chạy tay:** `./stack.sh backup`. Hai lần chạy không bao giờ chồng nhau (khóa `flock`).
- Server giữ mọi bản, không tự xóa.

## 3. Khôi phục

`./stack.sh restore <tên DB mới> [file bản DB] [--key <file khóa riêng>]`

- Luôn tạo **DB mới**, từ chối `gpt_shop`.
- Lỗi giữa chừng thì tự xóa DB dở, chạy lại được ngay.
- Thứ tự nạp:
  1. Bản DB, mặc định là bản mới nhất.
  2. Mọi file log cả ngày trước ngày của bản DB, từ cũ đến mới.
  3. File `partial-log` cùng giờ với bản DB.
- Log được nạp khi tắt trigger (`session_replication_role=replica`, cần superuser), nên `audit_log` giữ nguyên hash đã lưu.
- Báo `WARNING` khi:
  - thiếu một ngày ở giữa;
  - thiếu log của ngày ngay trước bản DB;
  - thiếu `partial-log`;
  - có checkpoint trỏ quá dòng audit cuối cùng.
- Chọn bản cũ hơn: `./stack.sh restore <tên DB> /backups/16-12-2026/db-03h00m00.dump.xz`. File phải giữ nguyên tên và nằm trong thư mục ngày của nó.
- File tải về từ Drive (`.age`): thêm `--key <file khóa riêng của Owner>`.

Sau khi khôi phục:

1. So số dòng với `index.txt`.
2. Chạy kiểm tra chuỗi nhật ký.
3. Đối chiếu từng Team với ChatGPT (khách thêm sau lúc sao lưu chưa có trong DB), rồi mới bật dọn tự động.

### Khóa phải cất riêng: `TOKEN_ENCRYPTION_KEY`

Bản sao lưu chứa dữ liệu nhạy cảm **ở dạng đã mã hóa bằng `TOKEN_ENCRYPTION_KEY`**: `teams.token_enc`, `chatgpt_proxy.proxy_url_enc`, `email_settings.gmail_app_password_enc`, `users.totp_secret_enc`.

- Khóa này chỉ nằm trong `docker/.env` của server, không nằm trong bản sao lưu.
- Mật khẩu, mã dự phòng, vé đăng nhập chỉ có hash.
- Cookie phiên đăng nhập phải ký bằng `SESSION_SECRET`, nên có `sessions.id` cũng không giả được.
- Mất server mà không còn khóa này thì token Team, proxy, Gmail, Google Authenticator đều không dùng được: phải dán lại token từng Team, mọi người cài lại 2 bước.
- Đổi khóa này thì bản sao lưu cũ cần khóa cũ. Chưa có script đổi khóa mà không mất dữ liệu. Chưa định đổi (15/12).
- Owner cất `TOKEN_ENCRYPTION_KEY` cùng khóa riêng sao lưu (mục 4), ở ít nhất 2 nơi.

## 4. Khóa của Owner cho bản trên Drive (4.1, 4.2 xong 17/12)

Mục tiêu: file trên Google Drive luôn mã hóa, chỉ Owner mở được. Người lấy được tài khoản Drive cũng không đọc được (xlsx sheet 9 dòng 7). Server chỉ giữ **khóa công khai** (để khóa), không bao giờ có **khóa riêng** (để mở).

Công cụ: `age` (X25519), đã có trong image `backup`. Khóa công khai dạng `age1...`, khóa riêng dạng `AGE-SECRET-KEY-1...`.

### 4.1 Owner tạo khóa

Trang `/settings/backup` (chỉ Owner), nút **"Tạo khóa sao lưu"**:

1. Trình duyệt của Owner tự tạo cặp khóa bằng thư viện `age-encryption` (bản JavaScript của chính tác giả age). **Khóa riêng không bao giờ gửi lên server.**
2. Trang hiện khóa riêng một lần duy nhất và bắt tải file `khoa-sao-luu-<ngày>.txt`.
3. Owner xác nhận đã cất ở ít nhất 2 nơi (ví dụ trình quản lý mật khẩu và USB hoặc bản in): tích ô xác nhận và gõ lại 6 ký tự cuối của khóa riêng.
4. Owner nhập mã Google Authenticator. Lúc đó trình duyệt mới gửi **khóa công khai** lên server.

Cách khác cho người rành kỹ thuật: tự chạy `age-keygen` rồi dán khóa công khai vào ô "Dùng khóa có sẵn".

### 4.2 Lưu và đổi khóa

- Bảng `backup_keys`: `id`, `public_key`, `label`, `created_by`, `created_at`, `retired_at`. Mỗi lúc chỉ một khóa đang dùng; khóa cũ chỉ đánh dấu ngưng, không xóa.
- Đổi khóa: chỉ Owner, phải nhập mã Google Authenticator.
  - Ghi nhật ký `BACKUP_KEY_CHANGED`, cảnh báo Owner trên web (và email khi có Gmail).
  - Người chỉ vào được web bằng tài khoản Admin không thể thay khóa để tự đọc bản trên Drive.
- File cũ trên Drive vẫn khóa bằng khóa cũ (server không sửa được file đã tải lên). Trang hiện danh sách khóa kèm khoảng ngày dùng, để Owner biết file nào cần khóa riêng nào. **Owner giữ mọi khóa riêng cũ.**
- Tùy chọn **khóa dự phòng**: một file được khóa cho 2 khóa công khai cùng lúc. Mất một khóa riêng vẫn mở được bằng khóa còn lại.

**Đã làm (17/12):**

- Migration `0027_backup_keys.sql`: cột `key_role` (`main` / `spare`), `public_key` (CHECK dạng `age1` + 58 ký tự),
  `key_label`, `created_by`, `created_at`, `retired_by`, `retired_at`.
  Chỉ mục duy nhất: mỗi loại chỉ một khóa đang dùng.
- Backend module `backup`: kiểm tra checksum bech32 thật của khóa (gõ sai một ký tự là bị từ chối)
  **trước** khi xét mã, để Owner không mất một lượt sai mã vì dán nhầm khóa.
- Đổi khóa chạy trong transaction có `pg_advisory_xact_lock`, hai lần bấm cùng lúc không tạo 2 khóa đang dùng.
- Khóa chính và dự phòng không được trùng nhau (`BACKUP_KEY_ALREADY_USED`).
- Sai mã: ghi `BACKUP_KEY_CHANGE_FAILED`; 5 lần trong 15 phút thì khóa thao tác và cảnh báo đỏ.
- File khóa tải về: dòng `#` ghi chú (gồm khóa công khai) rồi khóa riêng. `age -d -i <file>` đọc được thẳng,
  đã thử giải mã file khóa bằng khóa công khai lưu trong DB.

### 4.3 Đẩy lên Drive bằng rclone (xong 17/12)

**Đã làm (17/12):**

- Migration `0028_backup_runs_files.sql`: `backup_runs` (mỗi lần chạy) và `backup_files` (mỗi file), thay cho `backup_uploads`.
- `backup.sh` ghi run và file vào DB. File cũ trên đĩa chưa có dòng (trước 0028) được tự thêm, nên cũng được đẩy lên.
- Mỗi lần chạy có thêm `<ngày>/index-<giờ>.txt`: bản chụp `index.txt`, cũng được mã hóa và đẩy lên.
- Mã hóa bằng khóa chính, cộng khóa dự phòng nếu có (`age -r chính -r dự phòng`). Không có khóa chính: không đẩy,
  `upload_status = no_key`.
- File `.age` nằm ở `BACKUP_DIR/.upload/` tới khi Drive có file cùng md5 thì mới xóa. Lý do: age mã hóa lần nào ra nội
  dung cũng khác, nên lần thử lại phải gửi đúng file cũ, `--immutable` mới không báo trùng tên khác nội dung.
- Sau khi đẩy: `rclone lsjson --hash` so md5 từng file, ghi `drive_path`, `drive_file_id`. File đã lên mà nay mất
  (hoặc khác md5) thì ghi `drive_missing_at` và báo `WARNING`. Chưa tự đẩy lại file mất.
- `rclone about`: ghi dung lượng đã dùng và tổng vào `backup_runs`.
- Đẩy lỗi không làm hỏng lần sao lưu: file vẫn ở server. Lúc 3h thì thử lại 2 lần nữa, cách 15 phút. Lần sau đẩy bù.
- Bật bằng `BACKUP_REMOTE` (trong `GPT-Shop-Web/.env`), mỗi máy một thư mục: dev `gdrive:gpt-shop-web/dev`,
  server test `gdrive:gpt-shop-web/server-test`, server thật `gdrive:gpt-shop-web/production`. Hai máy dùng chung thư
  mục sẽ đụng tên file.
- `rclone.conf` ở `GPT-Shop-Web/rclone/` (`RCLONE_DIR`), gắn chỉ đọc. Mỗi lần đẩy chép ra thư mục tạm (rclone ghi lại
  token mới vào file cấu hình), xong thì xóa.
- Image `backup`: rclone 1.76.1 bản chính thức, ghim sha256; thêm `jq`, `ca-certificates`.
- `./stack.sh backup-upload`: chỉ đẩy bù.
- `restore.sh`: lần chạy đang dở trong bản dump được đánh dấu `failed` ở DB khôi phục.

**Đã thử (17/12, máy dev, Drive thật):** chưa có khóa thì không đẩy gì. Thiếu chứng chỉ CA thì ghi `failed`, file
`.age` vẫn giữ. Đẩy bù gửi lại đúng file cũ (md5 không đổi). 19/19 file lên, có file id. Tải cả thư mục từ Drive về,
khóa chính và khóa dự phòng đều mở được, sha256 khớp. Khôi phục từ bản tải về: 5 bảng log, `users`, `teams` giống từng
dòng với DB gốc. Lần sau chỉ đẩy file mới. Xóa một file trên Drive thì bị phát hiện. `BACKUP_REMOTE` trống thì
ghi `off`; thiếu `rclone.conf` thì ghi `failed`.

**Thiết kế ban đầu:**

Dùng **rclone** (`rclone copy`) thay cho Apps Script. Chạy trong dịch vụ `backup`, ngay sau mỗi lần sao lưu:

1. Đọc khóa công khai đang dùng từ `backup_keys`. **Chưa có khóa thì không đẩy gì**, cảnh báo đỏ "Chưa có khóa sao lưu: bản sao lưu chưa lên Drive". Không bao giờ đẩy file chưa mã hóa.
2. Với mỗi file chưa đẩy (theo bảng `backup_uploads`), mã hóa vào thư mục tạm: `age -r <khóa công khai> < file > file.age`. Giữ cấu trúc thư mục `DD-MM-YYYY/`.
3. Đẩy thư mục tạm lên: `rclone copy --immutable <thư mục tạm> gdrive:gpt-shop-web`.
   - `copy`, không bao giờ dùng `sync` hay `delete`: file đã có trên Drive không bị xóa.
   - `--immutable`: file trùng tên mà khác nội dung thì báo lỗi, không ghi đè.
   - rclone tự tải lại phần bị đứt và tự so mã kiểm tra (md5) sau khi tải, nên không cần chia file 30 MB như Apps Script.
4. Kiểm lại: `rclone check --one-way --download` hoặc so `rclone lsjson --hash` với sha256 đã ghi. Khớp thì ghi `backup_uploads` (file, khóa đã dùng, sha256, thời điểm). Không khớp thì coi là thất bại.
5. Lỗi thì thử lại 3 lần cách 15 phút, rồi cảnh báo. File vẫn còn trên server, lần sau đẩy bù.
6. Dung lượng Drive: `rclone about gdrive:` → cảnh báo khi trên 80%.

Bản `.age` chỉ là file tạm khi gửi. Server chỉ giữ bản không mã hóa.

**Không dùng `rclone crypt`:** crypt dùng mật khẩu đặt trong `rclone.conf` trên server, tức server mở được bản trên Drive. Dùng `age` thì server chỉ có khóa công khai, chỉ Owner mở được.

**Cài đặt:**
- Thêm `rclone` vào `backup.Dockerfile` (bản trong apt bookworm cũ, nên lấy bản chính thức từ rclone.org).
- Nên dùng **một tài khoản Google riêng cho sao lưu**, không dùng tài khoản Google chính của Owner.
- Tạo remote `gdrive` loại `drive`, `scope = drive.file`: rclone chỉ thấy file do chính nó tạo, không đụng tới file khác trong Drive.
- Owner đăng nhập Google trên máy có trình duyệt (`rclone authorize "drive"`), rồi dán token vào `rclone.conf` trên server.
- `rclone.conf` chỉ nằm trên server (quyền 600, gắn vào container chỉ đọc), không vào git, cất kèm `docker/.env`.
- Token Google có thể hết hạn (ví dụ app OAuth ở chế độ "Testing" hết hạn sau 7 ngày). Khi đó đẩy lỗi và cảnh báo; Owner đăng nhập lại. **Bắt buộc** tự tạo OAuth client và chuyển app sang "In production": client có sẵn của rclone ngừng chạy trong năm 2026 (xem 4.6).

**Rủi ro phải biết:** token rclone trên server có quyền xóa file nó đã tạo. Kẻ chiếm được server có thể xóa bản trên Drive (Apps Script thì không xóa được).
- File bị xóa vào Thùng rác của Drive, giữ 30 ngày, trừ khi bị xóa hẳn.
- Owner nên thỉnh thoảng tải một bản về máy mình hoặc ổ khác.
- Nếu sau này cần chắc hơn: thêm một bước bên Google (Apps Script chạy theo giờ trong tài khoản Owner chép file mới sang thư mục server không với tới).

### 4.4 Khôi phục từ Drive

1. Owner tải thư mục ngày cần dùng và các thư mục trước đó, giữ nguyên tên.
2. Chép lên máy chủ, vào `BACKUP_DIR`.
3. Chạy `./stack.sh restore <tên DB> --key <file khóa riêng>`. Khóa riêng chỉ cần lúc chạy lệnh, xong thì xóa khỏi máy chủ.

Đã thử (15/12): mã hóa cả bộ file như bản trên Drive rồi khôi phục bằng `--key`; DB khôi phục giống hệt DB gốc. Thiếu `--key` thì báo lỗi rõ và không để lại DB.

### 4.5 Server test

Dùng một cặp khóa thử do dev tạo (dữ liệu giả). Không dùng khóa này cho server thật.

### 4.6 Kết nối Drive

**Đã nối được (17/12)** bằng dự án Google Cloud mới `shop-backup-518013`:
- App "Shop-Backup", In production.
- Home page và privacy policy trỏ về server test.
- Client loại Desktop, scope `drive.file`.
- Remote rclone tên `gdrive`, thư mục `gdrive:gpt-shop-web`. File cấu hình ở `GPT-Shop-Web/rclone/rclone.conf` (quyền 600, ngoài mọi repo; trước 17/12 tối nằm ở `GPT-Shop-Web/rclone.conf`).

Đã thử ở máy dev:
- `lsf gdrive:` chỉ thấy thư mục do rclone tạo, đúng phạm vi `drive.file`.
- `copy --immutable` với file trùng tên khác nội dung báo `immutable file modified` và không ghi đè.
- `check --one-way` khớp sau khi tải lên.
- Lỗi `No code returned by remote server` lần đầu: đăng nhập lại bằng cửa sổ ẩn danh qua `rclone config reconnect gdrive:` thì được.

**Trước khi chạy thật:** client secret và token đã lộ trong chat ngày 17/12. Phải tạo client secret mới, tắt secret cũ, rồi chạy `rclone config reconnect gdrive:` để lấy token mới.

Phần dưới là ghi chép lần thử ngày 16/12 (dự án cũ `gpt-shop-web`, bỏ vì có chữ GPT).

**Đã làm:**
- Dự án Google Cloud `gpt-shop-web`.
- Branding đã điền: tên app "GPT-Shop-Web-Backup", email hỗ trợ. **Phải đổi tên app thành "Shop-Backup"**: không để chữ "GPT" ở bất cứ chỗ nào Google xem, tránh bị nghi lừa đảo.
- Audience: External, Testing.
- Đã cài `rclone` trong WSL. Cần cài `unzip` trước, nếu thiếu thì script cài báo lỗi.

**Vướng:**
1. **Không dùng được client có sẵn của rclone.** Khi chạy `rclone config`, rclone báo: *"rclone's shared Google Drive client_id is being retired and will stop working during 2026"*. Vậy bắt buộc phải tự tạo OAuth client.
2. **Nút Publish app bị khóa** (Audience), chưa rõ vì sao. Để ở Testing thì token hết hạn sau 7 ngày, sao lưu tự ngừng.
   - Lúc thử, dự án chưa có client, chưa khai báo quyền `drive.file`, chưa bật Drive API. Có thể làm đủ các bước này thì nút mở.
   - Nếu Google đòi trang chủ và trang chính sách bảo mật: thêm tên miền (đang có trên Cloudflare) vào Authorized domains, xác minh tên miền bằng bản ghi TXT.
   - Đã làm (17/12): trang `/` công khai khi chưa đăng nhập (đã đăng nhập thì vẫn sang `/dashboard`), trang `/privacy`, và `robots.txt` chỉ cho vào 2 trang này. Email liên hệ trên `/privacy` chỉ hiện khi đặt `PUBLIC_CONTACT_EMAIL`. Hai trang chỉ bằng tiếng Anh, dùng tên "Shop" và "Shop-Backup", không có chữ "GPT". Trên server test, nginx chỉ mở `/`, `/privacy`, `/_next/static/`.
3. **Google Drive không có quyền "ghi mà không xóa".** Quyền `drive.file` gồm cả xóa, nhưng chỉ trên file rclone tạo. Cách giảm rủi ro:
   - Code chỉ dùng `copy --immutable`, không bao giờ xóa.
   - Server vẫn giữ bản cục bộ.
   - Mỗi ngày đối chiếu DB với danh sách file trên Drive, file biến mất thì cảnh báo.
   - `rclone.conf` để quyền 600, chỉ container `backup` đọc.

**Làm tiếp, theo thứ tự:**
1. APIs & Services → Library → bật **Google Drive API**.
2. Google Auth Platform → Data access → thêm quyền `.../auth/drive.file` → Save.
3. Clients → Create client → **Desktop app**, tên `rclone`. Lưu Client ID và secret ở chỗ riêng của Owner, không dán vào chat hay git.
4. Audience → **Publish app → In production**. Vẫn khóa thì làm trang `/privacy` như ở mục 2 phần Vướng.
5. Dùng một **Gmail riêng cho sao lưu**, không dùng Gmail gửi mail nhắc hạn.
6. `rclone config` với các lựa chọn:
   - remote tên `gdrive`, loại `drive`;
   - điền client_id và client_secret vừa tạo;
   - scope chọn `drive.file` (số 3);
   - advanced chọn `n`, dùng trình duyệt chọn `y`, đăng nhập Gmail sao lưu.
   - Google có thể báo "app chưa xác minh": bấm Advanced → Go to ….
7. `rclone mkdir gdrive:gpt-shop-web`. Thư mục phải tạo bằng rclone, tạo tay trên web thì `drive.file` không thấy. Sau đó thử `copy`, `ls`, `about`.
8. `cp ~/.config/rclone/rclone.conf` vào thư mục workspace, `chmod 600`. Không đưa vào git, không in nội dung ra.

**Cách khác nếu Google rắc rối quá:** Backblaze B2.
- Miễn phí 10GB, không cần app OAuth.
- Tạo được khóa API chỉ có quyền đọc và ghi, **không có quyền xóa**.
- rclone hỗ trợ sẵn, chỉ đổi remote. Có thể dùng song song với Drive.
- Owner thấy phải đăng ký thêm tài khoản nên tạm chưa chọn.

## 5. Đã thử

Ở máy dev (15/12), bộ test trên DB thử riêng:

- Dòng log lúc 23:59:59.999999 vào ngày trước, lúc 00:00:00 vào ngày sau. Log hôm nay chỉ nằm trong `partial-log`.
- Tổng số dòng trong `index.txt` khớp DB, sha256 khớp file. Cột 2 của `index.txt` luôn là loại file.
- Khôi phục rồi so **mọi bảng, mọi dòng** với DB gốc: giống hệt nhau, kể cả log của hôm nay (nhờ `partial-log`). Hash `audit_log`, sequence, checkpoint đúng.
- Ký tự đặc biệt (tab, xuống dòng, `\`, `"`, `'`, tiếng Việt, emoji) trong text và jsonb giữ nguyên.
- Migration thêm cột sau khi đã sao lưu: file log cũ vẫn nạp được, cột mới lấy giá trị mặc định.
- Thiếu file ở giữa, thiếu log ngày trước bản DB, thiếu `partial-log`, checkpoint trỏ quá cuối: đều báo `WARNING`. Lần sao lưu sau tự lấp ngày thiếu.
- File `.tmp` còn sót bị xóa, hai lần chạy cùng lúc không ghi trùng.
- Bản DB nằm ngoài thư mục ngày bị từ chối trước khi tạo DB. File log hỏng làm khôi phục thất bại và DB dở bị xóa.
- Bản mã hóa (giả lập file tải về từ Drive) khôi phục được bằng `--key`.
- Hẹn giờ chạy đúng một lần, đúng giây 00. Sai mật khẩu DB thì báo lỗi.
- 1 triệu dòng `access_log` (318 MB trong DB, dữ liệu ngẫu nhiên nên khó nén hơn thật): sao lưu khoảng 70 giây, nén còn 38 MB, khôi phục khoảng 14 giây.

## 6. Dung lượng ước lượng

- Hệ thống cũ (đọc DB cũ 15/12): DB 230 MB, gần hết là bảng `logs`. Tháng nhiều nhất khoảng 42 MB, các tháng gần đây 3–16 MB.
- Dump nén bằng xz còn khoảng 1/7–1/8 so với dump chưa nén.
- Mỗi ngày: một bản DB không có log (vài MB), log một ngày và `partial-log` (vài trăm KB). Ước lượng 1–2 GB mỗi năm, nên Drive giữ được mọi bản mà không cần xóa.

## 7. Đã chạy

| Ngày | Nơi | Kết quả |
|---|---|---|
| 15/12 | Máy dev | Bộ test ở mục 5 |
| 15/12 | Server test | Dịch vụ `backup` chạy, file ở `/opt/backup/gpt-shop-web/` (`BACKUP_DIR` trong `.env` của server). Đã chạy tay một lần (có `partial-log`), khôi phục thử khớp DB gốc. Lần chạy lúc 3h ngày 16/12 sẽ tạo thư mục `16-12-2026/` có file log cả ngày đầu tiên (15/12) |

## 8. Còn phải làm

1. ~~**Khóa của Owner** (mục 4.1, 4.2)~~: xong 17/12.
2. ~~**Đẩy lên Drive bằng rclone** (mục 4.3)~~: xong 17/12. Còn: `rclone.conf` và `BACKUP_REMOTE` trên server test (sau khi đổi client secret và token).
   - Đã thống nhất ghi lịch sử vào DB để đối chiếu:
     - `backup_runs`: lúc bắt đầu, lúc kết thúc, tự động hay bấm tay, trạng thái, lỗi.
     - `backup_files`: loại file, đường dẫn trên server, dung lượng, số dòng, sha256, đường dẫn và file id trên Drive, khóa đã dùng, lúc tải lên, lúc kiểm lại, trạng thái. Bảng này thay cho `backup_uploads`.
   - `index.txt` vẫn giữ, và đẩy thêm một bản lên Drive.
3. ~~**Báo trên web**~~: xong 19/12 (migration 0029). Nút "Sao lưu ngay", lịch sử, 6 loại cảnh báo: `pages/settings.md`.
   - Dịch vụ `backup` xem yêu cầu mỗi 10 giây, chờ DB sẵn sàng khi khởi động (tối đa 2 phút), và đánh dấu lỗi các lần chạy bị ngắt giữa chừng ("Interrupted before the end").
   - File mất trên Drive chỉ được báo, chưa tự gửi lại.
4. **Gộp theo tháng:** ngày mùng 1 gộp log cả tháng trước thành 1 file, để khi khôi phục không phải nạp hàng trăm file ngày. Chưa cần ngay: nạp từng file ngày vẫn nhanh.
5. **Role DB riêng** cho sao lưu thay cho `gptshop`, khi lên server thật: đọc mọi bảng (`pg_read_all_data`), chỉ ghi `backup_runs`, `backup_files`.
