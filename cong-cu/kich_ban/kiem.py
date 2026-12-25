"""Kiểm kịch bản V1: python3 cong-cu/kich_ban/kiem.py [số phim ...]. Không ghi gì, chỉ báo lỗi."""
import re, sys, glob, collections, openpyxl
wb = openpyxl.load_workbook('Kho-tai-san-55-phim.xlsx', read_only=True)
T = {}
for r in list(wb['Tài sản'].iter_rows(values_only=True))[1:]:
    if r[0]: T[r[0]] = (r[1], set(range(1, 56)) if r[4] == 'Tất cả' else {int(x) for x in re.findall(r'\d+', str(r[4]))})
P = {int(r[0]): r for r in list(wb['55 phim'].iter_rows(values_only=True))[1:] if r[0]}
CAM = r'zombie|xác sống|máu me|Hà Nội|Việt Nam|Sài Gòn|Transformers|Optimus|Trung Quốc|Nga\b|Mỹ\b|Quốc xã'
so = [int(x) for x in sys.argv[1:]] or sorted(int(re.search(r'phim-(\d+)', f)[1]) for f in glob.glob('kich-ban/phim-*.md'))
tong = 0
for n in so:
    t = open(f'kich-ban/phim-{n:02d}.md').read(); loi, nhac = [], []
    if P[n][1] not in t.split('\n')[0]: loi.append('tên khác Excel')
    for d in ['**Muốn:**', '**Trở ngại:**', '**Cách giải quyết:**', '**Kết:**', '**Cái mới của phim:**', '**So với hai phim trước:**', '## Món còn thiếu', '## Cài và trả']:
        if d not in t: loi.append('thiếu ' + d)
    C = re.split(r'\n### ', t)[1:]; giay = 0
    if not 12 <= len(C) <= 20: loi.append(f'{len(C)} cảnh')
    for i, c in enumerate(C, 1):
        m = re.search(r'(\d+) giây', c.split('\n')[0])
        if not m: loi.append(f'cảnh {i} thiếu giây')
        else: giay += int(m[1])
        for d in ['**Nơi, giờ, thời tiết:**', '**Món dùng:**', '**Chuyện:**', '**Máy quay:**', '**Thoại chính:**']:
            if d not in c: loi.append(f'cảnh {i} thiếu {d}')
        if not re.search(r'\*\*Món dùng:\*\*.*CANH-', c): nhac.append(f'cảnh {i} không ghi mã bối cảnh')
        if not re.search(r'  - .+: "', c) and 'không lời' not in c.lower(): loi.append(f'cảnh {i} không có thoại')
    for nh in ['MỞ MÀN', 'HOÀNH TRÁNG 1', 'HOÀNH TRÁNG 2', 'HOÀNH TRÁNG 3', 'CÚ LẬT', 'ẢNH BÌA']:
        k = sum(f'[{nh}]' in c.split('\n')[0] for c in C)
        if k != 1: loi.append(f'nhãn {nh} có {k}')
    if not 1800 <= giay <= 3600: loi.append(f'dài {giay / 60:.0f} phút')
    dung = collections.Counter(re.findall(r'\b(?:MAY|CANH|NGUOI|SV|DAOCU|VL|KX|SFX|NHAC|GIONG)-\d{3}\b', '\n'.join(C)))
    for m in sorted(dung):
        if m not in T: loi.append(f'mã lạ {m}')
        elif n not in T[m][1]: nhac.append(f'{m} {T[m][0]} không xếp cho phim {n}')
    thieu = [m for m in T if n in T[m][1] and m.split('-')[0] in ('MAY', 'CANH', 'NGUOI', 'SV') and m not in dung and len(T[m][1]) < 55]
    if thieu: nhac.append('chưa dùng: ' + ', '.join(f'{m} {T[m][0]}' for m in thieu))
    x = re.search(CAM, t)
    if x: loi.append('từ cấm: ' + x[0])
    for q in re.findall(r'Trâu Sắt: "([^"]+)"', t):
        if len(q.split()) > 6: loi.append(f'Trâu Sắt nói quá 6 chữ: {q}')
    tong += len(loi)
    print(f'phim {n:02d}: {len(C)} cảnh, {giay / 60:.0f} phút, {len(dung)} mã', '| LỖI: ' + '; '.join(loi) if loi else '| ĐẠT', '| nhắc: ' + '; '.join(nhac) if nhac else '')
print('tổng lỗi', tong)
