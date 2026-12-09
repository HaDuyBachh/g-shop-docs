# Vấn đề cần xử lý sau

Những chỗ hệ thống đang chạy được nhưng chưa ổn, hoặc còn chờ Owner quyết. Mỗi vấn đề gồm: hiện tại hệ thống làm gì, vì sao chưa đủ, các hướng giải quyết. Xử lý xong thì xóa mục đó và ghi quyết định vào `tinh-nang.md`.

## 1. Khách chờ gỡ mà gỡ mãi không được (lỗi, timeout)

Gồm 3 loại người hệ thống muốn gỡ khỏi Team trên ChatGPT:

- khách đã hết hạn;
- khách đã gỡ trong hệ thống mà ChatGPT vẫn còn ("Gỡ chưa xong");
- người lạ.

### Hiện tại hệ thống làm gì

- **Một lần gỡ:**
  - Gọi lệnh gỡ, chờ tối đa 30 giây (`CHATGPT_DELETE_TIMEOUT_MS`). Bị giới hạn tốc độ (429) thì tự chờ rồi thử lại.
  - Timeout, mất kết nối hoặc lỗi 5xx: đọc lại danh sách trên ChatGPT. Nếu người đó đã biến mất thì coi là gỡ xong. Nếu vẫn còn thì thử thêm 1 lần nữa, tổng cộng 2 lần.
  - Vẫn còn thì báo lỗi "vẫn còn trên ChatGPT".
- **Sau khi gỡ thất bại:**
  - Audit ghi một dòng `error`.
  - Kết quả "Dọn ngay" hiện nhóm "Gỡ thất bại".
  - Với người lạ, tab "Người ngoài hệ thống" hiện "Gỡ thất bại".
  - Trong DB, khách vẫn ở trạng thái cũ, nên lượt dọn tự động sau lại thử. Dọn tự động mặc định 10 phút một lượt, mỗi lượt 1 Team.
- **Riêng người leo quyền:** gỡ không được thì Team tự tạm dừng và Owner nhận cảnh báo khẩn. Ba loại trên thì không có cảnh báo nào.

### Vì sao chưa đủ

- **Thử lại mãi:** hệ thống không đếm số lần thử, không biết dừng. Một khách lỗi vĩnh viễn sẽ bị thử lại mỗi lượt dọn, mỗi lần tốn một lượt quét Team. Việc này dễ dính giới hạn tốc độ và để lại dấu vết bất thường trên ChatGPT.
- **Không phân loại lỗi:** lỗi tạm (timeout, 5xx, mạng) và lỗi sẽ không tự hết (403, 400 lạ, ChatGPT từ chối vì chính sách) đang bị xử lý như nhau.
- **Owner không được báo:** chỉ thấy khi tự mở tab Đối chiếu hoặc tab Người ngoài hệ thống. Không có cảnh báo ở Tổng quan, không có nhãn trên dòng khách ở tab Thành viên.
- **Vẫn chiếm chỗ thật:** từ 2026-12-08, khách gỡ chưa xong và người lạ không được tính vào số chỗ. Nhưng trên ChatGPT họ vẫn chiếm chỗ. Khi Team gần đầy, lệnh mời khách mới có thể bị ChatGPT từ chối vì hết chỗ, dù hệ thống hiện còn chỗ trống.
- **Timeout không rõ kết quả:** nếu cả lần đọc lại sau timeout cũng lỗi, hệ thống không biết đã gỡ được hay chưa. Lượt sau mới biết.

### Hướng giải quyết (chưa chọn)

1. **Đếm số lần thử và giãn cách:**
   - Lưu số lần gỡ thất bại, lỗi gần nhất và giờ được thử lại, theo từng khách hoặc người lạ (cần migration mới).
   - Mỗi lần thất bại thì giãn thời gian chờ, ví dụ 10 phút, 30 phút, 2 giờ, 6 giờ.
   - Lượt dọn bỏ qua những người chưa đến giờ thử lại.
2. **Phân loại lỗi:**
   - Lỗi tạm thì thử lại theo hướng 1.
   - Lỗi không tự hết thì dừng ngay và báo Owner, không thử lại tự động.
3. **Báo Owner khi quá N lần:**
   - Cảnh báo mức thường "Gỡ không được" ở Tổng quan (bảng `owner_alerts` đã có, chỉ cần thêm loại).
   - Nhãn đỏ "Gỡ thất bại" trên dòng khách ở tab Thành viên.
4. **Nút xử lý tay:**
   - "Thử gỡ lại" để đặt lại bộ đếm.
   - "Đã gỡ tay trên ChatGPT" để lần đối chiếu sau xác nhận.
   - Có link mở trang quản lý Team trên ChatGPT.
5. **Tính chỗ thật khi mời:**
   - Số hiện trên trang vẫn chỉ là chỗ hợp lệ.
   - Riêng lúc mời, kiểm tra thêm số người thật trên ChatGPT, để không mời vào Team đã đầy thật.
   - Hoặc chỉ cảnh báo "Team có N chỗ bị chiếm không hợp lệ".

### Cần Owner quyết

- Thử tối đa bao nhiêu lần (N), và giãn cách bao lâu?
- Quá N lần thì chỉ báo, hay tạm dừng Team như với người leo quyền?
- Lỗi nào coi là "không tự hết"? Cần xem thêm log thật của hệ thống cũ, vì preset `chatgpt-fake` chỉ là mẫu.
- Lúc mời có tính chỗ bị chiếm không hợp lệ không (hướng 5)?

## 2. Tắt server giữa lúc đang gỡ hoặc mời

- **Hiện tại:** lúc tắt, server đóng kết nối ChatGPT và DB mà không chờ job đang chạy. Nếu ChatGPT đã gỡ mà DB chưa kịp ghi, DB vẫn ghi khách "đang mời". Dòng audit kẹt ở `pending`, job bị đánh dấu `interrupted` khi khởi động lại.
- **Owner chốt 2026-12-08: tạm chấp nhận.** Lượt quét sau tự sửa trạng thái chỗ. Lời mời có trong DB mà ChatGPT chưa có thì khách tự báo để mời lại.
- **Khi xử lý:** lúc tắt server, dừng lịch dọn, chờ job đang chạy (có giới hạn thời gian), rồi mới đóng ChatGPT và DB.

## 3. Khách "Mất chỗ" và khách leo quyền đã gỡ có được tính chỗ không

- **Hiện tại:** khách "Mất chỗ" (còn hạn, không còn trên ChatGPT) vẫn được tính là chỗ hợp lệ, vì shop còn nợ khách chỗ đó để mời lại. Khách leo quyền sau khi bị gỡ cũng thành "Mất chỗ", nên được tính lại.
- **Cần quyết:** khách leo quyền đã bị gỡ có còn được giữ chỗ không, hay coi là vi phạm và thả chỗ luôn?

## 5. Seller đổi email nhiều bất thường (xlsx 2.4 #13)

- **Yêu cầu:** cảnh báo Owner khi một Seller đổi email nhiều bất thường (số lần đổi trong tháng, những chỗ bị đổi nhiều).
- **Hiện tại:** chưa làm (Owner chốt 2026-12-09: để sau, vì khó định nghĩa thế nào là "bất thường"). Giới hạn 2 lần mỗi chu kỳ hạn và yêu cầu duyệt khi vượt (2.4 #12) vẫn làm ở cụm 2.
- **Cần quyết khi làm:** ngưỡng "bất thường" (ví dụ N lần đổi trong tháng, hoặc một chỗ bị đổi quá M lần); hiện ở Tổng quan hay chỉ trong nhật ký.

## 4. Lỗi nhỏ ở giao diện

- **Trang Cài đặt:** chữ "Đã lưu." vẫn còn khi sửa tiếp mà chưa bấm Lưu.
- **Dialog:** mọi Dialog dùng chung `id="dialog-title"`. Một trang có nhiều Dialog thì trùng id, và trình đọc màn hình có thể đọc sai tiêu đề.
