# Khách hàng (`/customers`)

- **Ai dùng:** Owner: mọi khách. Seller: chỉ khách của mình (lọc ở backend). Admin: xem mọi khách, không bán, không xuất.
- **Đặc tả:** xlsx 2.1–2.6; 1.3 (Mua lại); 4.2 (nút xin chuyển quyền); 10.1 #2. Docs `11` §2, §3, §5. (`zz_bach_docs/claude-docs/`)
- **Route con (sẽ có):** `/customers/[memberId]`: chi tiết 1 chỗ (1 email trong 1 Team), lịch sử sử dụng, lượt bán.
- **Backend:** Module `customers` (danh sách, xuất, kiểm tra đã vào Team). Gia hạn, mua lại, mời lại, đổi email, gỡ: các đợt sau của cụm 2.
- **Bảng DB:** `members` (đổi email / đổi Team = member mới, `previous_member_id`), `member_stints`, `member_events`, `sales`, `audit_log`, `approval_requests`, `removed_reasons`; mẫu COPY NỘI DUNG ở `app_settings.copy_template`.

## Đã có (cụm 2 đợt 3, 2026-12-09)

- Danh sách phân trang ở backend (50 dòng mỗi trang). Mỗi dòng là một khách {email, Team}.
- **Nhãn hạn dùng** (2.1 #1–4, #6): Còn hạn (xanh), Sắp hết hạn (cam, số ngày còn lại in đậm; mốc lấy từ Cài đặt), Hết hạn (đỏ), Không thời hạn, Đã gỡ (kèm lý do và số ngày bảo lưu).
- **Cột "Trên ChatGPT"** (2.1 #5): Đã vào / Đã mời, chưa vào / Chưa kiểm tra / Không thấy trên ChatGPT / Sai quyền / Gỡ chưa xong, kèm giờ kiểm tra gần nhất.
- **Lọc:** tìm email, Team, người bán (Owner, Admin), đã vào hay chưa, nhóm theo hạn dùng (Đang bán, Còn hạn, Sắp hết hạn, Hết hạn, Không thời hạn, Đã gỡ, Tất cả, Bị gỡ hôm nay do hết hạn). Bộ lọc nằm trên URL.
- **COPY EMAIL, COPY NỘI DUNG** (2.2 #1–4): nội dung lấy mẫu Owner soạn ở Cài đặt, tự điền email, Team, ngày giờ hết hạn, số ngày còn lại, email quản lý của người bán. Chưa có mẫu thì báo "Chưa có mẫu nội dung, liên hệ Owner". Cột Người bán hiện email quản lý (chưa khai thì ghi "chưa có email quản lý").
- **Kiểm tra đã vào Team** (2.6): nút Kiểm tra từng dòng, chạy nền, hiện Đã vào / Chưa vào / Chưa kiểm tra được kèm giờ. Seller chỉ kiểm tra khách của mình; Seller và Admin bị giới hạn theo Cài đặt (Seller: mỗi Team 1 lần, bất kể email; Admin: mỗi email 1 lần), trong lúc chờ thì hiện lại kết quả lần trước.
- **Xuất Excel** (2.1 #8): file CSV mở bằng Excel, đúng danh sách đang lọc, tối đa 20.000 dòng. Owner luôn xuất được; Seller chỉ khi Owner bật ở `/sellers/setting`; Admin không.
- Seller gọi thẳng API với khách của người khác: 403, nhật ký "Bị từ chối quyền", cảnh báo Owner (10.1 #14).

## Sẽ có

- Gia hạn, Mua lại (nút ở nhãn Hết hạn), Mời lại (nút ở nhãn Đã gỡ, dùng ngày bảo lưu), Đổi email, Gỡ
- Lịch sử sử dụng của từng khách (`/customers/[memberId]`)
- Gửi yêu cầu chuyển quyền quản lý
- Cảnh báo Seller chưa khai email quản lý ở trang Người bán (2.2 #5)

Code: `frontend/modules/customers/` (component, Server Action, gọi API). `frontend/app/(app)/customers/page.tsx` chỉ ghép lại.
