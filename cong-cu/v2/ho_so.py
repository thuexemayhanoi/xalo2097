"""Bổ sung hồ sơ trước khi giao kiểm: script dựng lại từng mã và lỗi còn lại đã biết. Chạy: python3 cong-cu/v2/ho_so.py DAOCU-011 ...
Lỗi riêng từng mã đọc ở cong-cu/v2/con_lai.json; chỉ điền khi danh sách đang trống, không đè kết quả người kiểm."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; RIENG = json.loads((R / 'cong-cu/v2/con_lai.json').read_text(encoding='utf8'))
KIEU = {'DAOCU': 'cong-cu/v2/dc/nen.py', 'MAY': 'cong-cu/v2/may/nen_may.py', 'CANH': 'cong-cu/v2/canh/nen_canh.py', 'VL': 'cong-cu/v2/vl/chay_vl.py', 'KX': 'cong-cu/v2/kx/nen_kx.py', 'NGUOI': 'cong-cu/v2/nguoi/chay_ng.py', 'SV': 'cong-cu/v2/sv/nen_sv.py'}
CHUNG = {'SV': 'Vật liệu thủ tục chưa nướng ra ảnh; chỉ dùng trong Blender', 'DAOCU': 'Vật liệu thủ tục chưa nướng ra ảnh: xuất GLB sẽ mất gỉ, xước, bẩn', 'MAY': 'Vật liệu thủ tục chưa nướng ra ảnh: xuất GLB sẽ mất gỉ, xước, bẩn', 'CANH': 'Vật liệu thủ tục chưa nướng ra ảnh; chỉ dùng trong Blender', 'VL': 'Vật liệu thủ tục, chưa nướng ra ảnh', 'KX': 'Chỉ dùng trong Blender và clip đã dựng', 'NGUOI': 'Áo choàng, tạp dề và tóc bám xương, chưa có mô phỏng vải'}
for ma in sys.argv[1:]:
    k = ma.split('-')[0]; d = next((R / 'tai-san' / k).glob(ma + '-*')) / 'v2'; f = d / 'status.json'; j = json.loads(f.read_text(encoding='utf8')); p = d / f'{ma}.py'
    if not p.exists(): p.write_text(f'"""Dựng lại {ma} V2: blender -b --factory-startup -P <tệp này>"""\nimport sys, runpy\nfrom pathlib import Path\nR = Path(__file__).resolve().parents[4]; sys.argv = sys.argv[:1] + ["--", "{ma}"]\nrunpy.run_path(str(R / "{KIEU[k]}"), run_name="__main__")\n', encoding='utf8')
    if not j.get('loi_con_lai'): j['loi_con_lai'] = RIENG.get(ma, []) + [CHUNG[k]]; f.write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    cu = [n for n in ('kiem-cau-mat-phang.png', 'goc-ben.png', 'cache-v2.json', 'preset-ro.png') if (d / n).exists()]   # ảnh bản nháp V2 trước, giữ lại để truy vết
    if cu: j['anh_ban_nhap_cu'] = cu; j['ghi_chu_anh_cu'] = 'Tệp của bản nháp trước, giữ lại để truy vết, không phản ánh bản hiện tại'; f.write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(ma, len(j['loi_con_lai']))
