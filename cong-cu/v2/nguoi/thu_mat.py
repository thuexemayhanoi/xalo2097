"""Thử nhanh mặt: chay.sh thu_mat.py -- 001 022 … (XEM = thư mục ảnh; BC = tên biểu cảm hoặc khẩu hình, cách nhau dấu phẩy)."""
import sys, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
from bieu_cam import BIEU_CAM, KHAU_HINH
for k in sys.argv[sys.argv.index('--') + 1:]:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; P = Phong(L[0], kw.get('cao', 1.74)); O = Path(os.environ['XEM']); j = 0
        for q in L[:int(os.environ.get('SO', 9))]:
            P.N = q
            for t in os.environ['BC'].split(','): q.mat({**BIEU_CAM, **KHAU_HINH}[t] if t in BIEU_CAM or t in KHAU_HINH else {a.split('=')[0]: float(a.split('=')[1]) for a in t.split('+')}); P.mat_(az=9, xa=.85); P.chup(O / f'{k}-t{j:02d}.png', 300, 330, 7); j += 1
            q.mat({})
        print('XEM', k, j, flush=True)
    except Exception: traceback.print_exc()
