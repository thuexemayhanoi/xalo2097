"""Xem nhanh: chay.sh xem_ng.py -- 021 022 …  (biến XEM = thư mục ảnh)"""
import sys, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
for k in sys.argv[sys.argv.index('--') + 1:]:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); import nen_ng as G; [m_ for m_ in [getattr(MH, '_S', None)] if hasattr(m_, 'clear') and m_.clear()]; m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; [khoa_hoa_van(q) for q in L]; P = Phong(L[0], kw.get('cao', 1.74)); O = Path(os.environ['XEM']); P.den and None
        w = 340 * len(L) if len(L) > 1 else 400; p = Vector((sum(q.rig.location.x for q in L) / len(L), 0, P.cao * .515)); P.sang(p, 1.0 if len(L) == 1 else 1.25)
        if os.environ.get('BO') and kw.get('bo'):   # từng bộ trang phục
            for t, i in kw['bo']: kw['mac'](i); bpy.context.view_layer.update(); [(P.ngam(p, P.cao * 1.72, a, 4, 60), P.chup(O / f'{k}-t{i}{j}.png', 300, 480, 6)) for j, a in enumerate((-22, 158))]
            print('XEM', k, 'bo', flush=True); continue
        if os.environ.get('MAT'):   # chỉ xem mặt theo các góc: MAT=90,40
            for i, q in enumerate(L): P.N = q; [(P.mat_(az=float(z), xa=.8), P.chup(O / f'{k}-g{i}{j}.png', 460, 460, 10)) for j, z in enumerate(os.environ['MAT'].split(','))]
            print('XEM', k, 'mat', flush=True); continue
        if os.environ.get('BC'):   # xem mặt theo biểu cảm: BC=cuoi_lon,dau_don
            for i, q in enumerate(L): P.N = q; [(q.mat({**BIEU_CAM, **KHAU_HINH}[t]), P.mat_(az=9), P.chup(O / f'{k}-b{i}{t}.png', 420, 420, 10)) for t in os.environ['BC'].split(',')]
            print('XEM', k, 'bieu cam', flush=True); continue
        for i, a in enumerate((-22, 158)): P.ngam(p, P.cao * (1.72 if len(L) == 1 else 2.75), a, 4, 60); P.chup(O / f'{k}-t{i}.png', w, 640, 8)
        for i, q in enumerate(L): P.N = q; P.mat_(az=(12, -16, 20, -10)[i % 4], xa=1.0); P.chup(O / f'{k}-m{i}.png', 420, 420, 10)
        print('XEM', k, len(L), P.tm, flush=True)
    except Exception: traceback.print_exc()
