"""Đầu mối duy nhất ghi kết quả một lô V2: python3 cong-cu/v2/ghi_lo.py <số lô> <tệp QA .json> [--ke-tiep MA]
Tệp QA do người kiểm độc lập viết: danh sách {ma, diem:{6 tiêu chí}, loai_ngay, bang_chung:[], loi_con_lai:[], nhan_xet}.
Kiểm điểm tối đa từng tiêu chí, cộng lại, chỉ ghi Đạt khi >= NGUONG và có bằng chứng; cập nhật status.json, Excel, báo cáo, checkpoint."""
import json, sys, datetime
from pathlib import Path
import openpyxl
ROOT = Path(__file__).resolve().parents[2]; XL = ROOT / 'Kho-tai-san-55-phim.xlsx'; OUT = ROOT / 'bao-cao/v2'
NGUONG = 70   # chủ dự án hạ từ 85 xuống 77 rồi 70 ngày 24/12/2026, áp dụng cho mọi loại ở cấp V2
HINH = dict(nhan_ra=20, ty_le_dang_chuyen_dong=20, vat_lieu_chi_tiet=20, phong_cach=15, ky_thuat=15, ho_so=10)
TIENG = dict(nhan_ra=25, thoi_luong_nhip=20, do_day=20, hop_the_gioi=15, ky_thuat=10, ho_so=10)
TEN = dict(nhan_ra='Nhận ra', ty_le_dang_chuyen_dong='Tỷ lệ, dáng, chuyển động', vat_lieu_chi_tiet='Vật liệu, chi tiết', phong_cach='Phong cách', ky_thuat='Kỹ thuật', ho_so='Hồ sơ', thoi_luong_nhip='Thời lượng, nhịp', do_day='Độ dày', hop_the_gioi='Hợp thế giới')

LENH = dict(VL='cong-cu/v2/vl/chay_vl.py', DAOCU='cong-cu/v2/dc/nen.py', MAY='cong-cu/v2/may/nen_may.py', CANH='cong-cu/v2/canh/nen_canh.py', KX='cong-cu/v2/kx/nen_kx.py', SV='cong-cu/v2/sv/nen_sv.py', NGUOI='cong-cu/v2/nguoi/nen_nguoi.py', SFX='cong-cu/v2/am/nen_am.py', NHAC='cong-cu/v2/am/nen_am.py', GIONG='cong-cu/v2/am/nen_am.py')

def script(ma, d):
    """Script chạy lại món: gọi bộ dựng chung với đúng mã."""
    p = d / 'v2' / (ma + '.py'); k = LENH.get(ma.split('-')[0])
    if k and not p.exists(): p.write_text(f'"""Dựng lại {ma} V2: blender -b --factory-startup -P <tệp này>"""\nimport sys, runpy\nfrom pathlib import Path\nR = Path(__file__).resolve().parents[4]; sys.argv = sys.argv[:1] + ["--", "{ma}"]\nrunpy.run_path(str(R / "{k}"), run_name="__main__")\n')

def anh(lo, L):
    """Ảnh tổng hợp để xem trên điện thoại: mỗi ô có mã, tên, điểm."""
    from PIL import Image, ImageDraw, ImageFont
    F = next((q for q in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',) if Path(q).exists()), None); f = ImageFont.truetype(F, 26) if F else None; L = [q for q in L if q[2].exists()]
    if not L: return
    W, H, c = 720, 405, 2; n = -(-len(L) // c); im = Image.new('RGB', (W * c, (H + 40) * n), (18, 18, 18)); g = ImageDraw.Draw(im)
    for i, (ma, ten, p, tong, tt) in enumerate(L):
        x, y = i % c * W, i // c * (H + 40); q = Image.open(p).convert('RGB'); q.thumbnail((W, H)); im.paste(q, (x + (W - q.width) // 2, y + 40)); g.text((x + 10, y + 5), f'{ma} {ten} · {tong} · {tt}'[:52], (255, 214, 96) if tt == 'Đạt' else (255, 120, 90), font=f)
    im.save(OUT / f'lo-{lo}.jpg', quality=86)

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; lo, qa = a[0], json.loads(Path(a[1]).read_text()); nxt = sys.argv[sys.argv.index('--ke-tiep') + 1] if '--ke-tiep' in sys.argv else '?'
    today = datetime.date.today().isoformat(); wb = openpyxl.load_workbook(XL); ws = wb['Tài sản']; row = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1)}; rep = []; ok, bad, wait = [], [], []
    for q in qa['mon'] if isinstance(qa, dict) else qa:
        ma = q['ma']; r = row[ma]; d = ROOT / ws.cell(r, 15).value; st = d / 'v2/status.json'; j = json.loads(st.read_text()); mx = TIENG if ma.split('-')[0] in ('SFX', 'NHAC', 'GIONG') else HINH
        assert set(q['diem']) == set(mx), (ma, q['diem'].keys()); assert all(0 <= q['diem'][k] <= mx[k] for k in mx), (ma, q['diem']); tong = sum(q['diem'].values())
        cho = bool(q.get('cho_qa')); dat = tong >= NGUONG and not q.get('loai_ngay') and bool(q.get('bang_chung')) and not cho; tt = 'Đạt' if dat else 'Chờ QA' if cho else 'Lỗi'
        lan = 1 + sum(any(x['ma'] == ma for x in (g['mon'] if isinstance(g, dict) else g)) for f in OUT.glob('lo-*.json') if f.stem != f'lo-{lo}' for g in [json.loads(f.read_text())]); j.update(trang_thai=tt, diem_qa=tong, diem_thanh_phan=q['diem'], bang_chung_qa=q.get('bang_chung', []), loi_con_lai=q.get('loi_con_lai', []), nguoi_kiem=q.get('nguoi_kiem', 'Người kiểm độc lập, không tham gia dựng'), ngay_kiem=today, lan_kiem=lan, lo_v2=lo, cap_nhat=today)
        assert j.get('nguon') and j.get('giay_phep'), ma + ' thiếu nguồn'; st.write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n')
        ws.cell(r, 10).value = 'Đạt' if dat else 'Đang làm' if cho else 'Lỗi'; ws.cell(r, 12).value = tong; ws.cell(r, 17).value = j['nguon'] + '. ' + j['giay_phep']
        if q.get('v1', {}).get('dat'):  # nền V1 vừa gỡ lỗi, người kiểm xác nhận 4 điều kiện mục 4.1
            v = d / 'status.json'; k = json.loads(v.read_text()) if v.exists() else dict(ma=ma, cap='V1'); k.update(trang_thai='Đạt', diem_qa=40, qa=q['v1'].get('qa', ''), nguon=j['nguon'], giay_phep=j['giay_phep'], loi_con_lai=['Bản thô V1'], cap_nhat=today); v.write_text(json.dumps(k, ensure_ascii=False, indent=2) + '\n'); ws.cell(r, 9).value = 'Đạt'
        old = str(ws.cell(r, 18).value or ''); old = '\n'.join(x for x in old.split('\n') if not x.startswith('V2:')).strip(); ws.cell(r, 18).value = (old + '\n' if old else '') + f'V2: lô {lo}, QA độc lập {tong}/100, {tt}. File trong v2/' + ('' if dat else '. ' + '; '.join(q.get('loi_con_lai', []))[:220])
        script(ma, d); (ok if dat else wait if cho else bad).append(ma); rep.append((ma, ws.cell(r, 2).value, q, tong, tt, mx))
    wb.save(XL)
    dem = {}
    for r in range(2, ws.max_row + 1): v = ws.cell(r, 10).value; dem[v] = dem.get(v, 0) + 1
    T = sum(dem.values()); tk = f"Đạt ≥{NGUONG}: {dem.get('Đạt', 0)} · Lỗi: {dem.get('Lỗi', 0)} · Chờ QA: {dem.get('Đang làm', 0)} · Còn lại: {dem.get('Chưa làm', 0)} · Tổng: {T}"
    L = [f'# QA V2 lô {lo}', '', f'Ngày {today}. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là {NGUONG}/100.', '', f'Lũy kế: {tk}', '', f'![Ảnh tổng hợp](lo-{lo}.jpg)', '']
    for mx in (HINH, TIENG):
        g = [x for x in rep if x[5] is mx]
        if g: L += ['| Mã | Tên | ' + ' | '.join(f'{TEN[k]} /{v}' for k, v in mx.items()) + ' | Tổng | Kết quả |', '|' + '---|' * (len(mx) + 4)] + [f'| {m} | {n} | ' + ' | '.join(str(q['diem'][k]) for k in mx) + f' | **{t}** | {s} |' for m, n, q, t, s, _ in g] + ['']
    for m, n, q, t, s, _ in rep: L += [f'## {m} · {n}: {t}/100, {s}', '', q.get('nhan_xet', ''), '', 'Bằng chứng: ' + '; '.join(q.get('bang_chung', [])), '', 'Lỗi còn lại: ' + ('; '.join(q.get('loi_con_lai', [])) or 'không'), '']
    OUT.mkdir(parents=True, exist_ok=True); anh(lo, [(m, n, ROOT / ws.cell(row[m], 15).value / 'v2/preview.png', t_, s_) for m, n, _, t_, s_, _ in rep]); (OUT / f'lo-{lo}.md').write_text('\n'.join(L)); (OUT / f'lo-{lo}.json').write_text(json.dumps(qa, ensure_ascii=False, indent=1) + '\n')
    c = ROOT / 'bao-cao/checkpoint.md'; t = c.read_text().rstrip(); head = '## V2 toàn kho · nhánh lam-v2'
    if head not in t: t += f'\n\n{head}\n- Quy trình: dựng trong `v2/` của từng tài sản, người kiểm độc lập chấm 6 tiêu chí, `cong-cu/v2/ghi_lo.py` là đầu mối duy nhất ghi Excel. Không gộp main, không bật lịch.\n'
    t += f"\n- V2 lô {lo} ({today}): Đạt {', '.join(ok) or 'không'}; Lỗi {', '.join(bad) or 'không'}; Chờ QA {', '.join(wait) or 'không'}. {tk}. Kế tiếp: {nxt}.\n"; c.write_text(t)
    print(tk); print('Đạt', ok, 'Lỗi', bad, 'Chờ', wait)
main()
