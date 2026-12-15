# Nhãn của trang Nhật ký hệ thống (`/logs`)

Trang `/logs` luôn hiện tên tiếng Việt kèm mã gốc lưu trong database (chữ nhỏ bên dưới). File này liệt kê mọi nhãn, kèm giải thích ngắn.

- **Sửa tên:** `frontend/modules/logs/labels/events.ts` (mã sự kiện) và `frontend/modules/logs/labels/values.ts` (các giá trị còn lại). Sửa ở code thì sửa luôn ở đây.
- **Mã chưa có tên:** chỉ hiện mã gốc, và nằm trong nhóm "Chưa có tên tiếng Việt" của bộ lọc "Loại thao tác".

## 1. Các tab và bảng nguồn

| Tab | Đọc từ bảng | Hiện gì |
|---|---|---|
| Thao tác | `audit_log` | Mỗi dòng là một thao tác. Bấm vào để xem từng bước và kết quả. |
| Đăng nhập | `login_events`, `login_ip_blocks` | Mọi lần đăng nhập, và các IP bị chặn vì thử nhiều tài khoản. |
| Truy cập | `access_log` | Mọi yêu cầu gửi lên máy chủ. |
| Truy vết theo email | `audit_log`, `member_events`, `stranger_sightings` | Toàn bộ lịch sử của một email. |
| Truy vết theo tài khoản | `audit_log`, `login_events` | Mọi thao tác và lần đăng nhập của một tài khoản. |
| Dấu hiệu bất thường | `audit_log`, `login_events`, `login_ip_blocks`, `stranger_sightings` | Bị từ chối quyền, bị khóa, IP bị chặn, thiết bị mới, người lạ, quyền quản trị Team. |
| Hoạt động của Admin | `audit_log`, `access_log`, `login_events` | Thao tác, truy cập và đăng nhập của mọi tài khoản Admin. |

## 2. Mã sự kiện (`audit_log.event_code`)

### Đăng nhập và tài khoản

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `SIGNED_IN` | Đăng nhập | Đăng nhập thành công vào hệ thống. |
| `SIGNED_OUT` | Đăng xuất | Tự đăng xuất khỏi thiết bị đang dùng. |
| `SIGNED_OUT_EVERYWHERE` | Đăng xuất mọi thiết bị | Tự đăng xuất khỏi tất cả thiết bị của mình. |
| `SESSION_REVOKED` | Thu hồi phiên đăng nhập | Kết thúc một phiên đăng nhập cụ thể. |
| `SESSIONS_REVOKED_ALL` | Thu hồi mọi phiên đăng nhập | Kết thúc mọi phiên của một tài khoản (ví dụ khi khóa hoặc đặt lại mật khẩu). |
| `PASSWORD_CHANGED` | Đổi mật khẩu | Người dùng tự đổi mật khẩu. |
| `PASSWORD_CHANGE_FAILED` | Đổi mật khẩu không thành công | Đổi mật khẩu bị từ chối, ví dụ nhập sai mật khẩu cũ. |
| `PASSWORD_RESET` | Đặt lại mật khẩu | Owner hoặc Admin đặt mật khẩu mới cho người khác. |
| `TOTP_ENABLED` | Bật xác thực hai lớp | Bật mã đăng nhập từ ứng dụng xác thực. |
| `TOTP_DISABLED` | Tắt xác thực hai lớp | Tắt mã đăng nhập từ ứng dụng xác thực. |
| `TOTP_DISABLE_FAILED` | Tắt xác thực hai lớp không thành công | Tắt bị từ chối vì nhập sai mã. |
| `BACKUP_CODES_RENEWED` | Tạo lại mã dự phòng | Tạo bộ mã dự phòng mới, bộ cũ hết hiệu lực. |
| `BACKUP_CODES_RENEW_FAILED` | Tạo lại mã dự phòng không thành công | Tạo lại bị từ chối vì nhập sai mã. |

### Quản lý người dùng

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `USER_CREATED` | Tạo tài khoản | Tạo tài khoản Admin hoặc người bán mới. |
| `USER_CREATE_FAILED` | Tạo tài khoản không thành công | Tạo bị từ chối, ví dụ tên đăng nhập đã có. |
| `USER_UPDATED` | Cập nhật tài khoản | Đổi tên hiển thị, email quản lý hoặc quyền của tài khoản. |
| `USER_LOCKED` | Khóa tài khoản | Khóa tài khoản: không đăng nhập được nữa. |
| `USER_UNLOCKED` | Mở khóa tài khoản | Cho tài khoản đăng nhập lại. |
| `GRANT_GIVEN` | Cấp quyền tạm thời | Cấp thêm quyền có thời hạn, ví dụ cho Admin quyền bán. |
| `GRANT_REVOKED` | Thu hồi quyền tạm thời | Thu hồi quyền đã cấp trước khi hết hạn. |

### Team

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `TEAM_CREATED` | Thêm Team | Thêm một Team ChatGPT vào hệ thống. |
| `TEAM_UPDATED` | Cập nhật Team | Đổi tên, token, số chỗ hoặc thông tin khác của Team. |
| `TEAM_PAUSED` | Tạm dừng Team | Người dùng tạm dừng: hệ thống ngừng gọi ChatGPT cho Team này. |
| `TEAM_RESUMED` | Kích hoạt lại Team | Cho Team hoạt động lại sau khi tạm dừng. |
| `TEAM_AUTO_PAUSED` | Hệ thống tự tạm dừng Team | Hệ thống tự dừng Team khi gặp lỗi nghiêm trọng, ví dụ token hết hạn. |
| `TEAM_RETIRED` | Ngừng sử dụng Team | Đưa Team ra khỏi sử dụng; lịch sử vẫn giữ. |
| `TEAM_EXEMPTION_ADDED` | Thêm email miễn dọn dẹp | Thêm email mà dọn dẹp không bao giờ gỡ khỏi Team. |
| `TEAM_EXEMPTION_REMOVED` | Bỏ email miễn dọn dẹp | Bỏ email khỏi danh sách miễn dọn dẹp. |
| `TEAM_RECONCILED` | Đối soát thành viên Team | So danh sách trên ChatGPT với hệ thống, gỡ người tự nâng quyền. |

### Khách hàng

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `MEMBER_INVITED` | Mời khách vào Team | Một lần mời (có thể nhiều email). Kết quả từng email nằm ở các bước con. |
| `MEMBER_INVITE_EMAIL` | Kết quả mời từng email | Bước con của lần mời: kết quả của một email. |
| `MEMBER_INVITE_RETRY` | Mời lại sau lỗi | Thử mời lại một email vừa bị lỗi. |
| `MEMBER_REINVITED` | Mời lại khách | Gửi lại lời mời cho khách đã có. |
| `MEMBER_RENEWED` | Gia hạn | Khách mua thêm thời gian, hạn được kéo dài. |
| `MEMBER_REBOUGHT` | Mua lại | Khách đã hết hạn hoặc đã bị gỡ mua lại. |
| `MEMBER_REMOVED` | Gỡ khách khỏi Team | Người dùng bấm gỡ khách. |
| `MEMBER_RESERVE_CANCELLED` | Hủy ngày bảo lưu | Bỏ số ngày còn lại được giữ cho khách. |
| `MEMBER_EMAIL_CHANGED` | Đổi email khách | Chuyển khách sang email mới. |
| `MEMBER_EMAIL_OLD_REMOVED` | Gỡ email cũ sau khi đổi | Gỡ email cũ khỏi Team sau khi đổi email. |
| `MEMBER_EMAIL_OLD_REMOVE_FAILED` | Gỡ email cũ không thành công | ChatGPT báo lỗi khi gỡ email cũ; cần kiểm tra tay. |
| `INVITE_ELEVATED_BLOCKED` | Chặn lời mời có quyền quản trị | Chặn một lời mời kèm quyền quản trị Team; có cảnh báo. |
| `CUSTOMER_TRANSFERRED` | Chuyển khách cho người bán khác | Đổi người bán sở hữu khách. |

### Yêu cầu

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `EMAIL_CHANGE_REQUESTED` | Gửi yêu cầu đổi email | Người bán xin đổi email cho khách, chờ duyệt. |
| `EMAIL_CHANGE_REJECTED` | Từ chối yêu cầu đổi email | Owner hoặc Admin từ chối yêu cầu đổi email. |
| `TRANSFER_REQUESTED` | Gửi yêu cầu chuyển khách | Xin chuyển khách sang người bán khác, chờ duyệt. |
| `TRANSFER_APPROVED` | Duyệt yêu cầu chuyển khách | Đồng ý chuyển khách. |
| `TRANSFER_REJECTED` | Từ chối yêu cầu chuyển khách | Không đồng ý chuyển khách. |
| `REQUEST_CANCELLED` | Hủy yêu cầu | Người gửi tự rút yêu cầu. |
| `REQUEST_EXPIRED` | Yêu cầu hết hạn | Không ai xử lý kịp, hệ thống tự đóng yêu cầu. |

### Dọn dẹp và chỗ ngồi

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `CLEANUP_TEAM` | Dọn dẹp Team | Một lượt dọn dẹp của một Team. Các việc gỡ nằm ở bước con. |
| `CLEANUP_EXPIRED_REMOVED` | Gỡ khách hết hạn | Gỡ khách đã hết hạn nhưng còn trong Team. |
| `CLEANUP_EXPIRED_MARKED` | Đánh dấu khách hết hạn đã rời Team | Khách hết hạn đã tự rời Team, hệ thống chỉ ghi nhận. |
| `CLEANUP_LINGERING_REMOVED` | Gỡ khách đã xóa nhưng còn trong Team | Khách đã gỡ trong hệ thống nhưng vẫn còn trên ChatGPT; gỡ nốt. |
| `CLEANUP_STRANGER_REMOVED` | Gỡ người lạ | Gỡ email mà hệ thống không biết khỏi Team. |
| `SEAT_ESCALATION_REMOVED` | Gỡ người tự nâng quyền quản trị | Gỡ người tự cho mình quyền quản trị Team. |
| `SEAT_FREED_FOR_INVITE` | Giải phóng chỗ để mời | Team đầy: gỡ một chỗ không hợp lệ để có chỗ mời khách. |
| `SEAT_REMOVE_SKIPPED` | Bỏ qua lệnh gỡ | Kiểm tra lại ngay trước khi gỡ thấy không nên gỡ nữa (đã gia hạn, được miễn…). |
| `SEAT_EMAIL_CHECKED` | Kiểm tra email trong Team | Xem một email hiện đang ở trạng thái nào trên ChatGPT. |
| `SEAT_STATE_UPDATED` | Cập nhật trạng thái khách | Bước của một lần kiểm tra: khách khác của Team được cập nhật trạng thái từ cùng lần đọc ChatGPT. |
| `CHATGPT_BLOCKED` | ChatGPT chặn truy cập | ChatGPT chặn hệ thống; mọi việc gọi ChatGPT tạm dừng một thời gian. |

### Bán hàng và quyết toán

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `SALE_ADJUSTMENT_CREATED` | Tạo khoản điều chỉnh | Thêm khoản cộng hoặc trừ vào doanh số của người bán. |
| `SETTLEMENT_VIEWED` | Xem quyết toán | Có người mở xem quyết toán của người bán. |
| `SETTLEMENT_EXPORTED` | Xuất file quyết toán | Tải file Excel quyết toán. |
| `SETTLEMENT_PERIOD_CLOSED` | Chốt kỳ quyết toán | Khóa số liệu một kỳ, không thêm đơn vào kỳ đó nữa. |
| `SETTLEMENT_PERIOD_REOPENED` | Mở lại kỳ quyết toán | Mở khóa một kỳ đã chốt. |
| `SETTLEMENT_PERIOD_PAID` | Đánh dấu kỳ đã thanh toán | Ghi nhận đã trả tiền cho kỳ này. |
| `SETTLEMENT_PERIOD_UNPAID` | Bỏ đánh dấu đã thanh toán | Gỡ ghi nhận đã trả tiền. |
| `ADMIN_VIEW_REQUESTED` | Admin xin quyền xem quyết toán | Admin gửi yêu cầu xem quyết toán, chờ Owner duyệt. |
| `ADMIN_VIEW_APPROVED` | Duyệt quyền xem quyết toán | Owner cho Admin xem trong một thời gian. |
| `ADMIN_VIEW_REJECTED` | Từ chối quyền xem quyết toán | Owner không cho xem. |
| `ADMIN_VIEW_ENDED` | Kết thúc quyền xem quyết toán | Hết thời gian xem, hoặc Owner thu hồi sớm. |

### Email nhắc hạn

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `EMAIL_SETTINGS_UPDATED` | Cập nhật cài đặt nhắc hạn | Đổi bật/tắt, các mốc nhắc hoặc giờ gửi. Chỉ ghi các mục có đổi. |
| `EMAIL_TEMPLATE_UPDATED` | Cập nhật mẫu email | Owner sửa tiêu đề hoặc nội dung mẫu. |
| `EMAIL_TEST_SENT` | Gửi email thử | Owner gửi thử mẫu tới một địa chỉ. |
| `EMAIL_REMINDERS_SCANNED` | Quét khách sắp hết hạn | Tìm khách tới mốc nhắc và đưa vào hàng chờ (hằng ngày hoặc bấm "Quét ngay"). |
| `EMAIL_REMINDER_SENT` | Gửi email nhắc hạn | Một email nhắc đã gửi đi. |
| `EMAIL_REMINDER_FAILED` | Gửi email nhắc hạn lỗi | Gửi lỗi; hệ thống tự thử lại sau 15 phút, tối đa 3 lần. |
| `EMAIL_REMINDER_CANCELLED` | Hủy email nhắc hạn | Hệ thống tự hủy, ví dụ khách đã gia hạn, bị gỡ hoặc có mốc mới hơn. |
| `EMAIL_REMINDERS_POSTPONED` | Dời email sang ngày sau | Đã hết giới hạn gửi trong ngày; phần còn lại dời sang hôm sau. |
| `EMAIL_REMINDERS_INTERRUPTED` | Email bị gián đoạn khi đang gửi | Máy chủ khởi động lại giữa lúc gửi; không rõ thư đã đi chưa. |
| `EMAIL_QUEUE_SEND_NOW` | Gửi ngay email trong hàng chờ | Người dùng bấm "Gửi ngay" cho các dòng đã chọn. |
| `EMAIL_QUEUE_SEND_NOW_ROW` | Gửi ngay từng email | Bước con của "Gửi ngay": một dòng cụ thể. |
| `EMAIL_QUEUE_CANCELLED` | Hủy email trong hàng chờ | Người dùng bấm "Hủy" cho các dòng đã chọn. |
| `EMAIL_QUEUE_CANCELLED_ROW` | Hủy từng email | Bước con của "Hủy": một dòng cụ thể. |

### Hệ thống

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `SETTINGS_UPDATED` | Cập nhật cài đặt hệ thống | Đổi cài đặt chung như dọn dẹp tự động hoặc giới hạn thao tác. |
| `PROXY_CHANGED` | Đổi proxy | Đổi proxy dùng để gọi ChatGPT. |
| `PROXY_CHANGE_FAILED` | Đổi proxy không thành công | Proxy mới không kết nối được nên không đổi. |
| `PERMISSION_DENIED` | Bị từ chối quyền | Ai đó gọi chức năng mình không có quyền; có cảnh báo cho Owner. |
| `ACTION_RATE_LIMITED` | Thao tác quá nhanh, bị tạm chặn | Thao tác vượt giới hạn mỗi phút, bị chặn tạm thời. |
| `ALERT_SEEN` | Đánh dấu đã xem cảnh báo | Có người đánh dấu đã xem một cảnh báo. |
| `NOTICE_READ` | Đánh dấu đã đọc thông báo | Có người đánh dấu đã đọc một thông báo. |
| `LOGS_EXPORTED` | Xuất nhật ký ra Excel | Xuất nhật ký từ trang này; ghi kèm bộ lọc và số dòng. |
| `AUDIT_CHAIN_CHECKED` | Kiểm tra toàn vẹn nhật ký | Một lần kiểm tra chuỗi nhật ký (tự động hằng ngày hoặc bấm "Kiểm tra ngay"). Thành công = chuỗi toàn vẹn; Lỗi = phát hiện can thiệp. |
| `JOB_DETAILS_CLEARED` | Xóa chi tiết kỹ thuật tác vụ ChatGPT quá 90 ngày | Hệ thống xóa trắng kết quả, tiến độ, chi tiết lỗi của job ChatGPT cũ; giữ lại dòng job và mọi nhật ký. |

## 3. Kết quả thao tác (`audit_log.status`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `pending` | Chưa rõ kết quả | Thao tác đã bắt đầu nhưng chưa ghi được kết quả, ví dụ máy chủ dừng giữa chừng. |
| `success` | Thành công | Làm xong, không có vấn đề. |
| `warning` | Thành công, có cảnh báo | Làm xong nhưng có điểm cần xem, ví dụ một vài email lỗi. |
| `error` | Lỗi | Không làm được. |
| `denied` | Bị từ chối | Bị chặn vì không có quyền hoặc vi phạm quy tắc. |

Bộ lọc "Thành công" gồm cả `success` và `warning`.

## 4. Vai trò (`actor_role`, `users.role`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `owner` | Owner | Chủ shop, toàn quyền. |
| `admin` | Admin | Quản trị viên. |
| `seller` | Người bán | Người bán hàng, chỉ thấy khách của mình. |
| `system` | Hệ thống | Việc hệ thống tự chạy: dọn dẹp, quét, gửi email. |

## 5. Đăng nhập

### Kết quả đăng nhập (`login_events.result`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `success` | Thành công | Đăng nhập được. |
| `bad_password` | Sai mật khẩu | Tên đăng nhập đúng, mật khẩu sai. |
| `unknown_user` | Tên đăng nhập không tồn tại | Không có tài khoản với tên này. |
| `locked` | Tài khoản bị khóa | Tài khoản đang bị khóa, do sai nhiều lần hoặc bị khóa tay. |
| `bad_totp` | Sai mã xác thực hai lớp | Mật khẩu đúng nhưng mã từ ứng dụng xác thực sai. |
| `bad_backup_code` | Sai mã dự phòng | Mã dự phòng nhập vào không đúng hoặc đã dùng. |
| `ip_blocked` | IP bị chặn | Không có trong `login_events`: đây là một dòng của `login_ip_blocks`. |

### Khác

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `is_new_device` | Thiết bị mới | Lần đầu tài khoản này đăng nhập từ thiết bị đó. |
| `login_ip_blocks` | Chặn IP | Một IP thử nhiều tên đăng nhập khác nhau nên bị chặn trong một thời gian. |

### Mã phản hồi ở tab Truy cập (`access_log.status_code`)

| Bộ lọc | Mã HTTP | Giải thích |
|---|---|---|
| Thành công | dưới 400 | Yêu cầu được xử lý. |
| Chưa đăng nhập hoặc không có quyền | 401, 403 | Chưa đăng nhập, hoặc không đủ quyền. |
| Yêu cầu không hợp lệ | 4xx khác | Dữ liệu gửi lên sai, hoặc không tìm thấy. |
| Lỗi máy chủ | 5xx | Máy chủ hoặc dịch vụ phía sau bị lỗi. |

## 6. Lịch sử khách (`member_events.event_kind`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `invited` | Mời mới | Khách được mời lần đầu. |
| `reinvited` | Mời lại | Gửi lại lời mời cho khách. |
| `renewed` | Gia hạn | Khách mua thêm thời gian. |
| `rebought` | Mua lại | Khách cũ mua lại sau khi hết hạn hoặc bị gỡ. |
| `removed` | Gỡ khỏi Team | Khách bị gỡ (người bấm hoặc dọn dẹp). |
| `email_changed_out` | Đổi sang email khác | Dòng của email cũ khi đổi email. |
| `email_changed_in` | Nhận từ email cũ | Dòng của email mới khi đổi email. |
| `team_moved_out` | Chuyển sang Team khác | Dòng ở Team cũ khi chuyển khách sang Team khác. |
| `team_moved_in` | Nhận từ Team khác | Dòng ở Team mới khi chuyển khách. |
| `owner_changed` | Chuyển người bán | Khách được chuyển cho người bán khác. |
| `reserve_cancelled` | Hủy ngày bảo lưu | Bỏ số ngày còn lại được giữ cho khách. |

Ở tab Truy vết theo email, sự kiện khách nào đã có dòng tương ứng trong `audit_log` thì không hiện lại, để khỏi trùng.

## 7. Người lạ (`stranger_sightings`)

### Sự kiện

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `stranger_seen` | Phát hiện người lạ trong Team | Email không có trong hệ thống xuất hiện trong Team. |
| `stranger_elevated` | Người lạ có quyền quản trị Team | Người lạ đó còn có quyền quản trị (`was_elevated`). |

### Phát hiện dưới dạng (`seen_as`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `member` | Thành viên | Đã ở trong Team. |
| `invite` | Lời mời đang chờ | Có lời mời chưa được nhận. |

### Lý do kết thúc (`end_reason`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `removed` | Đã gỡ | Hệ thống hoặc người dùng đã gỡ người lạ. |
| `invite_cancelled` | Đã hủy lời mời | Lời mời của người lạ đã bị hủy. |
| `gone` | Tự rời Team | Lần quét sau không còn thấy. |
| `now_known` | Đã thành khách của hệ thống | Email đó sau này được mời đúng quy trình. |

## 8. Nguồn của dòng (tab Truy vết, Bất thường, Admin)

| Mã | Tên hiển thị | Bảng |
|---|---|---|
| `action` | Thao tác | `audit_log` |
| `customer` | Lịch sử khách | `member_events` |
| `stranger` | Người lạ | `stranger_sightings` |
| `login` | Đăng nhập | `login_events` |
| `ip_block` | Chặn IP | `login_ip_blocks` |
| `access` | Truy cập | `access_log` |

## 9. Đối tượng của thao tác (`audit_log.subject_type`)

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `alert` | Cảnh báo | Một cảnh báo ở trang Tổng quan. |
| `email` | Email | Một địa chỉ email (lúc mời, lúc kiểm tra). |
| `email_queue` | Hàng chờ email | Dòng trong hàng chờ gửi. |
| `email_settings` | Cài đặt nhắc hạn | Cài đặt của trang Email nhắc hạn. |
| `audit_log` | Nhật ký thao tác | Chuỗi nhật ký thao tác (khi kiểm tra toàn vẹn). |
| `chatgpt_jobs` | Tác vụ ChatGPT | Các job gọi ChatGPT (khi xóa chi tiết quá 90 ngày). |
| `logs` | Nhật ký | Chính nhật ký (khi xuất Excel). |
| `member` | Khách hàng | Một khách trong một Team. |
| `notice` | Thông báo | Một thông báo gửi tới người dùng. |
| `request` | Yêu cầu | Yêu cầu đổi email hoặc chuyển khách. |
| `sale` | Đơn bán | Một lần bán (mời, gia hạn, mua lại). |
| `seller` | Người bán | Một người bán (ở quyết toán). |
| `session` | Phiên đăng nhập | Một phiên đăng nhập. |
| `setting` | Cài đặt | Cài đặt hệ thống. |
| `settlement` | Quyết toán | Quyết toán của một người bán. |
| `settlement_export` | File quyết toán | File Excel quyết toán đã xuất. |
| `settlement_period` | Kỳ quyết toán | Một kỳ quyết toán. |
| `team` | Team | Một Team ChatGPT. |
| `user` | Tài khoản | Một tài khoản đăng nhập. |

## 10. Mục trong "Trước khi đổi", "Sau khi đổi", "Thông tin thêm"

Ba phần này là `before_value`, `after_value`, `metadata` của `audit_log`. Trang hiện mỗi mục thành một dòng: tên tiếng Việt, mã của mục, rồi giá trị. Giá trị có/không hiện "Có"/"Không", thời gian theo giờ Việt Nam.

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `action` | Thao tác | Việc được làm, ví dụ `renew`, `rebuy`. |
| `actionId` | Mã dòng nhật ký | Số dòng trong `audit_log`. |
| `actionsPerMinute` | Số thao tác mỗi phút | Giới hạn số thao tác một người được làm mỗi phút. |
| `adjustmentId` | Mã khoản điều chỉnh | Khoản cộng/trừ doanh số. |
| `adjustmentIds` | Các khoản điều chỉnh | Danh sách khoản điều chỉnh thuộc kỳ. |
| `after` | Sau khi đổi | Giá trị mới (ở tab Truy vết). |
| `alreadyQueued` | Đã có trong hàng chờ | Số email nhắc đã có sẵn, không tạo thêm. |
| `asked` | Số dòng được chọn | Số dòng người dùng chọn khi bấm Gửi ngay / Hủy. |
| `attempt` | Lần thử | Lần thử thứ mấy. |
| `attemptsWhileBlocked` | Số lần thử khi đang bị chặn | IP vẫn thử đăng nhập trong lúc bị chặn. |
| `backupCodes` | Mã dự phòng | Số mã dự phòng (không lưu mã thật). |
| `before` | Trước khi đổi | Giá trị cũ (ở tab Truy vết). |
| `blockedUntil` | Chặn đến | Thời điểm hết chặn. |
| `brokenAtSeq` | Dòng sai đầu tiên | Số thứ tự `chain_seq` của dòng sai đầu tiên mà lần kiểm tra tìm thấy. |
| `brokenReason` | Lý do sai | Lý do dòng đó sai, xem mục 11. |
| `by` | Người thực hiện | Người làm việc đó. |
| `cause` | Nguyên nhân | Lý do kỹ thuật của lỗi. |
| `checkTrigger` | Cách khởi chạy | Lần kiểm tra chạy tự động hằng ngày hay do người bấm (trong cảnh báo `audit_tampered`). |
| `code` | Mã | Mã lỗi hoặc mã kết quả. |
| `count` | Số lượng | Số mục được xử lý. |
| `createdBefore` | Tạo trước ngày | Job ChatGPT tạo trước mốc này thì bị xóa chi tiết kỹ thuật. |
| `day` | Ngày | Ngày liên quan. |
| `days` | Số ngày | Số ngày (bán, bảo lưu, mốc nhắc). |
| `daysLeft` | Số ngày còn lại | Số ngày tới hạn. |
| `daysLeftInEmail` | Số ngày ghi trong email | Số ngày còn lại thật ghi trong email; khác `daysLeft` khi email gửi trễ hơn ngày xếp. |
| `device` | Thiết bị | Trình duyệt và hệ điều hành. |
| `displayName` | Tên hiển thị | Tên tài khoản hiện trên màn hình. |
| `distinctUsernames` | Số tên đăng nhập khác nhau | IP đã thử bao nhiêu tên đăng nhập. |
| `done` | Đã xử lý | Số dòng thực sự được xử lý. |
| `durationMs` | Thời gian xử lý (ms) | Máy chủ xử lý yêu cầu mất bao lâu. |
| `email` | Email | Địa chỉ email. |
| `enabled` | Đang bật | Tính năng hoặc mốc nhắc đang bật hay tắt. |
| `endedAt` | Kết thúc lúc | Lúc người lạ không còn trong Team. |
| `endReason` | Lý do kết thúc | Vì sao người lạ không còn trong Team (mục 7). |
| `error` | Lỗi | Nội dung lỗi. |
| `escalators` | Người tự nâng quyền | Số người tự nâng quyền quản trị phát hiện được. |
| `expired` | Khách hết hạn | Số khách hết hạn trong lượt dọn dẹp. |
| `expiredRemoved` | Đã gỡ khách hết hạn | Số khách hết hạn đã gỡ. |
| `expiresAt` | Hết hạn lúc | Thời điểm hết hạn. |
| `expiringSoonDays` | Số ngày báo sắp hết hạn | Còn bao nhiêu ngày thì coi là sắp hết hạn. |
| `failed` | Lỗi | Số mục bị lỗi. |
| `failedAttempts` | Số lần sai | Số lần đăng nhập sai. |
| `fields` | Các mục thay đổi | Những mục cài đặt được đổi. |
| `fileName` | Tên file | Tên file đã xuất. |
| `filters` | Bộ lọc | Bộ lọc lúc xuất nhật ký. |
| `freed` | Đã giải phóng | Chỗ đã được giải phóng để mời. |
| `from` | Từ | Giá trị hoặc người bán ban đầu. |
| `fromMemberId` | Từ khách | Khách gốc khi đổi email hoặc chuyển Team. |
| `httpStatus` | Mã phản hồi HTTP | Mã ChatGPT trả về. |
| `intervalMinutes` | Chu kỳ (phút) | Bao lâu chạy một lần. |
| `isNewDevice` | Thiết bị mới | Lần đầu đăng nhập từ thiết bị này. |
| `isTest` | Thử nghiệm | Chạy thử, không thật. |
| `jobs` | Số tác vụ | Số job ChatGPT đã xóa chi tiết kỹ thuật. |
| `keepDays` | Số ngày lưu | Số ngày giữ chi tiết kỹ thuật job ChatGPT (90). |
| `kind` | Loại | Loại quyền, loại yêu cầu… |
| `lastSeenAt` | Thấy lần cuối | Lần cuối thấy người lạ trong Team. |
| `limitPerMinute` | Giới hạn mỗi phút | Số thao tác tối đa mỗi phút. |
| `lineCount` | Số dòng | Số dòng trong file hoặc kỳ. |
| `lingering` | Khách đã xóa còn trong Team | Số khách đã gỡ trong hệ thống nhưng còn trên ChatGPT. |
| `lingeringRemoved` | Đã gỡ khách còn sót | Số khách còn sót đã gỡ. |
| `live` | Đang chạy thật | Đang gọi ChatGPT thật (không phải chế độ thử). |
| `locked` | Bị khóa | Tài khoản bị khóa hay không. |
| `lockedUntil` | Khóa đến | Thời điểm hết khóa. |
| `mailMode` | Chế độ gửi thư | `fake`: hộp thư giả trên máy dev; `off`: chưa kết nối Gmail. |
| `manageEmail` | Email quản lý | Email của người bán, dùng trong mẫu nhắc hạn. |
| `matched` | Số khách khớp | Số khách tới mốc nhắc khi quét. |
| `maxEmailChanges` | Số lần đổi email tối đa | Mỗi khách được đổi email tối đa bao nhiêu lần. |
| `memberId` | Mã khách | Số của khách trong hệ thống. |
| `memberIds` | Các mã khách | Danh sách khách liên quan. |
| `memberUpdated` | Đã cập nhật khách | Dòng khách đã được ghi lại. |
| `metadata` | Thông tin thêm | Thông tin phụ của thao tác (ở tab Truy vết). |
| `mode` | Chế độ | Chế độ chạy. |
| `month` | Tháng | Tháng liên quan. |
| `moved` | Đã chuyển | Số khách đã chuyển. |
| `mustChangePassword` | Phải đổi mật khẩu | Bắt đổi mật khẩu ở lần đăng nhập tới. |
| `newEmail` | Email mới | Email sau khi đổi. |
| `noChange` | Không có thay đổi | Lưu nhưng không có gì khác trước. |
| `note` | Ghi chú | Ghi chú người dùng nhập. |
| `notJoined` | Chưa vào Team | Số khách đã mời nhưng chưa nhận lời. |
| `oldEmail` | Email cũ | Email trước khi đổi. |
| `oldEmailOutcome` | Kết quả với email cũ | Email cũ đã gỡ được hay chưa. |
| `otherSessionsSignedOut` | Đã đăng xuất các phiên khác | Các thiết bị khác đã bị đăng xuất. |
| `outcome` | Kết quả | Kết quả của bước, ví dụ `removed_user`. |
| `ownerChanged` | Đã đổi người bán | Khách đã đổi người bán. |
| `ownerGmailOk` | Gmail chủ Team hợp lệ | Gmail chủ Team còn trong Team. |
| `ownerName` | Người bán | Người bán của khách (ở tab Truy vết). |
| `ownerUserId` | Mã người bán | Số của người bán sở hữu khách. |
| `page` | Trang | Trang đang xem. |
| `params` | Tham số | Tham số của yêu cầu. |
| `path` | Đường dẫn | Địa chỉ trang hoặc API. |
| `picked` | Cách chọn Team | `chosen`: người dùng chọn Team; `auto`: hệ thống tự chọn. |
| `points` | Các mốc nhắc | Các mốc nhắc hạn (số ngày, bật/tắt). |
| `previousStatus` | Trạng thái trước | Trạng thái trước khi đổi, ví dụ `queued`. |
| `proxy` | Proxy | Proxy dùng để gọi ChatGPT (không lưu mật khẩu). |
| `queued` | Đã đưa vào hàng chờ | Số email nhắc mới đưa vào hàng chờ. |
| `reason` | Lý do | Lý do của thao tác. |
| `removedFirst` | Đã gỡ trước | Đã gỡ xong chỗ khác trước khi mời. |
| `removedReason` | Lý do gỡ | Vì sao khách bị gỡ. |
| `removeError` | Lỗi khi gỡ | Lỗi khi gỡ người lạ. |
| `removeFirst` | Gỡ trước khi mời | Có gỡ chỗ khác trước khi mời hay không. |
| `removeFirstClicked` | Đã bấm gỡ trước | Người dùng đã chọn gỡ trước khi mời. |
| `reportOnly` | Chỉ báo cáo, không gỡ | Dọn dẹp chỉ liệt kê, không gỡ thật. |
| `requestedBy` | Người yêu cầu | Người gửi yêu cầu. |
| `requestId` | Mã yêu cầu | Số của yêu cầu. |
| `reservedSeconds` | Thời gian bảo lưu (giây) | Thời gian còn lại được giữ cho khách. |
| `retryAfterSeconds` | Thử lại sau (giây) | Phải chờ bao lâu mới thử lại. |
| `returnCount` | Số lần quay lại | Người lạ quay lại Team bao nhiêu lần. |
| `role` | Vai trò | Vai trò tài khoản, hoặc quyền trong Team. |
| `round` | Lượt chạy | Mã của một lượt dọn dẹp. |
| `rows` | Số dòng | Số dòng đã xuất. |
| `rowsChecked` | Số dòng đã kiểm tra | Số dòng nhật ký đã tính lại hash. |
| `saleCount` | Số đơn bán | Số đơn trong kỳ. |
| `saleId` | Mã đơn bán | Số của đơn bán. |
| `saleIds` | Các mã đơn bán | Danh sách đơn bán. |
| `salePeriodCode` | Mã kỳ bán | Mã kỳ quyết toán. |
| `saleStatus` | Trạng thái bán | Trạng thái của khách, ví dụ `invited`. |
| `scannedAt` | Quét lúc | Lúc quét Team. |
| `seatCount` | Số chỗ đang dùng | Số chỗ đang dùng trong Team. |
| `seatRole` | Quyền trong Team | Quyền trên ChatGPT, ví dụ `account-admin`. |
| `seatState` | Trạng thái trong Team | Khách đang ở trong Team, chờ nhận lời, hay đã rời. |
| `seenAs` | Phát hiện dưới dạng | Thành viên hay lời mời (mục 7). |
| `sellerId` | Mã người bán | Số của người bán. |
| `sellerName` | Tên người bán | Tên người bán. |
| `sessionsSignedOut` | Số phiên đã đăng xuất | Số phiên bị kết thúc. |
| `skipped` | Bỏ qua | Số dòng bỏ qua vì không còn hợp lệ. |
| `skippedBecause` | Lý do bỏ qua | Vì sao không quét: chưa có mẫu, chưa có mốc nhắc. |
| `skippedStale` | Bỏ qua vì dữ liệu đã cũ | Dữ liệu đổi trong lúc chạy nên bỏ qua. |
| `state` | Trạng thái | Trạng thái của đối tượng. |
| `status` | Trạng thái | Trạng thái của đối tượng. |
| `statusCode` | Mã phản hồi HTTP | Mã máy chủ trả về. |
| `stoppedEarly` | Dừng sớm | Lượt chạy dừng giữa chừng. |
| `strangers` | Người lạ | Số người lạ phát hiện. |
| `strangersListed` | Người lạ đã ghi nhận | Số người lạ đã ghi vào danh sách. |
| `strangersRemoved` | Đã gỡ người lạ | Số người lạ đã gỡ. |
| `tab` | Tab | Tab nhật ký đã xuất. |
| `test` | Thử nghiệm | Chạy thử. |
| `totalDays` | Tổng số ngày | Tổng số ngày bán. |
| `totalSales` | Tổng số đơn | Tổng số đơn bán. |
| `totpEnabled` | Bật xác thực hai lớp | Tài khoản có bật xác thực hai lớp không. |
| `toUserId` | Chuyển cho | Người bán nhận khách. |
| `traceId` | Mã truy vết | Mã của yêu cầu, dùng để tìm trong log máy chủ. |
| `trigger` | Cách khởi chạy | Tự động theo lịch, hay người dùng bấm. |
| `truncated` | Đã cắt bớt | Danh sách quá dài nên chỉ lưu một phần. |
| `until` | Đến | Thời điểm kết thúc. |
| `upToSeq` | Kiểm tra đến dòng | `chain_seq` mới nhất lúc bắt đầu kiểm tra. |
| `usedPercent` | Phần trăm đã dùng | Phần trăm dung lượng ổ đĩa đã dùng (trong cảnh báo `disk_almost_full`). |
| `username` | Tên đăng nhập | Tên dùng để đăng nhập. |
| `viewUntil` | Được xem đến | Admin được xem quyết toán đến lúc nào. |

Mục không có trong bảng thì hiện mã gốc. Một số giá trị bên trong các mục (ví dụ `removed_user`, `account-admin`, `invited`) hiện nguyên mã vì chưa có bộ tên riêng.

## 11. Toàn vẹn nhật ký (`audit_checks`) và cảnh báo mới

Phần "Toàn vẹn nhật ký thao tác" ở đầu trang và bảng "Xem các lần kiểm tra".

| Mã | Tên hiển thị | Giải thích |
|---|---|---|
| `ok` (`check_result`) | Toàn vẹn | Tính lại mọi dòng đều khớp, chuỗi nối liền, khớp mọi mã kiểm tra đã lưu. |
| `tampered` (`check_result`) | Bị can thiệp | Có dòng sai: trang hiện băng đỏ "Nhật ký bị can thiệp". |
| `daily` (`check_trigger`) | Tự động hằng ngày | Lịch nền chạy mỗi ngày sau khi lưu mã kiểm tra. |
| `manual` (`check_trigger`) | Kiểm tra thủ công | Owner hoặc Admin bấm "Kiểm tra ngay". |
| `row_changed` (`broken_reason`) | Nội dung dòng bị sửa | Tính lại hash của dòng không khớp hash đã lưu. |
| `row_missing` (`broken_reason`) | Dòng bị xóa giữa chuỗi | Thiếu một số `chain_seq` ở giữa. |
| `link_broken` (`broken_reason`) | Dòng không nối với dòng trước | `prev_hash` không bằng hash của dòng trước: có dòng bị sửa rồi tính lại hash. |
| `newest_deleted` (`broken_reason`) | Các dòng mới nhất bị xóa | `chain_seq` mới nhất nhỏ hơn mã kiểm tra đã lưu. |
| `checkpoint_mismatch` (`broken_reason`) | Chuỗi bị viết lại, lệch mã kiểm tra đã lưu | Dòng của một mã kiểm tra đã lưu nay có hash khác. |
| `audit_tampered` (`alert_kind`) | Nhật ký bị can thiệp | Cảnh báo khẩn ở Tổng quan khi kiểm tra thấy sai. |
| `disk_almost_full` (`alert_kind`) | Ổ đĩa sắp đầy | Cảnh báo khẩn khi ổ dữ liệu dùng trên 80%; một lần mỗi khi vượt ngưỡng. |
