"""Tạo hoặc cập nhật Ma-tran-lam-phim.xlsx từ kich-ban/*.md. Cột trạng thái đã ghi được giữ nguyên."""
import re, os, glob, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
RA = 'Ma-tran-lam-phim.xlsx'; TT = ['Chưa làm', 'Đang làm', 'Chờ QA', 'Đạt', 'Lỗi', 'Chờ duyệt']
P = {int(r[0]): r for r in list(openpyxl.load_workbook('Kho-tai-san-55-phim.xlsx', read_only=True)['55 phim'].iter_rows(values_only=True))[1:] if r[0]}
cu_p, cu_c = {}, {}
VP = ['Kịch bản V1', 'Lời thoại đầy đủ', 'Clip thử', 'Render', 'Âm thanh', 'Ghép phim', 'QA phim', 'Ảnh bìa', 'Duyệt đăng', 'Ghi chú']
VC = ['Dựng cảnh', 'Render', 'Âm thanh', 'QA cảnh', 'Ghi chú']
if os.path.exists(RA):
    w = openpyxl.load_workbook(RA)
    for ten, kho, cot, khoa in (('55 phim', cu_p, VP, 1), ('Cảnh', cu_c, VC, 2)):
        R = list(w[ten].iter_rows(values_only=True)); h = R[0]
        for r in R[1:]:
            if r[0]: kho[r[:khoa]] = {c: r[h.index(c)] for c in cot if c in h}
SO = open('kich-ban/00-so-tay-truyen.md').read(); L = {int(m[1]): [x.strip() for x in m[2].split('|')] for m in re.finditer(r'^\| (\d+) \|(.+)\|$', SO, re.M)}
F, C = {}, []
for f in sorted(glob.glob('kich-ban/phim-*.md')):
    n = int(re.search(r'phim-(\d+)', f)[1]); t = open(f).read(); g = 0; k = 0
    lay = lambda c, d: (re.search(r'\*\*' + d + r':\*\* *(.+)', c) or [0, ''])[1].strip()
    for k, c in enumerate(re.split(r'\n### ', t)[1:], 1):
        dau = c.split('\n')[0]; s = int((re.search(r'(\d+) giây', dau) or [0, 0])[1]); g += s
        th = ' / '.join(re.findall(r'  - (.+)', c.split('**Thoại chính:**')[-1].split('\n## ')[0]))
        C.append([n, k, re.sub(r'^\d+\.\s*|\s*\[.*|\s*·.*', '', dau), ', '.join(re.findall(r'\[([^\]]+)\]', dau)), s, lay(c, 'Nơi, giờ, thời tiết'), lay(c, 'Món dùng'), lay(c, 'Chuyện'), lay(c, 'Máy quay'), th])
    F[n] = (k, g, lay(t, 'Muốn'), lay(t, 'Trở ngại'), lay(t, 'Cách giải quyết'), lay(t, 'Cái mới của phim'))
wb = openpyxl.Workbook(); dam = PatternFill('solid', fgColor='1F2A36')
def trang(ten, dau, hang, rong, khoa):
    ws = wb.create_sheet(ten); ws.append(dau)
    for r in hang: ws.append(r)
    for i, c in enumerate(ws[1]):
        c.font = Font(bold=True, color='FFFFFF'); c.fill = dam; c.alignment = Alignment(wrap_text=True, vertical='center'); ws.column_dimensions[c.column_letter].width = rong[i]
    for r in ws.iter_rows(min_row=2):
        for c in r: c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.freeze_panes = khoa; ws.auto_filter.ref = ws.dimensions; return ws
def tt(ws, dau, cot):
    dv = DataValidation(type='list', formula1='"' + ','.join(TT) + '"', allow_blank=True); ws.add_data_validation(dv)
    for c in cot:
        l = openpyxl.utils.get_column_letter(dau.index(c) + 1); v = f'{l}2:{l}{ws.max_row}'; dv.add(v)
        for s, m in (('Đạt', 'BFE3C4'), ('Lỗi', 'F2B8B5'), ('Đang làm', 'FCE8A6'), ('Chờ QA', 'CFE0F5'), ('Chờ duyệt', 'E3D3F3')): ws.conditional_formatting.add(v, CellIsRule(operator='equal', formula=[f'"{s}"'], fill=PatternFill('solid', bgColor=m)))
D1 = ['Số', 'Tên phim (tạm)', 'Mùa', 'Người kể', 'Số cảnh', 'Phút'] + VP
H1 = [[n, P[n][1], P[n][2], L[n][0], F.get(n, (0,))[0] or None, round(F[n][1] / 60, 1) if n in F else None] + [cu_p.get((n,), {}).get(v) or ('Chưa làm' if v != 'Ghi chú' else None) for v in VP] for n in P]
for h in H1:
    if h[0] in F and h[6] == 'Chưa làm': h[6] = 'Đạt'
w1 = trang('55 phim', D1, H1, [5, 46, 22, 14, 8, 8] + [12] * 9 + [34], 'C2'); tt(w1, D1, VP[:-1])
D2 = ['Phim', 'Cảnh', 'Tên cảnh', 'Nhãn', 'Giây', 'Nơi, giờ, thời tiết', 'Món dùng', 'Chuyện', 'Máy quay', 'Thoại chính'] + VC
w2 = trang('Cảnh', D2, [r + [cu_c.get((r[0], r[1]), {}).get(v) or ('Chưa làm' if v != 'Ghi chú' else None) for v in VC] for r in C], [6, 6, 26, 18, 7, 26, 34, 70, 40, 46] + [11] * 4 + [26], 'D2')
if C: tt(w2, D2, VC[:-1])
trang('Chống lặp', ['Phim', 'Tên', 'Người kể', 'Kiểu mở', 'Màu, ánh sáng', 'Cách giải quyết', 'Kiểu kết', 'Nhân vật muốn gì', 'Trở ngại', 'Giải quyết trong kịch bản', 'Kết phim đã duyệt', 'Cái mới của phim'], [[n, P[n][1]] + L[n][:5] + ([F[n][2], F[n][3], F[n][4]] if n in F else [None] * 3) + [P[n][11], F[n][5] if n in F else None] for n in P], [6, 40, 14, 24, 28, 24, 24, 40, 40, 40, 36, 36], 'C2')
w0 = wb['Sheet']; w0.title = 'Tiến độ'; w0.append(['Khâu'] + TT + ['Tổng'])
for v in VP[:-1]:
    l = openpyxl.utils.get_column_letter(D1.index(v) + 1); w0.append([v] + [f"=COUNTIF('55 phim'!${l}$2:${l}$56,\"{s}\")" for s in TT] + [55])
w0.append([]); w0.append(['Số cảnh', f"=COUNT('Cảnh'!$B$2:$B$2000)"]); w0.append(['Tổng phút', f"=SUM('55 phim'!$F$2:$F$56)"]); w0.append(['Cảnh render Đạt', f"=COUNTIF('Cảnh'!$L$2:$L$2000,\"Đạt\")"])
for c in w0[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = dam
w0.column_dimensions['A'].width = 22; w0.freeze_panes = 'B2'; wb.save(RA); print(len(F), 'kịch bản,', len(C), 'cảnh')
