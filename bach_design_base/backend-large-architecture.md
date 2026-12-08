# Kiến trúc backend "user-v2" và quan hệ với frontend BFF

Ghi chú học kiến trúc, đọc tiếp theo `frontend_architecture_README.md`. Tài liệu đó dừng ở bước "Backend (ví dụ Go/Gin, tổ chức theo bounded context)". Tài liệu này mở hộp đen đó ra: một service backend tên `user-v2` được tổ chức thế nào, và nó khớp với từng tầng của frontend Next.js ra sao.

Tên tổ chức, tên các module khác, host, bảng DB, dịch vụ ngoài đều là tên giả. Code trích dẫn đã rút gọn. Chỉ giữ tên thư mục/hàm mang tính cấu trúc chung (`api/client`, `routes`, `application`...) để đối chiếu với code. Không dùng làm giá trị thật.

---

## Mục lục

1. [user-v2 là gì](#1-user-v2-là-gì)
2. [Vị trí trong toàn hệ thống](#2-vị-trí-trong-toàn-hệ-thống)
3. [Bên trong user-v2](#3-bên-trong-user-v2)
4. [Ánh xạ frontend và user-v2](#4-ánh-xạ-frontend-và-user-v2)
5. [Ví dụ một luồng đầy đủ](#5-ví-dụ-một-luồng-đầy-đủ)
6. [Ranh giới tin cậy: ai chịu trách nhiệm xác thực](#6-ranh-giới-tin-cậy-ai-chịu-trách-nhiệm-xác-thực)
7. [Các đặc điểm cần biết khi làm việc](#7-các-đặc-điểm-cần-biết-khi-làm-việc)
8. [Thêm một endpoint mới từ đầu đến cuối](#8-thêm-một-endpoint-mới-từ-đầu-đến-cuối)
9. [Thứ tự đọc code khi mới vào](#9-thứ-tự-đọc-code-khi-mới-vào)
10. [Câu hỏi tự kiểm tra](#10-câu-hỏi-tự-kiểm-tra)

---

## 1. user-v2 là gì

`user-v2` là một **bounded context** ở backend, phụ trách nghiệp vụ xoay quanh người dùng: hồ sơ, đăng ký, rút khỏi hệ thống, cài đặt mail, liên kết tài khoản ngoài (OAuth), điểm thưởng, phiếu quà tặng, hồ sơ sức khỏe, tài khoản doanh nghiệp...

| Thuộc tính | Giá trị |
|---|---|
| Ngôn ngữ / framework | Go + Gin (HTTP), GORM (MySQL) |
| Kiến trúc | Clean Architecture + DDD, chia theo domain |
| Kiểu triển khai | Go module, **không có `main.go` riêng**. Được một binary API chung import và gắn route vào |
| Quy mô (tham khảo) | khoảng 130 route, khoảng 20 domain con |
| Tiền tố URL | `/user/v2/...` |

### Vì sao tên là "v2"

Hệ thống có sẵn một module `user` cũ (v1). Thay vì sửa module cũ, đội tạo module mới `user-v2` và cho cả hai cùng chạy:

```
/user/v1/...   ──> module user     (cũ, vẫn giữ vài chức năng như đăng nhập bằng mật khẩu)
/user/v2/...   ──> module user-v2  (mới, chức năng mới viết ở đây)
```

Cùng "context" là `user`, khác "version". Đây chính là lý do frontend khai báo context và version tách riêng trong `config/` (xem mục 4).

---

## 2. Vị trí trong toàn hệ thống

```
Trình duyệt
 └─> Next.js (BFF)
      ├─ Server Component / Server Action / Route Handler
      └─ api/client/apiClient.ts
           │  HTTP nội bộ: {API_ORIGIN}/{context}/{version}/{controller}/{action}
           v
      Binary API chung (modular monolith)
      ├─ cmd/main.go ──> cmd/route.go
      │     RegisterRoutes(r):
      │       userRoutes.RegisterRoutes(r)       ──> /user/v1/*
      │       userV2Routes.RegisterRoutes(r)     ──> /user/v2/*   <── tài liệu này
      │       catalogRoutes.RegisterRoutes(r)    ──> /catalog/v1/*
      │       bookingRoutes.RegisterRoutes(r)    ──> /booking/v1/*
      │       commonRoutes.RegisterRoutes(r)     ──> /common/v1/*  (gửi mail, thông báo chat)
      │       ...
      └─ go.mod: replace example.org/user-v2 => ../user-v2   (mỗi module là 1 thư mục/repo riêng)
           │
           ├─> MySQL (dùng chung)
           ├─> Dịch vụ ngoài (OAuth provider, API điểm thưởng, API sức khỏe...)
           └─> Gọi ngược vào chính binary qua HTTP (/common/v1/mail/send ...)
```

Ý chính:

- **Modular monolith**: mỗi bounded context là một Go module riêng (repo riêng), nhưng build chung thành một binary. Dockerfile copy tất cả thư mục module vào, `go.mod` của binary chung dùng `replace` để trỏ tới thư mục local.
- Ưu điểm: deploy một lần, không cần service mesh, gọi chung DB. Nhược điểm: một module lỗi lúc khởi động (`log.Fatalf`) thì cả binary không lên.
- Các module **không import code của nhau**. Khi `user-v2` cần gửi mail, nó gọi HTTP sang `/common/v1/mail/send` dù cùng process. Ranh giới module được giữ bằng HTTP, không bằng import.

---

## 3. Bên trong user-v2

### 3.1 Cấu trúc thư mục

```
user-v2/
├─ routes/routes.go           # RegisterRoutes(): load config, dựng DI container, khai báo route
├─ config/                    # config.yaml theo môi trường (local / staging / production)
├─ internal/
│  ├─ di/modules/             # DI container: Core → Repository → UseCase → Handler + module từng domain
│  ├─ shared/                 # dùng chung giữa domain
│  │  ├─ presentation/        #   middleware làm sạch Unicode
│  │  ├─ infrastructure/      #   kết nối DB, HTTP client, transaction
│  │  ├─ domain/              #   interface TransactionManager
│  │  ├─ valueobjects/        #   Email, Name...
│  │  └─ services/            #   gửi mail, thông báo chat
│  ├─ user/                   # một domain
│  │  ├─ presentation/        #   handler Gin: bind request, gọi usecase, trả response
│  │  ├─ application/         #   usecase: 1 file = 1 use case, kèm Cmd (input) và Response (output)
│  │  ├─ domain/              #   entity, value object, interface repository, domain service
│  │  ├─ infrastructure/      #   cài đặt repository bằng GORM, client gọi dịch vụ ngoài
│  │  └─ integration/         #   test end-to-end của domain
│  ├─ corporation/  point/  gift/  healthcare/  ...   # các domain khác, cùng 4 tầng
│  └─ testing/
└─ pkg/
   ├─ response/               # ReturnResponse(): định dạng {data} / {error} chung
   └─ utils/                  # thời gian, mask, chuyển kiểu an toàn, cache TTL...
```

### 3.2 Bốn tầng và hướng phụ thuộc

```
presentation ──> application ──> domain <── infrastructure
 (handler)       (usecase)       (entity,     (GORM repo,
                                  interface)   API client)
```

| Tầng | Trách nhiệm | Không làm |
|---|---|---|
| presentation | Bind JSON/query vào `Cmd`, validate cú pháp bằng tag (`binding:"required"`), gọi usecase, trả `ReturnResponse` | Truy vấn DB, viết logic nghiệp vụ |
| application | Điều phối use case: tạo value object, gọi repository, mở transaction, ghép kết quả | Biết Gin hay GORM |
| domain | Quy tắc nghiệp vụ: entity, value object (ví dụ `UserID` phải > 0), interface repository | Phụ thuộc tầng nào khác |
| infrastructure | Cài đặt interface của domain: GORM, HTTP client gọi bên ngoài | Chứa quy tắc nghiệp vụ |

Domain chỉ khai báo **interface** `UserRepository`. Infrastructure cài đặt nó. Usecase nhận interface qua constructor, nên test usecase chỉ cần mock repository.

### 3.3 DI container

`routes.RegisterRoutes()` dựng container một lần lúc khởi động:

```
config.LoadConfig(".../config.yaml")
 └─ NewModularContainer(cfg)
     ├─ CoreModule        # DB, config, HTTP client, mail, transaction manager
     ├─ RepositoryModule  # các repository dùng chung
     ├─ UseCaseModule
     ├─ HandlerModule
     └─ Module từng domain: UserModule, PointModule, GiftModule, ...
          mỗi module tự new repository → usecase → handler của domain đó
 └─ validateContainer()   # thiếu handler nào thì dừng khởi động
 └─ router.Group("/user").Use(UnicodeSanitizeMiddleware).Group("/v2") ...
```

Không dùng thư viện DI. Mọi thứ nối bằng constructor viết tay, đọc từ trên xuống là thấy phụ thuộc.

### 3.4 Quy ước URL

```
/user/v2/{resource}/{action}
         └ nhóm route  └ hành động (kebab-case)

ví dụ:  GET  /user/v2/user/info
        POST /user/v2/user/update
        POST /user/v2/otp/send
        GET  /user/v2/user/gift-tickets/history
```

Đọc dữ liệu dùng GET (tham số qua query), ghi dùng POST (body JSON). Gần như không dùng PUT/DELETE.

---

## 4. Ánh xạ frontend và user-v2

### 4.1 Bảng tương ứng từng mảnh

| Frontend (Next.js) | user-v2 (Go) | Ghi chú |
|---|---|---|
| `config/fetch.ts` → `context.user_v2 = { name: 'user', version: 'v2' }` | `router.Group("/user").Group("/v2")` | Hai phía phải khớp tiền tố |
| `api/client/apiClient.ts` (`requestReadApi`, `requestWriteApi`) | Gin router của binary chung | Ghép URL, gắn header, parse envelope |
| `api/client/userApiClient_v2.ts` | `routes/routes.go` của user-v2 | Wrapper cố định context/version |
| `api/user_v2/<useCase>.ts` (khoảng 95 file) | 1 method handler + 1 file usecase | 1 use case đi xuyên 2 repo |
| tham số `controller` | nhóm route (`user`, `otp`, `email-change`...) | |
| tham số `action` | đường dẫn route (`verify-birthday`...) | |
| `params` (object JS) | struct `Cmd` có tag `json:"..."` | Tên field camelCase phải trùng tag JSON |
| `guardCallback` (type guard) | struct `Response` có tag `json:"..."` | Validate response ở frontend |
| `processResponse()` | `pkg/response.ReturnResponse()` | Cùng hợp đồng envelope (4.2) |
| header `X-User-Agent`, `X-Access-Ip`, `X-Referer` | handler đọc khi cần ghi log/lịch sử | Thông tin người dùng thật, vì request đến từ server Next.js |
| query `_traceId`, `_userId` | log | Đối chiếu log hai phía |

### 4.2 Hợp đồng envelope

user-v2 **luôn trả HTTP 200**:

```jsonc
// Thành công
{ "data": { *...* } }

// Lỗi (mọi loại lỗi)
{ "error": { "code": "500", "message": "Birthday verification failed: failed to get user: ..." } }
```

Frontend xử lý trong `processResponse()`:

```
HTTP khác 2xx           ──> FetchError            (user-v2 gần như không trả, trừ khi binary sập / proxy lỗi)
{ error: {...} }        ──> ApiError              (mọi lỗi của user-v2 rơi vào đây)
{ data } sai type guard ──> UnexpectedTypeError   (hai phía lệch struct)
không phải data/error   ──> ExternalServiceError
hợp lệ                  ──> trả data
```

Hệ quả: frontend **không phân biệt được** lỗi nghiệp vụ (dữ liệu không hợp lệ) với lỗi hệ thống (DB chết) chỉ bằng `code`, vì code luôn là `"500"`. Muốn phân biệt thì phải thiết kế ngay trong `data`, ví dụ trả `{ verified: false }` thay vì trả lỗi. Đây là điểm "trả lỗi kèm HTTP 200" mà mục 5.5 của tài liệu frontend đã nhắc.

### 4.3 Validate hai lần, mỗi bên một việc

```
Server Action / Route Handler      user-v2 handler                 user-v2 usecase / domain
 kiểm định dạng cho UX         ──>  binding tag (cú pháp)      ──>  value object + quy tắc nghiệp vụ
 (8 chữ số, ngày hợp lệ)            required, datetime=20060102     UserID > 0, so khớp dữ liệu DB
```

Frontend validate để báo lỗi sớm cho người dùng. Backend validate vì không được tin bất kỳ ai gọi tới. Không bên nào bỏ được.

---

## 5. Ví dụ một luồng đầy đủ

Tình huống (đơn giản hóa): trước khi vào một màn nhạy cảm, người dùng phải nhập lại ngày sinh. Sai 3 lần liên tiếp thì bị đăng xuất.

```
1. Trình duyệt
   └─ <form action={verifyBirthdayAction}>  chỉ gửi field "birthday"

2. Middleware Next.js
   └─ Server Action: Origin sai thì trả 400

3. Server Action  app/verify-birthday/action.ts  ('use server')
   ├─ birthday không phải 8 chữ số hoặc ngày không tồn tại ──> trả { error } (không gọi backend)
   ├─ userId = await fetchLoginUserId()            <── lấy từ SESSION, không lấy từ form
   │   └─ không có ──> redirect('/users/login/')
   └─ verifyBirthday({ userId, birthday })

4. api/user_v2/verifyBirthday.ts
   └─ requestWriteUserV2Api({ controller: 'user', action: 'verify-birthday',
                              method: 'POST', params: { userId, birthday },
                              guardCallback: isVerifyBirthdayResponse })
      catch ──> console.error + trả null

5. api/client/userApiClient_v2.ts ──> apiClient.requestWriteApi
   └─ POST {API_ORIGIN}/user/v2/user/verify-birthday?_traceId=...&_userId=...
      header: X-User-Agent / X-Access-Ip / X-Referer / Content-Type

   ─────────────── ranh giới Next.js | binary API ───────────────

6. Gin router của binary chung
   └─ nhóm /user ──> UnicodeSanitizeMiddleware (xóa ký tự biến thể, thay ký tự ngoài BMP bằng ■)
      └─ nhóm /v2/user ──> POST /verify-birthday ──> UserHandler.VerifyBirthday

7. presentation  internal/user/presentation/user_handler.go
   ├─ c.ShouldBindJSON(&cmd)   // VerifyBirthdayCmd{ UserID int32 `binding:"required"`,
   │                           //                    Birthday string `binding:"required,datetime=20060102"` }
   │   └─ lỗi ──> ReturnResponse(c, nil, wrap(err, "Invalid request parameters"))
   └─ verifyBirthdayUsecase.Execute(ctx, &cmd)

8. application  internal/user/application/verify_birthday.go
   ├─ userDomain.NewUserID(cmd.UserID)          // domain: ID <= 0 thì lỗi
   ├─ userRepository.GetByID(ctx, userID)       // gọi qua interface
   ├─ so sánh cmd.Birthday với user.Birth() (định dạng YYYYMMDD)
   └─ trả VerifyBirthdayResponse{ Verified, VerifiedAt }

9. infrastructure  internal/user/infrastructure/user_repository.go
   └─ GORM: SELECT ... FROM <bảng người dùng> WHERE id = ?  ──> map sang entity User

10. Đường về
    ├─ user-v2: ReturnResponse(c, result, nil) ──> 200 { "data": { "verified": true, "verifiedAt": "..." } }
    ├─ processResponse: guard isVerifyBirthdayResponse đúng ──> trả object
    └─ Server Action:
         ├─ ghi lịch sử 3 lần gần nhất vào session
         ├─ verified = true  ──> redirect tới trang định vào (lưu trong session)
         ├─ sai 3 lần liền   ──> logout + redirect trang đăng nhập
         └─ còn lại          ──> trả { error } để form hiển thị
```

Chú ý cách chia việc: user-v2 chỉ trả lời câu hỏi "ngày sinh có khớp không". Đếm số lần sai, đăng xuất, chuyển trang là việc của BFF vì nó gắn với session và UI.

---

## 6. Ranh giới tin cậy: ai chịu trách nhiệm xác thực

Đây là phần quan trọng nhất khi viết code ở cả hai phía.

### 6.1 user-v2 không tự xác thực người gọi

user-v2 **không có middleware đăng nhập**. Nó nhận `userId` trong body hoặc query và tin luôn. Lý do kiến trúc:

- Binary API nằm trong mạng nội bộ, trình duyệt không gọi được.
- Phiên đăng nhập nằm ở session service, chỉ BFF đọc được.
- Vậy BFF là nơi duy nhất biết "người đang thao tác là ai".

```
                      tin cậy
Trình duyệt ──X──> [ BFF Next.js ] ──────────> [ user-v2 ]
   (không tin)        biết session               tin userId BFF gửi
```

### 6.2 Hệ quả cho BFF

Nếu BFF lấy `userId` từ dữ liệu trình duyệt gửi lên, kẻ xấu chỉ cần đổi số là thao tác trên tài khoản người khác (lỗi IDOR). user-v2 không chặn được vì nó không biết session.

| Viết sai | Viết đúng |
|---|---|
| `export async function updateMail(userId: number, ...)` với `'use server'` | Action không nhận `userId`; bên trong gọi `fetchLoginUserId()` |
| Lấy `userId` từ `formData.get('userId')` hoặc hidden input | Lấy từ session |
| Route Handler đọc `?userId=` từ URL | Route Handler đọc session rồi mới gọi `api/user_v2/*` |
| Nhận mã hội viên/mã đơn từ client rồi gọi thẳng backend | So khớp mã đó có thuộc người đang đăng nhập không, trước khi gọi |

Nhớ: mọi hàm export trong file `'use server'` đều là một endpoint public. Trình duyệt gọi được nó với tham số tùy ý, kể cả khi UI không bao giờ truyền tham số đó.

Ví dụ ở mục 5 làm đúng: form chỉ gửi `birthday`, còn `userId` lấy từ session ở bước 3.

### 6.3 Lỗi backend không được ra tới trình duyệt

`message` trong envelope lỗi là chuỗi `err.Error()` sau nhiều lớp wrap, có thể chứa tên bảng, câu SQL lỗi, tên dịch vụ ngoài. BFF chỉ ghi log, rồi trả thông điệp chung cho người dùng (trong ví dụ mục 5 là câu kiểu "Có lỗi xảy ra, vui lòng thử lại sau").

---

## 7. Các đặc điểm cần biết khi làm việc

| Đặc điểm | Ảnh hưởng | Cách xử lý ở frontend / khi review |
|---|---|---|
| Luôn HTTP 200, `code` luôn `"500"` | Không phân loại lỗi bằng code, monitoring HTTP không thấy lỗi | Kết quả nghiệp vụ thiết kế trong `data` (`{ ok, reason }`); lỗi coi như lỗi hệ thống |
| Middleware thay ký tự ngoài BMP (emoji...) bằng `■` trong mọi body JSON | Người dùng nhập emoji sẽ thấy `■` sau khi lưu | Chấp nhận như spec; nếu cần chặn thì báo ngay ở form |
| Route nhận token ngoài được loại trừ khỏi log của middleware | Thêm route mới nhận token/secret mà quên đăng ký thì token có thể bị ghi log | Thêm route kiểu đó phải thêm cả vào danh sách loại trừ |
| Config load từ đường dẫn tuyệt đối trong container, lỗi thì `log.Fatalf` | Thiếu config là cả binary API (mọi module) không khởi động | Đổi config phải test khởi động binary chung, không chỉ test module |
| Kết nối DB có giá trị mặc định khi thiếu biến môi trường | Thiếu env không báo lỗi mà âm thầm nối sai chỗ | Kiểu "fail-open"; nên fail-fast như `lib/env.ts` ở tài liệu frontend |
| Một số giá trị nhạy cảm nằm trong file config được commit | Ai đọc được repo là đọc được | Nên chuyển sang biến môi trường / secret manager |
| Module gọi nhau qua HTTP dù chung process | Có độ trễ mạng, timeout riêng | Lỗi gửi mail có thể là lỗi của module `common`, không phải user-v2 |
| Song song v1 và v2 | Cùng một khái niệm có thể có ở cả `api/user/` và `api/user_v2/` | Chức năng mới viết ở v2; kiểm tra màn đang dùng bản nào trước khi sửa |
| Type guard frontend viết tay, struct Go viết tay | Hai phía lệch tên field thì chỉ phát hiện lúc chạy (`UnexpectedTypeError`) | Đổi tag JSON ở Go thì tìm `api/user_v2/*.ts` tương ứng và sửa guard cùng lúc |

---

## 8. Thêm một endpoint mới từ đầu đến cuối

Theo thứ tự từ trong ra ngoài:

```
user-v2 (Go)
 1. domain/          thêm value object / method entity / interface repository nếu cần
 2. infrastructure/  cài đặt method repository (GORM)
 3. application/     <use_case>.go: XxxCmd (tag json + binding), XxxResponse (tag json), Execute()
                     + <use_case>_test.go với mock repository
 4. di/modules/      new usecase trong module của domain, truyền vào handler
 5. presentation/    method handler: ShouldBind → Execute → ReturnResponse
 6. routes/routes.go khai báo route /user/v2/{resource}/{action}
                     route nhận token/secret ──> thêm vào danh sách loại trừ log của middleware

frontend (Next.js)
 7. api/user_v2/<useCase>.ts  type Response + type guard + gọi requestRead/WriteUserV2Api
 8. Server Action / Route Handler / Server Component gọi hàm ở bước 7
     ├─ userId lấy từ session
     ├─ validate input (unknown → schema)
     └─ không trả message lỗi backend cho trình duyệt
 9. UI
```

Checklist khớp hợp đồng giữa hai phía:

- [ ] `controller` / `action` frontend trùng đường dẫn route Go.
- [ ] Key trong `params` trùng tag `json` của `Cmd` (camelCase).
- [ ] Kiểu số: Go `int32` thì frontend gửi number, không gửi string.
- [ ] Type guard kiểm đủ các field của `Response`, kể cả field có thể `null`.
- [ ] GET dùng `requestReadUserV2Api` + `revalidate`; dữ liệu theo người dùng không được cache dùng chung.
- [ ] Không có tham số nào xác định "là ai" lấy từ trình duyệt.

---

## 9. Thứ tự đọc code khi mới vào

1. Binary chung: `cmd/route.go`. Xem có những module nào được gắn.
2. `user-v2/routes/routes.go`. Đọc danh sách route như mục lục của service.
3. `user-v2/internal/di/modules/container.go` rồi `user_module.go`. Hiểu cách nối phụ thuộc.
4. Chọn một use case đơn giản, đọc theo chiều request: handler → usecase → domain → repository.
5. `user-v2/pkg/response/response.go` (envelope) đối chiếu với `frontend/api/client/process.ts`.
6. Phía frontend: `config/fetch.ts` → `api/client/userApiClient_v2.ts` → `api/user_v2/<cùng use case>.ts` → nơi gọi nó (`grep` tên hàm trong `app/`, `modules/`).

---

## 10. Câu hỏi tự kiểm tra

1. Vì sao `/user/v1/...` và `/user/v2/...` cùng chạy trong một binary nhưng là hai module khác nhau?
2. user-v2 lỗi DB thì frontend nhận HTTP status bao nhiêu, và rơi vào lớp lỗi nào trong `processResponse`?
3. Một Server Action `deleteCard(userId, cardId)` có vấn đề gì? Sửa thế nào?
4. Đổi tag `json:"verifiedAt"` thành `json:"verified_at"` ở Go mà không sửa frontend thì chuyện gì xảy ra, ở bước nào?
5. Vì sao logic "sai 3 lần thì đăng xuất" đặt ở BFF chứ không đặt ở user-v2?
6. Thêm route nhận access token của nhà cung cấp OAuth thì phải nhớ sửa thêm chỗ nào ngoài route?

<details>

<summary>Gợi ý đáp án</summary>

1. Version mới tách module để không phải sửa module cũ. Binary chung import cả hai qua `go.mod` + `replace`, mỗi module tự đăng ký nhóm route của mình.
2. HTTP 200. Body là `{ error: { code: "500", ... } }` nên ném `ApiError`.
3. `userId` do trình duyệt quyết định, ai cũng xóa được thẻ của người khác. Bỏ tham số `userId`, lấy từ session; kiểm tra `cardId` thuộc người đó.
4. Response vẫn 200 nhưng type guard thất bại, ném `UnexpectedTypeError` ở `processResponse`. Hàm `api/user_v2` bắt lỗi và trả `null`, Server Action báo lỗi chung.
5. Đếm số lần sai và đăng xuất gắn với session và chuyển trang. Đó là trách nhiệm của BFF. user-v2 chỉ trả lời câu hỏi nghiệp vụ "có khớp không".
6. Danh sách đường dẫn loại trừ log của `UnicodeSanitizeMiddleware`. Nếu quên, token có thể bị ghi ra log khi body có ký tự bị thay.

</details>
