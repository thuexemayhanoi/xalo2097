"""Thử nhanh dáng đi và ngồi: chay.sh thu_dong.py -- 021 022 …  (XEM = thư mục ảnh). Đo khe chân, khe tay, chụp vài khung nhỏ."""
import sys, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
import chuyen_dong as CD
for k in sys.argv[sys.argv.index('--') + 1:]:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); import nen_ng as G; m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; sc = L[0].sc; P = Phong(L[0], kw.get('cao', 1.74)); O = Path(os.environ['XEM']); cao = P.cao; xg = sum(q.rig.location.x for q in L) / len(L)
        for i, q in enumerate(L):
            ik = CD.ChanIK(q); ik.bat(1); CD.dang_dung(q, 0); y0 = q.rig.location.copy(); CD.di(q, ik, 1, 26, nhip=26, sai=.58); q.rig.location = y0; q.rig.keyframe_insert('location', frame=31); [ik.dat(sd, (0, 0, 0), 0, 31) for sd in 'LR']; CD.dang_dung(q, 30); CD.ngoi(q, ik, 31, 30)
        g_ = [ghe(P) for _ in L]
        for g, q in zip(g_, L): g.location.x = q.rig.location.x
        w = 300 + 170 * len(L)
        if os.environ.get('NGANG'):   # dáng đi nhìn ngang, 8 pha
            for j, f in enumerate(range(1, 27, 3)): [setattr(g, 'hide_render', True) for g in g_]; sc.frame_set(f); p = Vector((xg, L[0].rig.location.y, cao * .5)); P.sang(p, 1.1); P.ngam(p, 2.3, -90, 2, 60); P.san.location = (0, 0, 0); P.chup(O / f'{k}-t{j}.png', 260, 480, 5); print('GOI', f, [round(math.degrees((N_.rig.pose.bones['upperleg01.' + sd].head - N_.rig.pose.bones['lowerleg01.' + sd].head).angle(N_.rig.pose.bones['lowerleg01.' + sd].head - N_.rig.pose.bones['foot.' + sd].head)), 1) for N_ in L[:1] for sd in 'LR'], flush=True)
            print('XEM', k, 'ngang', flush=True); continue
        for j, f in enumerate((8, 21, 46, 61)):
            sc.frame_set(f); bpy.context.view_layer.update(); y = L[0].rig.location.y if f < 30 else 0; [setattr(g, 'hide_render', f < 30) for g in g_]; p = Vector((xg, y, cao * (.5 if f < 30 else .42))); P.sang(p, 1.1); P.ngam(p, 3.4 + 1.1 * len(L), (-52, 40, -40, -32)[j], 6, 52); P.san.location = (0, 0, 0); P.chup(O / f'{k}-t{j}.png', w, 480, 7); print('SAN', k, f, [round(float(CD._luoi_the_gioi(q)[0][:, 2].min()) * 1000, 1) for q in L], flush=True)
        print('XEM', k, len(L), P.tm, flush=True)
    except Exception: traceback.print_exc()
