import math, re
src = open("/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/make_features3.py", encoding="utf-8").read()
ns = {}; exec(src.split('F = "Arial"')[0], ns)
G, D, Q, Z, K, P1 = ns["G"], ns["D"], ns["Q"], ns["Z"], ns["K"], ns["P1"]

# --- chỉnh dữ liệu: người lạ chỉ cần lưu lại ---
for gname, feats in G:
    for code, name, desc, cases in feats:
        for i, c in enumerate(cases):
            if code == "7.1" and c[0].startswith("Người có trong Team nhưng không có"):
                cases[i] = (c[0], "Gỡ khỏi Team và lưu vào danh sách người ngoài hệ thống (mục 8.3).", c[2], c[3])
            if code == "3.2" and c[0] == "Chỉ có trên ChatGPT":
                cases[i] = (c[0], "Đánh dấu \"Người lạ\" và lưu vào danh sách người ngoài hệ thống (mục 8.3). Dọn tự động sẽ gỡ người này, trừ chủ Team và quản trị Team.", c[2], c[3])
G = [g for g in G if not g[0].startswith("8.")]

G.append(("8. NHẬT KÝ HỆ THỐNG (lưu vết)", [
 ("8.1", "Nhật ký thao tác trên web (quan trọng nhất)",
  "Mục tiêu: luôn trả lời được câu hỏi \"AI đã làm GÌ, LÚC NÀO, Ở ĐÂU, với CÁI GÌ, kết quả ra sao\" cho mọi thao tác trên web, để truy vết khi có sai lệch, khiếu nại hoặc nghi ngờ gian lận.\n"
  "Quy tắc chung: mọi thao tác của mọi tài khoản (Owner, Admin, Seller) đều được ghi, kể cả thao tác thất bại hoặc bị từ chối. Mỗi dòng nhật ký gồm: tài khoản, vai trò, thời điểm (giờ Việt Nam), địa chỉ IP, thiết bị/trình duyệt, thao tác, đối tượng (Team, email, Seller, kỳ), giá trị TRƯỚC và SAU khi đổi, kết quả, lý do nếu lỗi. "
  "Thao tác và nhật ký được lưu cùng lúc: nếu không ghi được nhật ký thì thao tác bị hủy, không bao giờ có thao tác \"không dấu vết\". Không ai sửa hay xóa được nhật ký, kể cả Owner.",
  [
   ("Seller mời, gia hạn, đổi email, gỡ member", "Ghi đầy đủ giá trị trước và sau. Ví dụ gia hạn: \"Seller1 gia hạn a@gmail.com ở Team 3: hạn 10/01 → 09/02 (+30 ngày)\". Đổi email: ghi email cũ và email mới.", D, ""),
   ("Thao tác thất bại (ChatGPT từ chối, Team đầy, mất kết nối…)", "Vẫn ghi, kèm lý do lỗi. Nhờ đó biết Seller đã thử làm gì, kể cả khi không thành công.", D, ""),
   ("Thao tác bị từ chối vì không đủ quyền (ví dụ Seller cố mở hoặc sửa member của Seller khác)", "Ghi \"Bị từ chối quyền\" và đánh dấu cảnh báo đỏ để Admin/Owner chú ý.", D, ""),
   ("Một thao tác gồm nhiều bước (ví dụ đổi email = mời email mới + gỡ email cũ)", "Gom chung một mã thao tác. Xem 1 dòng tổng, bấm vào thì thấy từng bước con và kết quả từng bước.", D, ""),
   ("Thao tác hàng loạt (mời 10 email một lần)", "1 dòng tổng (\"mời 10 email: 8 thành công, 2 lỗi\") và 10 dòng con, mỗi email một dòng.", D, ""),
   ("Admin/Owner sửa Team, proxy, cài đặt, mẫu nội dung COPY, mốc nhắc hạn", "Ghi giá trị trước và sau. Riêng token Team, mật khẩu proxy, mật khẩu Gmail chỉ ghi \"đã thay đổi\", KHÔNG ghi giá trị.", D, ""),
   ("Tạo, khóa, mở khóa Seller; đặt lại mật khẩu; đổi vai trò", "Ghi ai làm, với tài khoản nào, trước và sau (ví dụ vai trò Seller → Admin). Không ghi mật khẩu.", D, ""),
   ("Đóng kỳ, mở lại kỳ, xuất file Excel", "Ghi Seller, mã kỳ, số lượt được chốt, tên file đã xuất.", D, ""),
   ("Tra cứu email, xem chi tiết kết toán, xuất nhật ký", "Ghi lại vì đây là hành động xem dữ liệu nhạy cảm (có thể bị dùng để dò thông tin). Việc mở các trang thông thường không ghi, để nhật ký không bị loãng.", D, Q + "Có cần ghi cả việc mở xem từng trang không, hay chỉ ghi các thao tác tra cứu và xuất file như đề xuất?"),
   ("Hệ thống tự làm (dọn tự động, gửi email nhắc hạn)", "Người làm ghi là \"Hệ thống\", kèm lý do (ví dụ \"gỡ do hết hạn 05/01\").", D, ""),
   ("Thao tác của Admin làm thay cho Seller", "Ghi rõ cả hai: người bấm là Admin, member thuộc Seller nào.", D, ""),
  ]),
 ("8.2", "Nhật ký đăng nhập và truy cập trái phép",
  "Mục tiêu: phát hiện người lạ vào hệ thống hoặc tài khoản bị lộ mật khẩu.\n"
  "Quy tắc chung: ghi mọi lần đăng nhập, đăng xuất, sai mật khẩu, kèm IP và thiết bị. Các dấu hiệu bất thường được đánh dấu và cảnh báo Admin/Owner.",
  [
   ("Đăng nhập thành công", "Ghi tài khoản, thời điểm, IP, thiết bị/trình duyệt.", D, ""),
   ("Đăng nhập từ IP hoặc thiết bị chưa từng dùng", "Vẫn cho vào nhưng đánh dấu \"Thiết bị mới\" và cảnh báo Admin/Owner.", D, Q + "Có cần gửi email báo cho Owner mỗi lần có đăng nhập từ thiết bị mới không?"),
   ("Sai mật khẩu", "Ghi tên đăng nhập đã thử và IP (không ghi mật khẩu đã gõ).", D, ""),
   ("Sai mật khẩu 5 lần trong 15 phút", "Khóa tạm tài khoản đó 15 phút và cảnh báo Admin/Owner.", D, ""),
   ("Một IP thử liên tục nhiều tài khoản (dò mật khẩu)", "Chặn tạm IP đó. Nhật ký gộp lại thành 1 dòng \"IP x thử sai N lần trong 1 phút\" để không làm đầy ổ đĩa.", D, ""),
   ("Tài khoản đã bị khóa vẫn cố đăng nhập", "Từ chối và ghi lại.", D, ""),
   ("Cố vào trang hoặc dữ liệu không có quyền", "Từ chối, ghi lại và cảnh báo (xem 8.1).", D, ""),
   ("Xem các phiên đang đăng nhập", "Admin/Owner xem được mỗi tài khoản đang đăng nhập ở thiết bị nào, IP nào, từ lúc nào, và buộc đăng xuất từ xa được. Việc buộc đăng xuất cũng được ghi.", D, ""),
   ("Đổi hoặc đặt lại mật khẩu", "Mọi phiên cũ bị đăng xuất. Ghi ai đổi, lúc nào.", D, ""),
  ]),
 ("8.3", "Ghi nhận người ngoài hệ thống trong Team",
  "Mục tiêu: biết Team nào có người được add ngoài hệ thống (add trộm, add tay trên ChatGPT).\n"
  "Quy tắc chung: khi kiểm tra Team (dọn tự động hoặc đối chiếu), hệ thống chỉ lưu những email KHÔNG có trong hệ thống. Không lưu toàn bộ kết quả quét. Lần quét bình thường không có gì lạ thì chỉ lưu giờ kiểm tra gần nhất của Team.",
  [
   ("Phát hiện email lạ trong Team", "Lưu email, Team, thời điểm thấy lần đầu và báo Admin/Owner.", D, ""),
   ("Email lạ đó vẫn còn ở các lần quét sau", "Không tạo dòng mới, chỉ cập nhật \"thấy lần cuối\".", D, ""),
   ("Email lạ bị dọn tự động gỡ", "Cập nhật \"đã gỡ\" kèm thời điểm gỡ.", D, ""),
   ("Email lạ quay lại Team sau khi đã bị gỡ", "Ghi thêm lần xuất hiện mới, và đánh dấu \"quay lại nhiều lần\" để Admin chú ý.", D, ""),
   ("Có lời mời trên ChatGPT không do hệ thống tạo", "Lưu email được mời, Team, thời điểm phát hiện.", D, ""),
   ("Có người được nâng lên quản trị Team mà không qua hệ thống", "Lưu lại và cảnh báo Admin/Owner ngay, vì quản trị Team có thể tự add người khác.", D, ""),
   ("Cần biết AI đã add người lạ", "ChatGPT không cho biết ai add. Hệ thống chỉ biết CÓ người lạ và thấy lúc nào. Muốn biết ai add thì xem những tài khoản đang có quyền quản trị Team đó (chủ Team, quản trị Team).", D, "Đây là giới hạn của ChatGPT, không phải của hệ thống."),
   ("Kiểm tra Team bị lỗi hoặc không lấy đủ danh sách", "Không kết luận ai là người lạ, không ghi gì.", D, ""),
  ]),
 ("8.4", "Xem, truy vết và xuất nhật ký",
  "Mục tiêu: tìm ra nhanh chuyện gì đã xảy ra.\n"
  "Quy tắc chung: chỉ Admin/Owner xem được toàn bộ nhật ký. Mọi việc xem và xuất nhật ký cũng được ghi lại.",
  [
   ("Lọc nhật ký", "Lọc theo khoảng ngày, người làm, loại thao tác, Team, email, kết quả (thành công / lỗi / bị từ chối), IP.", D, ""),
   ("Truy vết theo email", "Nhập 1 email, hiện toàn bộ dòng thời gian của email đó: được mời, gia hạn, đổi email, bị gỡ, từng bị phát hiện là người lạ, ai làm từng bước.", D, ""),
   ("Truy vết theo người", "Chọn 1 tài khoản, hiện mọi thao tác và mọi lần đăng nhập của tài khoản đó.", D, ""),
   ("Chỉ xem các dấu hiệu bất thường", "Một bộ lọc nhanh gồm: bị từ chối quyền, sai mật khẩu nhiều lần, thiết bị mới, người lạ trong Team, nâng quyền quản trị Team.", D, ""),
   ("Seller xem", "Chỉ xem lịch sử member của chính mình và lịch sử đăng nhập của chính mình. Không xem được nhật ký của người khác.", D, ""),
   ("Xuất file", "Xuất Excel theo bộ lọc đang chọn. Việc xuất được ghi vào nhật ký.", D, ""),
  ]),
 ("8.5", "Lưu giữ và bảo vệ nhật ký",
  "Mục tiêu: nhật ký phải còn và phải đáng tin khi cần dùng làm bằng chứng.\n"
  "Quy tắc chung: nhật ký chỉ được thêm, không được sửa hay xóa. Không bao giờ ghi mật khẩu, token Team, mật khẩu proxy vào nhật ký.",
  [
   ("Có người cố sửa hoặc xóa nhật ký trực tiếp trong cơ sở dữ liệu", "Mỗi dòng nhật ký có mã kiểm tra nối với dòng trước. Bị xóa hoặc sửa lén là hệ thống phát hiện và báo \"Nhật ký bị can thiệp\".", D, ""),
   ("Máy chủ bị chiếm quyền hoặc hỏng ổ đĩa", "Mỗi ngày tự gửi một bản sao nhật ký ra nơi lưu trữ khác ngoài máy chủ. Mất máy chủ vẫn còn bằng chứng.", D, ""),
   ("Thời gian lưu", "Nhật ký thao tác trên web, đăng nhập, người ngoài hệ thống: lưu tối thiểu 2 năm. Chi tiết kỹ thuật từng lần kết nối ChatGPT: giữ 90 ngày, sau đó chỉ giữ số liệu tổng hợp.", D, Q + "Thời gian lưu này có được không?"),
   ("Ổ đĩa gần đầy (trên 80%)", "Cảnh báo Admin/Owner. Hệ thống KHÔNG tự xóa nhật ký thao tác để lấy chỗ.", D, ""),
   ("Dung lượng dự kiến", "Khoảng 1–3 GB mỗi năm với 10–15 người dùng, nên máy chủ 20 GB đủ dùng nhiều năm.", D, ""),
  ]),
]))

exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_answers.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_spec.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_renew.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_review2.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_review3.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_review4.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_noref.py', encoding='utf-8').read())
exec(open('/home/bach/workspace/SourceGPT/claude-docs/_sheet-generator/patch_final.py', encoding='utf-8').read())
# --- bỏ toàn bộ câu hỏi khỏi file; dùng phương án đề xuất ---
for gname, feats in G:
    for code, name, desc, cases in feats:
        keep = []
        for sit, how, add, note in cases:
            if sit in ("Ý nghĩa \"ADD proxy tự động\"", "Có tính tiền trong file không"): continue
            if note.startswith("⚠"): note = ""
            if add.startswith("⚠"): add = "+1 lượt"
            if sit == "Gia hạn khi member đã bị gỡ (phải mời lại)": how = "Mời lại vào Team cũ, tạo lượt mới."
            if add == "+1 (theo spec)": add = "+1 lượt"
            how = how.replace("Đề xuất: ", "")
            keep.append((sit, how, add, note))
        cases[:] = keep

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.hyperlink import Hyperlink

F = "Arial"
NAVY, GROUP, FEAT, LABEL, HEAD, ZEBRA = "1F4E78", "2E75B6", "BDD7EE", "DDEBF7", "D9D9D9", "F5F8FC"
side = Side(style="thin", color="A6A6A6"); BOX = Border(left=side, right=side, top=side, bottom=side)
W = {"A": 6, "B": 40, "C": 80, "D": 20, "E": 46}
WIDE = W["C"] + W["D"] + W["E"]
LEGEND = ("Cách đọc: mỗi chức năng gồm Mục tiêu, Quy tắc chung và bảng liệt kê từng trường hợp có thể xảy ra, kèm cách hệ thống xử lý trường hợp đó.   "
          "Team = một tài khoản ChatGPT Team.   Lượt ADD = đơn vị kết toán với Seller.   "
          "Vai trò: Owner và Admin hiện có quyền như nhau và có đầy đủ quyền của Seller (cũng bán được, lượt tính cho chính mình); Seller chỉ bán hàng.   Gia hạn = khách còn hạn, không tính lượt.   Mua lại = khách đã hết hạn, tính 1 lượt.")

def fill(c): return PatternFill("solid", start_color=c)
def est(t, w):
    if not t: return 1
    return sum(max(1, math.ceil(len(p) / (w * 0.92))) for p in str(t).split("\n"))
def split_desc(desc):
    goal, rules = desc, ""
    if "\nQuy tắc chung: " in desc: goal, rules = desc.split("\nQuy tắc chung: ", 1)
    goal = goal.replace("Mục tiêu: ", "", 1)
    cap = lambda t: t[:1].upper() + t[1:]
    parts = [p.strip() for p in re.split(r'(?<=[.)])\s+(?=[A-ZĐÂĂÊÔƠƯÁÀẢÃẠÉÈÍÓÒÚÙÝ"])', rules) if p.strip()]
    return cap(goal), "\n".join("• " + cap(p) for p in parts)
def link(cell, sheet, ref="A1"):
    cell.hyperlink = Hyperlink(ref=cell.coordinate, location=f"'{sheet}'!{ref}")

def row_cells(ws, r, values, *, bg, bold=False, size=10, color="000000", center=(), merge_from=None, height=None, ncol=5):
    if merge_from: ws.merge_cells(start_row=r, start_column=merge_from[0], end_row=r, end_column=merge_from[1])
    for col in range(1, ncol + 1):
        c = ws.cell(row=r, column=col)
        if col <= len(values) and values[col - 1] is not None and not (merge_from and merge_from[0] < col <= merge_from[1]):
            c.value = values[col - 1]
        c.fill = fill(bg); c.border = BOX
        c.font = Font(name=F, size=size, bold=bold if not isinstance(bold, tuple) else (col in bold), color=color)
        c.alignment = Alignment(vertical="center" if height and height <= 26 else "top", wrap_text=True,
                                horizontal="center" if col in center else "left", indent=0 if col in center else 1)
    if height: ws.row_dimensions[r].height = height

def sheet_name(gname):
    n = gname.split(" (")[0]
    num, rest = n.split(". ", 1)
    n = num + ". " + rest.capitalize().replace("member", "member").replace("proxy", "Proxy").replace("team", "Team").replace("seller", "Seller")
    return n[:31]

def qcount(cases): return sum(1 for c in cases if c[3].startswith("⚠"))

wb = Workbook()
toc = wb.active; toc.title = "Mục lục"
names = [sheet_name(g) for g, _ in G]
anchors = {}  # code -> (sheet, row)

# ---- sheet từng nhóm ----
for (gname, feats), sname in zip(G, names):
    ws = wb.create_sheet(sname); ws.sheet_view.showGridLines = False
    for k, v in W.items(): ws.column_dimensions[k].width = v
    ws.merge_cells("A1:D1"); ws["A1"] = gname
    ws["A1"].font = Font(name=F, size=16, bold=True, color=NAVY); ws["A1"].alignment = Alignment(vertical="center", indent=1)
    pass
    pass  # ws["E1"].font = Font(name=F, size=10, bold=True, color="0563C1", underline="single"); ws["E1"].alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[1].height = 32
    ws.merge_cells("A2:E2"); ws["A2"] = LEGEND
    ws["A2"].font = Font(name=F, size=10, italic=True, color="595959"); ws["A2"].alignment = Alignment(wrap_text=True, vertical="center", indent=1)
    ws.row_dimensions[2].height = 34
    r = 4
    for code, name, desc, cases in feats:
        anchors[code] = (sname, r)
        goal, rules = split_desc(desc)
        row_cells(ws, r, [code, name], bg=FEAT, bold=True, size=11.5, color=NAVY, center=(1,), merge_from=(2, 5), height=24); r += 1
        row_cells(ws, r, [None, "Mục tiêu", goal], bg="FFFFFF", bold=(2,), merge_from=(3, 5), height=max(20, 15 * est(goal, WIDE) + 8))
        for col in (1, 2): ws.cell(row=r, column=col).fill = fill(LABEL)
        r += 1
        if rules:
            row_cells(ws, r, [None, "Quy tắc chung", rules], bg="FFFFFF", bold=(2,), merge_from=(3, 5), height=15 * est(rules, WIDE) + 10)
            for col in (1, 2): ws.cell(row=r, column=col).fill = fill(LABEL)
            r += 1
        row_cells(ws, r, ["STT", "Trường hợp", "Hệ thống xử lý", "Kết toán", "Ghi chú"],
                  bg=HEAD, bold=True, center=(1, 4), height=22); r += 1
        for n, (sit, how, add, note) in enumerate(cases, 1):
            bg = "FFFFFF" if n % 2 else ZEBRA
            h = max(20, 14 * max(est(sit, W["B"]), est(how, W["C"]), est(add, W["D"]), est(note, W["E"])) + 8)
            row_cells(ws, r, [n, sit, how, add, note], bg=bg, bold=(2,), center=(1, 4), height=h)
            d = ws.cell(row=r, column=4)
            if add.startswith("+1"): d.font = Font(name=F, size=10, bold=True, color="00803C")
            elif add.startswith("⚠"): d.font = Font(name=F, size=10, bold=True, color="C00000")
            elif add == D: d.font = Font(name=F, size=10, color="A6A6A6")
            e = ws.cell(row=r, column=5)
            if note.startswith("⚠"): e.font = Font(name=F, size=10, bold=True, color="C00000"); e.fill = fill("FDECEC")
            else: e.font = Font(name=F, size=10, italic=True, color="595959")
            r += 1
        r += 1
    ws.page_setup.orientation = "landscape"; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0

# ---- Mục lục ----
TW = {"A": 8, "B": 80}
for k, v in TW.items(): toc.column_dimensions[k].width = v
toc.sheet_view.showGridLines = False
toc.merge_cells("A1:B1"); toc["A1"] = "ĐẶC TẢ TÍNH NĂNG – WEBSITE QUẢN LÝ SLOT GPT TEAM"
toc["A1"].font = Font(name=F, size=16, bold=True, color=NAVY); toc["A1"].alignment = Alignment(vertical="center", indent=1)
toc.row_dimensions[1].height = 34
toc.merge_cells("A2:B2"); toc["A2"] = LEGEND
toc["A2"].font = Font(name=F, size=10, italic=True, color="595959"); toc["A2"].alignment = Alignment(wrap_text=True, vertical="center", indent=1)
toc.row_dimensions[2].height = 92
r = 4
row_cells(toc, r, ["Mã", "Nhóm chức năng / Chức năng"], bg=NAVY, bold=True, color="FFFFFF", center=(1,), height=24, ncol=2); r += 1
for (gname, feats), sname in zip(G, names):
    row_cells(toc, r, [gname.split(".")[0], gname.split(". ", 1)[1]], bg=GROUP, bold=True, size=11,
              color="FFFFFF", center=(1,), height=24, ncol=2)
    pass
    toc.cell(row=r, column=2).font = Font(name=F, size=11, bold=True, color="FFFFFF")
    r += 1
    for i, (code, name, _, cases) in enumerate(feats):
        row_cells(toc, r, [code, name], bg="FFFFFF" if i % 2 == 0 else ZEBRA, center=(1,), height=20, ncol=2)
        s_, ar = anchors[code]; c = toc.cell(row=r, column=2); pass
        c.font = Font(name=F, size=10, color="000000")
        c.alignment = Alignment(vertical="center", indent=3)
        r += 1
toc.freeze_panes = "A5"

out = "/home/bach/workspace/SourceGPT/claude-docs/Danh-sach-tinh-nang.xlsx"
for _ws in wb.worksheets:
    for m in list(_ws.merged_cells.ranges):
        if str(m).startswith("A2:"): _ws.unmerge_cells(str(m))
    _ws["A2"].value = None; _ws.row_dimensions[2].height = 8
wb.save(out)
print(out, names, "features", sum(len(f) for _, f in G))
