"""Thêm 7 dòng chủ dự án duyệt ngày 25/12/2026 (4 nhân vật, 3 giọng) và nới mọi công thức, bộ lọc, tô màu tới dòng cuối. Chạy lại không thêm trùng."""
import re, copy
from pathlib import Path
import openpyxl
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.worksheet.cell_range import MultiCellRange
X = Path(__file__).resolve().parents[2] / 'Kho-tai-san-55-phim.xlsx'; CU, G = 699, 'Thêm 25/12/2026, chủ dự án duyệt bổ sung'
NG = ('Nhân vật', 'Tự dựng trên nền MPFB2', 'realistic-human-3d; character-consistency', 662); GI = ('Giọng nói', 'Giọng AI offline, không nhái người thật', 'vieneu-tts; emotional-voice-acting', 699)
MOI = [
 ('NGUOI-033', 'Bé trai', NG, 'Dân các vùng', '11, 13, 15, 16, 20, 39, 40, 45, 48, 53', 3, 'Khoảng 8 tuổi, cao 1,27 m, áo khoác rộng, quần vá gối. 3 bộ: phố, vùng băng, sa mạc. Luôn mặc kín đáo', 'be-trai'),
 ('NGUOI-034', 'Bé gái', NG, 'Dân các vùng', '11, 13, 15, 17, 20, 33, 40, 45, 48, 53', 2, 'Khoảng 7 tuổi, cao 1,20 m, tóc ngắn, áo khoác bông. 3 bộ: phố, vùng băng, sa mạc. Luôn mặc kín đáo', 'be-gai'),
 ('NGUOI-035', 'Bà cụ', NG, 'Dân các vùng', '3, 5, 12, 22, 25, 35, 40, 42', 3, 'Khoảng 78 tuổi, cao 1,50 m, lưng còng nhẹ, tóc bạc, áo len và ghi lê bông. 3 bộ: trong hầm, khăn trùm, vùng băng', 'ba-cu'),
 ('NGUOI-036', 'Ông cụ', NG, 'Dân các vùng', '8, 11, 17, 20, 42, 45', 2, 'Khoảng 80 tuổi, cao 1,60 m, gầy, tóc và râu bạc, chống gậy gỗ. 3 bộ: khăn, mũ vải, vùng băng', 'ong-cu'),
 ('GIONG-023', 'Giọng người hàng xóm', GI, 'Giọng thoại', '2', 2, 'Nam trung niên, cởi mở rồi dè chừng, nói nhanh. 10 câu, 5 sắc thái', 'giong-nguoi-hang-xom'),
 ('GIONG-024', 'Giọng người đòi đuổi bớt người', GI, 'Giọng thoại', '3', 3, 'Nam, gắt, lấn lời, sợ hãi giấu sau tức giận. 10 câu, 5 sắc thái', 'giong-nguoi-doi-duoi-bot-nguoi'),
 ('GIONG-025', 'Giọng chỉ huy phe cứng rắn', GI, 'Giọng thoại', '42, 45, 53', 6, 'Nam trầm, lạnh, ra lệnh ngắn. 10 câu, 5 sắc thái', 'giong-chi-huy-phe-cung-ran')]
wb = openpyxl.load_workbook(X); ws = wb['Tài sản']; co = {ws.cell(r, 1).value for r in range(2, ws.max_row + 1)}; them = [m for m in MOI if m[0] not in co]
if them:
    assert ws.max_row == CU, ws.max_row; moi = CU + len(them)
    for i, (ma, ten, (loai, cach, cc, mau), nhom, phim, dot, yc, slug) in enumerate(them):
        r = CU + 1 + i; v = [ma, ten, loai, nhom, phim, f'=IF(E{r}="Tất cả",55,LEN(E{r})-LEN(SUBSTITUTE(E{r},",",""))+1)', dot, yc, 'Chưa làm', 'Chưa làm', 'Không cần', None, cach, cc, f"tai-san/{ma.split('-')[0]}/{ma}-{slug}/", None, None, G]
        for c, x in enumerate(v, 1): o, k = ws.cell(r, c), ws.cell(mau, c); o.value = x; o._style = copy.copy(k._style)
        ws.row_dimensions[r].height = ws.row_dimensions[mau].height
    doi = lambda s: re.sub(r'(\$?[A-Z]{1,2}\$?)699\b', rf'\g<1>{moi}', s)
    for sh in wb:
        for row in sh.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith('=') and not (sh is ws): c.value = doi(c.value)
                elif sh.title == 'Đọc trước' and isinstance(c.value, str): c.value = c.value.replace('698 món', f'{moi - 1} món')
    ws.auto_filter.ref = doi(ws.auto_filter.ref)
    cu = ws.conditional_formatting; ws.conditional_formatting = ConditionalFormattingList()
    for k in cu:
        for q in k.rules: ws.conditional_formatting.add(doi(str(k.sqref)), q)
    for d in ws.data_validations.dataValidation: d.sqref = MultiCellRange(doi(str(d.sqref)))
    wb.save(X)
for r in range(2, ws.max_row + 1):   # đám đông: khớp phim dùng với kịch bản, 3 thành 8 người mỗi mã
    if ws.cell(r, 1).value in ('NGUOI-021', 'NGUOI-022') and '8 người' not in ws.cell(r, 8).value:
        ws.cell(r, 5).value = '1, 2, 3, 4, 5, 8, 9, 11, 38, 42, 45, 50'; ws.cell(r, 8).value = '8 người khác mặt, tóc, vóc dáng và quần áo, bản nhẹ cho đám đông. Người 1 đến 3 ở v2/, 4 đến 6 ở them-b/v2/, 7 và 8 ở them-c/v2/'; wb.save(X)
print('Thêm', [m[0] for m in them], 'dòng cuối', ws.max_row)
