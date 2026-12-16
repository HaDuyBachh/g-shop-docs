# Kết toán (`/settlements`)

- **Ai dùng:** Owner: mọi người bán, đóng kỳ, mở lại, đánh dấu thanh toán, dòng điều chỉnh, xuất Excel. Seller: chỉ xem của mình, xuất Excel khi Owner bật quyền xuất. Admin: gửi yêu cầu, Owner duyệt thì chỉ xem trong 24 giờ, không xuất.
- **Đặc tả:** xlsx 5.1 #16 #17, 5.2–5.4. Docs `11` §4 (thay toàn bộ `07`) ở `zz_bach_docs/claude-docs/`. Quyết định: `trien-khai/2026-12-10-cum-3.md`.
- **Route con:** `/settlements/[sellerId]` (lượt chưa kết toán, đóng kỳ, lịch sử kỳ; `?dong-ky=1` mở luôn màn hình xác nhận), `/settlements/periods/[code]` (một kỳ, ví dụ `fakeseller01_KetToan_KY0001`), `/settlements/monthly?month=YYYY-MM` (thống kê tháng).
- **Backend:** module `settlements` (`backend/README.md`, mục Kết toán).
- **Bảng DB:** `sales`, `sale_adjustments`, `settlement_periods`, `settlement_period_items` (migration 0018), `approval_requests` và `user_grants` cho Admin xin xem, `member_events` cho cột "Về sau".

## Đã có (cụm 3, 2026-12-10)

- Bảng theo người bán (Owner một dòng riêng): số ngày và số lượt chưa kết toán, số kỳ đã đóng, kỳ gần nhất, tổng cả hệ thống. Seller chỉ thấy dòng của mình.
- Chi tiết lượt: mã lượt, loại, email lúc ADD, Team, thời điểm, số ngày, đã điều chỉnh bao nhiêu, khách hiện tại (email và Team hiện tại nếu đã đổi, trạng thái, hạn, ai gỡ và lý do), "Về sau" (gỡ, mời lại, đổi email, chuyển Team, gia hạn…), thuộc kỳ nào.
- Dòng điều chỉnh (chỉ Owner, bắt buộc lý do): lượt chưa kết toán thì nằm trong kỳ đang mở; lượt đã đóng kỳ thì vào kỳ đóng kế tiếp. Không cho lượt về dưới 0 ngày.
- Đóng kỳ: màn hình xác nhận (người bán, email quản lý, tổng lượt, tổng ngày, danh sách), chốt đúng danh sách đã hiện, mã `<tên đăng nhập>_KetToan_KY0001`, mỗi người bán đếm riêng từ KY0001 (cột `seller_number`, migration 0024; tên đăng nhập chỉ giữ chữ, số, dấu chấm, ký tự khác thành `-`). Bấm 2 lần hoặc 2 tab: chỉ lần đầu được, lần sau báo "Kỳ đã được đóng" và tải lại số.
- Mở lại kỳ gần nhất của người bán (bắt buộc lý do): kỳ thành "Đã hủy do mở lại", tổng về 0, lượt trả về danh sách chưa kết toán, mã kỳ giữ để tra cứu. Kỳ đã thanh toán phải bỏ đánh dấu trước.
- Đánh dấu / bỏ đánh dấu "Đã thanh toán" (bỏ đánh dấu bắt buộc lý do). Chỉ ghi nhận trên web.
- Lịch sử kỳ, xuất Excel `.xlsx` thật: kỳ (tên file = mã kỳ, `<user>_KetToan_KY0001.xlsx`), tạm tính (`<user>_KetToan_TamTinh_YYYYMMDD.xlsx`, ghi "TẠM TÍNH – chưa chốt"), tháng (`ThongKe_YYYY-MM.xlsx` cả shop, hoặc `<user>_ThongKe_…` một người).
- Thống kê theo tháng (giờ Việt Nam): lượt tính toàn bộ số ngày vào tháng bán, dòng điều chỉnh vào tháng tạo; không phụ thuộc kỳ.
- Admin xin xem: nút gửi yêu cầu ở trang này, Owner duyệt ở Yêu cầu duyệt ("Đồng ý cho xem 24 giờ"), Owner tắt sớm ở bảng kết toán. Mọi lần xem, xuất, đóng, mở lại, điều chỉnh đều ghi nhật ký.
- Mời, Gia hạn, Mua lại: tự nhập trên 365 ngày phải tích "đã kiểm tra lại" mới bấm được (5.1 #17).

- Owner gia hạn, mua lại, mời lại khách của Seller: Seller cũ nhận thông báo "Owner đã … và nhận quản lý khách này. Lượt đã bán trước đó vẫn tính cho bạn." (chốt 2026-12-16). Lượt đã bán vẫn của Seller cũ, lượt mới tính cho Owner.

## Chưa làm

- Tính tiền (tổng ngày × giá một ngày): sheet ghi "sau này nếu cần", chưa làm.
- (Tính sau) Cảnh báo nhắc Owner đóng kỳ khi một người bán vượt khoảng 2000 lượt chưa kết toán. Mục "Rà soát 2026-12-16", quyết định 3.
- (Khi nâng `pg` lên bản 9) Sửa các truy vấn đọc chạy song song trong transaction. Mục "Rà soát 2026-12-16".

Code: `frontend/modules/settlements/` (component, chữ, dựng file Excel ở `xlsx/`), `frontend/api/settlements/` (đọc và Server Action). `frontend/app/(app)/settlements/` chỉ ghép lại.

## Bố cục (đợt giao diện, chủ dự án chốt 2026-12-12)

- ~~Bảng kết toán chỉ còn nút "Xem chi tiết"~~ (đổi 2026-12-16, xem dưới).
- 2026-12-16: bảng có lại nút "Đóng kỳ" cạnh "Xem chi tiết" (chỉ Owner; người bán không còn lượt nào thì nút mờ). Bấm vào mở trang chi tiết `?dong-ky=1`: trong lúc tải hiện vòng quay + khung xám (`modules/ui/components/PageLoading`, `loading.tsx` của các route con, hiện sau 0,12 giây để trang nhanh không bị nháy), trang hiện ra rồi khoảng 0,35 giây sau màn xác nhận mới mở, mờ dần vào (hiệu ứng chung của `Dialog`, tắt khi máy đặt giảm chuyển động).
- Các bảng Kết toán căn giữa theo chiều dọc. Tiêu đề cột số được xuống 2 dòng.
- Khách đã đổi email: dòng khách ghi "Đã đổi email, nay là: … (cùng lượt này, không tính thêm ngày)"; cột Excel tương ứng tên "Email hiện tại (đổi từ email lúc ADD, cùng lượt)". Đổi email không tạo lượt bán mới (2026-12-16).
- Kiểm thử Playwright 16/12/2026 (41 case, có ảnh): `kiem-thu/2026-12-16-ket-toan/` (chỉ ở máy, không commit; chạy lại bằng `tools/auto-test/suites/ket-toan`).
- Di chuột vào hàng thì hàng sáng lên. Bấm chỗ nào trên hàng cũng mở trang chi tiết, Ctrl/Cmd + bấm thì mở tab mới (`modules/ui/components/LinkRow`).

## Rà soát 2026-12-16

Đọc lại toàn luồng (ghi lượt bán → bảng → điều chỉnh → đóng / mở lại kỳ → thanh toán → Excel) và đối chiếu với xlsx 5.1–5.4: khớp. 75/75 test của module qua (gồm test cần DB thật).

Quyết định của chủ dự án (2026-12-16):

1. **Mời bị lỗi giữa chừng không cần cảnh báo thêm.** Hai trường hợp: ChatGPT không trả lời rõ, hoặc ChatGPT đã mời nhưng lưu DB lỗi. Hệ thống không tính lượt, báo lỗi ngay cho người bán; người bán bấm Mời lại thì hệ thống nhận ra lời mời trước và tính đúng 1 lượt. Không báo Owner. Khách chậm join là việc của khách, hệ thống không giục (5.1 #10).
2. **Kỳ nhập từ hệ thống cũ chỉ đóng, không mở lại được.** Cần sửa thì Owner tạo dòng điều chỉnh. Chi tiết ở `trien-khai/2026-12-15-chuyen-du-lieu-cu.md` mục 3.4.
3. **Giới hạn 5000 dòng một lần đóng kỳ: giữ nguyên.** Chỉ gặp khi một người bán để quá 5000 lượt chưa đóng kỳ; đóng muộn thì tự đối chiếu. Dữ liệu cũ không bị ảnh hưởng: công cụ nhập ghi thẳng các kỳ, không đi qua nút Đóng kỳ. Có thể làm sau: cảnh báo nhắc Owner đóng kỳ khi một người bán vượt khoảng 2000 lượt chưa kết toán (chưa làm, tính sau; dữ liệu cũ lâu không đóng kỳ cũng chưa tới mức đó).
4. **Xác nhận trên 365 ngày chỉ ở giao diện: giữ nguyên** (quyết định 9 của cụm 3).

Còn để ý:

- Test DB in cảnh báo của thư viện `pg` ("client.query() when the client is already executing a query"): trong test, vài truy vấn đọc chạy song song trên cùng một transaction. Khi chạy thật mỗi truy vấn lấy kết nối riêng nên không ảnh hưởng. Chủ dự án chốt 2026-12-16: để nguyên, **sửa khi nâng `pg` lên bản 9** (cho các truy vấn đọc chạy lần lượt khi đang trong transaction).
