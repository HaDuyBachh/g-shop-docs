# auto-test: test Playwright có ảnh chụp, ra file Testcase .xlsx

Bộ công cụ này chạy test trên web dev thật bằng trình duyệt. Mỗi bước thao tác được khoanh đỏ trên ảnh chụp. Cuối cùng công cụ dựng file Excel gồm:

- **Tổng hợp:** số case theo luồng (công thức COUNTIF), cách giả lập sự cố, môi trường.
- **Testcase:** các cột ID, Luồng, Màn hình, Case, Thao tác, Dữ liệu, Kết quả mong đợi, Kết quả thực tế, Trạng thái, Ảnh (link sang sheet của case).
- **Mỗi case một sheet**, tên sheet là ID:
  - thông tin case ở trên;
  - ảnh bên dưới, lùi vào 1 cột so với lề trái;
  - mỗi ảnh có dòng mô tả và danh sách các bước, số thứ tự khớp với số trên khung đỏ;
  - link "← Về sheet Testcase".

Kết quả mỗi đợt kiểm thử để ở `kiem-thu/YYYY-MM-DD-<chủ đề>/`, ví dụ `kiem-thu/2026-12-16-ket-toan/`.

## Cấu trúc

```
tools/auto-test/
  run.sh              chạy một script của một bộ test trong image Playwright
  package.json        thư viện playwright (npm install một lần)
  core/lib.mjs        dùng chung: đăng nhập, testCase, chụp ảnh có khoanh bước, DB, ChatGPT giả
  core/build_sheet.py dựng file .xlsx từ kết quả và ảnh
  suites/<bộ test>/
    run.mjs           chạy cả bộ
    steps.mjs         thao tác hay dùng của bộ (mời, đổi email, đóng kỳ…)
    cases-*.mjs       các case
    sheet.json        tiêu đề file, thứ tự nhóm ID, ghi chú ở sheet Tổng hợp
    post_checks.py    (tùy chọn) kiểm tra thêm lúc dựng file, ví dụ đọc file Excel tải về
  out/<bộ test>/      kết quả chạy: results.json, shots/, files/ (không đưa lên git)
```

## Chuẩn bị (một lần)

1. Chạy Docker dev: frontend ở `localhost:3000`, backend, DB, ChatGPT giả.
   - Dùng `localhost`, không dùng `127.0.0.1`, vì với `127.0.0.1` trang không hydrate.
2. Chạy `npm install` trong `tools/auto-test/`.
3. Trên máy cần có `docker`, và Python có `openpyxl` cùng `Pillow`.

`run.sh` chạy script trong image `mcr.microsoft.com/playwright:v1.66.0-noble`. Lý do: trình duyệt trong WSL không chạy thẳng được, còn ở host thì không kết nối được Playwright server trong Docker Desktop. Script chạy với mạng của host và mount docker CLI cùng docker.sock vào container. Nhờ vậy script gọi được psql trong container DB và API điều khiển của ChatGPT giả trong container backend. Không cần cấu hình gì thêm: URL DB được lấy từ `DATABASE_URL` của container backend.

Các biến môi trường có thể đặt:

| Biến | Mặc định |
|---|---|
| `RUN` | nhãn lần chạy, gắn vào email test (`mk01-r5@example.test`) |
| `AT_BASE_URL` | `http://localhost:3000` |
| `AT_OUT` | `tools/auto-test/out/<bộ test>` |
| `AT_DB_CONTAINER`, `AT_BACKEND_CONTAINER` | `gpt-shop-database-1`, `gpt-shop-backend-1` |
| `AT_DB_URL` | lấy từ container backend |
| `DOCKER_CLI` | `/mnt/wsl/docker-desktop/cli-tools/usr/bin/docker`, nếu không có thì dùng `docker` trong PATH |

## Chạy và dựng file

```sh
cd zz_bach_docs/tools/auto-test
RUN=r5 ./run.sh ket-toan run.mjs           # chạy cả bộ ket-toan
RUN=r5 ./run.sh ket-toan run-invite.mjs    # chỉ chạy một phần
python3 core/build_sheet.py suites/ket-toan out/ket-toan \
    ../../kiem-thu/2026-12-16-ket-toan/Testcase-ket-toan.xlsx 16/12/2026
```

- Mỗi lần chạy dùng một nhãn `RUN` mới. Email của lần trước đã có trong DB nên sẽ cho kết quả khác.
- Chạy lại một phần: kết quả ghi đè theo ID vào `out/<bộ>/results.json`, các case khác giữ nguyên.
- File dựng ra có cờ "tính lại khi mở", nên Excel tự tính các công thức COUNTIF.

## Viết một case

```js
import { testCase, click, fill, choose, markStep, noteStep } from '../../core/lib.mjs';

await testCase({
    id: 'MK01', flow: 'Mời khách', screen: 'Mời khách',
    title: 'Mời mới gói 30 ngày',                       // cột Case
    steps: 'Seller nhập email, chọn Team, gói 30 ngày, bấm Mời', // cột Thao tác
    data: 'mk01-r5@example.test',
    expected: '"Đã mời"; 1 lượt 30 ngày',
}, async (tc) => {
    await fill(page, page.locator('textarea[name="emails"]'), email, `Nhập email ${email}`);
    await choose(page, page.locator('select[name="teamId"]'), teamId, 'Chọn FAKE Team 01');
    await click(page, page.getByRole('button', { name: 'Mời', exact: true }), 'Bấm Mời');
    await tc.shot(page, 'Kết quả: "Đã mời"');            // ảnh này khoanh 3 bước trên
    tc.check(text.includes('Đã mời'), 'Kết quả "Đã mời"');  // check sai thì case "Không đạt"
    tc.actual('Đã mời; 1 lượt');                         // cột Kết quả thực tế
});
```

Quy tắc khi viết case:

- **Mọi thao tác trên giao diện đi qua `click`, `fill`, `choose`** để được khoanh đỏ.
  - Thao tác khác, ví dụ tích ô: gọi `markStep(page, locator, 'mô tả')` trước.
  - Bước không có phần tử để khoanh, ví dụ "chờ 20 giây" hay "ChatGPT giả đang lỗi 500": dùng `noteStep`.
- **Mỗi ảnh ứng với một hoặc vài bước** của một chức năng. `tc.shot` khoanh và liệt kê mọi bước làm trên trang đó kể từ ảnh trước.
  - Phần tử đã biến mất trước khi chụp (menu đã đóng, trang đã chuyển) thì không có khung, nhưng bước vẫn được liệt kê dưới ảnh.
- **Chụp sau khi kết quả đã hiện:** chờ dòng kết quả, đừng chụp lúc đang tải.
- **Mô tả ảnh bằng tiếng Việt, ngắn**, nói ảnh cho thấy gì. Ví dụ: `Lần 1: "Chưa rõ kết quả", chưa tính lượt`.
- **Kiểm tra cả DB**, không chỉ màn hình: số lượt bán, trạng thái khách, mã kỳ…. Dùng `sql()` hoặc `one()`.
- **Đi trang bằng `go(page, url)`** (trong `steps.mjs` của bộ ket-toan). Hàm này chờ trang hydrate xong; bấm trước lúc đó thì form submit kiểu HTML và không ra kết quả.
- **Giới hạn tần suất "Bạn bấm Mời quá nhanh":** `waitInviteResult` của bộ ket-toan đã tự chờ rồi bấm lại.
- **Chỉ test tình huống người dùng hay gặp.** Không làm case vô lý, ví dụ mời xong 1 giây rồi gỡ ngay.

## Giả lập sự cố

| Sự cố | Cách làm |
|---|---|
| ChatGPT chậm, lỗi 500, rớt mạng, từ chối | `addFault({ op, accountId, email, times, preset, delayMs, drop, applyChange })` gọi API `/__fake/faults` của ChatGPT giả. `applyChange: true` = ChatGPT đã làm nhưng vẫn trả lỗi. `clearFaults()` chạy tự động sau mỗi case. Tránh preset `deactivated_workspace`: preset này làm Team bị tạm dừng |
| Khách nhận lời mời | `acceptInvite(accountId, email)` |
| DB lỗi đúng lúc ghi | `failInsert('sales', "email_at_sale = '…'")` (trong `suites/ket-toan/steps.mjs`) gắn trigger BEFORE INSERT báo lỗi. Gọi `dropFailure('sales')` ngay sau đó. Giao dịch rollback như khi DB hỏng thật |
| Thời gian trôi (hết hạn) | sửa `expires_at` trong DB bằng `sql()` |
| Hai người hoặc hai tab cùng làm | mở 2 trang (`login()` hai lần, hoặc `context.newPage()`) và cho chạy song song |

## Lưu ý

- **Test ghi thật vào DB dev**, và lượt bán không xóa được.
  - Trước khi chạy bộ lớn nên `pg_dump` DB dev ra một file.
  - Docker dev DB ở cổng 5433. DB trên host ở cổng 5432 là DB khác, không phải DB của web dev.
- **Ghế trên ChatGPT giả tích lại qua các lần chạy.** Khi gặp "Team đầy trên ChatGPT", nới `maxSeats` của ChatGPT giả và `teams.max_slots` trong DB:
  - `PATCH /__fake/accounts/<id>` với body `{"maxSeats":100}`;
  - `UPDATE teams SET max_slots = 100`.
- **Tài khoản test:** `run.sh` đọc `account.md` ở thư mục gốc workspace (mỗi dòng `user / mật khẩu`), không ghi mật khẩu trong thư mục này. File ở chỗ khác thì đặt `AT_ACCOUNT_FILE`.
