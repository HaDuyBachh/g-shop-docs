# Mời khách (`/invite`)

- **Ai dùng:** Owner, Seller. Admin chỉ khi Owner bật bán thử ở `/sellers/setting` (tự tắt sau 24 giờ); lượt của Admin gắn cờ "Thử nghiệm". Admin luôn thấy mục này trong menu; chưa được bật thì trang báo.
- **Đặc tả:** xlsx 1.1, 1.2. Quyết định: `../tinh-nang.md` §2.1 (bảng "Quyết định cho cụm 2"), `../trien-khai/2026-12-09-cum-2.md` mục 3.2.
- **Route con:** Không có.
- **Backend:** Module `invites` (`/invites/v1/options`, `/lookup`, `/invites`), job `invite_batch`; dùng `seats.freeOneSeat` và `seats.cleanupAfterInvite`.
- **Bảng DB:** `members`, `member_stints`, `sales`, `member_events`, `chatgpt_jobs`, `audit_log`, `teams`.

## Đã có (cụm 2 đợt 2, 2026-12-09)

- Ô nhập 1–20 email (mỗi dòng một email; tự chữ thường, bỏ trùng), chọn Team hoặc để hệ thống tự chọn (Team đang hoạt động, token còn hạn, theo thứ tự id, còn chỗ theo DB, chưa có email này).
- Gói 30 ngày, 365 ngày hoặc tự nhập 1–3650 ngày. Hạn dùng = lúc bấm Mời + số ngày.
- Nút Tra cứu (1.2): chỉ đọc DB. Seller thấy "Mời được", khách của mình (Team, hạn), hoặc "Email đang có người quản lý" (không lộ Team, người bán). Owner và Admin thấy đủ.
- Mời chạy nền, bảng kết quả từng email tự cập nhật: Đã mời, Đã có trong Team, Dùng Mời lại, Dùng Mua lại, Có người quản lý, Hết chỗ trống, Người lạ trong Team, Team đầy trên ChatGPT, ChatGPT từ chối (kèm lý do), Chưa rõ kết quả… Lượt mời bị ngắt giữa chừng (backend sập) thì báo email đang mời dở có thể đã nhận lời mời; mời lại các email chưa có kết quả, hệ thống không mời trùng. Mất kết nối backend thì tự hỏi lại khoảng 2 phút, nút Mời không bị kẹt.
- Bấm quá nhanh (Seller/Admin, mặc định 3 lần mỗi phút) thì báo "thử lại sau N giây".

## Đã có (cụm 2 đợt 3, 2026-12-09)

- Dưới khu mời có 2 danh sách (2.1 #7): khách sắp hết hạn (kèm COPY EMAIL / COPY NỘI DUNG) và khách bị dọn tự động gỡ hôm nay vì hết hạn. Seller chỉ thấy khách của mình. Mỗi danh sách hiện 50 dòng đầu, nhiều hơn thì có link sang `/customers`.

## Đã có (cụm 2 đợt 6, 2026-12-09)

- Seller: nút **Xin chuyển quyền** dưới email "đang có người quản lý" trong kết quả tra cứu, và dưới email bị báo "Có người quản lý" trong kết quả mời. Mở hộp ghi chú rồi gửi yêu cầu cho Owner (4.2 #2, #3; 1.2 #3, #4). Owner và Admin không có nút này.

## Bố cục (đợt giao diện, chủ dự án chốt 2026-12-12)

- Một cột: form Mời ở trên, dưới là kết quả Tra cứu / Mời, rồi hai danh sách cần chú ý.
- Form chia đôi trên màn rộng (xếp dọc khi ≤900px):
  - trái: ô Email;
  - phải: Team; Gói là 3 nút liền nhau "30 ngày / 365 ngày / Tự nhập" (gói đang chọn viền và chữ xanh dương nhạt, không tô nền),
    ô số ngày chỉ hiện khi chọn Tự nhập; hai nút Tra cứu / Mời chia đôi (Mời viền và chữ xanh lá, không tô nền).
- Hai danh sách "Sắp hết hạn" và "Bị dọn tự động gỡ hôm nay" mỗi cái có phân trang riêng
  (ô số trang kèm Trước / Sau, cỡ trang theo backend: 50 khách).
- Bảng kết quả Tra cứu và Mời chỉ còn 2 cột:
  - Email; ở bảng Mời, dòng phụ dưới email ghi Team · hạn;
  - Kết quả: nhãn, ghi chú bên dưới, và nút Xin chuyển quyền.

## Chưa làm

- Không còn việc của cụm 2 ở trang này (Mời lại, Gia hạn, Mua lại nằm ở `/customers`).

Code: `frontend/modules/invite/` (component, Server Action, gọi API). `frontend/app/(app)/invite/page.tsx` chỉ ghép lại.
