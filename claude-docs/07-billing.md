# 07 — Tính tiền và đối soát

> ⚠️ **Đã chốt yêu cầu mới (2026-12-07):** **toàn bộ file này đã bị thay thế.** Không còn owner farm, bảng giá theo farm hay slot-day. Kết toán bản mới = tổng số ngày đã bán theo người bán, kỳ riêng cho từng Seller, xem `11-yeu-cau-moi.md` §4. Chỉ đọc file này để hiểu dữ liệu cũ khi chuyển hệ thống.

## 1. Mô hình kinh doanh

- Mỗi farm trong một kỳ là **vốn của 1 admin (owner)**, tức người trả tiền mua farm.
- Admin khác (**guest**) mời member vào farm đó là đang dùng slot của owner, nên phải **trả tiền cho owner**.
- Owner dùng farm của mình: **0đ**.
- Admin chịu chi phí của một slot = `allocation.added_by` (gia hạn giữ added_by gốc).

## 2. Đơn vị: slot-day

```
billable_start = started_at
billable_end   = min(expires_at, ended_at)   (bỏ giá trị null; cả hai null → now)
billable_end   = max(billable_end, billable_start)
days           = (billable_end − billable_start) / 86 400 000      (số thực)
giá/ngày       = giá/slot/tháng ÷ 30          (1 tháng = 30 ngày, cố định)
thành tiền     = round(days × giá/ngày)
```

Hệ quả:
- **Không** tính kiểu `1 allocation = 1 slot`.
- Kick sau 10 ngày thì tính 10 ngày (`ended_at` cắt).
- Đổi email: dòng cũ đóng bằng `ended_at`, dòng mới tính phần còn lại, nên không bị nhân đôi.
- Gia hạn 30 và 60 ngày cho số tiền khác nhau vì độ dài khoảng khác nhau.

## 3. Kỳ kết toán (luồng đang dùng trên UI)

**Allocation thuộc kỳ nào:**
- Kỳ đang mở: mọi allocation có `period_id IS NULL`.
- Kỳ đã đóng: allocation có `period_id = kỳ`.
- Khi đóng kỳ, mọi allocation chưa gắn kỳ được gắn vào kỳ đó, tức là **theo ngày add** (started_at), và **cả khoảng** của allocation được tính vào kỳ đó, kể cả phần ngày ở sau thời điểm đóng (mô hình trả trước theo ngày add).

**Tổng hợp theo admin** (cho Excel và màn chi tiết):
```
với mỗi admin, nhóm theo farm:
  days_farm  = Σ days của allocation (admin, farm)
  amount     = Σ_farm round( round2(days_farm) × giá_farm / 30 )
slot_days admin = round2(Σ days)
thiếu giá bất kỳ farm nào có dòng → không tính được → API trả 400 "Thiếu giá…"
```

**Đối soát owner/guest** (trên từng allocation):
```
owner = team_owners[team_id]
nếu owner rỗng hoặc owner == added_by hoặc amount ≤ 0 → bỏ qua
ngược lại: added_by.paid += amount_allocation ; owner.received += amount_allocation
net = received − paid   (âm = phải trả; tổng net = 0 nếu mọi farm đều có owner)
```
(Ghi chú: tiền đối soát cộng tiền làm tròn từng dòng, còn tổng admin làm tròn theo farm, nên có thể lệch vài đồng. Bản mới nên thống nhất một cách làm tròn.)

**So lệch logic cũ** (tính năng phụ): logic cũ coi mỗi allocation = 30 ngày.
```
delta_days   = 30 − actual_days   (bỏ dòng |delta| < 0.01)
delta_factor = round2(delta_days / 30)       ("× A", A = giá farm)
delta_amount = round(delta_factor × giá_farm)
```
Dương nghĩa là logic cũ tính dư, âm là tính thiếu. Sheet "Tong hop admin" gom lệch theo admin và phân bổ bù trừ từ admin âm sang các admin dương (greedy).

## 4. File Excel kết toán (`.xlsx`, tự sinh, không thư viện ngoài)

1. **Tổng quan**: tiêu đề "KẾT TOÁN SLOT THEO NGÀY", kỳ (tên, start → end hoặc "hiện tại"), "1 tháng = 30 ngày", nhãn bảng giá; bảng `Admin | Số dòng | Slot-days | Thành tiền` + dòng TỔNG.
2. **Doi soat admin** (nếu có owner): bảng `Admin | Được nhận | Phải trả | Net`, rồi `Người trả | Người nhận | Farm | Email | Slot-days | Số tiền`.
3. **Mỗi admin 1 sheet**: `# | Email | Farm | Bắt đầu tính | Kết thúc tính | Số ngày | Giá/tháng | Giá/ngày | Thành tiền | Action | Lý do kết thúc` + dòng CỘNG.

File so lệch: sheet `Tong hop admin` (`Admin | Số dòng lệch | Lệch ngày | Lệch theo A | Lệch tiền | Ý nghĩa`, rồi bảng bù trừ `Admin âm | Admin dương | Số tiền bù trừ`) và sheet `So lech logic cu` (`# | Admin | Email | Farm | Bắt đầu tính | Kết thúc tính | Ngày logic cũ | Ngày thực tế | Lệch ngày | Lệch theo A | Giá A | Lệch tiền | Action | Lý do`).

Bản mới có thể dùng `exceljs` để có định dạng tiền và ngày chuẩn.

## 5. Mô hình ownership theo khoảng ngày (logic nền, API `/api/revenue`)

Bảng `farm_ownerships(farm, A, B, owner, giá)`. Với mỗi dòng ownership:
```
kỳ nửa mở [A, B)  (ngày B thuộc kỳ kế tiếp → không đếm trùng ở ranh giới)
với mỗi allocation của farm: days = overlap([started, min(expires,ended) | B], [A,B))
gom theo added_by → amount = days × giá/30 ; owner tự dùng = 0
→ detail (farm×kỳ×admin: slots=days/30, slot_days, amount)
→ settlement (guest → owner)
→ summary NET (received − paid), tổng NET = 0
```
Ở mô hình này, slot vắt qua nhiều kỳ bị **cắt theo từng kỳ**, khác với kỳ kết toán UI.

Ví dụ: Farm1 owner adminA giá 100k, 2 kỳ; Farm2 owner adminB giá 110k. Nếu B dùng 1 slot đủ 30 ngày ở kỳ 1 Farm1 thì B trả A 100.000. Nếu A dùng 1 slot đủ kỳ ở Farm2 thì A trả B 110.000.

> ⚠️ Bản cũ **không** đếm distinct email (docs cũ nói có nhưng code không làm). Allocation trùng lặp sẽ bị tính 2 lần. Bản mới cần tự chống trùng ở tầng dữ liệu.

## 6. Quyết định cần chốt khi viết lại

Xem `09-known-issues.md` §1. Ở bản cũ, kỳ đã đóng **không được đóng băng**: gia hạn hoặc kick sau khi đóng kỳ làm thay đổi số liệu kỳ cũ, và phần ngày còn lại có thể bị tính ở cả kỳ cũ (Excel đã xuất) lẫn kỳ mới. Phải chọn một trong hai:

- **(A) Trả trước theo ngày add, đóng băng khi đóng kỳ:** lưu `settled_start`, `settled_end`, `settled_days` và tiền vào bảng `settlement_lines` lúc đóng kỳ. Gia hạn sau đó chỉ tính **phần ngày tăng thêm** (`newExpires − oldExpires`) vào kỳ mới; kick sớm sinh dòng điều chỉnh âm ở kỳ mới nếu cần hoàn tiền.
- **(B) Tính theo thời gian sử dụng thực trong kỳ:** cắt `[period.start, period.end)` như mô hình ownership; kỳ đóng chỉ tính phần đã dùng đến `end_date`.
