# Nhật ký hệ thống (`/logs`)

- **Ai dùng:** Owner, Admin. Chỉ xem: không ai sửa hay xóa được nhật ký. Seller không thấy mục này trong menu; gọi thẳng API thì nhận 403 và Owner được cảnh báo.
- **Đặc tả:** xlsx 8.1, 8.4, 8.5. Kế hoạch và quyết định: `trien-khai/2026-12-11-cum-5.md` (đợt 3, 4).
- **Backend:** module `logs` (`backend/src/modules/logs/`). Contract `logs`.
- **Bảng DB:** `audit_log`, `access_log`, `login_events`, `login_ip_blocks`, `member_events`, `stranger_sightings`, `audit_checkpoints`, `audit_checks` (migration 0022). Cấu trúc cây của `audit_log`: migration 0023.
- **Code giao diện:** `frontend/modules/logs/` (component, nhãn, bộ lọc), `frontend/api/logs/` (gọi API, Server Action). `frontend/app/(app)/logs/page.tsx` chỉ ghép lại.
- **Nhãn:** mọi giá trị hiện tên tiếng Việt kèm mã gốc trong database. Danh sách và giải thích: `pages/logs-nhan.md`.

## Cấu trúc một thao tác trong `audit_log` (chốt 2026-12-15)

Mọi thao tác theo một khuôn: **một cây** các dòng chung `operation_id`.

| `row_kind` | Là gì | `parent_id` trỏ về |
|---|---|---|
| `root` | Thao tác: ai làm, làm gì, trên Team / email nào. Thao tác một dòng (đăng nhập, đổi cài đặt) chỉ có dòng này, giữ luôn kết quả | — |
| `step` | Một việc con, thường trên một email: một lần gỡ trong lượt dọn, một khách được cập nhật cùng lần kiểm tra | dòng `root` |
| `result` | Kết quả của dòng cha: của cả thao tác (dòng cuối) hoặc của một bước | `root`, hoặc `step` |

- Việc có gọi ChatGPT (thao tác hay bước) ghi dòng `pending` **trước** khi gọi, không ghi được thì không gọi (8.1). Kết quả là một dòng `result` riêng. Bước `pending` không có kết quả = máy chủ dừng giữa chừng, trang hiện "Chưa rõ kết quả".
- Ví dụ lượt dọn: `CLEANUP_TEAM` (root) → mỗi lần gỡ là một `step` (`CLEANUP_STRANGER_REMOVED`…, `pending`) có `result` riêng (`after.outcome`, `after.verifiedBy`: `reply` = ChatGPT trả lời, `scan` = đọc lại sau timeout) → `result` của lượt dọn (số đã gỡ, lỗi, bỏ qua). Trước đây mỗi lần gỡ là một thao tác rời, chỉ nối qua `metadata.round`.
- Ví dụ kiểm tra email: `SEAT_EMAIL_CHECKED` (root) → mỗi khách khác của Team được cập nhật cùng lần đọc là một `step` `SEAT_STATE_UPDATED` có email riêng (`before.seatState` → `after.seatState`), nên truy vết theo email tìm thấy → `result` (`metadata.counts.othersUpdated`).
- Cột riêng thay cho khóa trong `metadata`: `trace_id` (request đã bắt đầu thao tác, cùng mã với `access_log.trace_id`; trước là `metadata.traceId`), `job_id` (job ChatGPT; trước là `metadata.job`).
- `metadata` chỉ dùng khóa cố định: `reason` (vì sao làm), `error` (luôn `{ kind, message, ... }`; `kind` là loại lỗi ChatGPT, mã `AppError` hoặc `db_write_failed`), `counts` (số lượng).
- Dòng ghi trước 0023 giữ nguyên (bảng chỉ thêm): `row_kind` NULL, liên kết vẫn trong `metadata`. Trang đọc chúng theo cách cũ: kết quả là dòng con cùng mã thao tác.
- Hash tính cả 3 cột mới (hàm `audit_log_row_hash`), chỉ khi có giá trị, nên dòng cũ vẫn khớp hash cũ (đã thử trên 602 dòng của server test).

## Toàn vẹn nhật ký (trên cùng trang)

- Kết quả lần kiểm tra gần nhất, ai hoặc lịch nào chạy, số dòng đã kiểm tra, mã kiểm tra của ngày gần nhất.
- **Kiểm tra ngay:** Owner và Admin bấm để kiểm tra toàn bộ chuỗi ngay lúc đó.
- **Xem các lần kiểm tra:** 10 lần gần nhất, kèm dòng sai đầu tiên và lý do.
- **Băng đỏ "Nhật ký bị can thiệp":** hiện khi lần kiểm tra sai gần nhất chưa có lần kiểm tra đúng nào sau nó. Kèm số dòng (`chain_seq`) và lý do. Cùng lúc Owner và Admin nhận cảnh báo khẩn `audit_tampered` ở Tổng quan.
- Tự động mỗi ngày (giờ Việt Nam): lưu mã kiểm tra, xóa chi tiết kỹ thuật job ChatGPT quá 90 ngày, rồi kiểm tra chuỗi. Mỗi giờ đo ổ đĩa, trên 80% thì cảnh báo `disk_almost_full`.
- **Giới hạn:** người có quyền cao nhất trong Postgres có thể viết lại cả chuỗi lẫn mã kiểm tra. Chỉ bản mã gửi ra ngoài (làm cùng sao lưu hoặc Gmail) mới bắt được trường hợp đó.

## Các tab

| Tab | Đọc từ | Bộ lọc |
|---|---|---|
| Thao tác | `audit_log`, mỗi dòng một thao tác (dòng `root`); bấm vào xem từng bước kèm kết quả của bước, rồi kết quả cuối | Ngày, người làm, loại thao tác, Team, email, kết quả, IP (khớp bất kỳ dòng nào của cây thì hiện cả thao tác) |
| Đăng nhập | `login_events`, `login_ip_blocks` | Ngày, tên đăng nhập, IP, kết quả (gồm thiết bị mới, IP bị chặn) |
| Truy cập | `access_log`, mọi request do người dùng gửi; request trang tự gửi định kỳ chỉ ghi khi lỗi | Ngày, người, IP, đường dẫn, mã phản hồi |
| Truy vết theo email | `audit_log`, `member_events`, `stranger_sightings` | Một email đầy đủ, ngày |
| Truy vết theo tài khoản | `audit_log`, `login_events` | Một tài khoản, ngày |
| Dấu hiệu bất thường | Bị từ chối quyền, khóa đăng nhập, thiết bị mới, IP bị chặn, người lạ, quyền quản trị Team | Ngày |
| Hoạt động của Admin | Thao tác, truy cập, đăng nhập của mọi Admin | Ngày |

- Cột chi tiết của tab Thao tác: "N bước" (chỉ đếm bước thật, không đếm dòng kết quả), thêm "· M lỗi" khi có bước lỗi, cảnh báo hoặc chưa rõ kết quả; thao tác không có bước ghi "Chi tiết". Khung chi tiết có mã request và mã job. Quá 20 bước thì mặc định chỉ hiện bước có vấn đề, nút "Hiện tất cả (N)". Đang lọc theo email thì bước của email đó được tô viền.
- Bộ lọc giữ trên URL: tải lại trang hoặc gửi link vẫn giữ nguyên. API còn lọc được theo `jobId`, `traceId`.
- IP chỉ được gửi đi khi gõ đủ địa chỉ.
- **Xuất Excel** theo bộ lọc đang chọn, tối đa 20.000 dòng. Nhiều hơn thì báo số dòng và "Thu hẹp bộ lọc". Mỗi giá trị có mã ra 2 cột: tên tiếng Việt và mã gốc. Mỗi lần xuất ghi `LOGS_EXPORTED`.

## Quyết định

- **2026-12-15 (Owner): `access_log` chỉ giữ các request do người dùng làm.** 4 route trang tự gửi định kỳ không được ghi, trừ khi lỗi (mã 400 trở lên): `GET /auth/v1/sessions/current`, `GET /notifications/v1/notifications/unread-count`, `GET /jobs/v1/jobs/:jobId`, `GET /customers/v1/customers/stamp` (danh sách trong `backend/src/shared/audit/backgroundRoutes.ts`). Lý do: ý của xlsx 8.1 #9 là ghi việc người dùng xem và làm, không phải trang tự hỏi; và dung lượng (8.5 #5): với khoảng 30 người mở web 8 tiếng mỗi ngày, các request tự gửi này làm `access_log` tăng khoảng 15–18 GB mỗi năm, bỏ đi thì còn khoảng 1 GB.
- **2026-12-15: một khuôn cho mọi thao tác trong `audit_log`** (mục "Cấu trúc một thao tác" ở trên).

## Đã biết

- Lọc theo kết quả ở tab Thao tác chậm hơn khi nhật ký lớn: khoảng 0,5 giây với 200.000 dòng.
- "Kiểm tra ngay" tính lại khoảng 150.000 dòng mỗi giây. Khoảng 1 triệu dòng thì nút có thể báo lỗi do quá 10 giây chờ, nhưng lần kiểm tra vẫn chạy xong và hiện ra sau khi tải lại trang.
