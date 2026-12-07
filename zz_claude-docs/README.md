# claude-docs — Đặc tả hệ thống ChatGPT Team Manager (để viết lại bằng React + Node.js)

> Bộ tài liệu **tự chứa**: đọc bộ này là đủ để hiểu và viết lại hệ thống mà không cần mở code cũ.
> Viết ngày 2026-12-04, dựa trên việc đọc toàn bộ code tại commit `eb3fad0` (nhánh `master`).
> Code cũ: Node.js + Express 4 + PostgreSQL (Supabase) + frontend vanilla JS.

## Cách nạp lại cho một phiên AI mới

Đưa cho AI theo thứ tự sau (hoặc nạp cả thư mục):

1. `README.md` (file này): bản đồ và thuật ngữ.
2. `01-overview.md`: hệ thống làm gì, vai trò, quy ước.
3. `02-data-model.md`: schema đầy đủ và các bất biến dữ liệu.
4. `03-features.md`: tính năng theo từng màn hình và các quy tắc nghiệp vụ.
5. `04-flows.md`: luồng xử lý chi tiết từng bước (mời, gia hạn, đổi email, xóa, cleanup, kết toán, email).
6. `05-api.md`: danh sách API, request/response và quyền.
7. `06-chatgpt-integration.md`: cách gọi API nội bộ ChatGPT, rate limit, proxy.
8. `07-billing.md`: công thức tính tiền và đối soát, có ví dụ.
9. `08-ops-config.md`: biến môi trường, scheduler, deploy, script vận hành.
10. `09-known-issues.md`: lỗi và điểm yếu của bản cũ, **không được lặp lại**.
11. `10-rewrite-plan.md`: đề xuất kiến trúc React + Node và checklist chuyển đổi.

12. `11-yeu-cau-moi.md`: **yêu cầu mới đã chốt với khách**, thay phần nghiệp vụ của bản cũ.
13. `12-ha-tang-va-deploy.md`: hạ tầng thật (kiểm tra 07/12), toàn bộ key `.env`, chỗ cất bí mật, cách deploy và các bước chuyển server.
14. `Danh-sach-tinh-nang.xlsx`: đặc tả tính năng theo từng trường hợp (gửi khách duyệt). Sinh bằng `_sheet-generator/make_features5.py`, không sửa tay.

Khi viết lại chỉ một phần, nạp `README` + `11` + file liên quan.

> **Thứ tự ưu tiên khi mâu thuẫn:** `Danh-sach-tinh-nang.xlsx` > `11-yeu-cau-moi.md` > các file `01`–`10`. Các file `01`–`10` mô tả **bản cũ**: vai trò `admin`/`super_admin`, tính tiền slot-day theo owner farm. Những phần này đã bị thay thế, xem ghi chú ở đầu từng file.

## Mục tiêu viết lại: chỉ cần đúng chức năng

Chủ dự án chỉ cần bản mới **làm đúng các chức năng**, không cần giữ code, cấu trúc hay API của bản cũ.

- **Phần cần cẩn thận nhất:** `06-chatgpt-integration`. Mọi lệnh gọi ChatGPT phải làm đúng từng quy tắc ở §0, §3, §5, §7 và tránh các bẫy ở §9.
- **Nguồn chính (phải bám sát):** `Danh-sach-tinh-nang.xlsx` và `11-yeu-cau-moi` cho nghiệp vụ; `06-chatgpt-integration` cho cách gọi ChatGPT; các nguyên tắc vàng bên dưới. `03`, `04` chỉ dùng cho phần không mâu thuẫn với yêu cầu mới; `07` đã bị thay thế hoàn toàn.
- **Tham khảo, tự do thiết kế lại:** `02-data-model` (cần có đủ dữ liệu tương đương, đặc biệt là sổ cái allocation), `05-api` (đường dẫn và hình dạng API tùy chọn), `10-rewrite-plan` (chỉ là gợi ý kiến trúc).
- **Chỉ dùng để tránh bẫy:** `09-known-issues`, dùng như danh sách lỗi "đừng làm như vậy". `08-ops-config` §4–6 mô tả hạ tầng và script cũ, chỉ cần khi chuyển dữ liệu.
- Nghiệm thu bằng sheet **11. Tiêu chí nghiệm thu** trong `Danh-sach-tinh-nang.xlsx` (thay checklist ở `10` §5).

## Thuật ngữ

> Bảng dưới là thuật ngữ **bản cũ**. Bản mới: vai trò là **Owner / Admin (dev) / Seller**; người bán là chủ sở hữu member; kết toán theo **lượt** (Mời mới / Gia hạn / Mua lại) và **tổng số ngày đã bán**; không còn owner farm hay slot-day. Xem `11` §1, §4.

| Từ | Nghĩa |
|---|---|
| **Farm / Team** | 1 tài khoản ChatGPT Team (workspace) mà hệ thống quản lý. Trong DB là bảng `teams`. Hai từ dùng thay nhau. |
| **Member** | Một email được cấp chỗ (slot) trong một farm. |
| **Slot** | Một chỗ ngồi trong farm. `max_slots` = giới hạn số member hệ thống cho phép mời. |
| **Admin** | Người dùng app (người bán gói). Có 2 role: `admin`, `super_admin`. |
| **added_by** | Admin đã mời member, là "chủ" của member đó (quyền thao tác và tính tiền đều theo trường này). |
| **Allocation** | Một đợt cấp slot (append-only), dùng để kết toán. Bảng `slot_allocations`. |
| **Kỳ kết toán (period)** | Khoảng thời gian gom allocation để tính tiền giữa các admin. |
| **Owner farm** | Admin bỏ vốn mua farm trong kỳ. Admin khác dùng slot farm này phải trả tiền cho owner. |
| **Slot-day** | Đơn vị tính tiền: số ngày sử dụng thực tế của 1 slot. |
| **Auto-cleanup** | Tác vụ nền: quét farm, kick member hết hạn hoặc trái phép. |
| **Đã vào / Chưa vào** | Trạng thái thực tế: email có trong `/users` của farm trên ChatGPT hay chưa (khác trạng thái quản lý trong DB). |

## Nguyên tắc vàng (bắt buộc giữ khi viết lại)

1. **`members` là snapshot, sổ cái lượt bán là nguồn kết toán** (bản cũ là `slot_allocations`, bản mới là bảng lượt `sales`, xem `11` §4). Không bao giờ tính tiền từ `members`.
2. **Chỉ `/users` của ChatGPT chứng minh email đã vào farm.** `/invites` và lỗi API không được dùng để suy ra "đã vào" hoặc "đã rời".
3. **Lỗi API ≠ danh sách rỗng.** Quét lỗi hoặc thiếu trang thì dừng, không kick, không dọn DB.
4. **Mời chỉ với role `standard-user`.** Không bao giờ cấp admin/owner qua app.
5. **Mọi thao tác thay đổi một (farm, email) phải tuần tự** (khóa theo `team_id:email`) và **mọi request tới một farm phải tuần tự** (khóa theo farm, có giãn cách).
6. **Mọi hành động ghi audit log có cấu trúc** (`event_code`, `actor`, `metadata`).
7. Thời gian lưu UTC; hiển thị và cắt ngày theo `Asia/Ho_Chi_Minh`. Hạn dùng = thời điểm bấm + N×24h (không làm tròn cuối ngày).
8. Seller chỉ thấy và thao tác member của mình. **Lọc ở backend**, không chỉ ẩn trên UI.
