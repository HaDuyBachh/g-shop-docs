# Tính năng: cần làm gì, đã làm tới đâu

> Cập nhật 2026-12-12. Làm xong hoặc đổi quyết định thì sửa file này trong cùng đợt.
>
> **Nguồn đặc tả:** `claude-docs/Danh-sach-tinh-nang.xlsx` (gọi tắt **xlsx**, số mục như `2.4 #6` = sheet 2, mục 2.4, dòng STT 6). File này chỉ tóm các quy tắc **phải nhớ khi code** và trạng thái; từng trường hợp chi tiết vẫn đọc trong xlsx. Mâu thuẫn thì: xlsx > `claude-docs/11-yeu-cau-moi.md` > các quyết định ghi trong `pages/<trang>.md` > file này.

> Tóm tắt 5 cụm đã làm: `trien-khai/2026-12-12-tom-tat-5-cum.md`. Việc chưa làm và lưu ý chạy Docker: `trien-khai/2026-12-12-chua-lam.md`.

Ký hiệu: **Xong** · **Một phần** · **Chưa**.

## 1. Bức tranh chung

| Nhóm (xlsx) | Trạng thái | Đã có | Chặn bởi |
|---|---|---|---|
| Nền tảng: đăng nhập, phiên, vai trò | Xong | Đăng nhập 2 bước (Google Authenticator, mã dự phòng), bắt đổi mật khẩu, khóa khi sai nhiều lần, chặn IP dò mật khẩu, thiết bị mới, phiên phía server, đăng xuất mọi nơi, menu theo vai trò (cụm 4) | — |
| Cấu trúc DB | Một phần | Migration 0001–0012: đủ bảng cho người dùng, Team, member, lượt bán, kết toán, nhật ký, email, job ChatGPT, người lạ, cảnh báo; 0012: lịch sử khách, quyền theo user, yêu cầu duyệt, thông báo | — |
| 3.1 Quản lý Team | Một phần | Thêm, sửa, tạm dừng, ngừng dùng, token mã hóa, email miễn trừ, danh sách thành viên; có ghi nhật ký | — |
| **Adapter ChatGPT** (nền cho 1, 2, 3, 7) | Xong (đã nối vào app ở cụm 1) | `backend/src/shared/chatgpt/`: transport, quét đủ trang, hàng chờ theo Team, khóa, lệnh mời / gỡ / hủy invite / tra email có kiểm tra lại sau timeout; job chạy nền (`chatgpt_jobs`, module `jobs`). Test cả với `chatgpt-fake` | — |
| **Ghi nhật ký** (`audit_log`, nền cho mọi thao tác) | Xong (phần ghi) | `shared/audit`: `record`, `begin`/`step`/`finish`, ghi bù khi DB lỗi, che bí mật; hash chain do trigger DB (migration 0009); `access_log` cho mọi request người dùng gửi (request trang tự gửi định kỳ chỉ ghi khi lỗi, chốt 2026-12-15); cây root/step/result (migration 0023, 2026-12-15); dòng `PERMISSION_DENIED`; module teams đã ghi đủ | — |
| 1 Mời thành viên | Xong | Cụm 2: Mời, tra cứu, Mua lại (1.1–1.3) | — |
| 2 Quản lý member | Xong | Cụm 2: danh sách khách, COPY, Gia hạn, Đổi email, Gỡ, Mời lại, lịch sử sử dụng (2.1–2.6) | — |
| 3.2 Đối chiếu | Xong | Cụm 1: tab Đối chiếu ChatGPT ở trang Team | — |
| 3.3 Proxy | Xong | Cụm 4: `/settings/proxy` trạng thái Hoạt động / Lỗi / Bị chặn, Owner đổi proxy bằng mã Google Authenticator (thử trước, không được thì giữ cũ), cảnh báo khi proxy lỗi | — |
| 4 Seller, chuyển quyền | Xong | Chuyển quyền, yêu cầu duyệt, thông báo (4.2, cụm 2). Quản lý tài khoản `/sellers` (4.1, cụm 4): tạo, sửa, khóa, đặt lại mật khẩu, tắt 2 bước, phiên đang mở. Không đổi vai trò (Owner chốt) | — |
| 5 Kết toán | Xong (trừ 5.5) | Cụm 3: bảng theo người bán, đóng / mở lại kỳ, thanh toán, dòng điều chỉnh, xuất Excel, thống kê tháng, Admin xin xem 24 giờ (5.1 #16 #17, 5.2–5.4). 5.5 thuộc cụm 6 | — |
| 6 Email nhắc hạn | Xong | Cụm 5 đợt 1, 2: cài đặt, mẫu, quét 00:00, vòng gửi, hàng chờ `/email-reminders/queue`. 2026-12-16: gửi thật qua Gmail của shop (SMTP, mật khẩu ứng dụng, `MAIL_MODE=gmail`), kết nối và ngắt trên web, cảnh báo `gmail_lost`, email HTML đơn giản. Chi tiết `pages/email-reminders.md` | — |
| 7 Dọn tự động | Xong | Cụm 1: xoay vòng từng Team, gỡ thật, "Dọn ngay", chế độ chỉ báo; công tắc ở trang Cài đặt (mặc định tắt) | — |
| 8 Nhật ký | Một phần | 8.3 người lạ xong (cụm 1). 8.1, 8.5 phần ghi xong (hash chain, chặn sửa, che bí mật); `login_events` ghi đăng nhập. 8.4 #5 Lịch sử bán hàng `/history` xong (cụm 2 đợt 8). 8.2 xong ở cụm 4 (trừ email báo Owner, chờ Gmail). Cụm 5: `/logs` xem, lọc, truy vết, xuất Excel (8.1 phần xem, 8.4); mã kiểm tra hằng ngày, kiểm tra chuỗi, "Kiểm tra ngay", băng đỏ và cảnh báo `audit_tampered`, chi tiết job ChatGPT giữ 90 ngày, cảnh báo ổ đĩa (8.5). Chưa: gửi mã kiểm tra ra ngoài và email báo Owner (chờ sao lưu, Gmail) | — |
| 9 Sao lưu | Một phần | Sao lưu 3h và khôi phục chạy (15/12). Khóa của Owner `/settings/backup` và đẩy lên Drive (`backup_runs`, `backup_files`) xong (17/12). Nút "Sao lưu ngay", lịch sử, cảnh báo trên web, gộp log theo tháng, role DB riêng, mỗi khóa một thư mục Drive và đổi khóa thì gửi lại từ đầu xong (19/12). Chưa: bật Drive trên server | Server mới |
| 10 Phân quyền | Một phần | Kiểm tra vai trò ở backend cho route Team; menu theo vai trò | Từng module |

## 2. Thứ tự nên làm

Mỗi bước dựa vào bước trước. Không nhảy sang bước có gọi ChatGPT khi chưa có bước 1 và 2.

1. **Adapter ChatGPT** trong backend (mục 4.1). Test bằng `chatgpt-fake`.
2. **Ghi nhật ký thao tác** (mục 4.2): hàm dùng chung, ghi "đang làm" trước khi gọi ChatGPT. Bổ sung luôn nhật ký cho các thao tác Team đã có.
3. **Cụm 1: Kiểm tra, đối chiếu, dọn tự động** (2.6, 3.2, 7.1, 8.3). Xem mục 2.1. **Xong** (2026-12-08), xem mục 3.
4. **Cụm 2: Quản lý khách** (1.1–1.3, 2.1–2.5). Xem mục 2.1. **Xong** 2026-12-10, cả 8 đợt (nền, Mời, Danh sách khách, Gỡ và Mời lại, Gia hạn và Mua lại, Yêu cầu chuyển quyền và thông báo, Đổi email, Lịch sử bán hàng), xem mục 3. Còn treo: 2.2 #5, các quyết định tự chốt chờ Owner xem lại (`trien-khai/2026-12-09-cum-2.md` mục 4).
5. *(gộp vào cụm 2)*
6. *(gộp vào cụm 1)*
7. **Cụm 3: Kết toán** (5.1 #16 #17, 5.2–5.4). **Xong** 2026-12-10, đã commit (backend `c1749e3`, frontend `9d3832f`, database `dfb5b9f`); rà lại 2026-12-16 (`pages/settlements.md`); quyết định tự chốt ở `trien-khai/2026-12-10-cum-3.md` mục 3.
8. **Cụm 4: Tài khoản, Seller, Proxy** (4.1, 2.2 #5, 8.2, 3.3). **Xong** 2026-12-11, đã commit (backend `0f4648c`, frontend `140b372`, database `927463b`); quyết định ở `trien-khai/2026-12-11-cum-4.md` mục 5, 6.
9. **Cụm 5: Nhắc hạn, hàng chờ, Lịch sử hệ thống, bảo vệ nhật ký** (6.1, 8.1 phần xem, 8.4, 8.5). **Xong** 2026-12-12 cả 4 đợt, đã commit (backend `7d5d35b`, frontend `cdd6d3f`, database `8060d39`), đã `/code-review` và sửa 5 lỗi; quyết định ở `trien-khai/2026-12-11-cum-5.md` mục 5. Chưa dùng Gmail: nhắc hạn làm đủ nhưng chưa gửi thật. Kết nối Gmail và các email báo Owner (3.1 #10, 8.2 #2, 8.5 #1) để một đợt riêng, làm khi Owner muốn.
10. **Cụm 6: Sao lưu, chuyển dữ liệu, chạy thật** (9.1, 9.2, 5.5, sheet 12, nghiệm thu sheet 11).

Cụm 3–6 thiết kế 2026-12-10, chia đợt ở `trien-khai/2026-12-10-cac-cum-con-lai.md`. Chỉ làm những gì có trong xlsx; Tổng quan không thêm số khách sắp hết hạn hay lượt chưa kết toán (sheet không có).

### 2.1 Hai cụm tiếp theo (chốt 2026-12-08)

Đã đối chiếu với xlsx sheet 1, 2, 3, 7, 8 và code hệ thống cũ (`SourceGPT/src/server.js`).

**Cụm 1: Kiểm tra, đối chiếu, dọn tự động** (làm trước)

| Mục xlsx | Nội dung |
|---|---|
| Nợ của adapter | Tạo client và job runner trong `main.ts`, gọi `recover()` lúc khởi động, route xem job lọc theo vai trò, khóa chống chạy 2 process (mục 4.1) |
| 2.6 #1–6 | Kiểm tra email này, Kiểm tra khách đã vào Team chưa; cập nhật `seat_state`, `seat_checked_at`, `chatgpt_member_id` |
| 3.2 #1–4 | Đối chiếu ChatGPT với DB (bật nút đang tắt), chỉ Owner và Admin |
| 7.1 #1–15 | Dọn tự động **gỡ thật**, đủ cả "Chạy ngay" và chế độ "chỉ báo, không gỡ người lạ" |
| 8.3 #1–8 | Bảng `stranger_sightings` (migration mới), gồm cả lời mời lạ |
| 3.1 #13 | Số chỗ chỉ tính chỗ hợp lệ; lần quét thấy nhiều người hơn thì chỉ cảnh báo, không cộng vào (Owner đổi 2026-12-08) |
| 3.3 #8 | Chỉ trạng thái proxy "Bị chặn" và dọn tự động dừng 6 giờ; nút đổi proxy vẫn chờ TOTP |

Spec cần nên làm luôn trong cụm 1:
- **Cài đặt** (Owner/Admin): chu kỳ dọn tự động, bật/tắt, chế độ chỉ báo, giới hạn kiểm tra 5 phút.
- **Cảnh báo trên web** cho Owner: leo quyền (7.1 #3), gỡ leo quyền thất bại (#4), Gmail owner mất quyền (#5), bị chặn (#12), người lạ (8.3 #1). Email cảnh báo chờ kết nối Gmail.
- **Tự tạm dừng Team** khi 7.1 #4 hoặc #5.

**Cụm 2: Quản lý khách**

| Mục xlsx | Nội dung |
|---|---|
| 1.1 #1–14 | Mời thành viên |
| 1.2 #1–4 | Tra cứu email trước khi mời (chỉ đọc DB) |
| 1.3 #1–7 | Mua lại |
| 2.1 phần còn lại | #2 mốc sắp hết hạn chỉnh được, #7 hai danh sách dưới trang Mời, #8 quyền xuất Excel cho Seller |
| 2.2 #1–5 | COPY EMAIL, COPY NỘI DUNG, mẫu nội dung trong Cài đặt |
| 2.3 #1–12 | Gia hạn |
| 2.4 #1–15 | Đổi email |
| 2.5 #1–11 | Gỡ, Mời lại, ngày bảo lưu, lịch sử `member_stints` |

| 2.5 #11, 8.4 #5 | Lịch sử bán hàng (`/history`) |
| 2.6 #5 | Seller tự kiểm tra khách đã vào Team |
| 10.1 #2, #15 | Admin chỉ xem ở trang Khách hàng; giới hạn số lần bấm cho Seller/Admin |
| 4.2 #5, #6, #9 | Thông báo cho Seller; Owner chuyển trực tiếp |
| 1.1 #13, 2.1 #8 | Trang `/sellers/setting`: bán thử cho Admin, quyền xuất cho Seller |

Cụm 2 kéo theo: **yêu cầu chuyển quyền quản lý** (4.2, cần cho 1.1 #4 #6, 1.2 #3 #4, 1.3 #7, 2.3 #8) và yêu cầu đổi email vượt số lần (2.4 #12), ít nhất phần gửi và Owner duyệt; quyền bán tạm thời của Admin (1.1 #13); chỗ gọi hủy email nhắc hạn (2.3 #9) để nối khi có 6.1.

Việc cụm 1 để lại cho cụm 2:

1. **Cập nhật `seat_state` ngay sau lệnh mời và gỡ của hệ thống** (cũng ghi ở mục 4.5 và `pages/teams.md`):
   - Mời được thì `seat_state = 'pending'`, cùng `seat_checked_at`. Mời timeout mà đọc lại cũng lỗi thì **không lưu gì** (quyết định 1 bên dưới, sửa 2026-12-09).
   - Gỡ, Đổi email (email cũ) và hủy lời mời: thấy ChatGPT xác nhận thì `seat_state = 'absent'`. Lỗi thì giữ trạng thái cũ để thành "Gỡ chưa xong" và lượt dọn sau thử lại.
   - Hiện giờ chỉ lần quét (đối chiếu, kiểm tra email, dọn tự động) mới sửa `seat_state`. Hàm ghi đã có: `recordSeat` ở `backend/src/modules/seats/infra/seatRepository.ts` (có điều kiện `notAfter` để kết quả cũ không đè kết quả mới). Dùng lại, đừng viết thêm hàm ghi thứ hai.
2. **Gỡ thất bại nhiều lần, khách leo quyền đã gỡ:** Owner đã chốt 2026-12-09, xem "Quyết định sau review đợt 4" bên dưới.

**Quyết định của chủ dự án (2026-12-08):**

1. **Bỏ trạng thái "Đang xác nhận"** (khác xlsx 1.1 #9, 7.1 #10). Mời được thì coi như khách đã vào; khách chưa nhận lời mời thì tự xin mời lại. Mời timeout: adapter đọc lại ChatGPT. Thấy email thì thành công; không thấy thì thất bại, không lưu gì. **Sửa 2026-12-09:** đọc lại cũng lỗi thì **không lưu member, không tính lượt**, báo "Chưa rõ kết quả, bấm Mời lại"; lần bấm lại mà ChatGPT báo email đã có trong Team (`already_member`) thì chỉ ghi là thành công khi nhật ký có lần mời **do hệ thống gửi** cho đúng email và Team đó mà chưa rõ kết quả (trong 30 ngày); không có thì là người lạ (chốt lại 2026-12-09). Chấp nhận rủi ro: lời mời thật ra đã tới mà DB không có thì dọn tự động có thể gỡ như người lạ, người bán mời lại. Áp dụng cho mọi thao tác có mời: Mời, Mua lại, Gia hạn có mời lại, Mời lại (Đổi email xem bảng bên dưới). Không cần cột hay trạng thái mới.
2. **Dọn tự động quét cả thành viên lẫn lời mời** (khác `06` §6 mục 6 và code cũ, vốn chỉ đọc `/users`). Quy tắc:
   - Không có trong DB → gỡ nếu đã vào Team, hủy lời mời nếu mới được mời, ghi `stranger_sightings` (8.3 #1–6).
   - Khách còn hạn → không đụng.
   - Khách hết hạn → đang trong Team thì gỡ; còn lời mời thì hủy (xlsx 7.1 #8); không còn ở đâu thì chỉ cập nhật "Đã gỡ".
   - Gmail owner và email miễn trừ → không bao giờ đụng.
   - Quét thiếu trang thành viên **hoặc** lời mời thì bỏ cả lượt.
   - Ngay trước mỗi lần gỡ / hủy: đọc lại DB trong khóa (Team, email). Lệnh mời giữ khóa tới khi ghi xong member, nên dọn tự động không hủy nhầm lời mời vừa gửi.
3. **Hệ thống cũ hủy lời mời theo `invite_id` ở đâu:** chỉ khi người bán bấm Gỡ mà khách chưa nhận lời mời, và khi đổi email. Dọn tự động cũ không hủy lời mời. (Đóng câu hỏi mở ở mục 4.9.)
4. **Dọn tự động gỡ thật từ đầu**, không có bản tạm. Local chạy với `chatgpt-fake` và dữ liệu `fake:scenario`. Công tắc trong `app_settings` mặc định **tắt**; trên production chỉ bật khi DB đã có khách thật (sau cụm 2 hoặc sau khi chuyển dữ liệu cũ), nếu không nó sẽ gỡ mọi khách đang trả tiền.

**Quyết định cho cụm 2 (chủ dự án chốt 2026-12-09), theo mục xlsx:**

| Mục xlsx | Quyết định | Khác xlsx |
|---|---|---|
| 1.1 #11 | Lúc mời chỉ đếm chỗ hợp lệ trong DB. DB còn chỗ mà ChatGPT báo hết chỗ (bị chiếm trái phép) thì **gỡ ngay 1 người chiếm chỗ** (gỡ chưa xong, hết hạn, người lạ; lời mời trước người đã vào) rồi mời lại khách 1 lần cho nhanh; **sau đó** chạy 1 lượt dọn Team đó ở nền (chủ dự án chốt lại 2026-12-09) | Thêm |
| 1.1 #13, 2.1 #8 | Bán thử của Admin, quyền xuất Excel của Seller: Owner bật ở trang `/sellers/setting` (trang con của `/sellers`). Hướng (ý tưởng, thiết kế khi làm): **bảng quyền theo từng user** (loại quyền, hạn, ai cấp), backend kiểm tra trong DB mỗi lần thao tác, thay các cột `can_export`, `admin_sell_until`, `admin_billing_view_until` | — |
| 1.3 #3, 2.3 #3, 2.5 #7 | Một khách = {email, Team}. Team cũ hết chỗ, hoặc người bán chủ động chọn Team khác, thì tạo member mới {email, Team mới}: **cùng chủ sở hữu**, mang theo ngày bảo lưu. Member cũ giữ "Đã gỡ" | — |
| 1.3 #4, 2.3 #5, 2.5 #8 | ChatGPT xác nhận thành công (trả lời rõ, hoặc đọc lại thấy email) mới ghi member và lượt. **Không ghi bừa vào DB.** Áp dụng cả cho lệnh Mời. ChatGPT báo "đã là thành viên" mà hệ thống không có khách này ở Team đó, và nhật ký không có lần mời chưa rõ kết quả do hệ thống gửi = **người lạ** (không ghi khách, không tính lượt, báo Owner; để tự chọn thì thử Team kế tiếp) (chủ dự án chốt 2026-12-09) | — |
| 2.1 #4 | `removed_reason` lấy từ bảng mã có sẵn trong DB (người bán gỡ, hết hạn, đổi email…); trường hợp đặc biệt thì mã "khác" kèm ghi chú | — |
| 2.2 #5 | Email quản lý của Seller do Owner nhập ở `/sellers` (cụm 4); trang danh sách báo Seller nào chưa có | — |
| 1.1 chung, 1.3 chung, 2.3 #11, 2.5 | Owner gia hạn, mua lại, **mời lại** khách của Seller: không cần duyệt, khách chuyển sang Owner, **có báo** Seller cũ (chỉ thông báo, không cần Seller đồng ý; chốt 2026-12-16). Giữa các Seller thì phải gửi yêu cầu, Owner duyệt, có thông báo | — |
| 2.4 #13 | Ngưỡng Owner chốt 2026-12-09: một khách đổi email quá 3 lần thì cảnh báo Owner. Đếm cả chuỗi, không reset khi gia hạn, mỗi chuỗi một cảnh báo đang mở (tự chốt khi làm đợt 7, cần Owner xem lại; trước nằm ở `van-de.md` §1) | — |
| 2.4, mất kết nối | Chưa rõ email mới đã được mời chưa thì dừng, **không gỡ email cũ**, báo "chưa rõ kết quả, thử lại" | — |
| 2.5 #11, 8.4 #5 | Làm luôn trang Lịch sử bán hàng (`/history`) trong cụm 2 | Trước để bước 10 |
| 2.6 #5 | Seller tự kiểm tra khách của mình đã vào Team chưa | — |
| 4.2 #5, #6 | Bảng thông báo cho người dùng: Seller nhận báo được duyệt, bị từ chối, khách bị chuyển đi, yêu cầu hết hạn | — |
| 4.2 #8 | **Không có job.** Yêu cầu lưu hạn; đọc thấy quá hạn mà chưa duyệt thì coi là hết hạn | — |
| 4.2 #9 | Owner chọn 1 hoặc nhiều khách {email, Team} để chuyển cho một Seller | — |
| 5.1 #5, #9 | Bảng `member_events` thêm-only, gắn với khách (không gắn với lượt): mời mới, mời lại, gia hạn, mua lại, gỡ (cả dọn tự động, người làm là "Hệ thống"), đổi email, chuyển Team, đổi chủ, hủy ngày bảo lưu. Chỉ ghi việc đã xảy ra thật; lần thử thất bại chỉ nằm trong `audit_log`. Kết toán lấy sự kiện của khách sau lúc bán. Giữ `member_stints` riêng để tính số ngày đã ở | — |
| 5.4 | File kết toán có cột "Về sau" tóm tắt bằng chữ (ví dụ "Gỡ 04/01, mời lại 05/01", "Đổi email 2 lần"). Nội dung cột làm tới đâu chỉnh tới đó, miễn `member_events` ghi đủ | — |
| 2.4, 1.3 #3, 2.3 #3, 2.5 #7 | **Đổi email hoặc đổi Team = tạo khách mới {email, Team}, nối với khách cũ** (cột trỏ về member trước), mang theo **ngày giờ hết hạn** (không đổi sang số ngày, tránh lệch giờ) hoặc ngày bảo lưu, cùng chủ sở hữu. Khách cũ chuyển "Đã gỡ" (lý do "đổi email" hoặc "chuyển Team"); gỡ trên ChatGPT thất bại thì tự thành "Gỡ chưa xong". Không tạo lượt. Cột `members.email` không bao giờ đổi. Số lần đổi email trong chu kỳ đếm dọc theo chuỗi, tính từ lần gia hạn hoặc mua lại gần nhất (thay cột `email_changes_in_cycle`) | xlsx: đổi email trên cùng bản ghi |
| 4.2 #6, 8.4 #5 | Khách bị chuyển đi: Seller cũ vẫn thấy lịch sử **tới lúc chuyển** trong Lịch sử bán hàng (kèm dòng "đã chuyển cho người khác", không hiện người nhận), không thấy gì sau đó. Khách không còn trong danh sách Khách hàng của Seller cũ | — |
| 10.1 #2 | Admin xem mọi thứ như Owner, không bán (trừ bán thử). Kết toán vẫn theo xlsx: chỉ xem khi Owner duyệt | — |
| 10.1 #15 | Chỉ giới hạn thao tác **có gọi ChatGPT**. Seller/Admin: mời, mời lại, gia hạn có mời lại, mua lại có mời lại, đổi email, gỡ: mặc định **3 lần mỗi phút**, mỗi người, mỗi loại thao tác. Kiểm tra đã vào Team: **1 lần mỗi 5 phút** mỗi Team (như cụm 1). Thao tác chỉ đổi DB (gia hạn khách còn trong Team, mua lại khách còn trong Team, tra cứu) không giới hạn. Owner chỉnh trong Cài đặt, Owner không bị giới hạn | — |

**Quyết định sau review đợt 4 (chủ dự án chốt 2026-12-09):** các mục cũ của `van-de.md` §1–§4, §6.

1. **Gỡ thất bại nhiều lần (van-de §1 cũ):** không làm bộ đếm, giãn cách hay nút xử lý tay, để logic đơn giản. Mỗi lần gỡ vẫn thử tối đa 2 lần. Lúc mời mà gỡ bớt chỗ không được thì báo khách là Team đầy (`team_full_on_chatgpt`); tự chọn Team thì thử Team khác. Lượt dọn tự động vẫn thử lại như cũ.
2. **Server tắt hoặc sập giữa chừng (van-de §2 cũ):**
   - Tắt bình thường: dừng lịch dọn, không nhận job mới, chờ job đang chạy tối đa 30 giây rồi mới đóng ChatGPT và DB.
   - Sập đột xuất: job bị ghi "bị ngắt" khi khởi động lại, coi là không thành công. Lượt quét sau sửa trạng thái chỗ (đã gỡ mà DB chưa ghi thì khách thành "Mất chỗ", bấm Gỡ lại là xong).
   - Đã mời mà DB chưa ghi: lần bấm Mời lại mà ChatGPT báo "đã là thành viên" được ghi là khách (nhật ký còn dòng bắt đầu mà không có dòng kết quả, xử lý như "chưa rõ kết quả"). Chưa bấm lại thì dọn tự động gỡ như người lạ.
3. **Khách leo quyền đã gỡ (van-de §3 cũ):** Mời lại như khách thường. Hệ thống chưa có chức năng cấm khách; khi có thì khách bị cấm không Mời lại được.
4. **Một thao tác mỗi lúc trên một khách:** đang chạy Gỡ hoặc Mời lại thì người khác bấm Gỡ, Mời lại hay Hủy bảo lưu đều bị từ chối, báo thao tác gì đang chạy và đã chạy bao lâu. Chính người đó bấm lại đúng thao tác cũ thì nhận lại job đang chạy.
   - **Không bao giờ chặn vô hạn** (chốt 2026-12-09): chỉ xét job đang chạy thật trong backend, không đọc DB. Mọi chỗ có thể treo đều có giới hạn thời gian: ChatGPT (sẵn có), câu SQL 30 giây, chờ kết nối DB 10 giây, chờ khóa 20 phút. **Không tự bỏ chặn sau X phút**, vì bỏ chặn sẽ mở lại lỗi 6.1 và 6.4. Job khách chạy quá 30 phút (chỉ có thể do lỗi code) thì Owner nhận cảnh báo khẩn; khởi động lại backend là hết chặn.
5. **Lỗi review đợt 4 (van-de §6 cũ) và lỗi giao diện (van-de §4 cũ):** đã sửa, chi tiết ở `trien-khai/2026-12-09-cum-2.md` mục 2.2.
6. **Quét và dọn cùng một Team cùng lúc (van-de §2 cũ, chốt 2026-12-09):** giữ nguyên, không chặn. Hai job có thể cùng gỡ một người, lệnh thứ hai thừa (ChatGPT trả 404, hệ thống hiểu là đã gỡ). Thừa lệnh gọi không sao, miễn không hại hay hỏng dữ liệu.

## 3. Đã làm

### Docker (2026-12-12)

- Repo `g-shop-docker` (folder `docker/`): Dockerfile cho `backend`, `frontend`, `database`, `chatgpt-fake`, 3 file compose, lệnh `./stack.sh`. Cách dùng: `docker/README.md`.
- Công tắc trong `GPT-Shop-Web/.env`: `APP_ENV`, `CHATGPT_MODE`, `TOTP_SETUP_REQUIRED`, `MAIL_MODE` (`docker compose` chạy thẳng ở folder gốc). 3 tổ hợp chính: `dev` + `fake` (code hằng ngày), `prod` + `fake` (thử bản production với ChatGPT giả), `prod` + `real` (server thật). `dev` + `real` bị từ chối. `./stack.sh down` tắt app, giữ database; Adminer chạy trong Docker (bản dev).
- Backend: production được chạy `CHATGPT_MODE=fake` (Owner chốt 2026-12-12), có cảnh báo lúc khởi động; fake vẫn chỉ trỏ `127.0.0.1`. `fake:scenario` chặn theo `CHATGPT_MODE=fake` thay vì host DB.
- Đã chạy thử `dev` + `fake` và `prod` + `fake` bằng Playwright: đăng nhập Seller, danh sách khách, nút Kiểm tra gọi `chatgpt-fake`. `prod` + `real` mới kiểm tra cấu hình, chưa chạy.

### Cụm 2, đợt 8: Lịch sử bán hàng (2026-12-10)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.8, quyết định ở `pages/history.md`. Không có migration.

- Trang `/history` cho mọi vai trò: mọi thao tác trên khách (mời mới, mời lại, gia hạn, mua lại, đổi email, chuyển Team, gỡ, dọn tự động gỡ, chuyển quyền, hủy bảo lưu), lọc theo loại, email, Team, người bán, từ ngày đến ngày giờ Việt Nam (8.4 #5).
- Seller chỉ thấy việc xảy ra lúc khách còn là của mình. Khách chuyển đi: dòng cuối "Đã chuyển cho người khác", không tên người nhận (4.2 #6).
- Lịch sử sử dụng của một khách `/history/customers/[id]`: các email và Team của khách, mỗi lần ở Team một dòng (vào, rời, đã ở bao lâu, ai gỡ, lý do), mọi thao tác; với Seller cắt ở lúc chuyển đi (2.5 #11). Link "Lịch sử" ở mỗi dòng trang Khách hàng.
- Module backend `history` chỉ đọc `member_events`, `member_stints`.

### Cụm 2, đợt 7: Đổi email (2026-12-10)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.7. Migration 0017.

- Nút Đổi email ở `/customers` cho khách còn bán, chưa hết hạn. Email mới thành khách mới cùng Team, nối khách cũ, giữ đúng giờ hết hạn và người quản lý, không tạo lượt. Khách cũ thành "Đã gỡ" lý do "đổi email" (2.4 #1, #9).
- Mời email mới trước, được mới gỡ email cũ; gỡ email cũ lỗi thì "Gỡ chưa xong", báo Owner, dọn tự động gỡ lại. Chưa rõ email mới đã được mời chưa thì không đụng email cũ (2.4 #1, #5–#8).
- Email mới trùng, đã là khách của Team, đang do người khác quản lý, hoặc là email chủ Team: báo ngay, không gọi ChatGPT (2.4 #2, #3).
- Tối đa N lần mỗi chu kỳ hạn (Cài đặt, mặc định 2). Vượt thì Seller gửi yêu cầu, Owner duyệt ở `/requests` là hệ thống đổi luôn; Owner không bị giới hạn (2.4 #12).
- Team đầy: Seller thấy "Team đã đầy, liên hệ Owner"; Owner gỡ email cũ trước rồi mời email mới, không được thì mời lại email cũ, cả hai hỏng thì cảnh báo khẩn (2.4 #11, #15).
- Một khách đổi email quá 3 lần (cả chuỗi) thì cảnh báo Owner ở Tổng quan (2.4 #13).
- Hủy email nhắc hạn đang chờ của email cũ.

### Cụm 2, đợt 6: Yêu cầu chuyển quyền và thông báo (2026-12-09)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.6. Không có migration.

- Seller xin chuyển quyền một email: ở `/requests` hoặc từ kết quả tra cứu, kết quả mời ở `/invite`. Mỗi email 1 yêu cầu chờ; không ai khác quản lý thì không cần xin; Seller không thấy ai đang quản lý (4.2 #2, #3, #7).
- Trang `/requests`: Owner chọn chỗ rồi Đồng ý, hoặc Từ chối kèm lý do; Admin chỉ xem; Seller theo dõi và rút yêu cầu của mình. Tab Đang chờ / Đã xử lý (4.2 #4–#6).
- Đồng ý: khách sang người xin trong một transaction, kèm các dòng cũ hơn của khách đó; `member_events` `owner_changed` gắn yêu cầu; lượt cũ giữ cho người bán cũ (4.2 #6).
- Quá 7 ngày: tự hủy khi có người đọc yêu cầu hoặc thông báo, không có job (4.2 #8).
- Owner chuyển trực tiếp nhiều khách cho một Seller (hoặc cho mình) ở `/customers` (4.2 #9).
- Chuông thông báo ở đầu sidebar: số chưa đọc, danh sách, đánh dấu đã đọc. Seller nhận: được duyệt, bị từ chối, tự hủy, được chuyển khách, bị chuyển khách đi (không ghi người nhận).
- Không chuyển khi khách đang có Gỡ, Mời lại, Gia hạn, Mua lại; người xin bị khóa thì không đồng ý được.

### Cụm 2, đợt 5: Gia hạn và Mua lại (2026-12-09)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.5.

- Nút Gia hạn (khách còn hạn, không thời hạn, hoặc đã gỡ còn bảo lưu) và Mua lại (khách hết hạn, hoặc đã gỡ hết bảo lưu) ở `/customers`. Chọn 30 / 365 ngày hoặc tự nhập 1–3650, xem trước hạn mới (2.3, 1.3).
- Khách còn trong Team: chỉ đổi hạn, không gọi ChatGPT, không tính giới hạn bấm. Gia hạn = hạn cũ + số ngày; Mua lại = lúc bấm + số ngày (2.3 #1, #12; 1.3 #1).
- Khách đã gỡ: mời lại vào Team cũ, đầy thì Team khác (member mới nối member cũ), hoặc Team người bán chọn. Gia hạn = lúc bấm + bảo lưu + số ngày (2.3 #2–#3; 1.3 #2–#3). Khách còn bán mà không thấy trên ChatGPT thì mời lại vào Team cũ trước.
- Một lượt `renew` / `rebuy` cho người bấm, chỉ khi xong; bấm 2 lần hoặc gửi lại chỉ 1 lượt (1.3 #4–#5, 2.3 #5, #10). Bấm nhầm nút thì báo nút đúng (2.3 #7). Owner bán khách của Seller thì khách chuyển sang Owner, không báo Seller. Admin bán thử là lượt thử nghiệm.
- Hủy email nhắc hạn đang chờ theo hạn cũ (2.3 #9). Migration 0016: thêm 2 loại job.

### Cụm 2, đợt 4: Gỡ và Mời lại (2026-12-09)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.4.

- Gỡ từ `/customers` (có xác nhận, chạy nền): gỡ user hoặc hủy lời mời; không thấy trên ChatGPT thì chỉ ghi "Đã gỡ" sau khi đọc đủ 2 danh sách. Gỡ trước hạn thì bảo lưu phần còn lại. ChatGPT từ chối thì khách giữ nguyên; không rõ kết quả (backend sập giữa chừng, ChatGPT không trả lời) thì màn hình nói "chưa rõ", khách vẫn ghi đang bán, bấm Gỡ lại không bị trùng (2.5 #1–#5, cum-2 mục 2.2–2.3).
- Mời lại: hạn = lúc bấm + ngày bảo lưu, không tính lượt; Team cũ đầy thì sang Team khác thành member mới nối member cũ (2.5 #6–#8). Mời lại cả khách còn hạn mà lời mời đã mất.
- Owner hủy ngày bảo lưu, bắt buộc lý do (2.5 #10). Owner mời lại khách của Seller thì khách chuyển sang Owner, kể cả các dòng cũ hơn của khách (dòng ở Team cũ); Gia hạn, Mua lại cũng vậy (sửa 2026-12-09).
- Seller chỉ thao tác khách của mình; Admin chỉ khi được bật bán thử. Giới hạn 3 lần mỗi phút.
- Migration 0014: thêm 2 loại job. Trước đợt này đã sửa 4 lỗi review của đợt 2.
- Sau review đợt 4 (mục 11): một thao tác mỗi lúc trên một khách; tắt server chờ job xong; lời mời dở dang khi sập được nhận lại; nút Mời lại ẩn khi khách đã có dòng kế tiếp; hộp Mời lại không liệt kê Team tạm dừng; sửa "Đã lưu." ở Cài đặt và id của Dialog.

### Cụm 2, đợt 3: Danh sách khách hàng (2026-12-09)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.3.

- Trang `/customers`: phân trang ở backend, nhãn hạn theo mốc trong Cài đặt, lọc theo email, Team, người bán, đã vào hay chưa, nhóm hạn dùng. Seller chỉ thấy khách của mình, Admin chỉ xem (2.1, 10.1 #2).
- COPY EMAIL, COPY NỘI DUNG; Owner soạn mẫu ở Cài đặt (2.2 #1–4).
- Kiểm tra đã vào Team từ từng dòng, Seller tự kiểm tra khách của mình (2.6 #5).
- Xuất Excel: Owner, Seller khi được bật (2.1 #8). Hai danh sách dưới trang Mời (2.1 #7).
- Không có migration mới.

### Cụm 2, đợt 2: Mời và tra cứu (2026-12-09)

Chi tiết: `trien-khai/2026-12-09-cum-2.md` mục 3.2.

- Trang `/invite`: tra cứu email (chỉ đọc DB), mời 1–20 email chạy nền, tự chọn Team hoặc chọn sẵn, gói 30/365/tự nhập, kết quả từng email. Luật 1.1 #3–#7, #10, #11, #13, #14.
- ChatGPT báo đầy mà DB còn chỗ: gỡ ngay 1 người chiếm chỗ, mời khách, rồi dọn cả Team ở nền.
- "Đã là thành viên" chỉ được ghi nhận khi hệ thống từng gửi lời mời mà chưa rõ kết quả; không thì là người lạ.
- Trang `/sellers/setting`: Owner bật bán thử 24 giờ cho Admin, quyền xuất Excel cho Seller.
- Migration `0013` (job `invite_batch`).

### Cụm 2, đợt 1: nền (2026-12-09)

Chi tiết và tiến độ các đợt: `trien-khai/2026-12-09-cum-2.md`.

- Migration `0012`: `member_events`, `members.previous_member_id`, `removed_reasons`, `user_grants` (thay 3 cột quyền trong `users`), `approval_requests`, `user_notifications`, mốc "sắp hết hạn" và mẫu COPY trong `app_settings`, 5 loại cảnh báo Owner mới.
- Giới hạn bấm thao tác gọi ChatGPT cho Seller/Admin (`shared/ratelimit`), chưa có thao tác nào dùng (bắt đầu từ đợt 2).
- Module `grants` (kiểm tra quyền theo user), module `notifications` (API xem, đánh dấu đã đọc).
- Bị từ chối quyền thì có cảnh báo `permission_denied` cho Owner (10.1 #14).
- Dọn tự động gỡ khách hết hạn có ghi `member_events`.
- Trang Cài đặt: giới hạn thao tác, mục "Kinh doanh" (mốc sắp hết hạn). Tổng quan hiện được 5 loại cảnh báo mới.
- Sửa lỗi cụm 1: dọn tự động xoay vòng Team theo thứ tự chữ của id (`'109'` trước `'46'`), nay theo số.

### Cụm 1: Kiểm tra, đối chiếu, dọn tự động (2026-12-08)

Backend: module `seats` (đối chiếu, kiểm tra email, dọn tự động), `settings`, `alerts`; route xem job `GET /jobs/v1/jobs/:jobId`; migration `0011` (`stranger_sightings`, `owner_alerts`, trạng thái bị chặn, lý do tự tạm dừng Team). Frontend: tab "Đối chiếu ChatGPT" và "Người ngoài hệ thống" ở trang Team, trang Cài đặt, cảnh báo ở Tổng quan.

Quyết định khi làm:
- **Leo quyền** (7.1 #3): ai có quyền owner/admin trên ChatGPT đều bị gỡ khỏi Team, **kể cả khách đang trả tiền** (chủ dự án chốt). Chỉ Gmail owner chỉ định và email miễn trừ được giữ. Khách bị gỡ vẫn ở trạng thái "đã mời", hiện nhãn "Mất chỗ". Gỡ không được (Owner chốt 2026-12-08):
  - ChatGPT từ chối gỡ đúng người đó (403, lỗi 4xx khác, hoặc 404 mà danh sách vẫn còn người đó): Team tự tạm dừng, cảnh báo khẩn (7.1 #4).
  - Lỗi kết nối hoặc lỗi cả Team (proxy, mạng, timeout, 5xx, giới hạn tốc độ, token, bị chặn): Team vẫn chạy, cảnh báo khẩn "Chưa gỡ được… lượt sau thử lại"; lượt đó dừng, lượt sau thử lại.
- **Đối chiếu** chỉ gỡ người leo quyền; khách hết hạn, người lạ, "gỡ chưa xong" chỉ được liệt kê. Gỡ những người này là việc của dọn tự động hoặc "Dọn ngay".
- Đối chiếu và kiểm tra email từ chối Team đang tạm dừng. "Dọn ngay" chạy cả khi Team tạm dừng hoặc dọn tự động đang tắt (7.1 #14); lượt tự động thì bỏ qua Team tạm dừng.
- Giới hạn bấm (2.6 #6): Admin mỗi Team 1 lần trong N phút (Owner chỉnh, mặc định 5; 0 = không giới hạn); kiểm tra email tính riêng từng email. Owner không bị giới hạn. Bị giới hạn thì hiện lại kết quả lần trước kèm giờ.
- Cảnh báo lưu ở `owner_alerts`; cùng một việc lặp lại thì cộng số lần, không tạo dòng mới. Owner và Admin xem; chỉ Owner bấm "Đã xem".
- Bị Cloudflare chặn: lưu `chatgpt_blocked_until` (6 giờ), dọn tự động nghỉ tới lúc đó; bấm tay (đối chiếu, kiểm tra email, "Dọn ngay") vẫn gọi được, vì đó là Admin tự quyết (Owner chốt 2026-12-08).
- Bấm "Tạm dừng" khi lượt dọn tự động của Team đó đang chạy: lượt đó vẫn dọn hết, lượt sau mới bỏ qua Team (Owner chốt 2026-12-08).
- Team đã ngừng dùng bị bỏ qua ở mọi chỗ: danh sách Team, dọn tự động, lưu kết quả quét, cảnh báo ở Tổng quan, script dữ liệu giả.
- **Danh sách dài phải phân trang ở backend** (Owner chốt 2026-12-08): 50 dòng một trang, `?page=`, trả kèm tổng số (`contract/paging.ts`, giao diện dùng `modules/ui/components/Pager`: ô số trang 1 2 3 … kèm ‹ Trước / Sau ›, căn giữa, trang đang xem viền xanh dương nhạt; luôn hiện trang đầu, trang cuối và hai trang kề trang đang xem). Đã áp dụng:
  - Tab Thành viên: lọc, đếm theo nhãn và phân trang bằng SQL (`GET /teams/v1/teams/:teamId/members`); Xuất Excel lấy đủ mọi dòng đang lọc (`…/members/export`, chỉ Owner, tối đa 20.000 dòng).
  - Tab Người ngoài hệ thống (`…/strangers`).
  - Cảnh báo ở Tổng quan (`GET /alerts/v1/alerts?page=`).
  - Trang làm sau có danh sách khách (Khách hàng, Lịch sử bán hàng, Nhật ký, Yêu cầu, Kết toán) cũng làm theo cách này ngay từ đầu.
- Dọn tự động nghỉ 8–15 giây giữa hai lần gỡ **trước khi** lấy khóa email, rồi mới đọc lại DB và gọi ChatGPT: không ai phải chờ khóa trong lúc nghỉ, và lần đọc lại là việc cuối cùng trước khi gỡ.
- Số chỗ đã dùng chỉ tính chỗ hợp lệ: khách hệ thống đã mời (`sale_status = 'invited'`) và không ở trạng thái sai quyền. Khách gỡ chưa xong, khách đang leo quyền và người lạ không được tính, vì đó là chỗ không hợp lệ (quyết định của Owner 2026-12-08). Khách "Mất chỗ" vẫn được tính, vì shop còn nợ khách chỗ đó.
- Lần quét thấy nhiều người hơn số chỗ hợp lệ thì cảnh báo "Lệch số chỗ" và hiện "ChatGPT: N" cạnh số chỗ, nhưng không cộng vào số chỗ (3.1 #13).

### Nền tảng

- **Đăng nhập** (backend module `auth`, frontend module `auth`): argon2id; sai tên hay sai mật khẩu đều trả một câu; so hash giả khi không có tài khoản để không lộ qua thời gian; 5 lần sai (mật khẩu hoặc mã) trong 15 phút theo IP **hoặc** theo tài khoản thì khóa 15 phút; tài khoản bị khóa không vào được. Ghi `login_events`.
- **Đăng nhập 2 bước** (cụm 4): có Google Authenticator thì bước 2 nhập mã hoặc mã dự phòng (vé 5 phút). Tài khoản mới / bị đặt lại mật khẩu phải đổi mật khẩu ở `/setup`; Owner, Admin chưa cài 2 bước phải cài ở đó. Owner mất cả điện thoại lẫn mã dự phòng: `npm run user:reset-totp` trên máy chủ (`.standards/server.md` mục 9).
- **Phiên**: lưu trong bảng `sessions`, frontend hỏi backend mỗi request; đăng xuất, đăng xuất mọi nơi (`logoutAll`).
- **Vai trò** `owner`, `admin`, `seller` trong `users`. Owner tạo Admin, Seller ở `/sellers`; `backend npm run user:create` chỉ để tạo Owner đầu tiên trên máy chủ mới.
- **Khung app**: thanh bên theo vai trò (`frontend/modules/shell/nav.ts`), trang chưa làm hiện "Sắp có" và danh sách sẽ có.
- **Dữ liệu giả**: `fake:import` (lấy hình dạng từ DB cũ, đã che), `fake:scenario` (2 Team × 20 khách khớp với `chatgpt-fake`).

### Team (xlsx 3.1, một phần 2.1, 2.6)

Chi tiết và quyết định: `pages/teams.md`.

- Danh sách Team: chỗ đã dùng / tối đa, trạng thái, số ngày còn lại của token (đọc từ chính token), cảnh báo token còn ≤ 2 ngày.
- Thêm, sửa (để trống token thì giữ cũ), tạm dừng / bật lại, ngừng dùng. Trùng mã tài khoản thì báo lỗi, kể cả Team đã ngừng dùng. Gmail owner bắt buộc; chỉ Owner đổi (backend chặn Admin).
- Token mã hóa AES-256-GCM bằng `TOKEN_ENCRYPTION_KEY`, màn hình chỉ hiện 6 ký tự cuối.
- Email miễn trừ theo Team: thêm, bỏ.
- Thành viên của Team: một nhãn trạng thái mỗi dòng, giờ kiểm tra gần nhất, bộ lọc trên URL, Owner lọc theo người bán và xuất CSV.
- **Quyết định 2026-12-08**: trạng thái member tách thành `sale_status` (`invited` / `removed`) và `seat_state` (ChatGPT thấy gì). Thay 5 trạng thái của xlsx 3.1. Xem migration `0007` và `pages/teams.md`.

## 4. Chưa làm: mô tả để triển khai

### 4.1 Adapter ChatGPT (nền)

> Chi tiết đợt làm adapter, job nền và nhật ký (2026-12-08): `trien-khai/2026-12-08-chatgpt-va-nhat-ky.md`.

Đọc trước: `claude-docs/06-chatgpt-integration.md` (§0, §3, §5, §7, §9 là bắt buộc), `chatgpt-fake/README.md`.

- Đặt trong backend (module riêng hoặc `shared/chatgpt`), một hàm gửi request duy nhất cho mọi lệnh.
- 5 endpoint: liệt kê users, liệt kê invites, mời, gỡ user, hủy invite. Chỉ mời với `standard-user`; chặn ở tầng này, không chỉ ở UI.
- **Hàng chờ theo Team**: mọi request tới một Team đi tuần tự, có giãn cách. Lệnh bấm tay và dọn tự động đi chung hàng chờ.
- **Khóa theo (Team, email)** cho mọi thao tác thay đổi.
- Retry khi 429; timeout riêng cho lệnh gỡ; phân loại lỗi theo bảng §7 (token hết hạn, workspace bị khóa, Cloudflare chặn, không tìm thấy…).
- **Lỗi hoặc thiếu trang ≠ danh sách rỗng.** Quét không đủ thì trả lỗi, người gọi không được kết luận gì.
- Timeout hoặc mất kết nối sau lệnh mời/gỡ: không đoán, phải đọc lại danh sách để xác nhận.
- Luôn đi qua proxy; proxy lỗi thì dừng, không gọi thẳng.
- **Môi trường (chốt 2026-12-08)**: local dùng `chatgpt-fake`, ChatGPT thật chỉ ở production. Cấu hình `CHATGPT_MODE`, `CHATGPT_BASE_URL`, `CHATGPT_PROXY_URL` đã có và đã được kiểm tra lúc khởi động (`backend/src/shared/config.ts`). Adapter đọc các giá trị này, không tự chọn URL.
- Cấu hình đã thêm (2026-12-08): `CHATGPT_MIN_INTERVAL_MS`, `CHATGPT_MAX_429_RETRIES`, `CHATGPT_TIMEOUT_MS`, `CHATGPT_DELETE_TIMEOUT_MS`, `CHATGPT_PAGE_MIN/MAX_LIMIT`, `CHATGPT_PAGE_REST_MIN/MAX_MS`, `CHATGPT_CLIENT_BUILD_NUMBER/VERSION`. Giá trị mặc định lấy từ bản cũ (`12-ha-tang` §3.4). Chế độ `real` bắt buộc giãn cách ≥ 250 ms và nghỉ giữa trang ≥ 8 giây.

**Tiến độ:**

| Bước | Nội dung | Trạng thái |
|---|---|---|
| 1 | Cấu hình, đọc proxy, `ChatGptError` (phân loại theo §7), transport: header, timeout, retry 429, proxy qua `undici.ProxyAgent`, nhận ra Cloudflare | **Xong** 2026-12-08, có test (kể cả test chứng minh request đi qua proxy), đã chạy thử với `chatgpt-fake` ở chế độ header nghiêm |
| 2 | Parse (06 §4), quét đủ trang users/invites, `findUsers`; hàng chờ theo Team, khóa (Team, email), khóa giữ chỗ; client gom tất cả (`makeChatGpt`); bảng `chatgpt_jobs` (migration 0008) và module `jobs` | **Xong** 2026-12-08, có test; đã chạy thử job quét Team giả 01 với DB local và `chatgpt-fake` (header nghiêm, hẹn lỗi `short_page`) |
| 3 | Lệnh mời, gỡ user, hủy invite với kết quả có kiểu; kiểm tra lại sau timeout; test với `/__fake/faults` | **Xong** 2026-12-08: `operations.ts`, test đơn vị và `chatgpt-fake.test.ts` (14 kịch bản với server giả, chạy khi đặt `CHATGPT_FAKE_URL`) |

Quyết định khi làm bước 1 (2026-12-08):
- Adapter ở `backend/src/shared/chatgpt/`, không ghi DB. Có lỗi Cloudflare thì gọi hook `onBlocked` để nơi khác tạm dừng dọn tự động.
- Lệnh mời ghi cứng `role: standard-user` trong transport; không có tham số role.
- Proxy đọc lại ở mỗi request (để 3.3 đổi proxy không cần restart). Proxy sai định dạng hoặc thiếu khi bắt buộc thì không gọi, không bao giờ gọi thẳng.
- `Retry-After` dài hơn 60 giây thì không chờ, trả lỗi `rate_limited` kèm `retryAfterMs`.
- Response 2xx không phải JSON là `malformed`, không coi là rỗng.

Quyết định khi làm bước 2 (2026-12-08):
- **Job chạy nền lưu trong bảng `chatgpt_jobs`** (chủ dự án chốt). Mỗi (Team, loại, `dedupe_key`) chỉ một job đang chạy, bấm lặp nhận lại job cũ. Khởi động lại thì job dở thành `interrupted`.
- Dọn tự động chạy cùng process với API, dùng chung hàng chờ và khóa trong RAM. Chỉ chạy **một** process backend.
- Quét chặt hơn 06 §5.1: `total` đổi giữa các trang, cùng id xuất hiện 2 lần, hay số dòng khác `total` đều là lỗi `incomplete`. Trang ngắn giữa chừng thì hỏi tiếp từ chỗ dừng.
- Nghỉ giữa các trang nằm ngoài hàng chờ: thao tác bấm tay chen được vào giữa 2 trang của một lượt quét.
- Adapter không ghi DB. Đồng bộ `chatgpt_member_id` làm qua `onPage` ở module members.

Quyết định khi làm bước 3 (2026-12-08):
- **Gỡ không dùng `chatgpt_member_id` đã lưu.** Khác 06 §6.4: trước khi gỡ luôn tra lại email (quét invites rồi users), để biết quyền hiện tại (không gỡ owner/admin, trừ khi người gọi gỡ người leo quyền: `allowElevated`) và không xóa nhầm bằng id cũ. Dọn tự động truyền user vừa quét (`seen`) nên không quét lại. `chatgpt_member_id` vẫn lưu để hiển thị và đối chiếu.
- Tra email quét **invites trước, users sau**: lời mời được chấp nhận giữa 2 lần đọc sẽ hiện "Đã vào", không bao giờ thành "Không có".
- Timeout, mất kết nối và **cả 5xx** sau lệnh ghi đều đọc lại rồi mới kết luận. Lệnh mời không bao giờ gửi lại tự động; lệnh gỡ chỉ gửi lại sau khi đọc lại vẫn thấy người đó (tối đa 2 vòng).
- 404 khi gỡ mà đọc lại không thấy: kết quả `absent` (người đó đã tự rời hoặc lời mời hết hạn), không ghi là "do mình gỡ".
- Response 2xx của lệnh mời không nhắc tới email: không tin, đọc lại.
- Gmail owner và email miễn trừ do nơi gọi chặn; adapter chỉ tự chặn quyền owner/admin trên ChatGPT.
- Ghi chú `chatgpt-fake`: hẹn `drop` không kèm preset thì luôn thay đổi dữ liệu, bỏ qua `applyChange: false` (`src/chatgpt/routes.ts` dòng 110). Muốn "mất kết nối mà chưa làm" thì kèm một preset.

Việc nợ khi tính năng đầu tiên dùng adapter: ~~tạo client và job runner trong `main.ts`, gọi `recover()` lúc khởi động; route xem job có lọc theo vai trò; khóa `pg_try_advisory_lock` lúc khởi động~~ (xong ở cụm 1). Còn: dọn job cũ (chưa có hạn giữ).
- Test bằng control API `/__fake/faults` của server giả: 429 giữa lượt quét, trang thiếu, timeout nhưng thật ra đã làm, 503 gỡ dở, token chết, Cloudflare.

### 4.2 Ghi nhật ký thao tác (xlsx 8.1, 8.5)

- Bảng `audit_log` đã có (hash chain, chỉ ghi thêm). Cần hàm dùng chung trong backend.
- Mỗi dòng: tài khoản, vai trò, giờ, IP, thiết bị, thao tác, đối tượng, giá trị trước và sau, kết quả, lý do lỗi. Ghi cả thao tác thất bại và bị từ chối quyền (đánh dấu đỏ).
- Ghi "đang làm" **trước** khi gọi ChatGPT; không ghi được thì không gọi. ChatGPT làm xong mà ghi kết quả lỗi thì vẫn lưu dữ liệu, ghi bù, báo Owner.
- Thao tác nhiều bước hoặc hàng loạt: một mã thao tác, một dòng tổng, các dòng con.
- Không bao giờ ghi giá trị token, mật khẩu proxy, mã Gmail: chỉ ghi "đã thay đổi".
- Tách 2 loại (sheet 12 #7): `access_log` cho xem/tra cứu (không hash chain), `audit_log` cho thao tác có thay đổi.

**Trạng thái (2026-12-08): phần ghi xong.** Cách dùng: `backend/README.md` mục "Nhật ký", quy tắc: `.standards/backend.md` §6.

Quyết định:
- **Hash chain do trigger trong DB tính** (migration 0009), app không tính. Thứ tự nối là cột `chain_seq` gán trong khóa, không phải `id`; thiếu `chain_seq` nghĩa là có dòng bị xóa. Xóa các dòng mới nhất chỉ phát hiện được khi so với hash đã gửi ra ngoài (`verify(latest)`).
- `audit_log` chỉ thêm, nên một thao tác nhiều bước là nhiều dòng chung `operation_id`: dòng `pending` → các dòng con → dòng kết quả, đều trỏ `parent_id` về dòng `pending`. **Thay ngày 2026-12-15 (migration 0023):** cây `root` → `step` (→ `result` của bước) → `result`, cột `row_kind`, `trace_id`, `job_id`; xem `pages/logs.md`.
- Ghi bù: dòng kết quả không ghi được thì giữ trong bộ nhớ, ghi đầy đủ vào log process, thử lại mỗi 30 giây, theo đúng thứ tự. Trong lúc còn dòng chờ, `begin` không cho bắt đầu thao tác ChatGPT mới.
- Dòng bị DB từ chối vì dữ liệu sai (ví dụ team id không tồn tại) được ghi lại một lần, chuyển các id vào `metadata.unlinked`, để không kẹt hàng chờ.
- `access_log` ghi **mọi** request (kể cả chưa đăng nhập), không chỉ các lệnh xem; chi tiết nghiệp vụ nằm ở `audit_log`. **Đổi ngày 2026-12-15 (Owner):** 4 route trang tự gửi định kỳ (kiểm tra phiên, đếm thông báo, theo dõi job, mốc thay đổi danh sách khách) không ghi, trừ khi lỗi; xem `pages/logs.md` mục Quyết định.
- Module teams: `TEAM_CREATED`, `TEAM_UPDATED` (cũ → mới, token chỉ ghi `[changed]`), `TEAM_PAUSED`, `TEAM_RESUMED`, `TEAM_RETIRED`, `TEAM_EXEMPTION_ADDED`, `TEAM_EXEMPTION_REMOVED`; thất bại ghi `error` kèm mã lỗi.

Còn lại (làm cùng 8.4, 8.5, 9.1): trang xem / lọc / truy vết / xuất; hằng ngày gửi `chain_seq` + `hash` mới nhất ra ngoài và chạy `verify`; báo Owner khi còn dòng chờ ghi bù hoặc khi có `denied` (hiện mới có hook `onBacklog`); hạn giữ `access_log`.

### 4.3 Mời thành viên (xlsx 1.1–1.3, 2.2) — trang `/invite`

- Mời 1 hoặc nhiều email; chuẩn hóa chữ thường, bỏ khoảng trắng, bỏ trùng; xử lý lần lượt, mỗi email một kết quả.
- Chọn Team hoặc để hệ thống chọn Team hoạt động đầu tiên còn chỗ và chưa có email.
- Gói 30, 365 hoặc tự nhập 1–3650 ngày; trên 365 phải xác nhận lại. Hạn = lúc bấm + N×24h.
- Mời thành công = +1 lượt `sales` loại `new_invite`, tính ngay lúc gửi được lời mời. Người bấm là chủ sở hữu member.
- Chống trùng: `idempotency_key` của `sales`; bấm 2 lần hay retry chỉ 1 lượt.
- Không bao giờ vượt `max_slots`; hai người cùng mời vào chỗ cuối thì người sau sang Team khác hoặc nhận "Team đã đầy". Số chỗ = số chỗ hợp lệ hệ thống đếm, không cộng người lạ, khách leo quyền hay khách gỡ chưa xong (3.1 #13). Nếu ChatGPT báo hết chỗ thì báo lỗi mời như thường.
- **Đã chốt 2026-12-08:** bỏ "Đang xác nhận" (1.1 #9). Xem mục 2.1, quyết định 1. **Sửa 2026-12-09:** đọc lại cũng lỗi thì không lưu gì, báo "Chưa rõ kết quả, bấm Mời lại".
- Quyền sở hữu khách: email từng là khách của người khác (hết hạn hoặc đã gỡ) thì Seller không mời được, kể cả vào Team khác, cho tới khi Owner duyệt chuyển quyền (1.1 #6). Email đang còn hạn ở Seller khác thì vẫn mời được vào Team khác (1.1 #5).
- Tra cứu email (1.2): chỉ đọc DB, không gọi ChatGPT. Seller chỉ thấy "Email đang có người quản lý", không thấy Team hay tên Seller khác.
- Mua lại (1.3): khách đã hết hạn; +1 lượt `rebuy`; còn trong Team thì chỉ đổi hạn, đã gỡ thì mời lại (Team cũ hoặc Team khác).
- Admin chỉ mời được khi Owner bật bán thử (`users` có cột thời hạn), lượt `is_test = true`, không tính kết toán.
- Có người cố gửi quyền owner/admin: từ chối, không gọi ChatGPT, cảnh báo khẩn.
- Dưới khu mời: khách sắp hết hạn và khách vừa bị dọn hôm nay, kèm COPY EMAIL / COPY NỘI DUNG (mẫu do Owner soạn).

### 4.4 Quản lý member (xlsx 2.1–2.6) — trang `/customers`, trang Team

- **Nhãn hạn** (2.1): Còn hạn (xanh) / Sắp hết hạn ≤ 7 ngày, Owner chỉnh mốc (cam) / Hết hạn (đỏ, nút Mua lại) / Đã gỡ (xám, kèm lý do, số ngày bảo lưu và nút Mời lại) / Không thời hạn (dữ liệu cũ, không bao giờ bị gỡ vì hết hạn).
- **Gia hạn** (2.3): chỉ khách còn hạn. Còn trong Team: hạn mới = hạn cũ + N. Đã bị gỡ sớm: mời lại, hạn = lúc mời lại + ngày bảo lưu + N. +1 lượt `renew`, số ngày lượt = N (không gồm bảo lưu). Đọc hạn tại lúc bấm; đã quá hạn thì báo dùng Mua lại. Hủy email nhắc hạn đang chờ theo hạn cũ. Xong ở cụm 2 đợt 5 (cùng Mua lại 1.3), xem mục 3.
- **Gỡ** (2.5): có xác nhận. Đã vào Team thì gỡ user, chưa nhận lời mời thì hủy invite. Không thấy trên ChatGPT thì chỉ kết luận "Đã gỡ" sau khi quét **đủ** cả users và invites. Gỡ trước hạn thì lưu `reserved_seconds` = hạn − lúc gỡ. Mỗi lần ở trong Team là một dòng `member_stints`.
- **Mời lại**: dùng ngày bảo lưu, không tạo lượt. Owner hủy ngày bảo lưu được (bắt buộc lý do).
- **Đổi email** (2.4): **đã làm** ở cụm 2 đợt 7 (mục 3). Số lần mỗi chu kỳ đếm dọc chuỗi `previous_member_id` từ lần bán, gia hạn hoặc mua lại gần nhất (không có cột `email_changes_in_cycle`); giới hạn ở `app_settings.max_email_changes`.
- **Kiểm tra đã vào Team** (2.6): chỉ `/users` chứng minh "Đã vào". Quét không đủ thì "Chưa kiểm tra được". Seller/Admin mỗi Team tối đa 1 lần / 5 phút (Owner chỉnh), Owner không giới hạn. Cập nhật `seat_state`, `seat_checked_at`, lưu `chatgpt_member_id`.
- Seller chỉ thấy và thao tác member của mình: **lọc ở backend**.

### 4.5 Team: phần còn lại (xlsx 3.1, 3.2, 3.3)

- ~~Kiểm tra email, đối chiếu (3.2)~~: xong ở cụm 1. Còn: cập nhật `seat_state` ngay sau lệnh mời và gỡ (cụm 2).
- Gửi email cho Owner khi token còn ≤ 2 ngày.
- **Proxy** (3.3), đặt ở trang Cài đặt: chỉ Owner đổi, phải nhập mã TOTP, thử kết nối trước khi áp dụng, không cần khởi động lại. Thao tác đang chạy làm nốt bằng proxy cũ. Mật khẩu proxy che và mã hóa. Bị chặn thì trạng thái "Bị chặn", dọn tự động dừng 6 giờ. Admin chỉ xem trạng thái.

### 4.6 Seller và chuyển quyền (xlsx 4.1, 4.2) — trang `/sellers`, `/requests`

- Chỉ Owner tạo, khóa Seller, đặt lại mật khẩu, tạo Admin. **Không đổi vai trò** (Owner chốt 2026-12-11): cần vai trò khác thì tạo tài khoản mới. Không xóa Seller đã có dữ liệu, chỉ khóa. Khóa thì đăng xuất mọi phiên.
- Đặt lại mật khẩu: đăng xuất mọi nơi, bắt đổi mật khẩu lần đăng nhập sau (`must_change_password`).
- Owner bật bán thử cho Admin 24 giờ.
- Chuyển quyền: **đã làm** ở cụm 2 đợt 6 (mục 3). Bảng `approval_requests` (migration 0012) dùng chung cho đổi email quá số lần (đã làm ở đợt 7) và Admin xin xem kết toán.

### 4.7 Kết toán (xlsx 5.1–5.5) — trang `/settlements`

- Tính theo **tổng số ngày đã bán**, kèm số lượt. Chỉ đọc `sales` và `sale_adjustments`, không bao giờ đếm từ `members`.
- Số ngày cố định lúc bán; sai thì Owner tạo dòng điều chỉnh (bắt buộc lý do). Lượt gốc đã chốt kỳ thì điều chỉnh vào kỳ đóng kế tiếp.
- Đóng kỳ theo từng Seller, chỉ Owner; chốt đúng danh sách đã hiện trên màn hình xác nhận, làm trong một transaction. Mã kỳ `<tên đăng nhập>_KetToan_KY0001`, mỗi người bán đếm riêng từ KY0001 (chốt 2026-12-16, migration 0024). Bấm 2 lần chỉ lần đầu thành công.
- Mở lại chỉ kỳ gần nhất, chưa thanh toán, bắt buộc lý do; kỳ chuyển "Đã hủy do mở lại" và không còn lượt. Đánh dấu / bỏ đánh dấu "Đã thanh toán".
- Thống kê theo tháng (giờ Việt Nam, cả số ngày của lượt tính vào tháng bán). Owner có dòng riêng như một Seller.
- Xuất Excel kỳ (tên file = mã kỳ, ví dụ `fakeseller01_KetToan_KY0001.xlsx`), kỳ đang mở ghi "TẠM TÍNH". Seller xuất khi Owner bật. Admin xem 24 giờ khi Owner duyệt, chỉ xem.
- Dữ liệu cũ: chỉ khôi phục lượt có lịch sử rõ ràng (5.5).

### 4.8 Email nhắc hạn (xlsx 6.1) — trang `/email-reminders`

- Gmail của shop qua SMTP với mật khẩu ứng dụng (chốt 2026-12-16, thay cho OAuth2), Owner hoặc Admin kết nối trên web. Mốc mặc định 7 và 2 ngày, tối đa 4 mốc; quét 0h, gửi từ 8h (giờ Việt Nam); tối đa 500 email/ngày, gửi giãn cách.
- Mỗi member × mỗi mốc × mỗi hạn chỉ 1 email (`email_queue.dedupe_key`). Gia hạn, gỡ, đổi email thì bỏ email đang chờ. Không gửi cho khách đã quá hạn.
- Lỗi thì thử lại sau 15 phút, tối đa 3 lần. Chỉ Owner soạn mẫu. Có gửi thử, quét thủ công, hàng chờ, thống kê.

### 4.9 Dọn tự động (xlsx 7.1, 8.3)

> **Xong ở cụm 1** (mục 3). Phần dưới giữ làm quy tắc.

- Mỗi lượt **một Team**, xoay vòng; chu kỳ 10 phút – 24 giờ, bật/tắt trong DB (`app_settings`), không để công tắc ở `.env`.
- Thứ tự trong một lượt: quét đủ thành viên **và lời mời** → gỡ người leo quyền trước → khách hết hạn → người lạ (gỡ hoặc hủy lời mời). Quét thiếu thì bỏ cả lượt. Quy tắc đầy đủ: mục 2.1, quyết định 2.
- Không bao giờ gỡ Gmail owner chỉ định và email miễn trừ. Gmail owner mất quyền hoặc vắng mặt thì tạm dừng Team, cảnh báo, không gỡ ai.
- Đọc lại DB trong khóa (Team, email) ngay trước khi gỡ hoặc hủy. Khách hết hạn chưa nhận lời mời thì hủy lời mời. Các lần gỡ / hủy cách nhau 8–15 giây.
- Bị Cloudflare chặn: dừng 6 giờ, cảnh báo. Chế độ "chỉ báo, không gỡ người lạ" (mặc định tắt).
- Người lạ: bảng `stranger_sightings` (thấy lần đầu, thấy lần cuối, đã gỡ, quay lại). Chỉ lưu email không có trong DB.
- ~~Câu hỏi còn mở về hủy invite theo `invite_id`~~: đã đối chiếu code cũ, xem mục 2.1, quyết định 3.

### 4.10 Nhật ký: xem, đăng nhập, bảo vệ (xlsx 8.2, 8.4, 8.5) — trang `/logs`, `/history`, `/account`

- **TOTP** bắt buộc cho Owner và Admin, Seller tùy chọn; 10 mã dự phòng (`user_backup_codes`) chỉ cho Owner và Admin, Seller không có (Owner chốt 2026-12-11). Owner tắt 2 bước cho Admin/Seller mất điện thoại.
- Owner vẫn đăng nhập được từ IP khác khi tài khoản bị khóa, nếu đúng mật khẩu và mã TOTP (8.2 #4). Cảnh báo Owner khi bị khóa, khi đăng nhập từ thiết bị mới.
- Đổi mật khẩu: đăng xuất mọi phiên **khác** (phiên đang dùng giữ lại). Owner xem phiên của mọi tài khoản và buộc đăng xuất.
- Một IP thử nhiều tài khoản thì chặn IP, gộp nhật ký thành một dòng.
- Xem nhật ký: lọc theo ngày, người, thao tác, Team, email, kết quả, IP; truy vết theo email và theo người; bộ lọc "bất thường"; xuất Excel (việc xuất cũng được ghi). Seller chỉ có "Lịch sử bán hàng" của mình.
- Hash chain: mỗi ngày gửi mã kiểm tra mới nhất ra ngoài (kèm sao lưu, email Owner), phát hiện "Nhật ký bị can thiệp". Giữ 2 năm; chi tiết gọi ChatGPT giữ 90 ngày. Ổ đĩa > 80% thì cảnh báo, không tự xóa.
- **Trạng thái (2026-12-12, cụm 5):** xem, lọc, truy vết, xuất Excel xong; mã kiểm tra lưu hằng ngày trong `audit_checkpoints`, kiểm tra chuỗi hằng ngày và "Kiểm tra ngay", băng đỏ, cảnh báo `audit_tampered`, `disk_almost_full`, xóa chi tiết job quá 90 ngày. Chưa: gửi mã ra ngoài (cụm 6 / Gmail). Trang: `pages/logs.md`.

### 4.11 Sao lưu và máy chủ (xlsx 9.1, 9.2, sheet 12)

- Sao lưu toàn bộ DB lúc 3h sáng, nén (bản trên máy chủ không mã hóa, chốt 2026-12-15), mã hóa bằng khóa công khai khi đẩy lên Google Drive (Owner giữ khóa giải mã). Đẩy bằng rclone (dự định; chỉ copy, không xóa, không ghi đè). Owner bấm "Sao lưu ngay". Kiểm tra dung lượng và mã kiểm tra sau khi tải lên. Quá 2 ngày không có bản thành công thì cảnh báo đỏ. **Trạng thái (2026-12-15):** sao lưu hằng ngày lúc 3h và khôi phục đã chạy (dịch vụ `backup`, `trien-khai/2026-12-15-sao-luu-hang-ngay.md`). Khóa của Owner (`/settings/backup`, bảng `backup_keys`) và đẩy lên Drive bằng rclone xong 2026-12-17. Nút "Sao lưu ngay", lịch sử, cảnh báo trên web, gộp log theo tháng và role DB riêng xong 2026-12-19. Chỉ dùng một khóa; mỗi khóa một thư mục trên Drive, đổi khóa thì gửi lại toàn bộ vào thư mục mới (2026-12-19). Chưa có khóa thì gửi không mã hóa.
- Không có nút khôi phục trên web. Khôi phục xong phải đối chiếu với ChatGPT rồi mới bật dọn tự động.
- Hạ tầng còn thiếu: Caddy (HTTPS), ufw, 2 tên miền admin/seller, tài khoản dev riêng trên server. Xem `.standards/server.md` và `claude-docs/12-ha-tang-va-deploy.md` §6–8.
- Chặn gọi API từ ngoài (chỉ nhận đúng tên miền, backend không public, cookie HttpOnly, route mặc định cần đăng nhập, kiểm tra Origin, giới hạn tốc độ): bắt buộc khi deploy web mới. Xem `.standards/server.md` §8 "Chặn gọi API từ ngoài" (ghi 2026-12-08).

### 4.12 Phân quyền (xlsx 10.1)

Mỗi module mới phải tự kiểm tra ở backend, theo bảng 10.1. Điểm dễ quên:

- Admin không làm việc kinh doanh (trừ bán thử), không xem kết toán khi chưa được duyệt.
- Giới hạn số lần gọi ChatGPT cho Seller và Admin, Owner không bị giới hạn; vượt thì báo "thử lại sau X phút".
- Gọi thẳng API ngoài quyền: từ chối, ghi "Bị từ chối quyền", cảnh báo Owner.

### 4.13 Tổng quan (`/dashboard`)

Đã có (cụm 1): danh sách cảnh báo leo quyền, gỡ leo quyền thất bại, mất quyền owner, bị chặn, người lạ, lệch số chỗ. Cụm 5 thêm: nhật ký bị can thiệp (`audit_tampered`), ổ đĩa sắp đầy (`disk_almost_full`). Sao lưu (19/12): lỗi, chưa gửi Drive, quá 2 ngày, Drive trên 80%, chưa có khóa, mất file, file log ngày bị hỏng. Cũng đã có: proxy lỗi, ChatGPT chặn proxy, Gmail mất kết nối, thiết bị mới. Còn lại (theo sheet): token sắp hết hạn.

## 5. Bảng DB còn thiếu

| Cần cho | Bảng / cột |
|---|---|
| Yêu cầu duyệt (4.2, 2.4 #12, 5.2 #6) | bảng yêu cầu: loại, người gửi, đối tượng, trạng thái, người duyệt, hạn tự hủy |
| Proxy (3.3) | chỗ lưu proxy đã mã hóa và trạng thái (có thể trong `app_settings`) |
