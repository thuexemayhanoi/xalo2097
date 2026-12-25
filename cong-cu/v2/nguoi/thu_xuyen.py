"""Đo trước khi dựng, không render: chay.sh thu_xuyen.py 009 010 … Báo (1) da mặt chọc qua khăn, kính, mặt nạ ở 15 biểu cảm và các khẩu hình; (2) đồ đeo cắm vào áo quần, thân khi đi và ngồi. Đơn vị mm."""
import sys, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
from bieu_cam import BIEU_CAM, KHAU_HINH
from mathutils.bvhtree import BVHTree
import chuyen_dong as CD, nen_ng as G
BO = ('high-poly', 'low-poly', 'eyebrow', 'eyelash', 'teeth', 'tongue', 'khoang_mieng', 'mong', 'long_may', 'body', 'ghe', 'san')
def luoi_(o, dg):
    e = o.evaluated_get(dg).data; n = len(e.vertices); a = np.empty(n * 3, np.float32); e.vertices.foreach_get('co', a); mw = np.array(o.matrix_world); return a.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3], [tuple(p.vertices) for p in e.polygons], e
def do_deo(N): return [o for o in N.rig.children_recursive if o.type == 'MESH' and not o.hide_render and o is not N.body and not any(k in o.name for k in BO) and 'suit' not in o.name and 'shoes' not in o.name]
def mat_(N, ma):
    dg = bpy.context.evaluated_depsgraph_get(); N.mat({}); bpy.context.view_layer.update(); L_, Rr = G.moc_mat(N); c = (np.array(L_) + np.array(Rr)) / 2; d = (L_ - Rr).length; P = G.hinh_goc(N)[:13380]; I = np.nonzero((np.abs(P[:, 0]) < 1.1 * d) & (P[:, 1] < c[1] + .9 * d) & (P[:, 2] > c[2] - 2.0 * d) & (P[:, 2] < c[2] + 1.2 * d))[0]; mk = [m for m in N.body.modifiers if m.type == 'MASK' and m.show_viewport]; [setattr(m, 'show_viewport', False) for m in mk]
    def da():
        dg = bpy.context.evaluated_depsgraph_get(); X, F, e = luoi_(N.body, dg); q = np.empty(len(X) * 3, np.float32); e.vertices.foreach_get('normal', q); return X[I], (q.reshape(-1, 3) @ np.array(N.body.matrix_world)[:3, :3].T)[I], dg
    D = do_deo(N); X, nn, dg = da(); che = {}
    for o in D:
        V, F, _ = luoi_(o, dg)
        if not len(V) or (np.linalg.norm(V[:, None, ::1][::max(1, len(V) // 400)] - X[None, ::25], axis=2).min() > .03): continue
        bv = BVHTree.FromPolygons(V.tolist(), F); che[o] = [i for i in range(len(X)) if bv.ray_cast(X[i], nn[i], .030)[0]]
    kq = {}
    for t, b in {**BIEU_CAM, **KHAU_HINH}.items():
        N.mat(b); bpy.context.view_layer.update(); X, nn, dg = da()
        for o, J in che.items():
            V, F, _ = luoi_(o, dg); bv = BVHTree.FromPolygons(V.tolist(), F); to = 0
            for i in J:
                if bv.ray_cast(X[i], nn[i], .035)[0] is None: h = bv.ray_cast(X[i], -nn[i], .012); to = max(to, h[3] or 0)
            if to > .0008: kq.setdefault(o.name, []).append((round(to * 1000, 1), t))
    N.mat({}); [setattr(m, 'show_viewport', True) for m in mk]
    for o, v in kq.items(): print('DA_CHOC', ma, o, 'lớn nhất', max(v), 'số trạng thái', len(v), sorted(v)[::-1][:5], flush=True)
def tay_vat(N):
    """Bàn tay lọt vào trong vạt áo dài: bắn tia từ tay ra ngoài, gặp vải tức là tay đang ở trong."""
    VD = [o for o in N.rig.children_recursive if o.get('vat_dai') and not o.hide_render]
    if not VD: return 0, 0.
    mk = [m for m in N.body.modifiers if m.type == 'MASK' and m.show_viewport]; [setattr(m, 'show_viewport', False) for m in mk]; ten = [g.name for g in N.body.vertex_groups]; dg = bpy.context.evaluated_depsgraph_get(); X, _, _ = luoi_(N.body, dg); to = 0; day = 9.; mw = N.rig.matrix_world
    if not hasattr(N, 'vtay'): N.vtay = {sd: [v.index for v in N.body.data.vertices if v.index < 13380 and any(ten[g.group].endswith('.' + sd) and ten[g.group].startswith(('finger', 'metacarpal', 'wrist')) and g.weight > .5 for g in v.groups)][::9] for sd in 'LR'}
    for o in VD:
        V, F, _ = luoi_(o, dg); bv = BVHTree.FromPolygons(V.tolist(), F); day = min(day, V[:, 2].min())
        for sd, sg in (('L', 1), ('R', -1)):
            for i in N.vtay[sd]:
                h = bv.ray_cast(X[i], (sg, 0, 0), .14)
                if h[0] is not None: to = max(to, h[3])
    [setattr(m, 'show_viewport', True) for m in mk]; return round(to * 1000), round(float(day), 3)
def tay_tui(N):
    """Bàn tay, cẳng tay chìm vào túi đeo (mm, âm = còn cách) và mức túi chìm vào thùng ngồi (mm)."""
    TU = [o for o in N.rig.children_recursive if o.get('tui')]; [setattr(o, 'hide_viewport', False) for o in TU]   # đo cả túi của biến thể đang ẩn
    mk = [m for m in N.body.modifiers if m.type == 'MASK' and m.show_viewport]; [setattr(m, 'show_viewport', False) for m in mk]; ten = [g.name for g in N.body.vertex_groups]; dg = bpy.context.evaluated_depsgraph_get(); X, _, _ = luoi_(N.body, dg); to = -999.; day = 9.
    if not hasattr(N, 'vtay2'): N.vtay2 = [v.index for v in N.body.data.vertices if v.index < 13380 and any(ten[g.group].startswith(('finger', 'metacarpal', 'wrist', 'lowerarm')) and g.weight > .5 for g in v.groups)][::5]
    for o in TU:
        V, F, _ = luoi_(o, dg); bv = BVHTree.FromPolygons(V.tolist(), F); day = min(day, V[:, 2].min())
        for i in N.vtay2:
            h, n, _, d = bv.find_nearest(X[i].tolist()); to = max(to, d if (Vector(X[i].tolist()) - h).dot(n) < 0 else -d)
    [setattr(m, 'show_viewport', True) for m in mk]; return round(to * 1000), round(float(day), 3)
def vat_tay(N, o):
    """Vật cầm cứng trong tay: khe gần nhất tới da tay, số đỉnh da nằm trong vật mỏng, độ chìm sâu nhất của vật vào quần áo (mm), điểm thấp nhất (m)."""
    mk = [m for m in N.body.modifiers if m.type == 'MASK' and m.show_viewport]; [setattr(m, 'show_viewport', False) for m in mk]; dg = bpy.context.evaluated_depsgraph_get(); X, F, _ = luoi_(N.body, dg); V, _, _ = luoi_(o, dg); da = BVHTree.FromPolygons(X.tolist(), F); d = [da.find_nearest(p.tolist())[3] for p in V]; tr = [i for i, p in enumerate(V) if (lambda h: (Vector(p.tolist()) - h[0]).dot(h[1]) < 0 and h[3] < .02)(da.find_nearest(p.tolist()))]
    q = 0
    for v in [v for v in N.rig.children_recursive if v.type == 'MESH' and 'suit' in v.name and not v.hide_render]:
        A, B, _ = luoi_(v, dg); bv = BVHTree.FromPolygons(A.tolist(), B); q = max([q] + [h[3] for p in V for h in [bv.find_nearest(p.tolist(), .06)] if h[0] is not None and (Vector(p.tolist()) - h[0]).dot(h[1]) < 0])
    [setattr(m, 'show_viewport', True) for m in mk]; return round(min(d) * 1000, 1), len(tr), round(q * 1000, 1), round(float(V[:, 2].min()), 3)
def choang(N):
    """Áo choàng: (đỉnh áo, găng lòi ra ngoài, sâu nhất mm, đáy áo mm, đỉnh nằm trong thùng ngồi)."""
    dg = bpy.context.evaluated_depsgraph_get(); C = [o for o in N.rig.children_recursive if o.get('ao_choang')]; A, B, _ = luoi_(C[0], dg); bv = BVHTree.FromPolygons(A.tolist(), B); PB = N.rig.pose.bones; W = N.rig.matrix_world; c = W @ PB['neck01'].head; h = W @ ((PB['upperleg01.L'].head + PB['upperleg01.R'].head) / 2); n = 0; to = 0.; ten = {}
    for o in [o for o in N.rig.children_recursive if o.type == 'MESH' and not o.hide_render and o not in C and ('suit' in o.name or 'gang' in o.name or 'vat_ao' in o.name)]:
        P, _, _ = luoi_(o, dg)
        for p in P[::3]:
            p = Vector(p.tolist()); k = max(0, min(1, (c.z - p.z) / max(.05, c.z - h.z))); a = Vector((c.x + (h.x - c.x) * k, c.y + (h.y - c.y) * k, p.z)); d = a - p
            if d.length < .02: continue
            q = bv.ray_cast(p, d.normalized(), d.length)
            if q[0]: n += 1; to = max(to, q[3]); ten[o.name.split('_', 1)[1]] = ten.get(o.name.split('_', 1)[1], 0) + 1
    x = W.translation.x; g = (np.abs(A[:, 0] - x) < .25) & (np.abs(A[:, 1] - .47) < .20) & (A[:, 2] < .44); return n, round(to * 1000), round(float(A[:, 2].min()) * 1000), int(g.sum()), ten
def tay_ao(N):
    """Ngón và bàn tay nằm trong áo, quần khi đi: (sâu nhất mm, phần trăm đỉnh)."""
    mk = [m for m in N.body.modifiers if m.type == 'MASK' and m.show_viewport]; [setattr(m, 'show_viewport', False) for m in mk]; ten = [g.name for g in N.body.vertex_groups]; dg = bpy.context.evaluated_depsgraph_get(); X, _, _ = luoi_(N.body, dg); to = n = 0
    if not hasattr(N, 'vngon'): N.vngon = [v.index for v in N.body.data.vertices if v.index < 13380 and any(ten[g.group].startswith(('finger', 'metacarpal')) and g.weight > .5 for g in v.groups)][::7]
    V, F = [], []
    for o in [o for o in N.rig.children_recursive if o.type == 'MESH' and not o.hide_render and ('suit' in o.name or o.get('vat_dai'))]: A, B, _ = luoi_(o, dg); b = len(V); V += A.tolist(); F += [tuple(b + i for i in q) for q in B]
    bv = BVHTree.FromPolygons(V, F)
    for i in N.vngon:
        h, nn, _, d = bv.find_nearest(X[i].tolist(), .08)
        if h is not None and (Vector(X[i].tolist()) - h).dot(nn) < -.4 * d and bv.ray_cast(Vector(X[i].tolist()), nn, 1.5 * d + .005)[0]: to = max(to, d); n += 1
    [setattr(m, 'show_viewport', True) for m in mk]; return round(to * 1000), round(100 * n / len(N.vngon))
def sau(N):
    dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in [N.body] + [o for o in N.rig.children_recursive if o.type == 'MESH' and not o.hide_render and 'suit' in o.name]: a, f, _ = luoi_(o, dg); b = len(V); V += a.tolist(); F += [tuple(b + i for i in q) for q in f]
    bv = BVHTree.FromPolygons(V, F); K = {}
    for o in do_deo(N):
        X, _, _ = luoi_(o, dg); X = X[::max(1, len(X) // 1500)]; r = np.zeros(len(X))
        for i, p in enumerate(X):
            h = bv.find_nearest(p, .08)
            if h[0] is not None and (Vector(p) - h[0]).dot(h[1]) < 0: r[i] = h[3]
        K[o.name] = r
    return K
for k in sys.argv[sys.argv.index('--') + 1:]:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; sc = bpy.context.scene; cao = kw.get('cao', 1.74); kw.get('mac') and kw['mac'](1); bpy.context.view_layer.update()
        for i, q in enumerate(L):
            mat_(q, q.ma); ik = CD.ChanIK(q); CD.dang_dung(q, 240); y0 = q.rig.location.copy(); q.rig.keyframe_insert('location', frame=240); sc.frame_set(240); g0 = sau(q)
            for b in q.rig.pose.bones:
                if b.name.startswith(('spine', 'neck', 'head', 'clavicle', 'upperarm', 'lowerarm', 'wrist', 'toe', 'root')): b.rotation_mode = 'QUATERNION'; b.keyframe_insert('rotation_quaternion', frame=1); b.keyframe_insert('rotation_quaternion', frame=240)
            r = q.rig.pose.bones['root']; [r.keyframe_insert(k_, frame=f) for k_ in ('location', 'rotation_quaternion') for f in (1, 240)]; ik.bat(0, 1); ik.bat(0, 240); ik.bat(1, 261); q.rig.location = y0; CD.di(q, ik, 261, 52, nhip=(26, 28, 27)[i % 3], sai=(.60, .54, .57)[i % 3] * cao / 1.78, tay=(1., .8, .9)[i % 3]); q.rig.location = y0; q.rig.keyframe_insert('location', frame=331)
            for sd in 'LR': ik.dat(sd, (0, 0, 0), 0, 331)
            CD.dang_dung(q, 330); CD.ngoi(q, ik, 331, 60, kieu=i + int(k) - 1); T_ = {}
            for f in (268, 275, 281, 288, 355, 365, 391):
                sc.frame_set(f)
                for o, v in sau(q).items():
                    if o in g0 and len(v) == len(g0[o]): w = v - g0[o]; j = int(w.argmax()); T_.setdefault(o, []).append((round(float(w[j]) * 1000), f, int((w > .010).sum())))
            if os.environ.get('XEM') and not i:   # ảnh nhỏ các khung hay lỗi: hai góc sau, trước
                P = Phong(q, cao); [(sc.frame_set(f), P.than(az=a, el=6), P.chup(Path(os.environ['XEM']) / f'{k}-x{f}-{j}.png', 260, 420, 5)) for f in (268, 281, 352, 391) for j, a in enumerate((35, 145))]
            for o in [o for o in q.rig.children_recursive if o.get('cam_cung')]:
                print('VAT_TAY', o.name, '(khung, khe tay, đỉnh trong tay, chìm áo quần, thấp nhất)', [(f, *vat_tay(q, o)) for f in (240, 268, 281, 294, 331, 345, 365, 391) if not sc.frame_set(f)], flush=True)
                if os.environ.get('XEM'):
                    for f in (240, 281, 391):
                        sc.frame_set(f); p = o.matrix_world.translation
                        for j, a in enumerate((65, 5)): P.sang(p, .30); P.ngam(p, .75, a, 12, 85); P.chup(Path(os.environ['XEM']) / f'{k}-tay{f}-{j}.png', 300, 300, 8)
            if any(o.get('tui') for o in q.rig.children_recursive): print('TAY_TUI', q.ma, 'mm theo khung', [(f, *tay_tui(q)) for f in (240, *range(262, 314, 4), 345, 355, 365, 391) if not sc.frame_set(f)], flush=True)
            if any(o.get('vat_dai') for o in q.rig.children_recursive): print('TAY_VAT', q.ma, 'mm theo khung', [(f, tay_vat(q)[0]) for f in (*range(262, 314, 4), 345, 355, 365, 391) if not sc.frame_set(f)], 'đáy vạt khi ngồi', tay_vat(q)[1], flush=True)
            print('TAY_AO', q.ma, '(khung, sâu mm, % đỉnh)', [(f, *tay_ao(q)) for f in (240, *range(262, 314, 6)) if not sc.frame_set(f)], flush=True)
            if any(o.get('ao_choang') for o in q.rig.children_recursive): print('CHOANG', q.ma, '(khung, đỉnh lòi, sâu mm, đáy mm, trong thùng, món)', *[(f, *choang(q)) for f in (1, 262, 268, 274, 280, 286, 292, 299, 306, 331, 340, 346, 352, 358, 364, 370, 380, 391) if not sc.frame_set(f)], sep='\n  ', flush=True)
            KC = {sd: [] for sd in 'LR'}   # khoảng cách cổ tay tới trục đùi (mm) sau khi chạm ghế: phải êm, không nhún
            for f in range(353, 392, 2):
                sc.frame_set(f)
                for sd in 'LR': a = q.diem('upperleg01.' + sd); u = (q.diem('lowerleg01.' + sd) - a).normalized(); w = q.diem('wrist.' + sd) - a; KC[sd].append(round((w - u * w.dot(u)).length * 1000))
            print('NHUN_TAY', q.ma, {sd: (max(v) - min(v), v) for sd, v in KC.items()}, flush=True)
            for o, v in T_.items():
                if max(v)[0] >= 14: print('CAM_NGUOI', q.ma, o, 'sâu thêm, khung, số đỉnh', max(v), 'đi', max(x for x in v if x[1] < 331), flush=True)
            print('XONG_DO', q.ma, flush=True)
    except Exception: traceback.print_exc()
