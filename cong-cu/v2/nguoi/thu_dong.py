"""Thử nhanh phần chuyển động, không render: chay.sh thu_dong.py 005 006 … Báo tọa độ hỏng, trượt chân, độ chìm; dùng trước khi dựng thật."""
import sys, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
import chuyen_dong as CD
def soi(N, f, da=set()):
    dg = bpy.context.evaluated_depsgraph_get()
    for o in N.rig.children_recursive:
        if o.type != 'MESH' or o.hide_render: continue
        e = o.evaluated_get(dg).data; a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', a); x = int((~np.isfinite(a)).any() and (~np.isfinite(a.reshape(-1, 3))).any(1).sum()); to = float(np.nanmax(np.abs(a))) if len(a) else 0
        if (x or to > 50) and (o.name, x > 0) not in da: da.add((o.name, x > 0)); print('HONG', N.ma, 'khung', f, o.name, 'đỉnh NaN', x, 'lớn nhất', round(to, 2), [(m.name, m.type) for m in o.modifiers], flush=True)
for k in sys.argv[sys.argv.index('--') + 1:]:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; sc = bpy.context.scene; cao = kw.get('cao', 1.74); goc = CD.tranh_than
        def dem(q, TA, da=set()):
            dg = bpy.context.evaluated_depsgraph_get()
            for o, F in TA:
                n = len(o.evaluated_get(dg).data.vertices); x = max(max(p) for p in F)
                if x >= n and o.name not in da: da.add(o.name); print('LECH', q.ma, 'khung', sc.frame_current, o.name, 'đỉnh', n, 'cần', x + 1, [(m_.name, m_.type) for m_ in o.modifiers], flush=True)
        CD.tranh_than = lambda q, TA, *a, **b: (soi(q, sc.frame_current), dem(q, TA), goc(q, TA, *a, **b))[2]
        for i, q in enumerate(L):
            soi(q, 0); CD.dien_mat(q, 1, 10, kw.get('dien') or [(0, 'binh_thuong', 1, .1)], [(5.95, kw['thoai'])] if kw.get('thoai') else (), seed=1 + i); ik = CD.ChanIK(q); CD.dang_dung(q, 240); y0 = q.rig.location.copy(); q.rig.keyframe_insert('location', frame=240)
            for b in q.rig.pose.bones:
                if b.name.startswith(('spine', 'neck', 'head', 'clavicle', 'upperarm', 'lowerarm', 'wrist', 'toe', 'root')): b.rotation_mode = 'QUATERNION'; b.keyframe_insert('rotation_quaternion', frame=1); b.keyframe_insert('rotation_quaternion', frame=240)
            r = q.rig.pose.bones['root']; [r.keyframe_insert(k_, frame=f) for k_ in ('location', 'rotation_quaternion') for f in (1, 240)]; ik.bat(0, 1); ik.bat(0, 240); ik.bat(1, 261); q.rig.location = y0; CD.di(q, ik, 261, 52, nhip=(26, 28, 27)[i % 3], sai=(.60, .54, .57)[i % 3] * cao / 1.78, tay=(1., .8, .9)[i % 3]); q.rig.location = y0; q.rig.keyframe_insert('location', frame=331)
            for sd in 'LR': ik.dat(sd, (0, 0, 0), 0, 331)
            CD.dang_dung(q, 330); CD.ngoi(q, ik, 331, 60, kieu=i + int(k) - 1); [(sc.frame_set(f), soi(q, f)) for f in (1, 60, 150, 270, 300, 350, 391)]; sc.frame_set(1); print('DONG_TOT', q.ma, 'trượt', [round(float(x), 4) for x in do_truot(q, ik, 261, 52)], flush=True)
    except Exception: traceback.print_exc()
    CD.tranh_than = goc
