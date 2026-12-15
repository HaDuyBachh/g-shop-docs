# Ý tưởng: đếm nhanh thành viên Team (ghi 2026-12-15)

> **Chưa làm.** Owner sẽ triển khai khi hệ thống chạy thật.
> Mục đích: biết sớm khi có người lạ vào Team, không phải chờ lượt dọn quét hết danh sách.

## 1. Ý tưởng

Cứ **1 phút rưỡi** gọi một lần cho mỗi Team, chỉ đọc 1 dòng để lấy tổng số:

| Gọi | Lấy |
|---|---|
| `GET /users?offset=0&limit=1&query=` | `total` = số người đang trong Team |
| `GET /invites?offset=0&limit=1` | `total` = số lời mời đang chờ |

Tổng số tăng mà hệ thống không mời ai thì chạy lượt quét đầy đủ (lượt dọn) cho Team đó.
Số đếm chỉ dùng để **quyết định có quét hay không**, không bao giờ dùng để gỡ ai.

### 1.1 Lệch thì chỉ đọc đúng phần lệch

Quét nhẹ thấy `/users` **nhiều hơn** số hệ thống đang biết k người thì không quét hết danh sách,
chỉ đọc `limit = k + dư` (dư 2–3 người, phòng lúc đọc đang có người nhận lời mời).
Ví dụ lệch 2 người thì đọc khoảng 4–5 dòng: 1 request thay cho cả chục trang.

- **Số hệ thống đang biết** = `total` của lần quét đầy đủ gần nhất, cộng hoặc trừ các lần mời / gỡ của chính hệ thống sau đó.
  Không so với số khách trong DB, vì `total` còn có owner, admin, email được miễn.
- Đọc xong, mỗi email lạ trong k + dư dòng đó đi theo đúng luật của lượt dọn: người lạ, người tự nâng quyền admin…
- **Rơi về quét đầy đủ** khi:
  - `/users` **ít hơn** số đang biết (có người ra): đọc vài dòng đầu không biết được ai ra.
  - Trong k + dư dòng không thấy đủ k email mới (thứ tự danh sách không như mong đợi, hoặc vừa có người vào vừa có người ra).
  - Lệch lớn hơn một ngưỡng (vd 10 người): quét đầy đủ cho chắc.

**Phải kiểm tra trước khi làm:** cách này chỉ đúng nếu `/users` trả **người mới vào ở đầu danh sách**
(theo `created_time` mới nhất trước). Chưa thử. Lần thử trên 1 Team nhỏ (mục 4 bước 3) phải xem thứ tự này:
đọc vài dòng đầu, so `created_time`, và xem một người vừa được mời rồi nhận lời có hiện ở đầu không.
Nếu thứ tự không theo thời gian thì bỏ mục 1.1, chỉ giữ "lệch thì quét đầy đủ".

## 2. Đã thử thật (2026-12-15, hệ thống cũ, chỉ GET, qua proxy)

- Mỗi trang của `/users` và `/invites` đều có `total`, kể cả khi `limit=1`:
  `{ "items": [1 dòng], "total": N, "limit": 1, "offset": 0 }`.
- `total` **đúng**: đọc ở `offset = total − 1` ra 1 dòng, ở `offset = total` ra 0 dòng (cả hai danh sách).
- **Điểm lạ:** `/invites` đọc ở vị trí đã quá cuối thì trả `total: 0`. Vì vậy **chỉ tin `total` ở `offset=0`**.
- Code hiện có đã đọc `total` (`backend/src/shared/chatgpt/parse.ts`, `extractTotal`), chưa có hàm đếm riêng.

## 3. Giới hạn gọi API

- `backend-api` là API nội bộ, OpenAI **không công bố** giới hạn. Cộng đồng chỉ có báo cáo 429 ở endpoint khác.
- Hệ thống cũ từng bị 429 liên tục ở Team lớn khi quét đầy đủ khoảng 2 phút một lượt (nhiều trang 50–100 dòng mỗi lượt).
  Giãn lượt dọn ra khoảng 15 phút thì 429 gần như hết. Team nhỏ gần như không bị.
- Đếm nhanh nhẹ hơn nhiều: 1–2 request mỗi lần, mỗi request 1 dòng, luôn ở vị trí 0.
  Nhưng chưa biết giới hạn tính theo **số request** hay theo **lượng dữ liệu**, nên phải thử trước.

## 4. Khi triển khai

1. Thêm hàm đếm vào `shared/chatgpt/operations.ts`: trả `{ users, invites }`, thiếu `total` thì trả "không rõ".
   Đi qua hàng chờ theo Team như mọi request khác.
   Thêm hàm đọc k dòng đầu của `/users` cho mục 1.1. Mỗi Team lưu `total` đã biết để so lần sau.
2. Chu kỳ đếm để trong **Cài đặt** (mặc định 90 giây), không ghi cứng.
3. Thử trước trên **1 Team nhỏ** vài giờ, theo dõi 429 và Cloudflare. Ổn thì mới bật cho các Team khác.
4. Các Team đếm **so le nhau**, không gọi cùng một lúc qua một proxy.
5. Gặp 429 hoặc Cloudflare: **dừng đếm Team đó** một thời gian, không thử lại ngay. Việc đếm là phụ, không được lấy phần request của mời, gỡ, dọn.
6. Bỏ qua Team đang có job chạy (đằng nào cũng đang quét) và Team đang tạm dừng.
7. Không ghi `audit_log` cho mỗi lần đếm (90 giây × 20 Team là rất nhiều dòng). Chỉ ghi khi số đếm làm chạy một lượt quét.

## 5. Cần lưu ý

- `total` của `/users` có cả owner, admin, email được miễn. Một email vừa có lời mời vừa đã vào có thể bị tính hai lần.
  So sánh theo **thay đổi** của tổng số giữa hai lần đếm, không so với số ghế trong DB.
- Có người vào và có người ra trong cùng một khoảng thì tổng số không đổi. Lượt dọn định kỳ vẫn phải giữ để bắt trường hợp này.
