# Kiến trúc frontend Next.js theo mô hình BFF

Ghi chú học kiến trúc: cách một bộ frontend Next.js (App Router) đứng giữa trình duyệt và backend, cùng cách chọn cấu trúc phù hợp với quy mô app.

Tài liệu chỉ mô tả kiến trúc. Tên host, endpoint, biến môi trường và code mẫu đều là ví dụ minh họa, không phải giá trị thật của hệ thống nào.

---

## Mục lục

1. [Ý tưởng chính: BFF](#1-ý-tưởng-chính-bff)
2. [Luồng request tổng quan](#2-luồng-request-tổng-quan)
3. [Vai trò từng tầng](#3-vai-trò-từng-tầng)
4. [Ví dụ một luồng đầy đủ](#4-ví-dụ-một-luồng-đầy-đủ)
5. [Quy tắc thiết kế](#5-quy-tắc-thiết-kế)
6. [Khi nào cấu trúc này quá nặng](#6-khi-nào-cấu-trúc-này-quá-nặng)
7. [Cấu trúc đề xuất theo quy mô](#7-cấu-trúc-đề-xuất-theo-quy-mô)
8. [Code mẫu tối giản](#8-code-mẫu-tối-giản)
9. [Checklist bảo mật](#9-checklist-bảo-mật)

---

## 1. Ý tưởng chính: BFF

BFF (Backend for Frontend) là mô hình trong đó server của Next.js làm tầng trung gian:

- Trình duyệt chỉ nói chuyện với server Next.js.
- Server Next.js gọi tiếp xuống backend thật (API service, session service, service ngoài).
- Backend nằm trong mạng nội bộ, trình duyệt không truy cập trực tiếp được.

Lợi ích:

| Lợi ích | Giải thích |
|---|---|
| Giấu backend | Không lộ URL nội bộ, token, secret ra trình duyệt |
| Chuẩn hóa dữ liệu | Đổi tên field, gán giá trị mặc định, gộp nhiều API thành 1 response cho UI |
| Validate tập trung | Dữ liệu vào/ra đều kiểm tra kiểu tại server |
| Kiểm soát lỗi | Không trả chi tiết lỗi backend cho trình duyệt |
| Bảo mật request | Kiểm tra Origin (CSRF), gắn header tracking, IP, User-Agent tại một chỗ |

---

## 2. Luồng request tổng quan

```
Trình duyệt
 ├─(A) Mở trang ──────────> app/**/page.tsx (Server Component)
 │                            └─> features/**/components (server) ──> api/<domain>/*.ts ──┐
 ├─(B) fetch('/bff/xxx') ──> app/bff/xxx/route.ts (Route Handler) ──> api/<domain>/*.ts ──┤
 └─(C) Submit form ────────> Server Action ('use server') ──────────> api/<domain>/*.ts ──┤
                                                                                         │
                         api/client/*  <─────────────────────────────────────────────────┘
                          ├─ apiClient      ──> Backend API  /{context}/{version}/{controller}/{action}
                          ├─ sessionClient  ──> Session service (nếu dùng session chung với hệ cũ)
                          └─ externalClient ──> Service bên ngoài
```

Middleware của Next.js chạy trước cả ba luồng:

```
middleware.ts
 ├─ Đường dẫn BFF (/bff/*)   ──> chỉ kiểm tra Origin cho POST/PUT/PATCH/DELETE (chống CSRF)
 ├─ Server Action            ──> Origin sai thì trả 400 sớm (tránh lỗi 500 ở phía sau)
 └─ Trang                    ──> chain: khởi tạo response
                                        ├─ set session cookie
                                        ├─ set header chung
                                        ├─ đánh dấu nguồn truy cập (quảng cáo, đối tác...)
                                        ├─ xử lý đăng nhập đặc biệt (đăng nhập thay, SSO)
                                        └─ redirect bắt buộc (đổi mật khẩu, thiết lập ban đầu...)
```

Mỗi bước của chain là một hàm nhỏ có cùng chữ ký `(request, event, response) => response`. Hàm `chain([...])` chạy lần lượt các bước. Muốn thêm hoặc bớt bước thì chỉ cần sửa mảng.

---

## 3. Vai trò từng tầng

| Tầng | Thư mục ví dụ | Vai trò | Không nên làm |
|---|---|---|---|
| Routing / trang | `app/**/page.tsx` | Khai báo metadata, render Wrapper của feature | Viết logic nghiệp vụ, gọi fetch trực tiếp |
| BFF route handler | `app/bff/**/route.ts` | Nhận request từ Client Component, validate body, gọi `api/*`, chuẩn hóa lỗi | Trả nguyên lỗi backend, bỏ qua validate |
| Feature | `features/<domain>/` | `components/`, `actions/` (Server Action), `types/` (type + validate), `utils/`, `hooks/` | Import chéo lung tung giữa các feature |
| Hàm API theo use case | `api/<domain>/*.ts` | 1 file = 1 use case. Map tham số sang format backend, chỉ định schema validate | Xử lý UI, redirect |
| HTTP client dùng chung | `api/client/` | Ghép URL, header, cache/revalidate, parse response, ném lỗi có kiểu | Chứa logic của 1 nghiệp vụ cụ thể |
| Config | `config/` | Origin backend, context/version từng domain, các mốc thời gian cache | Hardcode secret (secret lấy từ biến môi trường) |
| Lỗi | `error/` | `BaseError` và các lớp con: `infra/` (Fetch, Api, ExternalService, Timeout), `domain/` (Validation, NotFound, Auth...) | Ném `Error` trơn không phân loại |
| Middleware | `middleware/` + `middleware.ts` | Mỗi file một bước của chain | Gọi API nặng trong middleware |

### Chọn cách gọi ở client

| Nhu cầu | Cách dùng |
|---|---|
| Lấy dữ liệu khi render trang | Server Component gọi trực tiếp `api/*` |
| Submit form, ghi dữ liệu, cần redirect hoặc flash message | Server Action |
| Client Component cần gọi tương tác mà không chuyển trang (kiểm tra mã, tính tiền, lịch...) | Route Handler (`/bff/*`) |
| Webhook, bên ngoài gọi vào | Route Handler |

---

## 4. Ví dụ một luồng đầy đủ

Tình huống: người dùng chọn tùy chọn rồi bấm "Tiếp", hệ thống kiểm tra xem có đặt được không.

```
1. Client Component
   └─ fetch('/bff/check-available/', { method: 'POST', body: JSON.stringify(form) })

2. Middleware
   └─ Origin khớp domain của site thì đi tiếp, không khớp thì trả 400

3. Route Handler  app/bff/check-available/route.ts
   ├─ const data: unknown = await request.json()
   ├─ Body không đúng schema  ──> 400
   └─ checkAvailable(data)

4. api/booking/checkAvailable.ts
   └─ requestWriteBookingApi({ controller: 'validation', action: 'check-available',
                               params: { ...đổi tên field cho khớp backend, gán mặc định... },
                               schema: z.boolean() })

5. api/client/bookingApiClient.ts
   └─ Gắn context='booking', version='v1' (lấy từ config) ──> requestWriteApi(...)

6. api/client/apiClient.ts
   ├─ URL: {API_ORIGIN}/booking/v1/validation/check-available?_traceId=...
   ├─ Header: User-Agent / IP / Referer của người dùng
   └─ processResponse(res, schema)
        ├─ HTTP khác 2xx                 ──> FetchError
        ├─ Body { error: {code,message} } ──> ApiError
        ├─ Body { data } sai schema        ──> UnexpectedTypeError
        ├─ Body không phải {data}/{error}  ──> ExternalServiceError
        └─ Hợp lệ                          ──> trả data

7. Backend (ví dụ Go/Gin, tổ chức theo bounded context)
   └─ routes ──> presentation (controller) ──> application (use case) ──> domain ──> infrastructure (DB, service ngoài)

8. Đường về
   ├─ Route Handler: lỗi nghiệp vụ (ApiError...) trả cho client xử lý,
   │                 lỗi khác đổi thành thông điệp chung (không lộ chi tiết)
   └─ Client: kiểm tra kiểu response rồi mới cập nhật UI
```

---

## 5. Quy tắc thiết kế

### 5.1 Kiến trúc

1. Trình duyệt không gọi trực tiếp backend hay session service.
2. URL backend có dạng cố định `/{context}/{version}/{controller}/{action}`. Context và version khai báo tập trung trong `config/`.
3. Mỗi context có một client riêng, tất cả bọc quanh hai hàm gốc `requestReadApi` (GET) và `requestWriteApi` (POST/PUT/DELETE).
4. GET đi kèm `revalidate`, giá trị lấy từ hằng số trong config (5 giây, 1 phút, 1 giờ, 1 ngày...). Không truyền thì dùng mặc định.
5. Request ghi gắn thêm query tracking (`traceId`, `userId`) để đối chiếu log giữa frontend và backend.
6. Code gọi backend hoặc session đặt `import 'server-only'` để không bị bundle vào client. Thao tác nào trình duyệt cần gọi thì phải qua wrapper có mục đích cố định, không public một client "đọc/ghi gì cũng được".
7. Nếu dùng session chung với hệ cũ: forward cookie session và User-Agent thật của người dùng. Nếu gửi User-Agent mặc định của Node, hệ cũ có thể coi là session giả và hủy nó.

### 5.2 An toàn kiểu dữ liệu

- Mọi response từ backend phải qua bước validate (type guard hoặc schema zod).
- Mọi body nhận từ client đều có kiểu `unknown` và phải validate trước khi dùng.
- Type và schema đặt cạnh feature (`features/<domain>/types`).

### 5.3 Xử lý lỗi

- Tầng client HTTP ném lỗi có kiểu (Fetch / Api / ExternalService / UnexpectedType) và ghi log tập trung.
- Tầng `api/<domain>` thường ném lại lỗi lên trên. Riêng các hàm đọc dữ liệu không quan trọng có thể trả `null`.
- Tầng BFF không trả chi tiết lỗi nội bộ cho trình duyệt.
- Thông báo cho người dùng dùng flash message rồi redirect sang trang lỗi. Log hệ thống ghi riêng.

### 5.4 Convention code

- Import tuyệt đối từ gốc dự án (`api/...`, `features/...`, `config`, `error/...`).
- ESLint ép thứ tự import theo nhóm và alphabet, key object và props JSX theo alphabet.
- Hàm client dùng chung có JSDoc đầy đủ: tham số, giá trị trả về, lỗi ném ra.

### 5.5 Điểm dễ lệch khi dự án lớn dần

| Hiện tượng | Hậu quả | Cách phòng |
|---|---|---|
| Vừa dùng Route Handler vừa dùng Server Action cho cùng loại việc | Người mới không biết theo cách nào | Quy định rõ trường hợp nào dùng cái nào (bảng ở mục 3) |
| Trả lỗi kèm HTTP 200 rồi để client đoán bằng guard | Monitoring không thấy lỗi, client phải tự phân loại | Trả status đúng, hoặc kết quả dạng `{ ok: false, error }` |
| Thư mục `types/` ở gốc lẫn với `types/` trong feature | Không biết type nằm đâu | Chỉ đặt type cạnh feature, gốc chỉ chứa type toàn cục |
| Client cũ xử lý lỗi theo cách riêng | Lỗi không đồng nhất | Mọi client đi qua cùng một `processResponse` |

---

## 6. Khi nào cấu trúc này quá nặng

Cấu trúc đầy đủ ở trên giải các bài toán của hệ lớn. App đơn giản thường không có những bài toán đó:

| Thành phần nặng | Lý do hệ lớn cần | App đơn giản |
|---|---|---|
| 3 tầng client (gốc, theo domain, theo use case) | Backend có nhiều bounded context, mỗi cái có version riêng | 1 hàm `apiFetch` là đủ |
| Session service dùng chung với hệ cũ | Chạy song song hệ cũ và hệ mới | Cookie/JWT hoặc thư viện auth |
| Middleware chain dài | Nghiệp vụ tích lũy nhiều năm | Chỉ cần kiểm tra đăng nhập |
| Type guard viết tay cho mọi response | Backend là hệ ngoài, không sinh type chung được | Dùng zod (vừa sinh type vừa validate) |
| Hệ thống error class nhiều tầng | Vận hành production, có alert | 1 class `ApiError` lúc đầu |
| Nhiều Route Handler cùng Server Action | Lịch sử phát triển | Chọn một cách mặc định |

---

## 7. Cấu trúc đề xuất theo quy mô

### 7.1 App nhỏ, Next.js tự làm backend (không có backend riêng)

Không cần BFF. Server Component đọc DB trực tiếp, thao tác ghi dùng Server Action.

```
app/
  (routes)/.../page.tsx      # Server Component, đọc dữ liệu trực tiếp
lib/
  db.ts                      # ORM client (Prisma / Drizzle)
  auth.ts
features/<tên>/
  queries.ts                 # 'server-only', hàm đọc
  actions.ts                 # 'use server', hàm ghi + validate bằng zod
  schema.ts
  components/
```

### 7.2 App nhỏ hoặc vừa, có backend riêng

Giữ nguyên tắc "trình duyệt không gọi thẳng backend", nhưng gộp bớt tầng.

```
lib/
  api.ts                     # apiFetch<T>(path, opts, schema): ghép URL, header, parse {data|error}, validate
  env.ts                     # đọc và validate biến môi trường một lần
features/<tên>/
  api.ts                     # các hàm gọi endpoint của feature
  actions.ts                 # Server Action cho form/ghi
  schema.ts                  # zod schema = type + validate
  components/
app/.../page.tsx
app/api/...                  # chỉ khi client cần GET động / poll, hoặc webhook
middleware.ts                # kiểm tra đăng nhập
```

### 7.3 Hệ lớn, nhiều team, nhiều backend, có hệ cũ

Dùng cấu trúc đầy đủ như mục 2 và 3.

### 7.4 Bảng chọn nhanh

| Câu hỏi | Có | Không |
|---|---|---|
| Có backend riêng không? | Dùng 7.2 trở lên | Dùng 7.1 |
| Backend có nhiều context/version? | Tách client theo context (7.3) | 1 `apiFetch` (7.2) |
| Có phải dùng chung session với hệ cũ? | Thêm session client có `server-only` | Bỏ qua |
| Client Component cần gọi API mà không submit form? | Thêm Route Handler | Chỉ dùng Server Action |

---

## 8. Code mẫu tối giản

Mẫu cho cấu trúc 7.2. Biến môi trường và đường dẫn chỉ là ví dụ.

### 8.1 `lib/env.ts`

```ts
import 'server-only';
import { z } from 'zod';

// Đọc và kiểm tra biến môi trường một lần lúc khởi động
const EnvSchema = z.object({
    API_ORIGIN: z.string().url(),
    APP_ORIGIN: z.string().url(),
});

export const env = EnvSchema.parse(process.env);
```

### 8.2 `lib/api.ts`

```ts
import 'server-only';
import { headers } from 'next/headers';
import { z } from 'zod';

import { env } from './env';

export class ApiError extends Error {
    constructor(
        message: string,
        readonly status: number,
        readonly code?: string
    ) {
        super(message);
        this.name = 'ApiError';
    }
}

const Envelope = z.union([
    z.object({ data: z.unknown() }),
    z.object({ error: z.object({ code: z.string(), message: z.string() }) }),
]);

type Options = {
    body?: unknown;
    method?: 'GET' | 'POST' | 'PUT' | 'DELETE';
    revalidate?: number | false;
};

export async function apiFetch<T>(path: string, schema: z.ZodType<T>, opts: Options = {}): Promise<T> {
    const h = await headers();
    const res = await fetch(`${env.API_ORIGIN}${path}`, {
        body: opts.body === undefined ? undefined : JSON.stringify(opts.body),
        headers: {
            'Content-Type': 'application/json',
            'X-User-Agent': h.get('user-agent') ?? '',
        },
        method: opts.method ?? 'GET',
        next: opts.revalidate === undefined ? undefined : { revalidate: opts.revalidate },
    });

    if (!res.ok) {
        throw new ApiError(`HTTP ${res.status}`, res.status);
    }

    const parsed = Envelope.safeParse(await res.json());
    if (!parsed.success) {
        throw new ApiError('Unexpected response structure', 502);
    }
    if ('error' in parsed.data) {
        throw new ApiError(parsed.data.error.message, 400, parsed.data.error.code);
    }

    return schema.parse(parsed.data.data);
}
```

### 8.3 `features/booking/api.ts`

```ts
import 'server-only';
import { z } from 'zod';

import { apiFetch } from 'lib/api';

import { CheckAvailableInput } from './schema';

export const checkAvailable = (input: CheckAvailableInput) =>
    apiFetch('/booking/v1/validation/check-available', z.boolean(), {
        body: { frameId: input.frameId, planId: input.planId },
        method: 'POST',
    });
```

### 8.4 `features/booking/actions.ts` (Server Action)

```ts
'use server';

import { ApiError } from 'lib/api';

import { checkAvailable } from './api';
import { CheckAvailableSchema } from './schema';

type Result = { ok: true; available: boolean } | { ok: false; message: string };

export async function checkAvailableAction(raw: unknown): Promise<Result> {
    const input = CheckAvailableSchema.safeParse(raw);
    if (!input.success) {
        return { message: 'Dữ liệu không hợp lệ', ok: false };
    }

    try {
        return { available: await checkAvailable(input.data), ok: true };
    } catch (e) {
        // Chỉ trả thông điệp chung, không lộ chi tiết lỗi backend
        if (e instanceof ApiError && e.code) {
            return { message: e.message, ok: false };
        }
        console.error(e);
        return { message: 'Đã có lỗi xảy ra', ok: false };
    }
}
```

### 8.5 `app/api/booking/check-available/route.ts` (chỉ khi thật sự cần Route Handler)

```ts
import { NextResponse, type NextRequest } from 'next/server';

import { checkAvailable } from 'features/booking/api';
import { CheckAvailableSchema } from 'features/booking/schema';

export async function POST(request: NextRequest) {
    const input = CheckAvailableSchema.safeParse(await request.json());
    if (!input.success) {
        return NextResponse.json({ error: 'Invalid request' }, { status: 400 });
    }

    try {
        return NextResponse.json({ data: await checkAvailable(input.data) });
    } catch {
        return NextResponse.json({ error: 'Failed to check' }, { status: 502 });
    }
}
```

### 8.6 `middleware.ts` (kiểm tra Origin cho Route Handler)

```ts
import { NextResponse, type NextRequest } from 'next/server';

const STATE_CHANGING = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);

export function middleware(request: NextRequest) {
    if (request.nextUrl.pathname.startsWith('/api') && STATE_CHANGING.has(request.method)) {
        const allowed = process.env.APP_ORIGIN;
        // Không cấu hình Origin cũng coi là không hợp lệ (an toàn hơn)
        if (!allowed || request.headers.get('origin') !== allowed) {
            return NextResponse.json({ error: 'Invalid origin' }, { status: 400 });
        }
    }
    return NextResponse.next();
}

export const config = { matcher: ['/((?!_next|static).*)'] };
```

---

## 9. Checklist bảo mật

- [ ] Secret và URL backend chỉ đọc ở server, không dùng tiền tố `NEXT_PUBLIC_`.
- [ ] File gọi backend có `import 'server-only'`.
- [ ] Không export Server Action dạng "đọc/ghi gì cũng được" (ví dụ `writeSession(key, value)`). Mỗi action có mục đích cố định.
- [ ] Mọi input từ client được validate (zod) tại BFF hoặc Server Action.
- [ ] Mọi response từ backend được validate trước khi dùng.
- [ ] Route Handler xử lý request ghi có kiểm tra Origin (Server Action đã tự làm).
- [ ] Không trả stack trace hay thông điệp lỗi nội bộ cho trình duyệt.
- [ ] Không ghi log thông tin cá nhân hay token.
- [ ] Kiểm tra quyền (đăng nhập, sở hữu dữ liệu) ở server, không chỉ ẩn nút trên UI.
- [ ] Cache (`revalidate`) chỉ dùng cho dữ liệu công khai. Dữ liệu theo người dùng dùng `no-store`.
