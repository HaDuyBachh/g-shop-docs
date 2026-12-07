# Kiến trúc backend Node.js cho một hệ thống nhỏ

Ghi chú học kiến trúc: dựng một backend Node.js quy mô nhỏ, học lại những ý tưởng tốt của một backend lớn đang chạy (kiểu `user-v2` trong `user_v2_architecture_README.md`), đồng thời bỏ những phần nặng hoặc yếu.

Tài liệu chỉ nói về kiến trúc: không có code, không chọn thư viện. Tên module, nghiệp vụ, đường dẫn đều là ví dụ minh họa.

Đọc kèm:

- `frontend_architecture_README.md`: tầng BFF phía trước.
- `user_v2_architecture_README.md`: backend lớn được dùng làm hình mẫu.

---

## Mục lục

1. [Bối cảnh và mục tiêu](#1-bối-cảnh-và-mục-tiêu)
2. [Hình dạng tổng thể](#2-hình-dạng-tổng-thể)
3. [Học gì từ backend lớn](#3-học-gì-từ-backend-lớn)
4. [Không chép gì](#4-không-chép-gì)
5. [Module và ranh giới](#5-module-và-ranh-giới)
6. [Bên trong một module](#6-bên-trong-một-module)
7. [Một request đi qua hệ thống](#7-một-request-đi-qua-hệ-thống)
8. [Hợp đồng API](#8-hợp-đồng-api)
9. [Danh tính và ranh giới tin cậy](#9-danh-tính-và-ranh-giới-tin-cậy)
10. [Lỗi](#10-lỗi)
11. [Dữ liệu và transaction](#11-dữ-liệu-và-transaction)
12. [Cấu hình và secret](#12-cấu-hình-và-secret)
13. [Quan sát hệ thống: log, trace](#13-quan-sát-hệ-thống-log-trace)
14. [Chiến lược test](#14-chiến-lược-test)
15. [Lớn dần theo quy mô](#15-lớn-dần-theo-quy-mô)
16. [Quyết định cần chốt trước khi dựng](#16-quyết-định-cần-chốt-trước-khi-dựng)
17. [Checklist](#17-checklist)

---

## 1. Bối cảnh và mục tiêu

### 1.1 "Hệ thống nhỏ" ở đây là gì

| Tiêu chí | Giá trị giả định |
|---|---|
| Team | 1–5 người |
| Nghiệp vụ | 3–5 mảng chính (ví dụ người dùng, đặt lịch, thông báo) |
| Bên gọi backend | 1 frontend BFF, có thể thêm 1 màn quản trị |
| Tải | Vừa phải, một tiến trình (có thể nhân bản) là đủ |
| Hạ tầng | 1 database quan hệ, vài dịch vụ ngoài |

### 1.2 Mục tiêu kiến trúc

1. Sửa một chức năng chỉ phải động vào một chỗ.
2. Quy tắc nghiệp vụ không dính vào HTTP hay database, nên test được dễ.
3. Hợp đồng giữa frontend và backend chỉ định nghĩa một lần.
4. An toàn mặc định: thiếu cấu hình thì dừng, không tin dữ liệu từ ngoài, không lộ lỗi nội bộ.
5. Đủ gọn để người mới đọc hiểu trong một buổi.
6. Khi lớn lên thì tách ra được, không phải viết lại.

---

## 2. Hình dạng tổng thể

```
Trình duyệt
 └─> Frontend BFF
      ├─ đọc session, biết "người đang thao tác là ai"
      ├─ validate input cho trải nghiệm người dùng
      └─ không trả chi tiết lỗi nội bộ ra trình duyệt
           │
           │  hợp đồng API chung + danh tính có chữ ký + trace id
           v
      Backend Node.js  (modular monolith, 1 lần deploy, nằm trong mạng nội bộ)
      ├─ Biên chung
      │    xác minh danh tính, kiểm tra request theo hợp đồng, làm sạch input,
      │    gắn trace id, che dữ liệu nhạy cảm trong log, chuyển lỗi thành response
      ├─ Module "Người dùng"  ─┐
      ├─ Module "Đặt lịch"     ├─ gọi nhau qua cửa công khai của module, trong cùng tiến trình
      ├─ Module "Thông báo"   ─┘
      └─ Hạ tầng dùng chung
           kết nối database, quản lý transaction, client gọi dịch vụ ngoài, gửi mail
                │
                ├─> Database
                └─> Dịch vụ ngoài
```

Ba quyết định nền:

| Quyết định | Lý do |
|---|---|
| **Modular monolith**, không microservice | Hệ nhỏ không đủ người vận hành nhiều service. Ranh giới module vẫn rõ như microservice |
| **Có BFF đứng trước** | Trình duyệt không chạm vào backend; session và UI ở một chỗ |
| **Backend trong mạng nội bộ, nhưng vẫn xác minh danh tính** | Phòng thủ nhiều lớp, không đặt toàn bộ niềm tin vào BFF |

---

## 3. Học gì từ backend lớn

| Ý tưởng | Ở backend lớn | Áp dụng cho hệ nhỏ |
|---|---|---|
| Chia theo nghiệp vụ | Mỗi bounded context là một module, bên trong chia theo domain | Mỗi mảng nghiệp vụ là một module, 3–5 module là đủ |
| Modular monolith | Nhiều module build chung một binary | Giữ nguyên |
| Module không dính vào bên trong nhau | Module không import code của nhau | Mỗi module có một cửa công khai, module khác chỉ đi qua cửa đó |
| 4 tầng, phụ thuộc hướng vào trong | tiếp nhận request → use case → domain ← hạ tầng | Giữ hướng phụ thuộc, gộp bớt tầng khi nghiệp vụ còn mỏng |
| 1 use case là 1 đơn vị | Mỗi use case một file, có đầu vào và đầu ra riêng | Giữ nguyên. Danh sách use case chính là "mục lục" của hệ thống |
| Value object tự kiểm tra | ID phải lớn hơn 0, email đúng định dạng… | Chỉ áp dụng cho vài khái niệm cốt lõi |
| Use case quyết định transaction | Use case mở và đóng transaction | Giữ nguyên |
| Nối phụ thuộc ở một chỗ lúc khởi động | Container dựng một lần; thiếu thành phần thì dừng | Giữ ý tưởng "một chỗ nối, thiếu thì dừng", bỏ container nhiều lớp |
| URL theo khuôn cố định | `/{context}/{version}/{resource}/{action}` | Giữ khuôn; version chỉ tăng khi phá vỡ tương thích |
| Envelope response thống nhất | Thành công trả `data`, thất bại trả `error` | Giữ, nhưng sửa phần mã lỗi (mục 10) |
| Xử lý chung ở biên | Middleware làm sạch Unicode, loại một số route khỏi log | Giữ: làm sạch input, che log, gắn trace id |
| Trace id xuyên hai phía | Frontend gắn trace id vào mọi request ghi | Giữ, và áp dụng cho cả request đọc |
| Backend không ra Internet | Chỉ BFF gọi được | Giữ nguyên |

---

## 4. Không chép gì

| Hiện trạng ở backend lớn | Vấn đề | Hệ nhỏ làm thế nào |
|---|---|---|
| Luôn trả HTTP 200, mã lỗi luôn "500" | Không phân loại được lỗi; monitoring HTTP không thấy lỗi | Status HTTP đúng nghĩa + danh sách mã lỗi nghiệp vụ có tên |
| Backend tin hoàn toàn `userId` mà BFF gửi | BFF viết sai một chỗ là lộ dữ liệu người khác | Danh tính đi kèm chữ ký, backend xác minh lại (mục 9) |
| Secret trong file config được commit | Ai đọc được repo là đọc được secret | Secret chỉ đến từ môi trường hoặc kho secret |
| Thiếu cấu hình DB thì dùng giá trị mặc định | Lỗi cấu hình bị che, âm thầm nối sai chỗ | Kiểm tra cấu hình lúc khởi động, thiếu là dừng |
| Hợp đồng viết tay hai lần (backend một bản, frontend một bản) | Hai bên lệch nhau, chỉ lộ ra lúc chạy | Một nguồn định nghĩa hợp đồng duy nhất (mục 8) |
| Module gọi nhau qua HTTP dù chung tiến trình | Thêm độ trễ, timeout, điểm lỗi | Gọi qua cửa công khai trong tiến trình; ranh giới giữ bằng quy tắc phụ thuộc |
| Interface và mock cho mọi thành phần, container DI bốn lớp | Nhiều nghi thức | Chỉ trừu tượng hóa chỗ thật sự có thể thay: DB, dịch vụ ngoài, mail |
| Bản cũ và bản mới chạy song song lâu dài | Một khái niệm nằm ở hai nơi | Tạo bản mới là phải có hạn chót gỡ bản cũ |
| Một module chứa khoảng 20 domain | Module phình to, khó nắm | Domain đủ lớn thì tách thành module riêng |
| Một module lỗi lúc khởi động làm cả hệ thống không lên | Lỗi lan rộng | Vẫn dừng khi thiếu cấu hình (an toàn hơn), nhưng thông báo lỗi phải chỉ rõ module nào, thiếu gì |

---

## 5. Module và ranh giới

### 5.1 Chọn module thế nào

- Chia theo **danh từ nghiệp vụ** mà người dùng hiểu (người dùng, đặt lịch, thanh toán, thông báo), không chia theo kỹ thuật (controller, service, model).
- Mỗi module sở hữu dữ liệu của mình. Module khác muốn đọc thì hỏi qua cửa công khai, không truy vấn thẳng vào bảng của module đó.
- Ít nhất một module "dùng chung" cho hạ tầng (DB, mail, gọi ngoài). Module này không chứa nghiệp vụ.

### 5.2 Quy tắc phụ thuộc giữa module

```
           ┌──────────────┐
           │  Người dùng  │  <── không phụ thuộc module nghiệp vụ nào
           └──────▲───────┘
                  │ cửa công khai
           ┌──────┴───────┐        ┌──────────────┐
           │   Đặt lịch   │ ─────> │  Thông báo   │
           └──────────────┘  cửa   └──────────────┘
                                    công khai

Tất cả ──> Hạ tầng dùng chung
```

| Quy tắc | Lý do |
|---|---|
| Chỉ phụ thuộc một chiều, không vòng | Vòng phụ thuộc làm không tách được module |
| Chỉ đi qua cửa công khai | Bên trong module thay đổi tự do |
| Hạ tầng dùng chung không phụ thuộc ngược vào module nghiệp vụ | Tránh hạ tầng biết nghiệp vụ |
| Có công cụ kiểm tra quy tắc tự động trong CI | Quy tắc chỉ ghi trong tài liệu thì sẽ bị phá |

### 5.3 Khi module cần phản ứng với việc xảy ra ở module khác

Ví dụ: đặt lịch xong thì gửi thông báo.

| Cách | Khi nào dùng |
|---|---|
| Gọi thẳng cửa công khai của module "Thông báo" | Mặc định cho hệ nhỏ, dễ hiểu, dễ debug |
| Phát sự kiện nội bộ, module "Thông báo" đăng ký nghe | Khi một việc kéo theo nhiều phản ứng, hoặc không muốn "Đặt lịch" biết về "Thông báo" |
| Hàng đợi bên ngoài | Chỉ khi cần chạy nền, thử lại, hoặc đã tách service |

---

## 6. Bên trong một module

### 6.1 Các phần

```
module/
├─ tiếp nhận request   # nhận request, kiểm tra theo hợp đồng, gọi use case, trả envelope
├─ use case            # mỗi use case một đơn vị; điều phối, quyết định transaction
├─ domain              # khái niệm và quy tắc nghiệp vụ thuần, không I/O
├─ hạ tầng             # truy cập database, gọi dịch vụ ngoài
└─ cửa công khai       # danh sách những gì module khác được phép dùng
```

| Phần | Trách nhiệm | Không làm |
|---|---|---|
| Tiếp nhận request | Chuyển request thành đầu vào use case, chuyển kết quả thành response | Chứa quy tắc nghiệp vụ, truy cập DB |
| Use case | Thực hiện một việc nghiệp vụ trọn vẹn; mở transaction | Biết về HTTP |
| Domain | Quy tắc: khi nào được đặt lịch, khi nào được hủy… | Gọi DB, gọi mạng |
| Hạ tầng | Đọc ghi dữ liệu, gọi bên ngoài | Quyết định nghiệp vụ |
| Cửa công khai | Đưa ra một số use case hoặc truy vấn cho module khác | Lộ chi tiết bên trong |

### 6.2 Hướng phụ thuộc

```
tiếp nhận request ──> use case ──> domain <── hạ tầng
```

Domain ở trung tâm, không biết ai dùng mình. Use case cần dữ liệu thì khai báo "cần một nơi lấy người dùng theo ID". Hạ tầng đáp ứng nhu cầu đó. Nhờ vậy, test use case chỉ cần thay hạ tầng bằng bản giả.

### 6.3 Gọn hơn backend lớn ở đâu

| Backend lớn | Hệ nhỏ |
|---|---|
| Luôn tách domain riêng | Nghiệp vụ còn mỏng thì gộp quy tắc vào use case. Tách domain khi cùng một quy tắc bị lặp ở nhiều use case |
| Trừu tượng hóa mọi repository | Chỉ trừu tượng hóa chỗ cần thay thế khi test hoặc có thể đổi nhà cung cấp |
| Container DI riêng cho từng tầng | Mỗi module có một chỗ tự nối phụ thuộc của mình; điểm khởi động gọi lần lượt từng module |

---

## 7. Một request đi qua hệ thống

Tình huống: người dùng đặt một lịch hẹn.

```
1. Trình duyệt
   └─ gửi form đặt lịch (chỉ có thông tin lịch, không có ID người dùng)

2. Frontend BFF
   ├─ kiểm tra Origin (chống CSRF)
   ├─ đọc session ──> biết người dùng là ai; không có thì chuyển trang đăng nhập
   ├─ kiểm tra input theo hợp đồng chung
   └─ gọi backend: kèm danh tính có chữ ký + trace id

   ──────────────── ranh giới BFF | backend ────────────────

3. Biên chung của backend
   ├─ xác minh chữ ký danh tính ──> sai thì trả 401
   ├─ kiểm tra request theo hợp đồng ──> sai thì trả 400
   ├─ làm sạch input
   └─ gắn trace id vào ngữ cảnh log

4. Module "Đặt lịch" ─ tiếp nhận request
   └─ chuyển request thành đầu vào use case "Đặt lịch" (danh tính lấy từ bước 3, không lấy từ body)

5. Use case "Đặt lịch"
   ├─ mở transaction
   ├─ hỏi module "Người dùng" qua cửa công khai: người này có được đặt không
   ├─ domain kiểm tra: khung giờ còn trống, chưa quá hạn mức, không trùng lịch
   │    └─ vi phạm ──> lỗi nghiệp vụ có tên (ví dụ "khung giờ đã đầy")
   ├─ hạ tầng ghi lịch hẹn
   ├─ đóng transaction
   └─ gọi module "Thông báo" qua cửa công khai (sau khi transaction thành công)

6. Đường về
   ├─ backend: 200 + data, hoặc 4xx + mã lỗi nghiệp vụ, hoặc 5xx + thông điệp chung
   ├─ BFF: lỗi nghiệp vụ ──> thông điệp dễ hiểu cho người dùng
   │       lỗi hệ thống  ──> ghi log + thông điệp chung
   └─ trình duyệt: cập nhật giao diện
```

Ba điểm cần nhớ:

- Danh tính đi theo đường riêng, có chữ ký, không bao giờ nằm trong body.
- Quy tắc nghiệp vụ nằm ở domain, không nằm ở BFF hay ở phần tiếp nhận request.
- Hiệu ứng phụ (thông báo) chạy sau khi dữ liệu chính đã ghi xong.

---

## 8. Hợp đồng API

### 8.1 Một nguồn duy nhất

```
          Định nghĩa hợp đồng (một nơi)
          ├─ request của từng use case
          ├─ response của từng use case
          └─ danh sách mã lỗi
                 │
     ┌───────────┴────────────┐
     v                        v
Frontend BFF               Backend
- kiểm tra input           - kiểm tra request ở biên
- kiểm tra response        - đảm bảo response đúng khuôn
- sinh type                - sinh tài liệu API
```

Sửa hợp đồng là cả hai phía cùng thấy ngay lúc build, không phải đợi đến lúc chạy.

### 8.2 Quy ước

| Hạng mục | Quy ước |
|---|---|
| URL | `/{context}/{version}/{resource}/{action}` hoặc theo REST, chọn một kiểu và dùng nhất quán |
| Đọc / ghi | Đọc dùng GET, ghi dùng POST (hoặc PUT/PATCH/DELETE nếu theo REST) |
| Tên field | Một kiểu viết duy nhất (ví dụ camelCase) cho toàn hệ thống |
| Envelope | Thành công: `data`. Thất bại: `error` gồm mã lỗi, thông điệp, trace id |
| Version | Chỉ tăng khi phá vỡ tương thích; bản cũ phải có hạn chót gỡ |
| Thời gian | Một định dạng và một múi giờ thống nhất trong hợp đồng |

---

## 9. Danh tính và ranh giới tin cậy

### 9.1 Ai tin ai

```
Trình duyệt ──(không tin)──> BFF ──(tin có điều kiện)──> Backend
                              │                           │
                     đọc session, biết            xác minh chữ ký
                     người dùng là ai             trước khi dùng danh tính
```

### 9.2 Nguyên tắc

| Nguyên tắc | Lý do |
|---|---|
| Danh tính không bao giờ lấy từ dữ liệu trình duyệt gửi lên | Chống IDOR |
| BFF chuyển danh tính xuống backend kèm chữ ký, có hạn ngắn | Backend tự xác minh, không phụ thuộc hoàn toàn vào việc BFF viết đúng |
| Backend kiểm tra quyền sở hữu ở use case | "Lịch hẹn này có phải của người này không" là quy tắc nghiệp vụ |
| Mọi endpoint mặc định yêu cầu danh tính; endpoint công khai phải khai báo rõ | Quên khai báo thì kết quả là "bị chặn", không phải "bị lộ" |
| Backend chỉ nhận kết nối từ mạng nội bộ | Lớp phòng thủ thêm, không thay cho xác minh danh tính |

So sánh với backend lớn: backend lớn chỉ dựa vào mạng nội bộ và việc BFF viết đúng. Hệ nhỏ thêm lớp xác minh ở backend, chi phí thấp nhưng chặn được cả nhóm lỗi IDOR.

---

## 10. Lỗi

### 10.1 Phân loại

| Loại | Ví dụ | Status | Thông điệp tới người dùng |
|---|---|---|---|
| Input sai hợp đồng | Thiếu field, sai định dạng | 400 | BFF hiển thị lỗi ở form |
| Chưa xác thực | Thiếu hoặc sai chữ ký danh tính | 401 | Chuyển trang đăng nhập |
| Không có quyền | Thao tác trên dữ liệu của người khác | 403 hoặc 404 | Thông điệp chung (không xác nhận dữ liệu có tồn tại) |
| Lỗi nghiệp vụ | Khung giờ đã đầy, quá hạn mức | 409 hoặc 422, kèm mã lỗi có tên | Thông điệp cụ thể theo mã lỗi |
| Lỗi hệ thống | DB không kết nối được, dịch vụ ngoài timeout | 5xx | Thông điệp chung + trace id để tra cứu |

### 10.2 Lỗi đi qua các tầng

```
domain / use case  ──> ném lỗi nghiệp vụ có tên
hạ tầng            ──> chuyển lỗi kỹ thuật thành lỗi hệ thống (không để lộ câu truy vấn, tên bảng)
biên chung         ──> map lỗi thành status + mã lỗi + trace id, ghi log chi tiết
BFF                ──> lỗi nghiệp vụ: thông điệp cho người dùng; lỗi hệ thống: thông điệp chung
```

Thông điệp kỹ thuật chỉ nằm trong log, không đi theo response.

---

## 11. Dữ liệu và transaction

| Nguyên tắc | Ghi chú |
|---|---|
| Mỗi module sở hữu bảng của mình | Chung một database vẫn được, nhưng chỉ module chủ được ghi |
| Use case quyết định ranh giới transaction | Một use case ghi thì một transaction |
| Không gọi dịch vụ ngoài bên trong transaction | Dịch vụ ngoài chậm sẽ giữ khóa DB lâu |
| Hiệu ứng phụ (mail, thông báo) chạy sau khi transaction thành công | Tránh gửi mail cho một thao tác đã bị rollback |
| Thay đổi schema có quy trình migration và có bản ghi | Không sửa tay trên môi trường thật |
| Dữ liệu theo từng người dùng không được cache dùng chung | Tránh người này thấy dữ liệu của người khác |

---

## 12. Cấu hình và secret

```
Khởi động
 ├─ đọc cấu hình từ môi trường
 ├─ kiểm tra đủ và đúng định dạng
 │    └─ thiếu hoặc sai ──> dừng, báo rõ thiếu gì (không dùng giá trị mặc định cho thông tin kết nối)
 ├─ nối phụ thuộc từng module
 │    └─ module nào thiếu thành phần ──> dừng, báo rõ module nào
 └─ mở cổng nhận request
```

| Nguyên tắc | Lý do |
|---|---|
| Secret chỉ đến từ môi trường hoặc kho secret, không nằm trong repo | Chống lộ secret |
| Cấu hình không phải secret (timeout, URL công khai) có thể nằm trong file theo môi trường | Dễ đọc, dễ so sánh giữa các môi trường |
| Không có giá trị mặc định cho thông tin kết nối DB và dịch vụ ngoài | Lỗi cấu hình phải lộ ra ngay |
| Có endpoint kiểm tra sức khỏe | Hạ tầng biết khi nào tiến trình sẵn sàng |

---

## 13. Quan sát hệ thống: log, trace

| Hạng mục | Quy ước |
|---|---|
| Trace id | Sinh ở BFF, đi theo mọi request xuống backend, có trong mọi dòng log và trong response lỗi |
| Định dạng log | Có cấu trúc (trường cố định), không phải câu tự do |
| Mức log | Lỗi hệ thống: error. Lỗi nghiệp vụ: info hoặc warn. Request thường: info |
| Che dữ liệu | Không ghi mật khẩu, token, thông tin cá nhân. Route nhận dữ liệu nhạy cảm được khai báo một lần ở biên chung |
| Chỉ số | Số request, độ trễ, tỉ lệ lỗi theo status, theo từng use case |
| Cảnh báo | Theo tỉ lệ 5xx và độ trễ, không theo từng dòng log |

Status HTTP đúng nghĩa (mục 10) là điều kiện để chỉ số và cảnh báo có ý nghĩa.

---

## 14. Chiến lược test

```
            ┌──────────────┐
            │ End-to-end   │  ít: vài luồng chính qua BFF + backend
            ├──────────────┤
            │ Tích hợp     │  vừa: từng module với database thật (môi trường test)
            ├──────────────┤
            │ Use case     │  nhiều: hạ tầng thay bằng bản giả
            ├──────────────┤
            │ Domain       │  nhiều: quy tắc nghiệp vụ thuần, nhanh nhất
            └──────────────┘
      + Test hợp đồng: kiểm tra response thật khớp định nghĩa hợp đồng
      + Test quy tắc phụ thuộc giữa module trong CI
```

| Tầng test | Bắt được lỗi gì |
|---|---|
| Domain | Sai quy tắc nghiệp vụ |
| Use case | Sai điều phối, thiếu kiểm tra quyền sở hữu, sai transaction |
| Tích hợp | Sai truy vấn, sai migration |
| Hợp đồng | Frontend và backend lệch nhau |
| End-to-end | Luồng chính bị gãy |

---

## 15. Lớn dần theo quy mô

| Giai đoạn | Dấu hiệu | Cách làm |
|---|---|---|
| Bắt đầu | 1–2 người, 2–3 module | Mỗi module có tiếp nhận + use case + hạ tầng; chưa tách domain riêng |
| Nghiệp vụ dày lên | Quy tắc bị lặp ở nhiều use case | Tách domain, thêm value object, mở rộng danh sách mã lỗi |
| Nhiều bên gọi | Thêm màn quản trị, đối tác | Thêm version cho hợp đồng; tách quyền theo vai trò |
| Một module lệch tải hoặc có team riêng | Module đó cần scale hoặc deploy riêng | Tách module đó thành service; cửa công khai trở thành API mạng hoặc hàng đợi |
| Nhiều service | Có 3 service trở lên | Lúc này mới cân nhắc các thứ của hệ lớn: client riêng theo context, gateway, tracing phân tán |

Nhờ có cửa công khai và quy tắc phụ thuộc từ đầu, bước tách service chỉ thay cách gọi (từ gọi trong tiến trình sang gọi qua mạng), không phải viết lại logic bên trong.

---

## 16. Quyết định cần chốt trước khi dựng

| # | Câu hỏi | Gợi ý |
|---|---|---|
| 1 | Có thật sự cần backend riêng? | Chỉ một frontend dùng và không có bên khác gọi: BFF tự làm backend là đủ (mục 7.1 tài liệu frontend) |
| 2 | Danh sách module ban đầu là gì? | 3–5 module theo danh từ nghiệp vụ |
| 3 | Danh tính đi từ BFF xuống backend thế nào? | Có chữ ký, hạn ngắn, backend xác minh |
| 4 | Hợp đồng định nghĩa ở đâu? | Một nơi duy nhất, hai phía cùng dùng |
| 5 | Kiểu URL: khuôn `context/version/resource/action` hay REST? | Chọn một, dùng nhất quán |
| 6 | Danh sách mã lỗi và quy ước status | Viết thành bảng ngay từ đầu |
| 7 | Quy tắc phụ thuộc giữa module | Vẽ sơ đồ và đưa vào kiểm tra tự động |
| 8 | Quy trình migration database | Có bản ghi, không sửa tay |
| 9 | Log và trace id | Định dạng và các trường bắt buộc |

---

## 17. Checklist

### Kiến trúc

- [ ] Module chia theo nghiệp vụ, không chia theo kỹ thuật.
- [ ] Module chỉ gọi nhau qua cửa công khai; không có vòng phụ thuộc.
- [ ] Mỗi use case là một đơn vị, có đầu vào và đầu ra rõ ràng.
- [ ] Domain không có I/O.
- [ ] Phụ thuộc được nối ở một chỗ lúc khởi động.

### Hợp đồng và lỗi

- [ ] Hợp đồng định nghĩa một nơi, frontend và backend cùng dùng.
- [ ] Status HTTP đúng nghĩa, lỗi nghiệp vụ có mã lỗi tên rõ ràng.
- [ ] Response lỗi không chứa chi tiết kỹ thuật, có trace id.

### Bảo mật

- [ ] Danh tính không lấy từ dữ liệu trình duyệt gửi lên.
- [ ] Backend xác minh danh tính, kiểm tra quyền sở hữu ở use case.
- [ ] Endpoint mặc định yêu cầu danh tính; endpoint công khai được khai báo rõ.
- [ ] Secret không nằm trong repo; thiếu cấu hình thì dừng.
- [ ] Log không chứa mật khẩu, token, thông tin cá nhân.
- [ ] Dữ liệu theo người dùng không bị cache dùng chung.

### Vận hành

- [ ] Trace id đi xuyên BFF và backend.
- [ ] Có endpoint kiểm tra sức khỏe.
- [ ] Có chỉ số tỉ lệ lỗi và độ trễ theo use case.
- [ ] Migration database có quy trình.
- [ ] Test domain, use case, tích hợp, hợp đồng, quy tắc phụ thuộc chạy trong CI.
