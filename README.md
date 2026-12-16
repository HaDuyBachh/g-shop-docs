# zz_bach_docs

Tài liệu của hệ thống GPT Shop. Repo riêng tư trên GitHub (`g-shop-docs`).

| Đường dẫn | Nội dung |
|---|---|
| `tinh-nang.md` | Tính năng đã làm, chưa làm, thứ tự làm, quyết định còn mở. Cập nhật mỗi khi xong một phần |
| `van-de.md` | Vấn đề còn tồn: đang chạy được nhưng chưa ổn, hoặc chờ Owner quyết. Kèm các hướng giải quyết |
| `claude-docs/` | Đặc tả: `Danh-sach-tinh-nang.xlsx` (bản chốt với khách), `11-yeu-cau-moi.md`, tài liệu hệ thống cũ (`01`–`10`), hạ tầng (`12`). Bản đồ: `claude-docs/README.md` |
| `pages/` | Mỗi trang của web một file (`teams.md`, `invite.md`…): ai dùng, đặc tả liên quan, quyết định đã chốt, đã có, chưa làm. Code ở `frontend/modules/<trang>/` |
| `bach_design_base/` | Kiến trúc frontend, backend và mẫu giao diện |
| `kiem-thu/` | Mỗi đợt kiểm thử một thư mục (`YYYY-MM-DD-<chủ đề>/`): file Testcase .xlsx (case, kết quả, ảnh chụp). Chỉ giữ ở máy, không commit (script ở `tools/auto-test/suites/`) |
| `tools/auto-test/` | Bộ test Playwright tự chụp ảnh và dựng file Testcase .xlsx. Cách dựng một bộ test mới: `tools/auto-test/README.md` |
| `trien-khai/` | Mỗi đợt triển khai một file (`YYYY-MM-DD-<chủ đề>.md`): đã làm gì, quyết định tự chốt cần xem lại, lưu ý cho người làm tiếp, cách kiểm thử, việc còn lại |

Muốn làm gì thì đọc gì: `../.standards/README.md`.
