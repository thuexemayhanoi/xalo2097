"""Thử nhanh clip ngồi xuống: thu_ngoi.py -- 021  (XEM = thư mục ảnh). Đo độ lún của tay vào quần từng khung, chụp 12 khung nhỏ."""
import sys, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
import chuyen_dong as CD
k = sys.argv[sys.argv.index('--') + 1]; t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); import nen_ng as G; m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; sc = L[0].sc; O = Path(os.environ['XEM']); print('DUNG', round(time.time() - t0), flush=True)
if os.environ.get('MOT'): L = L[int(os.environ['MOT']):][:1]
P = Phong(L[0], kw.get('cao', 1.74)); cao = P.cao; xg = sum(q.rig.location.x for q in L) / len(L)
for i, q in enumerate(L):
    ik = CD.ChanIK(q); ik.bat(1); CD.dang_dung(q, 0); CD.ngoi(q, ik, 1, 60, kieu=int(os.environ.get('KIEU', i + int(k)))); print('XONG_DO', round(time.time() - t0), flush=True)
for q in L: ghe(P).location.x = q.rig.location.x
for q in L:   # xem nhanh: bỏ tóc sợi
    for o in q.rig.children_recursive: o.hide_render = o.hide_render or o.type in ('CURVES', 'CURVE') and 'toc' in o.name.lower()
p = Vector((xg, 0, cao * .42)); P.sang(p, 1.1)
for j, f in enumerate((8, 14, 18, 22, 26, 30, 34, 38, 44, 61)): sc.frame_set(f); P.ngam(p, 3.0 + 1.0 * len(L), -50, 8, 52); P.chup(O / f'{k}-n{j:02d}.png', 230 + 90 * len(L), 330, 4)
print('XEM', k, round(time.time() - t0), flush=True)
