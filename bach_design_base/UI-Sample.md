# App quản lý Team và Thành viên: Phong cách thiết kế và tài liệu tham khảo

Mục tiêu app: tạo team, thêm/xem/xóa thành viên, có hạn thành viên (hết hạn thì gỡ), có lịch sử, có trang tài khoản. Dùng React.

Ghi chú: các link tham khảo bên dưới tôi chỉ đọc phần mô tả chữ, chưa xem ảnh chụp giao diện. Các thông số ở mục 1 là mặc định tôi đề xuất theo phong cách SaaS hiện đại, không phải số đo lấy từ sản phẩm cụ thể nào.

---

## 1. Phong cách thiết kế chung: SaaS hiện đại, tối giản

### 1.1. Tinh thần

- Sạch, nhiều khoảng trắng, nền sáng, chữ rõ.
- Một màu nhấn duy nhất, còn lại là gam xám trung tính.
- Viền mảnh thay vì bóng đổ đậm. Bóng chỉ dùng cho thành phần nổi (menu, modal).
- Bo góc vừa phải, nhất quán toàn app.
- Dữ liệu là trung tâm: bảng dễ quét, nhãn trạng thái rõ, thao tác nằm gần dữ liệu.
- Chuyển động ngắn và tinh tế, không gây chú ý.

### 1.2. Nguyên tắc cần giữ nhất quán

1. Phân cấp thị giác: cái quan trọng nhất phải nổi nhất (tên người, hạn, nút hành động chính).
2. Một thành phần chỉ có một cách hiển thị. Nút "Xóa" luôn cùng một kiểu ở mọi trang.
3. Mọi giá trị (màu, cỡ chữ, khoảng cách, bo góc) lấy từ token, không viết số rời rạc trong code.
4. Mỗi thao tác đều có phản hồi (thông báo, trạng thái đang tải). Thao tác nguy hiểm có bước xác nhận.
5. Không chỉ dựa vào màu để truyền đạt trạng thái: nhãn luôn có chữ.

### 1.3. Token thiết kế

Màu (gam xám trung tính, một màu nhấn chàm/xanh):

| Token | Giá trị | Dùng cho |
|---|---|---|
| `--bg` | `#FFFFFF` | Nền trang, thẻ |
| `--bg-subtle` | `#F8FAFC` | Nền thanh bên, hàng khi di chuột, nền phụ |
| `--border` | `#E2E8F0` | Viền thẻ, bảng, ô nhập |
| `--text` | `#0F172A` | Chữ chính |
| `--text-muted` | `#64748B` | Chữ phụ, tiêu đề cột |
| `--primary` | `#4F46E5` | Nút chính, liên kết, viền focus |
| `--primary-hover` | `#4338CA` | Nút chính khi di chuột |
| `--success-text` / `--success-bg` | `#15803D` / `#F0FDF4` | Còn hạn |
| `--warning-text` / `--warning-bg` | `#B45309` / `#FFFBEB` | Sắp hết hạn |
| `--danger-text` / `--danger-bg` | `#DC2626` / `#FEF2F2` | Đã hết hạn, nút xóa |
| `--neutral-text` / `--neutral-bg` | `#475569` / `#F1F5F9` | Đã gỡ, không hoạt động |

Chữ trạng thái dùng sắc đậm (700) trên nền nhạt để đủ độ tương phản. Các giá trị trên là đề xuất khởi điểm, hãy kiểm tra lại tỷ lệ tương phản (tối thiểu 4.5:1 cho chữ nhỏ) bằng công cụ kiểm tra trước khi chốt.

Chữ:

- Font: Inter (hoặc font sans-serif hệ thống làm dự phòng).
- Cỡ: 12 / 13 / 14 / 16 / 20 / 24 / 30 px. Chữ thân 14px, dòng cao 1.5.
- Độ đậm: 400 (thường), 500 (nhấn nhẹ, tiêu đề cột), 600 (tiêu đề).
- Tiêu đề trang 24px độ đậm 600. Tiêu đề phần 16px độ đậm 600.

Khoảng cách (cơ sở 4px): 4, 8, 12, 16, 24, 32, 48.

Bo góc: 6px (ô nhỏ, chip), 8px (nút, ô nhập), 12px (thẻ, modal), tròn hẳn (nhãn trạng thái, avatar).

Bóng đổ:

- Thẻ và bảng: không bóng, chỉ viền 1px.
- Menu thả xuống, modal: bóng mềm, nhẹ.

Chuyển động: 150ms ease-out cho di chuột và đổi màu, 200ms cho mở modal/panel.

### 1.3.1. Mẫu biến CSS

```css
:root {
  --bg: #ffffff;
  --bg-subtle: #f8fafc;
  --border: #e2e8f0;
  --text: #0f172a;
  --text-muted: #64748b;
  --primary: #4f46e5;
  --primary-hover: #4338ca;

  --success-text: #15803d;  --success-bg: #f0fdf4;
  --warning-text: #b45309;  --warning-bg: #fffbeb;
  --danger-text:  #dc2626;  --danger-bg:  #fef2f2;
  --neutral-text: #475569;  --neutral-bg: #f1f5f9;

  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;

  --space-1: 4px;  --space-2: 8px;  --space-3: 12px;
  --space-4: 16px; --space-6: 24px; --space-8: 32px;

  --font-sans: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --duration-fast: 150ms;
  --duration-base: 200ms;
}
```

### 1.4. Bố cục khung trang

- Thanh bên trái: rộng khoảng 240px, nền `--bg-subtle`, mục đang chọn có nền nhấn nhẹ.
- Thanh trên: cao khoảng 56px, chứa chọn team (team switcher), tìm kiếm chung, menu tài khoản.
- Vùng nội dung: nền trắng, căn lề 24 đến 32px, chiều rộng tối đa khoảng 1200px.
- Mỗi trang theo cùng một khuôn:
  1. Tiêu đề trang (trái) và nút hành động chính (phải).
  2. Mô tả ngắn dưới tiêu đề (nếu cần).
  3. Thanh công cụ: ô tìm kiếm, bộ lọc.
  4. Nội dung chính (bảng, form, thẻ).
  5. Phân trang (nếu có).

### 1.5. Thành phần chính

Nút:

- 4 kiểu: chính (nền `--primary`), phụ (viền), ẩn (chỉ chữ), xóa (nền đỏ).
- Chiều cao 32 / 36 / 40px. Mỗi màn hình chỉ có một nút chính.

Ô nhập:

- Cao 36 đến 40px, viền `--border`, bo 8px.
- Khi focus: viền và vòng sáng 2px màu `--primary`.
- Nhãn đặt phía trên ô, thông báo lỗi bên dưới bằng màu `--danger-text`.

Bảng:

- Tiêu đề cột: chữ 12 đến 13px, màu `--text-muted`, độ đậm 500.
- Hàng cao khoảng 48 đến 52px, kẻ ngang 1px, không tô sọc.
- Di chuột vào hàng: nền `--bg-subtle`.
- Mỗi hàng có avatar, tên, email phụ (chữ muted), và menu ba chấm ở cuối hàng.
- Sắp xếp, lọc và tìm kiếm nằm phía trên bảng.

Nhãn trạng thái (badge):

- Dạng viên thuốc, chữ 12px độ đậm 500, có thể kèm chấm màu nhỏ phía trước.
- Còn hạn (xanh), Sắp hết hạn (vàng), Đã hết hạn (đỏ), Đã gỡ (xám).
- Ngưỡng "sắp hết hạn" (ví dụ 7 ngày) là tham số bạn tự chọn.

Avatar: 32px, tròn, có chữ cái đầu làm dự phòng khi không có ảnh.

Modal và panel trượt:

- Rộng khoảng 480px. Dùng cho thêm thành viên và tạo team.
- Bố cục: tiêu đề, nội dung, chân trang có nút Hủy (phụ) và nút xác nhận (chính).

Hộp thoại xóa:

- Nêu rõ đối tượng và hậu quả (ví dụ: "Xóa An khỏi team Marketing?").
- Nút xóa màu đỏ, nút Hủy bên cạnh. Có thể thêm "Hoàn tác" ngay sau khi xóa.

Trạng thái rỗng: biểu tượng, tiêu đề ngắn, mô tả một câu, nút hành động (ví dụ "Thêm thành viên đầu tiên").

Đang tải: dùng khung xương (skeleton) thay vì vòng xoay toàn trang.

Thông báo (toast): góc dưới phải, tự ẩn sau vài giây, có chữ rõ ràng ("Đã thêm 1 thành viên").

### 1.6. Mẫu cho từng trang của app

| Trang | Cấu trúc |
|---|---|
| Danh sách thành viên | Tiêu đề, nút "Thêm thành viên", tìm kiếm, lọc theo team và trạng thái, bảng (tên, team, ngày vào, hạn, trạng thái, thao tác) |
| Thêm thành viên | Modal hoặc panel: email/tên, chọn team, ngày hết hạn, nút Thêm |
| Danh sách team | Bảng hoặc lưới thẻ: tên team, số thành viên, ngày tạo; nút "Tạo team" |
| Tạo team | Modal: tên, mô tả, ảnh đại diện, tùy chọn thêm thành viên ngay |
| Lịch sử | Bộ lọc (người, team, khoảng thời gian) phía trên, bảng sự kiện theo thời gian, xuất Excel |
| Báo cáo số ngày | Bảng tổng hợp theo người và theo team (tổng số ngày), xuất Excel |
| Tài khoản | Tách "Hồ sơ" (tên, ảnh) và "Cài đặt tài khoản" (mật khẩu, bảo mật) bằng tab |

### 1.7. Khả năng tiếp cận

- Chữ thường đạt tỷ lệ tương phản tối thiểu 4.5:1.
- Luôn có vòng focus nhìn thấy được khi dùng bàn phím.
- Vùng bấm tối thiểu khoảng 32px.
- Mọi hộp thoại và menu dùng được bằng bàn phím (Esc để đóng, Tab để di chuyển).
- Hỗ trợ chế độ tối là phần mở rộng, nên làm sau khi bản sáng đã ổn định (chỉ cần thay bộ token).

---

## 2. Tham khảo giao diện theo từng trang

### 2.1. Danh sách và quản lý thành viên

- Figma, Members list (bảng và nhãn quyền): https://mobbin.com/explore/screens/0aa8d226-17aa-4c92-8900-2dc82b171fe2
- Mobbin, Team Dashboard (Linear, GitHub, Featurebase): https://mobbin.com/explore/web/screens/team-dashboard
- SaaSFrame, Team Members (Arc, Tines, Shortcut, Sprout Social): https://www.saasframe.io/collections/inviting-teammates-and-setting-permissions
- Vercel, Managing Team Members (Settings, Members, xóa thành viên): https://vercel.com/docs/rbac/managing-team-members
- Linear, Members và Roles: https://linear.app/docs/members-roles

### 2.2. Thêm / mời thành viên

- Mobbin, Invite Teammates (FLORA, Better Stack, OpenSea): https://mobbin.com/explore/web/screens/invite-teammates
- Mobbin, luồng mời thành viên: https://mobbin.com/explore/web/flows/inviting-teammates-friends
- SaaSFrame, Invite Team Members (100 ví dụ, nhiều file Figma, phần lớn cần trả phí): https://www.saasframe.io/categories/invite-team-members
- Chú ý các chi tiết: form mời, giải thích quyền, trạng thái chờ, thông báo sau khi mời.

### 2.3. Tạo team mới

- Untitled UI, Create a new team (modal tạo team và thêm thành viên): https://www.Dribbble.com/shots/22646436-Create-a-new-team-Untitled-UI
- SaaSFrame, Logbook (biểu tượng, tên, tải logo, Next): https://www.saasframe.io/examples/logbook-create-a-team
- SaaSFrame, Cafe (bước đặt tên team riêng, hàng nhập lặp lại): https://www.saasframe.io/examples/cafe-teams-setup
- SaaSFrame, Cal.com (luồng tạo team): https://www.saasframe.io/flows/cal-com-create-a-team
- Moqups, Add and Manage Teams: https://moqups.com/hc/teams-roles/add-manage
- GitLab, đề xuất UX tạo team (tên, mô tả, avatar): https://gitlab.com/gitlab-org/gitlab/-/issues/21779

### 2.4. Lịch sử (activity log và audit log)

- Mobbin, Timeline & History (Databricks, Canva, Jobber, Jasper): https://mobbin.com/explore/web/screens/timeline-history
- Mintlify (bảng, điều hướng bên, ô tìm kiếm, nhãn): https://mobbin.com/explore/screens/e8cf69b1-8a61-47fe-be10-da38ed4d63f3
- QuickBooks (bảng, thanh công cụ, phân trang, tìm kiếm): https://mobbin.com/explore/screens/493f00d3-7e49-4996-882f-40e02f8a1d1e
- Buffer (danh sách xếp chồng có avatar): https://mobbin.com/explore/screens/485d2745-9c20-4127-8e9c-5c649c518015
- SaaSFrame, Audit Log (Tines, Unkey) và hướng dẫn thiết kế: https://www.saasframe.io/patterns/audit-log
- SaaSFrame, Activity Log và hướng dẫn thiết kế: https://www.saasframe.io/patterns/activity-log
- Vercel, Activity Log: https://vercel.com/docs/activity-log
- Vercel, Audit Log (chọn khung thời gian, xuất CSV): https://vercel.com/docs/audit-log
- Linear, Audit Log (lưu 90 ngày): https://linear.app/docs/audit-log

Lưu ý thiết kế:

- Bộ lọc và chọn khoảng thời gian đặt phía trên danh sách.
- Kết quả trống cần phân biệt "chưa có hoạt động" với "không có gì khớp bộ lọc".
- Các mẫu trên chỉ là danh sách sự kiện. Báo cáo "ai ở team nào bao nhiêu ngày" cần thiết kế thêm (xem bảng 1.6).

### 2.5. Tài khoản và hồ sơ

- Mobbin, Account Page (Mintlify, AirOps, Calendly, fal): https://mobbin.com/explore/web/screens/account-page
- Mobbin, User Settings: https://mobbin.com/explore/web/screens/user-settings
- Mobbin, Settings và Preferences (có mục My Account và Profile): https://mobbin.com/explore/web/screens/settings-preferences
- Untitled UI, My details settings page (trang hồ sơ dạng tab): tìm "My details profile settings Untitled UI" trên Dribbble.
- Lưu ý: tách trang "Account" (thông tin) với "Account Settings" (cấu hình: tên, mật khẩu, bảo mật, ảnh đại diện).

---

## 3. Nơi xem nhiều giao diện cùng lúc

- Mobbin: https://mobbin.com (có bản miễn phí, giới hạn).
- SaaSFrame: https://www.saasframe.io (xem được một phần miễn phí, bản đầy đủ trả phí).
- Dribbble: tìm "team members", "create team", "settings", "audit log".

---

## 4. Template React để bắt đầu

- Shadcn Admin (React, Vite, Tailwind, MIT, hơn 12K sao). Danh sách các template shadcn khác: https://adminlte.io/blog/shadcn-admin-dashboard-templates/
- Next Shadcn Dashboard Starter (bảng dữ liệu có tìm kiếm, lọc, phân trang, trang quản lý người dùng, workspace nhiều team): https://github.com/Kiranism/next-shadcn-dashboard-starter
- Tabler và AdminLTE (Bootstrap 5, MIT): https://colorlib.com/wp/free-admin-templates/
- Refine (khung headless cho admin app, có xác thực): https://colorlib.com/wp/react-admin-dashboard-templates/

Bộ công cụ phù hợp với phong cách ở mục 1: shadcn/ui (Table, Badge, Dialog, Dropdown) cùng Tailwind, và TanStack Table cho bảng có sắp xếp, lọc, phân trang.

---

## 5. Sản phẩm có tính năng tương tự (hạn thành viên, tự gỡ, lịch sử)

Chưa thấy công cụ nào làm trọn cả ba việc: nhiều team, tự kick khi đủ hạn và báo cáo cộng dồn số ngày từng người ở từng team. Các công cụ dưới đây làm được từng phần.

### Có demo hoặc mã nguồn để học giao diện

- Admidio (mã nguồn mở, nhóm và vai trò): https://github.com/Admidio/admidio, demo: https://www.admidio.org/demo
- Meta Membership (plugin WordPress, có demo chạy trên trình duyệt): https://wordpress.org/plugins/meta-membership
- 6am Gym Management (mã nguồn mở, có demo admin): https://6amtech.com/free-products/6am-gym-management/
- Zenbership (CRM hội viên mã nguồn mở): https://www.opensourcecms.com/zenbership

### Nhóm doanh nghiệp, tự gỡ thành viên khi hết hạn

- Google Groups (Cloud Identity): đặt hạn thành viên nhóm, hết hạn tự gỡ. Chỉ có ở Workspace Enterprise Standard/Plus và Cloud Identity Premium.
- Microsoft Entra PIM for Groups: thành viên theo thời hạn, có lịch sử audit. Cần giấy phép Entra Premium P2.
- Okta Identity Governance: hẹn giờ gỡ nhóm sau khi duyệt yêu cầu.
- JumpCloud: thành viên tạm thời của nhóm sau khi được duyệt.
- Opal Security: tạo nhóm, thêm người, cấp quyền có thời hạn.
- Twingate (Ephemeral Access): cấp quyền cho nhóm theo khung thời gian.

### Nhóm coworking và hội viên

- Nexudus và OfficeRnD (quản lý coworking, có team và group membership): chủ yếu xem qua ảnh hoặc đặt lịch demo.
- Member Mojo, Member Jungle, ClubExpress, Zoho Billing: quản lý hạn, gia hạn và lịch sử.

Không nên sao chép nguyên giao diện của sản phẩm khác (biểu tượng, chữ, màu thương hiệu). Hãy học bố cục và cách đặt thành phần.
