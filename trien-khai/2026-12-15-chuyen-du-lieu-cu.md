# Phương án hợp nhất hệ thống cũ vào hệ thống mới (2026-12-15)

> **Trạng thái:** mới điều tra và lên kế hoạch, **chưa triển khai gì**. Chưa có code nhập, chưa đụng DB cũ ngoài đọc.

> Yêu cầu: `claude-docs/11-yeu-cau-moi.md` §4 ("Dữ liệu cũ: chỉ khôi phục lượt có lịch sử rõ ràng"), xlsx 5.5, sheet 12 #1, `trien-khai/2026-12-12-chua-lam.md` §2.2 dòng 2.
> Số liệu dưới đây đọc từ DB cũ ngày 15/12, chỉ đọc (`BEGIN TRANSACTION READ ONLY`), chỉ đếm, không lấy email hay token.

## 1. Quyết định của người làm dự án (15/12)

- **Không chuyển log cũ.** Bảng `logs` (545 nghìn dòng) ở lại trong bản sao lưu DB cũ để tra cứu khi cần.
- **Lịch sử mua bán phải đầy đủ và rõ ràng.**
- **Mọi khách và mọi lượt bán thuộc Owner**, vì chỉ có Owner bán. Tên người thêm cũ (`added_by`, 3 tên) không chuyển.

## 2. Hệ thống cũ có gì

| Bảng cũ | Số dòng | Chuyển? |
|---|---|---|
| `teams` | 9 Team, đều đang chạy | Có |
| `members` | 2.976 còn trong Team, 2.807 đã gỡ | Có |
| `slot_allocations` | 10.200 dòng, từ 07/05/2026 | Có: thành lượt bán và lịch sử ở Team |
| `settlement_periods` | 3 kỳ đã đóng, 1 kỳ đang mở (từ 20/09) | Có, dạng kỳ đã thanh toán |
| `admins` | 3 tài khoản | Không: tạo tài khoản mới trên hệ thống mới |
| `logs` | 545 nghìn | Không |
| `email_templates`, `email_settings`, `app_settings` | 1 dòng mỗi bảng | Không: Owner nhập lại trên web |
| `email_queue`, `email_events` | vài chục | Không |
| `farm_ownerships` | 0 | Không |

`slot_allocations` theo loại:

| `action` cũ | Số dòng | Nghĩa |
|---|---|---|
| `invite` | 7.839 | Bán mới (trong đó 143 dòng `end_reason = imported`, mục 4.1) |
| `renew` | 2.129 | Gia hạn |
| `change_email` | 232 | Đổi email, không phải lượt bán |

Dữ liệu cũ khá sạch:

- Mọi dòng đều có Team và hạn.
- Không có email viết hoa.
- Mỗi email chỉ có tối đa một lượt đang mở trong một Team.
- Khách còn trong Team đều có lượt đang mở.
- Chỉ 20 khách không có lượt nào (mục 4.3).

## 3. Ghép bảng cũ sang bảng mới

### 3.1 Team

| Mới | Lấy từ |
|---|---|
| `name`, `account_id`, `max_slots`, `client_build_number`, `client_version` | Giữ nguyên |
| `token_enc` | `bearer_token` cũ (đang lưu chữ thường), mã hóa bằng `TOKEN_ENCRYPTION_KEY` lúc nhập |
| `owner_gmail` | **Cũ không có.** Đọc từ ChatGPT (người có vai trò owner trong danh sách thành viên, chỉ GET qua proxy), Owner xác nhận từng Team |
| `team_exemptions` | Cũ không có. Owner nhập sau trên web |
| `status` | `active`, nhưng dọn tự động vẫn **tắt** cho tới khi đối chiếu xong (mục 5) |

### 3.2 Khách (`members`) và lịch sử ở Team (`member_stints`)

Ở hệ thống mới, đổi email tạo một dòng khách mới, nối với dòng cũ bằng `previous_member_id`. Một email vào lại Team sau khi bị gỡ cũng là dòng khách mới; dòng đã gỡ giữ làm lịch sử.

Cách dựng: xếp các dòng `slot_allocations` cùng Team và cùng email theo thời gian, rồi nối thành chuỗi:

- `invite` mở một **dòng khách mới** và một **lần ở Team** (`member_stints.joined_at = started_at`).
- `renew` nối vào khách đang có (dòng trước kết thúc `renewed` đúng lúc gia hạn: 1.828/2.129 dòng khớp giây; số còn lại so theo thời gian).
- `change_email` mở dòng khách mới với email mới, `previous_member_id` trỏ tới khách cũ. Khách cũ thành `removed`, lý do `email_changed`.
- `end_reason = removed` đóng lần ở Team: `left_at = ended_at`, khách thành `removed`.
- Chuỗi chưa đóng: khách còn trong Team; `expires_at` lấy từ lượt cuối. `sale_status = invited`, `seat_state` để trống, chờ đối chiếu ChatGPT.
- `owner_user_id` = Owner cho mọi khách.
- `chatgpt_member_id` lấy từ `members` cũ nếu có.

### 3.3 Lượt bán (`sales`)

Mỗi dòng `invite` và `renew` thành một lượt bán:

| Mới | Lấy từ |
|---|---|
| `kind` | `invite` → `new_invite`, `renew` → `renew`. Hệ thống cũ không có "mua lại" nên không tạo `rebuy` |
| `seller_id` | Owner |
| `team_id`, `member_id` | Team, khách dựng ở 3.2 |
| `email_at_sale` | Email của dòng cũ |
| `days` | `invite`: `expires_at − started_at`. `renew`: hạn mới − hạn cũ (đã kiểm: hệ thống cũ cộng vào hạn cũ, nên tính từ lúc bấm sẽ ra 31–34 ngày thay vì 30) |
| `created_at` | `transaction_at` (luôn bằng `started_at`) |
| `idempotency_key` | `old-alloc-<id cũ>`: chạy lại không tạo trùng |
| `is_test` | `false` |

Giờ cũ lưu dạng UTC không múi giờ: chuyển bằng `AT TIME ZONE 'UTC'`.

### 3.4 Kỳ kết toán

Lượt bán thuộc Owner, nên không có ai cần trả tiền. Nhưng lượt nào không nằm trong kỳ nào sẽ hiện là "chưa kết toán". Vì vậy:

- **Trước ngày chuyển, Owner đóng kỳ đang mở trên hệ thống cũ** (chủ dự án chốt 2026-12-16), để mọi lượt cũ đều thuộc một kỳ đã đóng.
- 3 kỳ cũ đã đóng (cùng kỳ Owner vừa đóng) → kỳ của Owner, trạng thái **Đã thanh toán**, đủ lượt như cũ (601, 522, 2.362 dòng cũ). Ghi chú "Chuyển từ hệ thống cũ, kỳ <id cũ>".
- Lượt còn sót sau lần đóng cuối tới lúc dừng app cũ (nếu có) → 1 kỳ "Trước khi chuyển hệ thống", Đã thanh toán.
- Lượt bán trên hệ thống mới bắt đầu từ trang trắng.
- Công cụ nhập ghi thẳng kỳ và dòng của kỳ trong transaction nhập, không đi qua nút Đóng kỳ, nên không bị giới hạn 5000 dòng một lần đóng.

**Bảng `settlement_periods` là bảng của hệ thống mới** (migration 0004 và 0018), không phải bảng cũ. Bảng cũ cùng tên có cấu trúc khác (tính theo `settled_days`), chỉ đọc để lấy danh sách kỳ. Bảng mới chưa có chỗ ghi chú, nên khi viết công cụ nhập thì thêm một migration (chủ dự án chốt 2026-12-16):

- Thêm cột ghi rõ kỳ nhập từ hệ thống cũ, kèm id kỳ cũ và ghi chú, công cụ nhập tự điền lúc chuyển.
- **Kỳ nhập từ hệ thống cũ không mở lại được** (chặn ở backend và DB). Owner cần sửa thì tạo dòng điều chỉnh, dòng đó vào kỳ đóng kế tiếp như bình thường (5.1 #16). Lý do: mở lại một kỳ cũ sẽ trả hàng nghìn lượt về "chưa kết toán".

Kỳ cũ tính theo "slot-ngày" (`settled_days`), kỳ mới tính theo lượt và số ngày. Không chuyển `settled_days`; số liệu kỳ mới tính lại từ lượt bán.

## 4. Chỗ không rõ: đã chốt (15/12)

| # | Trường hợp | Nguyên nhân | Cách nhập |
|---|---|---|---|
| 4.1 | 143 dòng `imported` (07–13/05) | Lượt bán thật, được bổ sung từ file sheet nhập tay lúc mới dựng hệ thống cũ | **Tính là lượt bán** `new_invite`, như các dòng `invite` khác |
| 4.2 | Lượt có số ngày lẻ: bán mới 10, 16–20 ngày; gia hạn 25–26 ngày; khoảng 300 lượt gia hạn mà dòng trước không kết thúc đúng lúc gia hạn | Bán lẻ vài ngày theo ngày tự chọn, hoặc lượt bị đổi email giữa chừng | **Nhập đúng số ngày đã ghi**, không làm tròn. Báo cáo vẫn liệt kê để so lại |
| 4.3 | 20 khách không có lượt nào | Lúc bán chỉ nhập khách bằng tay, không tạo lượt | Nhập **khách và lịch sử ở Team**, **không tạo lượt bán** (không có ngày bán và số ngày rõ ràng). Muốn tính lượt bán cho họ thì Owner cho biết ngày bán và số ngày từng khách, công cụ nhập thêm vào trước ngày chuyển (dòng điều chỉnh chỉ sửa được lượt đã có, không tạo lượt mới) |
| 4.4 | Gmail owner của từng Team | Hệ thống cũ không lưu | Đọc từ ChatGPT (chỉ GET qua proxy), Owner xác nhận từng Team |
| 4.5 | Email trong Team trên ChatGPT mà DB cũ không có | Phát hiện lúc đối chiếu | Đưa vào "Người lạ" như bình thường, không tự tạo khách |

Công cụ nhập vẫn in danh sách 4.2 và 4.3 trong báo cáo để Owner xem lại, nhưng không dừng vì chúng.

## 5. Các bước

1. **Viết công cụ nhập** (`backend`, ví dụ `npm run import:old -- <file dump DB cũ>`):
   - Chỉ đọc từ **bản dump DB cũ** nạp vào một DB tạm, không đọc thẳng DB cũ đang chạy.
   - Ghi vào DB mới trong **một transaction**: lỗi thì không ghi gì.
   - Ghi một dòng nhật ký gốc `OLD_SYSTEM_IMPORTED` kèm số Team, khách, lượt, kỳ.
   - In báo cáo: số dòng theo từng bảng, theo Team, theo tháng, và danh sách chỗ không rõ (mục 4).
2. **Chạy thử nhiều lần trên máy dev và server test** với bản dump cũ, chế độ `CHATGPT_MODE=fake`.
   - So: tổng lượt bán và tổng ngày theo tháng, theo Team; khớp với bảng thống kê của hệ thống cũ.
   - Mở web mới: trang Khách, Lịch sử, Kết toán hiện đúng.
3. **Owner xem báo cáo**: tổng lượt, tổng ngày theo tháng và Team; các dòng ở mục 4.2, 4.3.
4. **Ngày chuyển** (ban đêm, ít khách):
   1. Dừng app cũ `gpt-shop-bot`. Hai hệ thống không được chạy cùng lúc trên cùng các Team (cả hai đều mời và gỡ).
   2. Dump DB cũ lần cuối, cất kỹ (có token Team ở dạng chữ thường).
   3. Chạy công cụ nhập vào DB thật của hệ thống mới. Dọn tự động đang **tắt**.
   4. Đối chiếu từng Team với ChatGPT (chỉ GET qua proxy): đặt `seat_state`, `owner_gmail`, tìm người lạ, khách đã rời.
   5. Owner xem từng Team trên web rồi mới bật dọn tự động.
5. **Quay lại nếu hỏng:** hệ thống cũ không bị sửa gì. Bật lại `gpt-shop-bot` là chạy như trước, bỏ DB mới.

## 6. Không chuyển, cần Owner làm lại trên web

- Tài khoản Admin và Seller (tạo mới, cài Google Authenticator).
- Mẫu email nhắc hạn, kết nối Gmail, thời gian dọn tự động.
- Gmail owner và email miễn trừ của từng Team (mục 3.1).
- Proxy.
