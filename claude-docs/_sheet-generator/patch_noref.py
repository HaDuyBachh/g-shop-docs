# --- 07/12: bỏ "Team thử nghiệm"; bỏ trích dẫn kiểu (mục 4.2), viết thẳng logic ---
import re as _re2

# 1. Không có Team thử nghiệm: Team test trên production là Team thật, ai cũng chọn được
drop_case("3.1", "Đánh dấu Team thử nghiệm")
ADMIN_TEST = ("Admin mời, gia hạn, mua lại được như một người bán, nhưng chỉ với khách do chính Admin mời; không đụng được khách của Seller hay Owner. "
              "Quyền tự tắt sau 24 giờ (Owner tắt sớm được). Lượt tạo ra được đánh dấu \"Thử nghiệm\", không tính vào kết toán.")
edit_case("4.1", "Owner bật quyền bán hàng tạm thời cho Admin", how=ADMIN_TEST)
edit_case("1.1", "Admin mời khi Owner đã bật quyền bán tạm thời",
  how="Mời được như người bán khác. Member do Admin mời thuộc Admin; lượt được đánh dấu \"Thử nghiệm\" và không tính vào kết toán. Quyền tự tắt sau 24 giờ.", note="")
edit_case("10.1", "Mời, mời lại, gia hạn, mua lại",
  how="Owner, Seller: Có. Admin: chỉ khi Owner bật quyền tạm thời (tự tắt sau 24 giờ), chỉ với khách do chính Admin mời, lượt là \"Thử nghiệm\" và không tính kết toán.")

# 2. Chỗ trích dẫn mang ý nghĩa: viết rõ logic
MAT_KN = "Mất kết nối thì hệ thống kiểm tra lại trên ChatGPT xem lời mời đã thật sự gửi chưa, như khi mời mới."
edit_case("1.3", "Mời lại thất bại hoặc mất kết nối", how=MAT_KN + " Thất bại thì không tính lượt và không đổi hạn.")
edit_case("2.3", "Mời lại bị ChatGPT từ chối hoặc mất kết nối",
  how="Không đổi hạn dùng, không tính lượt, báo lỗi. " + MAT_KN + " Xác nhận mời được thì mới đổi hạn và tính lượt.")
edit_case("2.5", "Mời lại thất bại hoặc mất kết nối", how=MAT_KN + " Thất bại thì số ngày bảo lưu giữ nguyên, khách vẫn ở trạng thái \"Đã gỡ\".")
edit_case("2.1", "Đã mời nhưng khách chưa nhận lời mời", how="Trạng thái \"Đã mời\". Bấm \"Kiểm tra khách đã vào Team chưa\" để biết khách đã vào Team thật chưa.")
edit_case("9.1", "Giữ bao nhiêu bản",
  how="Trên Google Drive: giữ tất cả, hệ thống không bao giờ tự xóa (và cũng không có quyền xóa). Trên máy chủ: giữ nguyên các bản trong thư mục sao lưu; ổ đĩa dùng trên 80% thì cảnh báo Owner, Owner quyết định xóa bớt.")

# 3. Ghi chú cột "Mục" ở sheet nghiệm thu: đổi mã thành tên chức năng
_names = {f[0]: f[1] for _g, fs in G for f in fs}
for _g, fs in G:
    for f in fs:
        if f[0] != "11.1": continue
        cs = f[3]
        for j, (a_, b_, c_, d_) in enumerate(cs):
            if d_.startswith("Mục "):
                codes = _re2.findall(r"\d{1,2}\.\d", d_)
                cs[j] = (a_, b_, c_, "; ".join(_names[c] for c in codes if c in _names))

# 4. Bỏ mọi trích dẫn còn lại
_REF = r"\d{1,2}\.\d(?:\s*[–,]\s*\d{1,2}\.\d)*"
def _strip(t):
    if not t: return t
    t = _re2.sub(r"\((?:mục |xem )?" + _REF + r", ", "(", t)              # (mục 2.3, +1 lượt) -> (+1 lượt)
    t = _re2.sub(r"\s*\((?:mục |Mục |xem |Xem )?" + _REF + r"\)", "", t)  # (mục 4.2), (8.1), (1.1–1.3, 2.3)
    t = _re2.sub(r"^(?:Xem|xem) (?:mục )?" + _REF + r"\.?$", "", t.strip())
    return t
for _k, (_g, fs) in enumerate(G):
    for i, (c_, n_, d_, cs) in enumerate(fs):
        lines = d_.split("\n")
        fs[i] = (c_, _strip(n_), "\n".join(_strip(x) for x in lines), [tuple(_strip(x) if isinstance(x, str) else x for x in cs_) for cs_ in cs])
