"""Ghi kết quả QA cho gói người thêm (NGUOI-02xb, c): ghi_goi.py <tệp QA .json>. Mã gốc giữ nguyên điểm, chỉ thêm ghi chú vào Kho."""
import json, sys, datetime
from pathlib import Path
import openpyxl
R = Path(__file__).resolve().parents[3]; X = R / 'Kho-tai-san-55-phim.xlsx'; MX = dict(nhan_ra=20, ty_le_dang_chuyen_dong=20, vat_lieu_chi_tiet=20, phong_cach=15, ky_thuat=15, ho_so=10)
qa = json.loads(Path(sys.argv[1]).read_text()); qa = qa['mon'] if isinstance(qa, dict) else qa; wb = openpyxl.load_workbook(X); ws = wb['Tài sản']; row = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1)}; ngay = datetime.date.today().isoformat()
for q in qa:
    ma, goi = q['ma'][:9], q['ma'][9:]; r = row[ma]; f = R / ws.cell(r, 15).value / f'them-{goi}/v2/status.json'; j = json.loads(f.read_text()); d = q['diem']
    assert set(d) == set(MX) and all(0 <= d[k] <= MX[k] for k in MX), d
    t = sum(d.values()); ok = t >= 70 and not q.get('loai_ngay') and q.get('bang_chung')
    j.update(ma=ma, goi=goi, trang_thai='Đạt' if ok else 'Lỗi', diem_qa=t, diem_thanh_phan=d, bang_chung_qa=q['bang_chung'], loi_con_lai=q.get('loi_con_lai', []), nguoi_kiem=q.get('nguoi_kiem', 'Người kiểm độc lập'), cap_nhat=ngay, lenh=j['lenh'].rsplit(' ', 1)[0] + ' ' + q['ma'])
    f.write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n'); g = f'Gói them-{goi}: QA độc lập {t}/100, {j["trang_thai"]}'; o = [x for x in str(ws.cell(r, 18).value or '').split('\n') if not x.startswith(f'Gói them-{goi}:')]; ws.cell(r, 18).value = '\n'.join(o + [g]); print(q['ma'], t, j['trang_thai'])
wb.save(X); (R / f'bao-cao/v2/goi-{qa[0]["ma"][:9]}.json').write_text(json.dumps(qa, ensure_ascii=False, indent=1) + '\n')
