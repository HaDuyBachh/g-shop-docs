# Nhật ký hệ thống (`/logs`)

- **Ai dùng:** Owner, Admin. Chỉ xem: không ai sửa hay xóa được nhật ký. Seller không thấy mục này trong menu; gọi thẳng API thì nhận 403 và Owner được cảnh báo.
- **Đặc tả:** xlsx 8.1, 8.4, 8.5. Kế hoạch và quyết định: `trien-khai/2026-12-11-cum-5.md` (đợt 3, 4).
- **Backend:** module `logs` (`backend/src/modules/logs/`). Contract `logs`.
- **Bảng DB:** `audit_log`, `access_log`, `login_events`, `login_ip_blocks`, `member_events`, `stranger_sightings`, `audit_checkpoints`, `audit_checks` (migration 0022).
- **Code giao diện:** `frontend/modules/logs/` (component, nhãn, bộ lọc), `frontend/api/logs/` (gọi API, Server Action). `frontend/app/(app)/logs/page.tsx` chỉ ghép lại.
- **Nhãn:** mọi giá trị hiện tên tiếng Việt kèm mã gốc trong database. Danh sách và giải thích: `pages/logs-nhan.md`.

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
| Thao tác | `audit_log`, mỗi dòng một thao tác; bấm vào xem từng bước và kết quả | Ngày, người làm, loại thao tác, Team, email, kết quả, IP |
| Đăng nhập | `login_events`, `login_ip_blocks` | Ngày, tên đăng nhập, IP, kết quả (gồm thiết bị mới, IP bị chặn) |
| Truy cập | `access_log`, mọi request lên máy chủ | Ngày, người, IP, đường dẫn, mã phản hồi |
| Truy vết theo email | `audit_log`, `member_events`, `stranger_sightings` | Một email đầy đủ, ngày |
| Truy vết theo tài khoản | `audit_log`, `login_events` | Một tài khoản, ngày |
| Dấu hiệu bất thường | Bị từ chối quyền, khóa đăng nhập, thiết bị mới, IP bị chặn, người lạ, quyền quản trị Team | Ngày |
| Hoạt động của Admin | Thao tác, truy cập, đăng nhập của mọi Admin | Ngày |

- Bộ lọc giữ trên URL: tải lại trang hoặc gửi link vẫn giữ nguyên.
- IP chỉ được gửi đi khi gõ đủ địa chỉ.
- **Xuất Excel** theo bộ lọc đang chọn, tối đa 20.000 dòng. Nhiều hơn thì báo số dòng và "Thu hẹp bộ lọc". Mỗi giá trị có mã ra 2 cột: tên tiếng Việt và mã gốc. Mỗi lần xuất ghi `LOGS_EXPORTED`.

## Đã biết

- Lọc theo kết quả ở tab Thao tác chậm hơn khi nhật ký lớn: khoảng 0,5 giây với 200.000 dòng.
- "Kiểm tra ngay" tính lại khoảng 150.000 dòng mỗi giây. Khoảng 1 triệu dòng thì nút có thể báo lỗi do quá 10 giây chờ, nhưng lần kiểm tra vẫn chạy xong và hiện ra sau khi tải lại trang.
