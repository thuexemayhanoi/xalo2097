"""Bộ dựng kỹ xảo V2: mô phỏng → bộ nhớ đệm VDB/Alembic dùng lại, hai lớp render (nền, hiệu ứng có alpha), hai biến thể, clip 5 giây.
blender -b --factory-startup -P cong-cu/v2/kx/nen_kx.py -- KX-002 ... [--kiem dựng thử|--xem vài khung]"""
import bpy, os, sys, json, math, time, resource, importlib, random, subprocess, tempfile, shutil
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
HERE = Path(__file__).resolve().parent
for q in (HERE, HERE.parent / 'canh', HERE.parent / 'may', HERE.parent / 'dc', HERE.parent / 'vl'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
import hat_gn as hg
sys.dont_write_bytecode = True
import nen, bang_mau
from nen import Luoi, DaoCu, R, ROOT
from nen_canh import Canh

def chieu_nang(D, dx, huong, day):
    """Nắng tới từng ô khối: cộng dồn độ dày theo tia xiên từ trên xuống, để mặt khuất tối và mép nắng sáng mà không cần nảy khối."""
    x, y, z = huong; lx, ly = x / z, y / z; m = math.sqrt(1 + lx * lx + ly * ly); nz = D.shape[2]; A = np.zeros_like(D); U = np.zeros_like(D); a = np.zeros(D.shape[:2], np.float32); u = a.copy()
    def doi(M, s, ax):  # lấy mẫu ở vị trí dời s ô về phía mặt trời
        i = math.floor(s); w = s - i; R0 = np.zeros_like(M); R1 = np.zeros_like(M)
        for R_, k in ((R0, i), (R1, i + 1)):
            c = [slice(None)] * 2; d = [slice(None)] * 2; n = M.shape[ax]
            if abs(k) >= n: continue
            c[ax] = slice(max(0, -k), min(n, n - k)); d[ax] = slice(max(0, k), min(n, n + k)); R_[tuple(c)] = M[tuple(d)]
        return R0 * (1 - w) + R1 * w
    for k in range(nz - 1, -1, -1):
        if k < nz - 1: a = doi(doi(a + D[:, :, k + 1] * dx * day * m, lx, 0), ly, 1); u = u + D[:, :, k + 1] * dx * day
        A[:, :, k] = a; U[:, :, k] = u
    L = .80 * np.exp(-A) + .20 * np.exp(-.5 * U); K = D > .004
    for ax in range(3): K = K | np.roll(K, 1, ax) | np.roll(K, -1, ax)
    return np.where(K, np.maximum(L, .02), 0)

class Kx(Canh):
    def __init__(s, ma, cache=None):
        Canh.__init__(s, ma); sc = s.sc; s.ck = s.d / 'v2' / 'cache'; s.cs = s.cb; s.cs.name = f'{ma}_nen_boi_canh'; s.col = s.cs; s.cf = {}; s.hat_ = []; s.dem_ = {}
        s.bt = 'abc' if ma in ('KX-009', 'KX-014', 'KX-027') else 'ab'
        for k in s.bt: c = bpy.data.collections.new(f'{ma}_hieu_ung_{k}'); sc.collection.children.link(c); s.cf[k] = c
        s.cx = bpy.data.collections.new(f'{ma}_nen_xa'); sc.collection.children.link(s.cx)
        for o in s.v1 + s.aux: o.hide_render = True; o.hide_viewport = True; s.done.add(o.name)
        g = bpy.data.objects.new(f'{ma}_goc', None); s.cf['a'].objects.link(g); g.empty_display_size = .3; s.goc = g; sc['bien_the'] = 1; sc.id_properties_ui('bien_the').update(min=1, max=len(s.bt), description='1, 2, 3 ứng với biến thể a, b, c'); sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, 120
        for m in list(bpy.data.objects):
            if m.animation_data and m.name.startswith(ma): pass
    def xa(s, o):
        """Sàn, phông xa: có trong lớp nền, bỏ khỏi lớp hiệu ứng cho nhẹ."""
        for c in list(o.users_collection): c.objects.unlink(o)
        s.cx.objects.link(o); return o
    # ---- biến thể
    def chon(s, o, k):
        if k not in s.cf: return
        d = o.driver_add('hide_render').driver; v = d.variables.new(); v.name = 'b'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = s.sc; v.targets[0].data_path = '["bien_the"]'; d.expression = f'b != {s.bt.index(k) + 1}'
    def gia(s, idb, path, a, b, i=-1, c=None):
        """Một thông số có giá trị riêng theo biến thể."""
        d = (idb.driver_add(path, i) if i >= 0 else idb.driver_add(path)).driver; v = d.variables.new(); v.name = 'b'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = s.sc; v.targets[0].data_path = '["bien_the"]'; d.expression = f'{a:.5g} if b < 1.5 else {b:.5g}' if c is None else f'{a:.5g} if b < 1.5 else ({b:.5g} if b < 2.5 else {c:.5g})'
    def lac(s, o, T, A, i=0, w=13.0, tat=3.0, do=False, nua=0.0):
        """Đồ đạc phản ứng khi sóng khí tới: T (giây) và A (độ) là một số hoặc bộ theo biến thể; do=True là đổ hẳn, nua: nửa bề ngang để chân đế không lún."""
        def bo(x): x = tuple(x) if isinstance(x, (tuple, list)) else (x,) * 3; x = x + (x[-1],) * (3 - len(x)); return f'({x[0]:.4g} if b < 1.5 else ({x[1]:.4g} if b < 2.5 else {x[2]:.4g}))'
        A_ = [R(q) for q in A] if isinstance(A, (tuple, list)) else R(A); t = f'max(0,(frame-1)/24-{bo(T)})'; goc = f'{bo(A_)}*min(1,pow({t}*2.1,2))' if do else f'{bo(A_)}*exp(-{tat:.3g}*{t})*sin({w:.3g}*{t})'
        for path, j, e in [('rotation_euler', i, goc)] + ([('location', 2, f'{o.location.z:.4g}+{nua:.4g}*abs(sin({goc}))')] if nua else []):
            d = o.driver_add(path, j).driver; v = d.variables.new(); v.name = 'b'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = s.sc; v.targets[0].data_path = '["bien_the"]'; d.expression = e
    def vao(s, o, k, che=True):
        s.cf[k if k in s.cf else 'a'].objects.link(o); o.parent = s.goc; s.chon(o, k); s.new.append(o); return o
    # ---- khói, lửa từ mô phỏng
    def npz(s, k):
        s.ck.mkdir(parents=True, exist_ok=True); f = s.ck / f'mo-phong-{k}.npz'  # bản nén gọn, đổi lại thành VDB được bất cứ lúc nào
        if not f.exists(): subprocess.run([os.environ.get('PY3', 'python3'), str(HERE / 'mo_phong.py'), s.ma, k, str(f)], check=True, env={**{a: b for a, b in os.environ.items() if not a.startswith(('PYTHON', 'BLENDER'))}})
        return np.load(f)
    def khoi(s, k, vl, ten='khoi', lap=False, xoay=0, tl=1.0, loc=(0, 0, 0), tu=None, toi=None, nang=None, sdf=False):
        """Đổi .npz thành dãy VDB (nửa độ chính xác) rồi gắn vào cảnh."""
        import pyopenvdb as vdb
        if toi: loc = Vector(toi) - Matrix.Rotation(R(xoay), 3, 'Z') @ Vector(tu) * tl  # điểm nguồn tu của mô phỏng đặt đúng vào toi của cảnh
        z = s.npz(k); D, H = z['d'], z['h']; dx = float(z['dx']); goc = z['goc']; p = s.ck / k; p.mkdir(parents=True, exist_ok=True); [q.unlink() for q in p.glob('*.vdb')]; T = vdb.createLinearTransform(voxelSize=dx); T.translate(tuple(float(g) + dx / 2 for g in goc))
        for f in range(len(D)):
            G = []; H_ = H
            if f == 0 and not sdf and not lap:   # mép hộp về 0 dần để không lộ cạnh thẳng trên đất
                me = lambda n: np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 4.0) ** 1.2 if n > 14 else np.ones(n); ma_ = (me(D.shape[1])[:, None, None] * me(D.shape[2])[None, :, None] * np.minimum(1, np.arange(D.shape[3])[::-1] / 4.0)[None, None, :]).astype(np.float32)
            if nang: H_ = [None] * (f + 1); H_[f] = chieu_nang(D[f].astype(np.float32) / 63, dx * tl, *nang) * 63
            for A, n in ((D, 'density'), (H_, 'flame')):
                if not len(A): continue
                if sdf and n == 'flame': continue
                g = vdb.FloatGrid(); g.copyFromArray(A[f].astype(np.float32) * (ma_ if not sdf and not lap else 1) / 63, tolerance=0.0); g.prune(); g.name = n; g.transform = T; g.saveFloatAsHalf = True; g.gridClass = vdb.GridClass.FOG_VOLUME; G.append(g)
            vdb.write(str(p / f'{f + 1:04d}.vdb'), grids=G)
        v = bpy.data.volumes.new(f'{s.ma}_{ten}_{k}'); v.filepath = str(p / '0001.vdb'); v.is_sequence = True; v.frame_start = 1; v.frame_duration = len(D); v.sequence_mode = 'REPEAT' if lap else 'EXTEND'; v.materials.append(vl); v.render.space = 'OBJECT'; v.render.step_size = 0; o = bpy.data.objects.new(v.name, v); s.vao(o, k); o.scale = (tl,) * 3; o.rotation_euler.z = R(xoay); o.location = loc; s.dem_[k] = s.dem_.get(k, 0) + sum(q.stat().st_size for q in p.glob('*.vdb'))
        if s.khoi_xa_nen:   # hộp khói nằm trong nhóm con riêng để lớp Nen bỏ hẳn: hết mảng sáng mép thẳng trên đất
            t = f'{s.ma}_khoi_rieng_{k}'; c = bpy.data.collections.get(t) or bpy.data.collections.new(t); (c.name in s.cf[k].children) or s.cf[k].children.link(c); s.cf[k].objects.unlink(o); c.objects.link(o)
        return o
    def vl_khoi(s, ten, col, day, hap=None, di=.25, hat=5.0, mon=.35, troi=(0, 0, 1), lua=None, tro=0.0):
        """Chất khói: day độ đặc, mon mức gặm mép theo nhiễu cỡ hat, troi vận tốc nhiễu (m/s); lua = (độ sáng, [(mốc, màu)])."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); pv = N.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (*col, 1); pv.inputs['Density Attribute'].default_value = ''; pv.inputs['Anisotropy'].default_value = di
        if hap: pv.inputs['Absorption Color'].default_value = (*hap, 1)
        def mt(op, a, b=None, kep=False):
            n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = kep
            for i, w in enumerate((a, b)):
                if w is None: continue
                if isinstance(w, (int, float)): n.inputs[i].default_value = w
                else: K.new(w, n.inputs[i])
            return n.outputs[0]
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'density'; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'troi'; K.new(tc.outputs['Object'], mp.inputs[0])
        for i in range(3):
            if troi[i]: d = mp.inputs['Location'].driver_add('default_value', i).driver; d.expression = f'{-troi[i] / 24:.5g} * frame'
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = hat; no.inputs['Detail'].default_value = 2; no.inputs['Roughness'].default_value = .62; K.new(mp.outputs[0], no.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .30; r.inputs['From Max'].default_value = .70; K.new(no.outputs[0], r.inputs['Value']); d = mt('MAXIMUM', mt('SUBTRACT', mt('MULTIPLY', at.outputs['Fac'], 1 + mon * .6), mt('MULTIPLY', r.outputs[0], mon)), 0.0); q = mt('MULTIPLY', d, day); q.node.name = 'do_dac'; K.new(q, pv.inputs['Density'])
        if tro and not lua: a2 = N.new('ShaderNodeAttribute'); a2.attribute_name = 'flame'; cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (*[c * w for c, w in zip(col, (.22, .24, .30))], 1); e[1].color = (*[min(1, c * w) for c, w in zip(col, (1.25, 1.12, .95))], 1); K.new(a2.outputs['Fac'], cr.inputs[0]); K.new(cr.outputs[0], pv.inputs['Emission Color']); K.new(mt('MULTIPLY', q, tro), pv.inputs['Emission Strength'])  # sáng trời tán nhiều lần trong bụi dày, thay cho nảy khối tốn giờ
        if lua:
            a2 = N.new('ShaderNodeAttribute'); a2.attribute_name = 'flame'; h = mt('MAXIMUM', mt('SUBTRACT', mt('MULTIPLY', a2.outputs['Fac'], 1 + mon * .8), mt('MULTIPLY', r.outputs[0], mon)), 0.0); cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
            for i, (t, c) in enumerate(lua[1]):
                q = e[i] if i < 2 else e.new(t); q.position = t; q.color = (*c, 1)
            K.new(h, cr.inputs[0]); K.new(cr.outputs[0], pv.inputs['Emission Color']); w = mt('MULTIPLY', mt('POWER', h, 1.35), lua[0]); w.node.name = 'do_sang'; K.new(w, pv.inputs['Emission Strength'])
        K.new(pv.outputs[0], out.inputs['Volume']); return m
    # ---- hạt và mảnh: Geometry Nodes, dữ liệu nằm trong .blend
    def soat(s, o, k, ten, dem=None, tam=None):
        """Đọc lại lưới sau nút ở ba khung: số đỉnh hoặc trọng tâm phải khớp hàm gốc, để không bao giờ xuất hạt đứng yên."""
        F_ = s.sc.frame_end; T = []
        co = [i + 1 for i, n in enumerate(dem) if n] if dem is not None else list(range(1, F_ + 1))  # chỉ soát khung có hạt
        for f in sorted({co[len(co) * i // 6] for i in range(6)} | {co[-1]}):
            s.sc.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; w = np.zeros(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', w); w = w.reshape(-1, 3); w = w if len(w) else np.array([i.matrix_world.translation[:] for i in bpy.context.evaluated_depsgraph_get().object_instances if i.is_instance and i.parent and i.parent.original == o] or np.zeros((0, 3)), np.float32); T.append(w.mean(0) if len(w) else np.zeros(3)); l = f'{s.ma} {ten}-{k} khung {f}: {len(w)} đỉnh'
            if dem is not None and len(w) != dem[f - 1] * 12: raise RuntimeError(l + f', cần {dem[f - 1] * 12}')
            if tam is not None and np.abs(T[-1] - tam(f)).max() > .01: raise RuntimeError(l + f', trọng tâm {T[-1]} lệch {tam(f)}')
        if len(co) > 1 and max(np.abs(a - b).max() for a, b in zip(T, T[1:])) < 1e-6: raise RuntimeError(f'{s.ma} {ten}-{k}: hạt đứng yên')
    def hat(s, k, ten, khung, vl):
        """khung(f) → Vet: vệt hạt, số lượng thay đổi từng khung."""
        o, b, dem = hg.tao_vet(f'{s.ma}_{ten}_{k}', khung, s.sc.frame_end, vl); s.vao(o, k); s.dem_[k] = s.dem_.get(k, 0) + b; s.hat_.append(o); s.soat(o, k, ten, dem=dem); return o
    def roi(s, k, ten, X, lo, kich, v, ts, A, w, ph, r, sang, dai, may, gan, vl, bong=False):
        o, b = hg.tao_roi(f'{s.ma}_{ten}_{k}', X, lo, kich, v, ts, A, w, ph, r, sang, dai, may, gan, vl, bong); s.vao(o, k); s.dem_[k] = s.dem_.get(k, 0) + b; s.hat_.append(o); s.soat(o, k, ten); return o
    def manh(s, k, ten, V, I, T, fn, vl):
        """fn(f) → (tâm, quaternion, cỡ) của từng mảnh cứng."""
        o, d, b = hg.tao_manh(f'{s.ma}_{ten}_{k}', V, I, T, fn, s.sc.frame_end, vl); s.vao(o, k); s.vao(d, k); s.dem_[k] = s.dem_.get(k, 0) + b; s.hat_.append(o); I = np.asarray(I, int); V = np.asarray(V, float)
        def tam(f):
            P, q, c = fn(f); q = np.asarray(q)[I]; u = q[:, 1:]; v = V * np.broadcast_to(c, (len(P),))[I][:, None]; t = 2 * np.cross(u, v); return (v + q[:, :1] * t + np.cross(u, t) + np.asarray(P)[I]).mean(0)
        s.soat(o, k, ten, tam=tam); return o
    def vl_sang(s, ten, moc, manh):
        """Hạt phát sáng: thuộc tính 'sang' chọn màu trên dải moc và độ chói."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'sang'; r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        for i, (t, c) in enumerate(moc): q = e[i] if i < 2 else e.new(t); q.position = t; q.color = (*c, 1)
        K.new(a.outputs[0], r.inputs[0]); w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.name = 'do_sang'; w.inputs[1].default_value = manh; K.new(a.outputs[0], w.inputs[0]); x = N.new('ShaderNodeEmission'); K.new(r.outputs[0], x.inputs[0]); K.new(w.outputs[0], x.inputs[1]); K.new(x.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; s.co_hat = True; v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; K.new(r.outputs[0], v.inputs[0]); K.new(w.outputs[0], v.inputs['Scale']); q = N.new('ShaderNodeOutputAOV'); q.aov_name = 'hat'; K.new(v.outputs[0], q.inputs['Color']); q = N.new('ShaderNodeOutputAOV'); q.aov_name = 'hat_che'; q.inputs['Value'].default_value = 1; return m   # hạt ghi riêng ra kênh 'hat' để không bị khử nhiễu làm nhòe
    co_hat = False; vet = hg.Vet
    def luoi_dong(s, k, ten, fn, T, vl, buoc=3, co=None, uv=None):
        """fn(f) → (đỉnh, bọt): lưới hoặc đám điểm biến dạng theo mốc."""
        o, d, b = hg.tao_luoi(f'{s.ma}_{ten}_{k}', fn, T, s.sc.frame_end, buoc, vl, co, uv); s.vao(o, k); s.vao(d, k); s.dem_[k] = s.dem_.get(k, 0) + b; s.hat_.append(o); s.soat(o, k, ten); return o
    def long(s, k, vl, loc=(0, 0, 0), tl=1.0):
        """Nước: bộ nhớ đệm mức nước (.npz) → VDB → mặt lưới trong nút."""
        kh = s.khoi(k, vl, ten='muc_nuoc', loc=loc, tl=tl, sdf=True); kh.hide_render = True; kh.driver_remove('hide_render'); me = bpy.data.meshes.new(f'{s.ma}_mat_nuoc_{k}'); o = bpy.data.objects.new(me.name, me); hg.gan(o, hg.nhom_long(), Khối__nước=kh, Vật__liệu=vl); s.vao(o, k); return o
    def phong(s, chan=(.10, .11, .125), dinh=(.02, .024, .032), y=6, cao=9, rong=40, manh=1.0, bang=None):
        """Phông trời tròn bán kính y quanh cảnh, tự phát sáng nhẹ, chuyển màu từ chân lên đỉnh."""
        L = Luoi().grid(40, 10, lambda u, v: Vector((math.cos(u * math.tau) * y, math.sin(u * math.tau) * y, -.4 + cao * v)), closeu=True); rong = y * 2; m = bpy.data.materials.new(f'{s.ma}_phong'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeNewGeometry'); p = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], p.inputs[0]); r = N.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = cao; K.new(p.outputs['Z'], r.inputs['Value']); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6 / rong * 6; n.inputs['Detail'].default_value = 6; K.new(g.outputs['Position'], n.inputs['Vector']); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .35; a.inputs[2].default_value = -.17; K.new(n.outputs[0], a.inputs[0]); b = N.new('ShaderNodeMath'); b.operation = 'ADD'; b.use_clamp = True; K.new(a.outputs[0], b.inputs[0]); K.new(r.outputs[0], b.inputs[1]); c = N.new('ShaderNodeValToRGB'); E_ = c.color_ramp.elements; M_ = bang or [(0, chan), (.75, dinh)]
        for i, (t, col) in enumerate(M_): q = E_[i] if i < 2 else E_.new(t); q.position = t; q.color = (*col, 1)
        K.new(b.outputs[0], c.inputs[0]); K.new(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = manh; K.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; q = s.them('phong_troi', L, m, goc=180); q.visible_shadow = False; q.visible_diffuse = False; return s.xa(q)
    def dong(s, dulieu, path, fn, i=-1, buoc=1):
        """Đặt khóa cho một thông số theo hàm của khung."""
        for f in range(1, s.sc.frame_end + 1, buoc):
            g = fn(f); setattr_ = dulieu.path_resolve(path) if i >= 0 else None
            if i >= 0: setattr_[i] = g
            else:
                q, _, n = path.rpartition('.'); setattr(dulieu.path_resolve(q) if q else dulieu, n, g)
            dulieu.keyframe_insert(path, index=i, frame=f)
    # ---- hai lớp render và ghép
    def nhe(s):
        """Tia phụ và lớp khoét chỉ thấy bản màu trung bình của vật liệu bối cảnh; tia nhìn thẳng ở lớp Nen mới tính đủ chi tiết."""
        kho, O = set(), list(s.cs.all_objects) + list(s.cx.all_objects)
        while O:
            o = O.pop(); c = getattr(o, 'instance_collection', None)
            if c and c.name not in kho: kho.add(c.name); O += list(c.all_objects)
            if o.type in ('MESH', 'CURVE'): s.vl_nen_ |= {x.material for x in o.material_slots if x.material}
        s.vl_nen_ -= {x.material for c in s.cf.values() for o in c.objects if o.type == 'MESH' for x in o.material_slots if x.material}   # vật liệu có mặt trên mảnh hiệu ứng thì giữ đủ vân
        M = []
        for m in sorted(s.vl_nen_, key=lambda m: m.name):
            if m.library or not m.use_nodes or 'nhe_toa_do' in m.node_tree.nodes: continue
            nt = m.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None); kieu = {n.type for n in nt.nodes}; con = [n.node_tree for n in nt.nodes if n.type == 'GROUP' and n.node_tree]; kieu |= {n.type for g in con for n in g.nodes}
            if o and o.inputs['Surface'].links and not o.inputs['Volume'].links and not kieu & {'BSDF_TRANSPARENT', 'BSDF_GLASS', 'BSDF_REFRACTION', 'HOLDOUT'} and kieu & {'TEX_NOISE', 'TEX_VORONOI', 'GROUP'}: M.append((m, o))
        if not M: return
        sc = bpy.data.scenes.new('do_mau'); me = bpy.data.meshes.new('o_mau'); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); w = bpy.data.worlds.new('trang'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world = w; n = len(M); O = []
        for i, (m, _) in enumerate(M): d = me.copy(); d.materials.append(m); q = bpy.data.objects.new('o_mau', d); q.location = (i, 0, 0); sc.collection.objects.link(q); O.append(q)
        cd = bpy.data.cameras.new('do_mau'); cd.type = 'ORTHO'; cd.ortho_scale = n; cam = bpy.data.objects.new('do_mau', cd); cam.location = (n / 2, .5, 3); sc.collection.objects.link(cam); sc.camera = cam; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 2; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; r.resolution_x, r.resolution_y = 16 * n, 16; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; t = Path(tempfile.mkdtemp()) / 'mau.exr'; r.filepath = str(t); bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(str(t)); px = np.empty(16 * n * 16 * im.channels, np.float32); im.pixels.foreach_get(px); px = px.reshape(16, n, 16, im.channels).mean((0, 2)); bpy.data.images.remove(im); shutil.rmtree(t.parent)
        for q in O + [cam]: bpy.data.objects.remove(q)
        bpy.data.scenes.remove(sc); bpy.data.worlds.remove(w)
        for (m, o), c in zip(M, px):
            nt = m.node_tree; N, K = nt.nodes, nt.links; cu = o.inputs['Surface'].links[0].from_socket; b = N.new('ShaderNodeBsdfDiffuse'); b.name = 'nhe_mau'; b.inputs[0].default_value = (*[float(min(.9, max(0, x))) for x in c[:3]], 1); lp = N.new('ShaderNodeLightPath'); lp.name = 'nhe_toa_do'; at = N.new('ShaderNodeAttribute'); at.attribute_type = 'VIEW_LAYER'; at.attribute_name = 'day_du'; f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; tia = lp.outputs['Is Camera Ray']
            if s.nhin_xuyen: mx_ = N.new('ShaderNodeMath'); mx_.operation = 'MAXIMUM'; K.new(tia, mx_.inputs[0]); K.new(lp.outputs['Is Transmission Ray'], mx_.inputs[1]); mg_ = N.new('ShaderNodeMath'); mg_.operation = 'MAXIMUM'; K.new(mx_.outputs[0], mg_.inputs[0]); K.new(lp.outputs['Is Glossy Ray'], mg_.inputs[1]); tia = mg_.outputs[0]   # màng khúc xạ phải thấy đủ chi tiết phía sau
            K.new(tia, f.inputs[0]); K.new(at.outputs['Fac'], f.inputs[1]); x = N.new('ShaderNodeMixShader'); K.new(f.outputs[0], x.inputs[0]); K.new(b.outputs[0], x.inputs[1]); K.new(cu, x.inputs[2]); K.new(x.outputs[0], o.inputs['Surface'])
    def lop(s, spp, spn):
        s.vl_nen_ = set(); s.nhe()
        sc = s.sc; sc.render.engine = 'CYCLES'; sc.view_layers[0].name = 'Nen'; a = sc.view_layers['Nen']; b = sc.view_layers.new('HieuUng'); a.samples, b.samples = spn, spp; nen_ = {s.cs.name}
        for vl in (a, b):
            for lc in vl.layer_collection.children:
                n = lc.name
                if n in [c.name for c in s.cf.values()]: lc.indirect_only = vl is a; [setattr(q, 'exclude', vl is a) for q in lc.children if '_khoi_rieng_' in q.name]
                elif n == s.cs.name: lc.holdout = vl is b
                elif n == s.cx.name: lc.exclude = vl is b and not s.san_khoet; lc.holdout = vl is b and s.san_khoet
            vl['day_du'] = 1.0 if vl is a else 0.0; vl.use_pass_combined = True; vl.cycles.denoising_store_passes = False
        sc.use_nodes = True; nt = sc.node_tree; N, K = nt.nodes, nt.links; N.clear(); r1 = N.new('CompositorNodeRLayers'); r1.layer = 'Nen'; r1.name = 'lop_nen'; r2 = N.new('CompositorNodeRLayers'); r2.layer = 'HieuUng'; r2.name = 'lop_hieu_ung'; ov = N.new('CompositorNodeAlphaOver'); K.new(r1.outputs[0], ov.inputs[1]); ra = ov.outputs[0]
        anh = r2.outputs[0]
        if s.co_hat:   # tách hạt khỏi ảnh gộp → khử nhiễu phần còn lại → cộng hạt trở lại, hạt giữ nguyên nét
            [(q := v.aovs.add(), setattr(q, 'name', t), setattr(q, 'type', k)) for v in ((a, b) if os.environ.get('HAT_CA_HAI', '1') == '1' else (b,)) for t, k in (('hat', 'COLOR'), ('hat_che', 'VALUE'))]; b.cycles.use_denoising = False; b.cycles.denoising_store_passes = True
            def tron(kieu, x, y): q = N.new('CompositorNodeMixRGB'); q.blend_type = kieu; q.inputs[0].default_value = 1; [K.new(v, q.inputs[i]) if not isinstance(v, tuple) else setattr(q.inputs[i], 'default_value', v) for i, v in ((1, x), (2, y))]; return q.outputs[0]
            d2 = N.new('CompositorNodeDenoise'); d2.name = 'khu_nhieu_khong_hat'; K.new(tron('LIGHTEN', tron('SUBTRACT', r2.outputs[0], r2.outputs['hat']), (0, 0, 0, 1)), d2.inputs['Image']); [K.new(r2.outputs[t], d2.inputs[t.split()[-1]]) for t in ('Denoising Albedo', 'Denoising Normal')]; anh = tron('ADD', d2.outputs[0], r2.outputs['hat'])
        if s.co_che and not s.co_hat:   # bông tuyết: khử nhiễu làn sương, riêng điểm ảnh có bông thì giữ nguyên để không mất hạt nhỏ
            [(q := v.aovs.add(), setattr(q, 'name', 'hat_che'), setattr(q, 'type', 'VALUE')) for v in (a, b)]; b.cycles.use_denoising = False; b.cycles.denoising_store_passes = True
            d2 = N.new('CompositorNodeDenoise'); d2.name = 'khu_nhieu_suong'; [K.new(r2.outputs[t], d2.inputs[u]) for t, u in (('Image', 'Image'), ('Denoising Albedo', 'Albedo'), ('Denoising Normal', 'Normal'))]; mk = N.new('CompositorNodeMath'); mk.operation = 'MULTIPLY'; mk.use_clamp = True; mk.inputs[1].default_value = 5; mk.name = 'mat_na_bong'; K.new(r2.outputs['hat_che'], mk.inputs[0]); q = N.new('CompositorNodeMixRGB'); K.new(mk.outputs[0], q.inputs[0]); K.new(d2.outputs[0], q.inputs[1]); K.new(r2.outputs[0], q.inputs[2]); anh = q.outputs[0]
        dn = N.new('CompositorNodeDenoise'); dn.name = 'khu_nhieu_alpha'; dn.prefilter = 'NONE'; dn.use_hdr = False; K.new(r2.outputs['Alpha'], dn.inputs['Image']); bw = N.new('CompositorNodeRGBToBW'); K.new(dn.outputs[0], bw.inputs[0]); sa = N.new('CompositorNodeSetAlpha'); sa.mode = 'REPLACE_ALPHA'; K.new(anh, sa.inputs[0]); al = bw.outputs[0]
        if s.co_hat:   # độ đục của hạt: phần che hoặc độ chói, lấy số lớn hơn, để ghép lên cảnh khác vẫn giữ màu
            sp = N.new('CompositorNodeSeparateColor'); K.new(anh if s.cong_het else r2.outputs['hat'], sp.inputs[0])
            def lon(x, y, kep=False): q = N.new('CompositorNodeMath'); q.operation = 'MAXIMUM'; q.use_clamp = kep; K.new(x, q.inputs[0]); K.new(y, q.inputs[1]); return q.outputs[0]
            nh = N.new('CompositorNodeMath'); nh.operation = 'MULTIPLY'; nh.inputs[1].default_value = 2.6; nh.use_clamp = True; K.new(lon(lon(sp.outputs[0], sp.outputs[1]), sp.outputs[2]), nh.inputs[0]); mu = N.new('CompositorNodeMath'); mu.operation = 'POWER'; mu.inputs[1].default_value = .5; K.new(nh.outputs[0], mu.inputs[0]); al = lon(lon(al, r2.outputs['hat_che']), mu.outputs[0], True)   # nén theo độ sáng mắt thấy: phần mềm dựng ghép ở không gian hiển thị, giữ được cả đốm mờ
        if s.co_che and not s.co_hat: q = N.new('CompositorNodeMixRGB'); K.new(mk.outputs[0], q.inputs[0]); K.new(dn.outputs[0], q.inputs[1]); K.new(r2.outputs['Alpha'], q.inputs[2]); b2 = N.new('CompositorNodeRGBToBW'); K.new(q.outputs[0], b2.inputs[0]); al = b2.outputs[0]
        if s.al_sang and not s.co_hat:   # hơi mỏng sáng nhờ đèn: độ đục không thấp hơn độ sáng mắt thấy, để ghép lên nền sáng vẫn còn hơi
            b3 = N.new('CompositorNodeRGBToBW'); K.new(anh, b3.inputs[0]); m3 = N.new('CompositorNodeMath'); m3.operation = 'MULTIPLY'; m3.use_clamp = True; m3.inputs[1].default_value = s.al_sang; K.new(b3.outputs[0], m3.inputs[0]); p3 = N.new('CompositorNodeMath'); p3.operation = 'POWER'; p3.inputs[1].default_value = .6; K.new(m3.outputs[0], p3.inputs[0]); x3 = N.new('CompositorNodeMath'); x3.operation = 'MAXIMUM'; x3.use_clamp = True; K.new(al, x3.inputs[0]); K.new(p3.outputs[0], x3.inputs[1]); al = x3.outputs[0]
        K.new(al, sa.inputs[1]); K.new(sa.outputs[0], ov.inputs[2])  # kênh alpha của khói cũng khử nhiễu
        if s.choi: g = N.new('CompositorNodeGlare'); g.glare_type = 'FOG_GLOW'; g.quality = 'MEDIUM'; g.threshold = s.choi[0]; g.size = s.choi[1]; g.mix = s.choi[2]; g.name = 'quang_sang'; K.new(ra, g.inputs[0]); ra = g.outputs[0]
        c = N.new('CompositorNodeComposite'); K.new(ra, c.inputs[0]); fo = N.new('CompositorNodeOutputFile'); fo.name = 'xuat_alpha'; fo.format.file_format = 'PNG'; fo.format.color_mode = 'RGBA'; fo.format.color_depth = '8'; fo.file_slots[0].path = 'fx-'; K.new(sa.outputs[0], fo.inputs[0]); s.fo = fo; (s.co_hat and K.new(s._dac(N, K, anh) if s.cong_het else r2.outputs['hat'], fo.inputs[fo.file_slots.new('hat-').name])); [setattr(n, 'location', (i * 260, 0)) for i, n in enumerate(N)]
    def _dac(s, N, K, anh):   # đặt độ đục bằng 1: ảnh cộng sáng giữ đúng độ chói, mép khói mỏng không bị chia ngược thành đốm trắng
        q = N.new('CompositorNodeSetAlpha'); q.mode = 'REPLACE_ALPHA'; q.inputs[1].default_value = 1.0; K.new(anh, q.inputs[0]); return q.outputs[0]
    khoi_xa_nen = False; nhin_xuyen = False; lop_tron = False   # lop_tron: xuất thêm lớp alpha không bị đạo cụ cảnh mẫu che
    al_sang = 0; goc_tai = None; co_che = False; choi = None; cong_het = False; san_khoet = False  # cong_het: hiệu ứng toàn ánh sáng (cực quang) → xuất cả hiệu ứng trên nền đen để ghép cộng sáng, đủ mọi biến thể; san_khoet: hiệu ứng chui xuống dưới sàn nên sàn phải khoét
    def xong(s, fast=False, goc=None, note=None, nguon='', phoi=0.0, spp=10, spn=4, anh=(48, 90), canh2=None, buoc_a=2, buoc_b=2, vsteps=192, nay=0, co=(480, 270), buoc_tich=2.5):
        """goc = (vị trí, điểm nhìn, tiêu cự); anh = hai khung làm ảnh tĩnh."""
        out = s.d / 'v2'; out.mkdir(exist_ok=True); sc = s.sc; bpy.context.preferences.filepaths.save_version = 0
        if s.goc_tai: s.goc.location = s.goc_tai; [setattr(c, 'matrix_parent_inverse', Matrix.Translation(-Vector(s.goc_tai))) for c in s.goc.children]   # đặt gốc đúng chỗ gắn (miệng, bánh xe…), hiệu ứng đứng yên tại chỗ
        q = s.may(1, *goc); mq = [q] + [s.may(i + 2, *g) for i, g in enumerate([canh2] if canh2 and len(canh2) == 3 and not isinstance(canh2[0][0], tuple) else canh2 or [])]; s.lop(spp, spn); cy = sc.cycles; sc.render.engine = 'CYCLES'; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .08; cy.adaptive_min_samples = 4; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 24; cy.volume_bounces = nay; cy.volume_max_steps = vsteps; cy.volume_step_rate = buoc_tich; cy.sample_clamp_indirect = 3; cy.caustics_reflective = cy.caustics_refractive = False; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = phoi; sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_percentage = 100; sc.render.film_transparent = True; sc.unit_settings.system = 'METRIC'; sc.camera = q; tm = []; tam = Path(tempfile.mkdtemp(prefix=s.ma)); s.fo.base_path = str(tam)
        def chup(f, ra, bt, w, h, n=None):
            sc['bien_the'] = bt; sc.camera = mq[min(bt, len(mq)) - 1]; sc.update_tag(); sc.frame_set(f); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_layers['HieuUng'].samples = n or spp; sc.render.filepath = str(ra); t0 = time.monotonic(); bpy.ops.render.render(write_still=True); tm.append(round(time.monotonic() - t0, 2)); return tam / f'fx-{f:04d}.png'
        if fast == 'kiem': print('V2_KIEM', s.ma, 'lưới', s.tri(), 'cache KB', {k: round(v / 1024) for k, v in s.dem_.items()}, 'đạo cụ', len(s.dat_), 'thiếu', s.thieu, flush=True); shutil.rmtree(tam); return
        if fast == 'xem':
            X = Path(os.environ['XEM'])
            for i, (f, bt) in enumerate(eval(os.environ.get('XEM_KX', '((30,1),(75,1),(115,1),(75,2))'))): a = chup(f, X / f'{s.ma}-{i + 1}.png', bt, *co); shutil.copy(a, X / f'{s.ma}-{i + 1}-alpha.png'); s.co_hat and shutil.copy(tam / f'hat-{f:04d}.png', X / f'{s.ma}-{i + 1}-hat.png')
            print('V2_XEM', s.ma, tm, 'cache KB', {k: round(v / 1024) for k, v in s.dem_.items()}, 'RAM', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True); shutil.rmtree(tam); return
        N = sc.frame_end
        for k, bt, b in [('a', 1, buoc_a), ('b', 2, buoc_b), ('c', 3, buoc_b)][:len(s.bt)]:
            p = tam / k; p.mkdir(); al = tam / f'{k}-alpha'; al.mkdir()
            for i, f in enumerate(range(1, N + 1, b)): shutil.move(chup(f, p / f'{i + 1:04d}.png', bt, *co), al / f'{i + 1:04d}.png')
            fr = str(24 // b); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-i', str(p / '%04d.png'), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out / f'clip-{k}.mp4')], check=True)
            if k == 'a':
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-i', str(al / '%04d.png'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-crf', '10' if s.co_hat else '24', '-b:v', '0', '-threads', '2', str(out / 'lop-alpha.webm')], check=True)
                if s.co_hat and not s.cong_het: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-pattern_type', 'glob', '-i', str(tam / 'hat-*.png'), '-vf', 'format=rgb24,format=yuv420p', '-c:v', 'libx264', '-crf', '12', '-movflags', '+faststart', str(out / 'lop-tia-cong.mp4')], check=True)   # tia lửa trên nền đen, ghép cộng sáng
                if s.lop_tron:
                    vn, vh = sc.view_layers['Nen'], sc.view_layers['HieuUng']; lc = next(x for x in vh.layer_collection.children if x.name == s.cs.name); vn.use = False; lc.exclude = True; at_ = tam / 'tron'; at_.mkdir()
                    for i, f in enumerate(range(1, N + 1, b)): shutil.move(chup(f, tam / 'bo.png', bt, *co), at_ / f'{i + 1:04d}.png')
                    chup(anh[0], tam / 'bo.png', bt, 960, 540, spp * 2); shutil.move(tam / f'fx-{anh[0]:04d}.png', out / 'fx-alpha-khong-khoet.png'); vn.use = True; lc.exclude = False; lc.holdout = True; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-i', str(at_ / '%04d.png'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-crf', '24', '-b:v', '0', '-threads', '2', str(out / 'lop-alpha-khong-khoet.webm')], check=True)
            if s.cong_het:
                vn, vh = sc.view_layers['Nen'], sc.view_layers['HieuUng']; ls = [(x, x.exclude, x.holdout) for x in vh.layer_collection.children if x.name in (s.cs.name, s.cx.name)]; vn.use = False; [setattr(x, 'exclude', True) for x, _, _ in ls]; [q.unlink() for q in tam.glob('hat-*.png')]; [chup(f, tam / 'bo.png', bt, *co) for f in range(1, N + 1, b)]
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-pattern_type', 'glob', '-i', str(tam / 'hat-*.png'), '-vf', 'format=rgb24,format=yuv420p', '-c:v', 'libx264', '-crf', '12', '-movflags', '+faststart', str(out / f'lop-cong-{k}.mp4')], check=True); vn.use = True
                for x, e, h in ls: x.exclude = e; x.holdout = h
        chup(anh[0], out / 'preview.png', 1, 960, 540, spp * 2); shutil.move(tam / f'fx-{anh[0]:04d}.png', out / 'fx-alpha.png'); [chup(anh[1], out / f'bien-the-{k}.png', i + 2, 960, 540, spp * 2) for i, k in enumerate(s.bt[1:])]; s.fo.mute = True; sc.render.use_compositing = True
        sc['bien_the'] = 1; sc.camera = mq[0]; sc.update_tag(); sc.frame_set(anh[0]); sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.render.filepath = '//khung-'; s.fo.base_path = '//lop-alpha/'; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{s.ma}.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); ram = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1); shutil.rmtree(tam)
        j = dict(ma=s.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac_boi_canh=s.tri(), lop=dict(Nen='bối cảnh nhận ánh sáng và bóng của hiệu ứng', HieuUng='chỉ hiệu ứng, nền khoét trong suốt, xuất RGBA'), bien_the=dict(chon='Scene["bien_the"]: 1 là a, 2 là b' + (', 3 là c' if len(s.bt) > 2 else '')), bo_nho_dem={k: f'{round(v / 1048576, 2)} MB' for k, v in s.dem_.items()}, goc_dat=f'{s.ma}_goc (kéo để đặt hiệu ứng vào cảnh khác)', khung=f'1–{N} ở 24 khung/giây', tep=['preview.png', 'bien-the-b.png', 'fx-alpha.png', 'clip-a.mp4', 'clip-b.mp4', 'lop-alpha.webm', f'{s.ma}.blend'] + (['lop-cong-a.mp4', 'lop-cong-b.mp4'] if s.cong_het else ['lop-tia-cong.mp4'] if s.co_hat else []) + (['lop-alpha-khong-khoet.webm', 'fx-alpha-khong-khoet.png'] if s.lop_tron else []) + (['bien-the-c.png', 'clip-c.mp4'] if len(s.bt) > 2 else []) + ([f'cache/mo-phong-{k}.npz' for k in s.bt if (s.ck / f'mo-phong-{k}.npz').exists()]), object_v1='giữ nguyên tên trong file, ẩn khi render', dao_cu_con_o_v1=s.thieu, nguon=nguon or 'Tự mô phỏng và dựng bằng mã trong dự án', giay_phep='Thuộc chủ dự án', cong_cu='Blender ' + bpy.app.version_string + ', Cycles CPU, OpenImageDenoise; mô phỏng numpy + scipy', seed=int(s.ma[-3:]), giay_moi_khung=round(sum(tm) / len(tm), 2), tong_giay_render=round(sum(tm)), ram_dinh_mib=ram, loi_con_lai=[], cap_nhat=time.strftime('%Y-%m-%d'))
        if any((s.ck / f'mo-phong-{k}.npz').exists() for k in s.bt): j['dung_lai_bo_nho_dem'] = f'Tệp khói VDB không đưa vào git vì nặng. Chạy một lần: blender -b -P cong-cu/v2/kx/nen_kx.py -- --kiem {s.ma} để đổi mo-phong-*.npz thành VDB rồi mới mở .blend.'
        else: j['bo_nho_dem_nam_o'] = 'Dữ liệu từng khung nằm ngay trong .blend (nút hình học), không cần tệp ngoài'
        if note: j['ghi_chu'] = note
        (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n'); print('V2_KX', s.ma, 'giây/khung', j['giay_moi_khung'], 'tổng', j['tong_giay_render'], 'RAM', ram, j['bo_nho_dem'], flush=True)

if __name__ == '__main__':
    import nen_kx as G
    a = sys.argv[sys.argv.index('--') + 1:]; fast = 'kiem' if '--kiem' in a else 'xem' if '--xem' in a else False; BANG = {}
    for f in sorted(HERE.glob('kx_*.py')): m = importlib.import_module(f.stem); BANG.update({int(n[1:]): getattr(m, n) for n in dir(m) if n[0] == 'k' and n[1:].isdigit()})
    for ma in [x for x in a if x.startswith('KX-')]:
        try: random.seed(int(ma[-3:])); D = G.Kx(ma); kw = BANG[int(ma[-3:])](D) or {}; D.xong(fast, **kw)
        except Exception as e:
            import traceback; traceback.print_exc(); print('V2_LOI', ma, repr(e)[:200], flush=True)
