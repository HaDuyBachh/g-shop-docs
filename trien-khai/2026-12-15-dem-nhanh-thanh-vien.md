# Quét nhẹ Team: bắt người lạ, lời mời lạ và người tự lên quyền (ghi 2026-12-15, cập nhật 2026-12-16)

> **Chưa làm.** Sẽ triển khai sau, khi hệ thống chạy thật.
> Mục đích: biết sớm khi có người lạ vào Team hoặc có người leo lên quyền owner, admin, rồi gỡ đi. Không phải chờ lượt dọn xoay vòng (9 Team, mỗi lượt cách nhau ít nhất 10 phút, nên mỗi Team khoảng 1,5 giờ mới được quét lại).
> Lỗ hổng hiện tại của phần canh quyền: `van-de.md` §1.

## 1. Cách làm đã chốt (16/12)

| Việc | Chu kỳ | Request mỗi Team |
|---|---|---|
| **Đếm** `GET /users?offset=0&limit=1&query=`, lấy `total` | 60–90 giây (để trong Cài đặt) | 1 |
| **Quét đầy đủ** khi số đếm lệch: đọc hết người dùng và lời mời | Khi lệch | 2–4 trang người dùng + 1 trang lời mời |
| **Quét định kỳ** như trên | 15–30 phút, **chạy cả khi dọn tự động tắt** | như trên |

- **Không đếm `/invites`** ở lượt đếm. Lời mời đang chờ, kể cả mang quyền admin, chưa làm được gì trong Team. Khi người đó nhận lời mời thì `/users` tăng 1, và lần đếm kế tiếp sẽ thấy.
- **Số lệch so với số hệ thống đang biết** (tăng hoặc giảm) thì quét đầy đủ.
  - Số đang biết = `total` của lần quét đầy đủ gần nhất, cộng trừ các lần mời và gỡ của chính hệ thống.
  - Khách nhận lời mời cũng làm số tăng. **Cứ tăng là quét**, không trừ bớt theo số lời mời đang chờ của mình. Nếu trừ bớt, kẻ trộm có thể lọt vào đúng lúc khách còn lời mời chưa nhận. Mỗi Team chỉ vài lần mỗi ngày.
- **Quét định kỳ** bắt những gì số đếm không thấy:
  - người đang trong Team được nâng lên admin (tổng số không đổi);
  - một người vào và một người ra trong cùng khoảng.

Số đếm chỉ dùng để **quyết định có quét hay không**, không bao giờ dùng để gỡ ai.

### 1.1 Lượt quét đầy đủ làm gì

Theo đúng thứ tự (code hiện có đã làm phần lớn, `backend/src/modules/seats/`):

1. Gmail owner phải có quyền owner. Không có thì cảnh báo khẩn và tạm dừng Team.
2. **Người có quyền quản trị** (trừ Gmail owner và email miễn trừ), kể cả lời mời mang quyền admin: gỡ trước tiên, cảnh báo khẩn.
3. **Lời mời lạ** (email không phải khách của mình): gỡ. Gỡ lời mời không đụng tới người đã vào Team.
4. **Người lạ** đã vào Team: gỡ theo luật dọn tự động.
5. **Nhiều người lạ cùng lúc** (từ 3–5 người trở lên, con số để trong Cài đặt): thêm cảnh báo khẩn "Team có thể đã bị chiếm quyền", kèm hướng dẫn đổi mật khẩu Gmail owner và xem lại danh sách admin bên ChatGPT. Người lạ vẫn quay lại liên tục sau khi gỡ thì tạm dừng Team, để Owner xử lý tay.

Gỡ không có lệnh theo danh sách: **mỗi người một lệnh** (`DELETE /invites` với một email, `DELETE /users/<id>`). Giữa hai lệnh nghỉ 8–15 giây. 20 người lạ mất khoảng 3–5 phút.

## 2. Đã thử thật

Trên hệ thống cũ, chỉ GET, qua proxy.

### 2.1 Ngày 15/12: `total`

- Mỗi trang của `/users` và `/invites` đều có `total`, kể cả khi `limit=1`: `{ "items": [1 dòng], "total": N, "limit": 1, "offset": 0 }`.
- `total` **đúng**: đọc ở `offset = total − 1` ra 1 dòng, ở `offset = total` ra 0 dòng (cả hai danh sách).
- **Điểm lạ:** `/invites` đọc ở vị trí đã quá cuối thì trả `total: 0`. Vì vậy **chỉ tin `total` ở `offset=0`**.
- Code hiện có đã đọc `total` (`backend/src/shared/chatgpt/parse.ts`, `extractTotal`), chưa có hàm đếm riêng.

### 2.2 Ngày 16/12: lời mời của 3 Team chọn ngẫu nhiên (8 GET)

| | Team A | Team B | Team C |
|---|---|---|---|
| Người trong Team (ChatGPT / DB cũ) | 196 / 196 | 194 / 193 | 175 / 175 |
| Lời mời đang chờ | 5 | 9 | 3 |
| Quyền của lời mời | đều `standard-user` | đều `standard-user` | đều `standard-user` |
| Lời mời có email không có trong DB cũ | 2 | 8 (7 tạo trong ngày) | 2 |

- **Team lớn: 175–196 người**, không phải vài chục. Quét đầy đủ tốn 2–4 trang, nên đếm bằng `limit=1` đáng giá.
- **Lời mời ít** (3–9 mỗi Team): đọc hết lời mời chỉ 1 request.
- Số người trên ChatGPT gần như khớp DB (lệch 0–1), nên so tổng số là dùng được.
- Có lời mời của khách đã gỡ và lời mời quá 30 ngày chưa nhận: lời mời cũ chưa được dọn.
- Lời mời không có trong DB cũ nhiều khả năng được thêm tay ngoài hệ thống (hệ thống cũ ghi khách vào DB khi mời).
- 1 trong 9 Team có token đã hết hạn 31 ngày (trả 401). Chỉ gọi Team còn token.
- Mỗi lời mời có trường `creation_source` (và `account_user_created_time`, `status`…). **Chưa xem giá trị.** Nếu `creation_source` phân biệt được mời qua API hay trên giao diện thì dùng để phát hiện thêm tay.

## 3. Giới hạn gọi API

- `backend-api` là API nội bộ, OpenAI **không công bố** giới hạn. Cộng đồng chỉ có báo cáo 429 ở endpoint khác.
- Hệ thống cũ từng bị 429 liên tục ở Team lớn khi quét đầy đủ khoảng 2 phút một lượt (nhiều trang 50–100 dòng mỗi lượt). Giãn lượt dọn ra khoảng 15 phút thì 429 gần như hết.
- Đếm nhẹ hơn nhiều: 1 request mỗi Team, 1 dòng, luôn ở vị trí 0. 9 Team, 90 giây một lần là khoảng 8.600 request mỗi ngày.
- Chưa biết giới hạn tính theo **số request** hay theo **lượng dữ liệu**, nên phải thử trước.

## 4. Khi triển khai

1. Thêm hàm đếm vào `shared/chatgpt/operations.ts`: trả `total` của `/users`, thiếu `total` thì trả "không rõ". Đi qua hàng chờ theo Team như mọi request khác. Mỗi Team lưu số đã biết để so lần sau.
2. Tách lượt quét định kỳ (canh quyền, lời mời lạ, người lạ) khỏi công tắc dọn tự động (`van-de.md` §1).
3. Chu kỳ đếm, chu kỳ quét định kỳ và ngưỡng "nhiều người lạ" để trong **Cài đặt**, không ghi cứng.
4. Thử trước trên **1 Team** vài giờ, theo dõi 429 và Cloudflare. Ổn thì mới bật cho các Team khác.
5. Các Team đếm **so le nhau**, không gọi cùng một lúc qua một proxy.
6. Gặp 429 hoặc Cloudflare: **dừng đếm Team đó** một thời gian, không thử lại ngay. Việc đếm là phụ, không được lấy phần request của mời, gỡ, dọn.
7. Bỏ qua Team đang có job chạy (đằng nào cũng đang quét), Team đang tạm dừng và Team có token hết hạn.
8. Không ghi `audit_log` cho mỗi lần đếm. Chỉ ghi khi số đếm làm chạy một lượt quét.
