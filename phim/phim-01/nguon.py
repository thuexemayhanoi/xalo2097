"""Sinh NGUON.md: mọi món phim 1 dùng, nguồn và giấy phép, đọc từ v2/status.json. Chạy ở gốc kho."""
import glob, json, re
import openpyxl
W = openpyxl.load_workbook('Kho-tai-san-55-phim.xlsx', read_only=True)['Tài sản']
TEN = {str(r[0]): r[1] for r in W.iter_rows(values_only=True) if r[0]}
M = {'GIONG-001'}
for f in glob.glob('phim/phim-01/to-khai/*.json') + ['phim/phim-01/' + x for x in ('rieng.py', 'khai.py', 'am_thanh.py')]:
    M |= set(re.findall(r'\b(?:MAY|CANH|NGUOI|SV|DAOCU|VL|KX|SFX|NHAC|GIONG)-\d{3}\b', open(f).read()))
GC = next(l[2:].strip() for l in open('cong-cu/soat/README.md') if l.startswith('> Giọng đọc:'))
o = ['# Nguồn và giấy phép phim 1', '', f'{len(M)} món, tất cả ở cấp V2. Bảng sinh bằng `phim/phim-01/nguon.py` từ `status.json` của từng món.', '',
     '## Dòng bắt buộc dán vào mô tả video', '', '> ' + GC, '', '## Từng món', '', '| Mã | Tên | Điểm | Nguồn | Giấy phép |', '|---|---|---|---|---|']; F = []
sach = lambda s: str(s or '').replace('|', '/').replace('\n', ' ')
for m in sorted(M):
    j = json.load(open(glob.glob(f'tai-san/{m.split("-")[0]}/{m}-*/v2/status.json')[0]))
    assert j['trang_thai'] == 'Đạt' and j['diem_qa'] >= 70, m
    o.append(f"| {m} | {sach(TEN.get(m))} | {j['diem_qa']} | {sach(j.get('nguon'))} | {sach(j.get('giay_phep'))} |")
    F += [(m, sach(b.get('ma')), sach(b.get('ten')), sach(b.get('nguoi_thu')), sach(b.get('giay_phep'))) for b in j.get('ban_thu') or [] if isinstance(b, dict)]
o += ['', '## Bản thu thật dùng trong tiếng động', '', '| Món | Mã bản thu | Tên | Người thu | Giấy phép |', '|---|---|---|---|---|'] + ['| ' + ' | '.join(x) + ' |' for x in F]
open('phim/phim-01/NGUON.md', 'w').write('\n'.join(o) + '\n'); print(len(M), 'món', len(F), 'bản thu', {x[4] for x in F})
