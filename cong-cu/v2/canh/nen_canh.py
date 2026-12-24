"""Bộ dựng bối cảnh V2: thay lưới trong object V1, dàn đạo cụ V2 của kho, ba mức sáng trong cùng một file, đường máy quay, ba góc chụp.
blender -b --factory-startup -P cong-cu/v2/canh/nen_canh.py -- CANH-001 ... [--kiem dựng thử|--xem ảnh nháp]
Đổi mức sáng trong file: Scene > Custom Properties > muc_sang = 1 (ngày), 2 (hoàng hôn), 3 (đêm)."""
import bpy, os, sys, json, math, time, resource, importlib, random, subprocess, tempfile, shutil
from pathlib import Path
from mathutils import Vector, Matrix
HERE = Path(__file__).resolve().parent
for q in (HERE, HERE.parent / 'may', HERE.parent / 'dc', HERE.parent / 'vl'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
sys.dont_write_bytecode = True
import nen, bang_mau
from nen import Luoi, DaoCu, R, ROOT
from nen_may import May, MX

def dung_yen(O):
    """Xe trong kho đứng yên ở dạng gốc: gỡ hoạt cảnh khoe (bánh quay, tầng tách) để xe đỗ không tự chạy."""
    for o in O:
        for d in (o, getattr(o.data, 'shape_keys', None)):
            if d is not None and d.animation_data and d.animation_data.action: d.animation_data.action = None

class Canh(May):
    def __init__(s, ma):
        DaoCu.__init__(s, ma); s.tl = 1.0; s.khop = []; s.kho = {}; s.dat_ = []; s.den_ = []; s.sc['muc_sang'] = 1; s.sc.id_properties_ui('muc_sang').update(min=1, max=3, description='1 ngày, 2 hoàng hôn, 3 đêm')
        for o in s.v1:
            if o.hide_render: s.done.add(o.name)
        for o in list(s.sc.objects):
            if o.type in ('LIGHT', 'CAMERA'): o.hide_render = True
        s.cb = bpy.data.collections.new(f'{ma}_dan_dung'); s.sc.collection.children.link(s.cb); s.cl = bpy.data.collections.new(f'{ma}_anh_sang'); s.sc.collection.children.link(s.cl); s.cc = bpy.data.collections.new(f'{ma}_may_quay'); s.sc.collection.children.link(s.cc); s.thieu = []
    # ---- đạo cụ trong kho
    def _nap(s, ma):
        if ma in s.kho: return s.kho[ma]
        d = next((ROOT / 'tai-san' / ma.split('-')[0]).glob(ma + '-*')); f = d / 'v2' / f'{ma}.blend'; v2 = f.exists()
        if not v2: f = d / f'{ma}.blend'; s.thieu.append(ma)
        with bpy.data.libraries.load(str(f)) as (a, b): b.objects = [n for n in a.objects if n.startswith(ma)]
        c = bpy.data.collections.new(f'kho_{ma}'); O = [o for o in b.objects if o]; ma.startswith('MAY') and dung_yen(O); bo = [o for o in O if o.type in ('LIGHT', 'CAMERA') or o.hide_render or any(k in o.name for k in ('phong_nen', 'san_xoay', 'san_thu', 'san_preview', '_stage', 'box_nen', '_xemthu_')) or o.name.endswith('_nen') or (o.type == 'MESH' and max(o.dimensions) > 60)]
        for o in O:
            if o not in bo: c.objects.link(o)
        for o in bo:
            if not any(o is q.parent for q in O if q not in bo) and not any(m.type == 'BOOLEAN' and m.object is o for q in O if q not in bo for m in q.modifiers): bpy.data.objects.remove(o)
            elif o.type not in ('LIGHT', 'CAMERA'): c.objects.link(o)
        goc = {}
        for g in list(bpy.data.node_groups):  # cùng một nhóm vật liệu chỉ giữ một bản
            n = g.name.rsplit('.', 1); b0 = n[0] if len(n) == 2 and n[1].isdigit() else g.name
            if b0.startswith('VL-'): goc.setdefault(b0, []).append(g)
        for b0, L in goc.items():
            L.sort(key=lambda g: g.name)
            for g in L[1:]: g.user_remap(L[0]); bpy.data.node_groups.remove(g)
        s.kho[ma] = c; return c
    def dat(s, ma, loc, rz=0, sc=1.0, rot=None):
        """Đặt một đạo cụ, xe của kho vào cảnh bằng bản nhân (dùng chung lưới)."""
        c = s._nap(ma); o = bpy.data.objects.new(f'{s.ma}_dat_{ma}_{len(s.dat_) + 1:02d}', None); o.instance_type = 'COLLECTION'; o.instance_collection = c; o.empty_display_size = .1; s.cb.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot] if rot else (0, 0, R(rz)); o.scale = (sc,) * 3; s.dat_.append(o); return o
    def nhan(s, ten, L, mats, cho, goc=32):
        """Nhân bản một lưới tới nhiều chỗ: cho = [(vị trí, quay z, tỉ lệ)]."""
        me = s._mesh(ten, L, mats, None, goc); O = []
        for i, q in enumerate(cho): p, rz, k = (tuple(q) + (0, 1))[:3] if len(q) < 3 else q; o = bpy.data.objects.new(f'{s.ma}_{ten}_{i + 1:03d}', me); s.col.objects.link(o); o.location = p; o.rotation_euler = (0, 0, R(rz)) if not isinstance(rz, tuple) else [R(a) for a in rz]; o.scale = (k,) * 3 if not isinstance(k, tuple) else k; s.new.append(o); O.append(o)
        return O
    # ---- ba mức sáng
    def muc(s, idb, path, gia, i=-1, quan=0):
        if gia[0] == gia[1] == gia[2] and not quan: return
        d = (idb.driver_add(path, i) if i >= 0 else idb.driver_add(path)).driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'm'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = s.sc; v.targets[0].data_path = '["muc_sang"]'; d.expression = f'{gia[0]:.5g} if m < 1.5 else ({gia[1]:.5g} if m < 2.5 else {gia[2]:.5g})'
        if quan:
            nguoc, quan = quan < 0, abs(quan)   # quan âm: chỉ sáng khi quận đó tắt
            if f'quan_{quan}' not in s.sc: s.sc[f'quan_{quan}'] = 1.0
            v = d.variables.new(); v.name = 'q'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = s.sc; v.targets[0].data_path = f'["quan_{quan}"]'; d.expression = f'{"(1 - q)" if nguoc else "q"} * ({d.expression})'
    def den(s, ten, kieu, loc, gia, col=(1, .85, .65), size=.3, nhin=None, quan=0, **kw):
        """Đèn có ba mức công suất. col là một màu hoặc ba màu theo mức."""
        q = bpy.data.lights.new(f'{s.ma}_{ten}', kieu); o = bpy.data.objects.new(q.name, q); s.cl.objects.link(o); o.location = loc; gia = gia if isinstance(gia, (tuple, list)) else (gia,) * 3; q.energy = gia[0]; s.muc(q, 'energy', gia, quan=quan); C = col if isinstance(col[0], (tuple, list)) else (col,) * 3; q.color = C[0]; [s.muc(q, 'color', [c[i] for c in C], i) for i in range(3)]
        if kieu == 'AREA': q.shape = 'RECTANGLE' if isinstance(size, tuple) else 'SQUARE'; q.size = size[0] if isinstance(size, tuple) else size; q.size_y = size[1] if isinstance(size, tuple) else size
        elif kieu == 'SUN': q.angle = R(size)
        else: q.shadow_soft_size = size
        if nhin is not None: o.rotation_euler = (Vector(nhin) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        for k, v in kw.items(): setattr(q, k, v) if hasattr(q, k) else setattr(o, k, v)
        if kieu == 'AREA': o.visible_camera = o.visible_transmission = o.visible_glossy = False  # tấm đèn không lộ qua kính, không hiện trong vệt phản chiếu
        s.den_.append(o); return o
    def sang(s, ten, col, gia, nen_=(.02, .02, .02), quan=0):
        """Vật liệu phát sáng có ba mức."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*nen_, 1); b.inputs['Roughness'].default_value = .4; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = gia[0]; s.muc(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', gia, quan=quan); return m
    def troi(s, chan, dinh, manh=(1, 1, 1), sao=0):
        """Trời ba mức: màu chân trời, màu đỉnh, độ mạnh."""
        w = bpy.data.worlds.new(f'{s.ma}_troi'); s.sc.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .55; mr.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['Z'], mr.inputs['Value']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'mau_troi'; L.new(mr.outputs[0], mx.inputs[0])
        for k, C in ((6, chan), (7, dinh)):
            mx.inputs[k].default_value = (*C[0], 1); [s.muc(nt, f'nodes["mau_troi"].inputs[{k}].default_value', [c[i] for c in C], i) for i in range(3)]
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .62; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.4); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .46; r.inputs['From Max'].default_value = .74; r.inputs['To Max'].default_value = .38; L.new(nz.outputs['Fac'], r.inputs['Value']); m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'SCREEN'; L.new(r.outputs[0], m2.inputs[0]); L.new(mx.outputs[2], m2.inputs[6]); L.new(mx.outputs[2], m2.inputs[7]); out = m2.outputs[2]
        if sao: v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 130; L.new(tc.outputs['Generated'], v.inputs['Vector']); a = N.new('ShaderNodeMath'); a.operation = 'LESS_THAN'; a.inputs[1].default_value = .045; L.new(v.outputs['Distance'], a.inputs[0]); b = N.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; b.name = 'sao'; L.new(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = 0; s.muc(nt, 'nodes["sao"].inputs[1].default_value', (0, .15 * sao, 1.2 * sao)); ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; L.new(out, ad.inputs[6]); L.new(b.outputs[0], ad.inputs[7]); out = ad.outputs[2]
        L.new(out, bg.inputs[0]); bg.inputs[1].default_value = manh[0]; s.muc(nt, 'nodes["Background"].inputs[1].default_value', manh); return w
    def tia(s, ten, cho, huong, dai, gia, col=(1, .82, .56)):
        """Luồng nắng qua lỗ: cho = [(điểm, bán kính)], ống mờ phát sáng nhẹ, mép tan dần."""
        L = Luoi(); h = Vector(huong).normalized()
        for p, r in cho: p = Vector(p); u = h.cross(Vector((0, 0, 1)) if abs(h.z) < .95 else Vector((0, 1, 0))).normalized(); v = h.cross(u); n = 20; V = [p + h * dai * t + (u * math.cos(math.tau * i / n) + v * math.sin(math.tau * i / n)) * r * (1 + .10 * t) for t in (0, .25, .5, .75, 1) for i in range(n)]; L.raw(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)])
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.name = 'phat'; e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = 1; lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; K.new(lw.outputs['Facing'], iv.inputs[1]); pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.4; K.new(iv.outputs[0], pw.inputs[0]); tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 4; K.new(tc.outputs['Object'], nz.inputs['Vector']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K.new(pw.outputs[0], mu.inputs[0]); K.new(nz.outputs['Fac'], mu.inputs[1]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.name = 'do_day'; K.new(mu.outputs[0], k.inputs[0]); k.inputs[1].default_value = gia[0]; s.muc(nt, 'nodes["do_day"].inputs[1].default_value', gia); K.new(k.outputs[0], mx.inputs[0]); K.new(t.outputs[0], mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0]); q = s.them(ten, L, m, goc=180); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; return q
    def suong(s, ten, tam, kich, day, col=(.8, .85, .9), diaz=.2):
        """Hộp sương mỏng thật (thể tích), ba mức dày."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumeScatter'); v.name = 'suong'; v.inputs['Color'].default_value = (*col, 1); v.inputs['Density'].default_value = day[0]; v.inputs['Anisotropy'].default_value = diaz; s.muc(nt, 'nodes["suong"].inputs["Density"].default_value', day); nt.links.new(v.outputs[0], o.inputs['Volume']); q = s.them(ten, Luoi().box(tam, kich, 0), m); q.display_type = 'WIRE'; return q
    def man_suong(s, ten, tam, rong, cao, mau, gia, xoay=0, chan=.12, luoi=None, mem=0.):
        """Lớp sương xa: màn mờ dựng đứng, dày ở chân, tan dần lên cao, ba mức màu và độ dày; chỉ máy quay thấy."""
        L = luoi or Luoi().grid(1, 1, lambda u, v: Vector((tam[0] + (u - .5) * rong * math.cos(R(xoay)), tam[1] + (u - .5) * rong * math.sin(R(xoay)), tam[2] + cao * v))); m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.name = 'mau'; C = mau if isinstance(mau[0], (tuple, list)) else (mau,) * 3; e.inputs[0].default_value = (*C[0], 1); [s.muc(nt, 'nodes["mau"].inputs[0].default_value', [c[i] for c in C], i) for i in range(3)]
        g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], sp.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = tam[2] + cao * chan; mr.inputs['From Max'].default_value = tam[2] + cao; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; K.new(sp.outputs['Z'], mr.inputs['Value']); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.2 / cao; nz.inputs['Detail'].default_value = 5; K.new(g.outputs['Position'], nz.inputs['Vector']); r2 = N.new('ShaderNodeMapRange'); r2.inputs['From Min'].default_value = .3; r2.inputs['From Max'].default_value = .7; r2.inputs['To Min'].default_value = .65; r2.inputs['To Max'].default_value = 1.1; K.new(nz.outputs['Fac'], r2.inputs['Value']); ben = None
        if mem:   # tan dần về hai đầu màn để không lộ mép đứng
            vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SUBTRACT'; K.new(g.outputs['Position'], vm.inputs[0]); vm.inputs[1].default_value = tam; vd = N.new('ShaderNodeVectorMath'); vd.operation = 'DOT_PRODUCT'; K.new(vm.outputs[0], vd.inputs[0]); vd.inputs[1].default_value = (math.cos(R(xoay)) * 2 / rong, math.sin(R(xoay)) * 2 / rong, 0); ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; K.new(vd.outputs['Value'], ab.inputs[0]); be = N.new('ShaderNodeMapRange'); be.interpolation_type = 'SMOOTHSTEP'; be.inputs['From Min'].default_value = 1 - mem; be.inputs['From Max'].default_value = 1; be.inputs['To Min'].default_value = 1; be.inputs['To Max'].default_value = 0; K.new(ab.outputs[0], be.inputs['Value']); ben = N.new('ShaderNodeMath'); ben.operation = 'MULTIPLY'; K.new(r2.outputs[0], ben.inputs[0]); K.new(be.outputs[0], ben.inputs[1])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K.new(mr.outputs[0], mu.inputs[0]); K.new((ben or r2).outputs[0], mu.inputs[1]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.name = 'do_day'; k.use_clamp = True; K.new(mu.outputs[0], k.inputs[0]); k.inputs[1].default_value = gia[0]; s.muc(nt, 'nodes["do_day"].inputs[1].default_value', gia); K.new(k.outputs[0], mx.inputs[0]); K.new(t.outputs[0], mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0]); q = s.them(ten, L, m); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; return q
    def kinh_mong(s, ten, ban=.25, phan=.55, mau=(.90, .94, .95)):
        """Kính tấm mỏng nhìn xuyên: trong suốt, phản chiếu theo góc, lớp bụi và vệt lau rất nhẹ."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*mau, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; a = N.new('ShaderNodeMixShader'); K.new(bang_mau.schlick(N, K, phan), a.inputs[0]); K.new(t.outputs[0], a.inputs[1]); K.new(g.outputs[0], a.inputs[2])
        d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.42, .38, .32, 1); q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 7; q.inputs['Detail'].default_value = 7; q.inputs['Distortion'].default_value = 1.5; ge = N.new('ShaderNodeNewGeometry'); K.new(ge.outputs['Position'], q.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .42; r.inputs['From Max'].default_value = .82; r.inputs['To Max'].default_value = ban; K.new(q.outputs[0], r.inputs['Value']); b = N.new('ShaderNodeMixShader'); K.new(r.outputs[0], b.inputs[0]); K.new(a.outputs[0], b.inputs[1]); K.new(d.outputs[0], b.inputs[2]); K.new(b.outputs[0], o.inputs[0]); m.diffuse_color = (*mau, .2); return m
    # ---- đường máy quay
    def duong(s, P, nhin, lens=28, khung=120, ten='duong_may'):
        """Máy quay chạy êm qua các điểm P, luôn nhìn theo nhin (một điểm hoặc danh sách cùng số)."""
        c = bpy.data.curves.new(f'{s.ma}_{ten}', 'CURVE'); c.dimensions = '3D'; sp = c.splines.new('BEZIER'); sp.bezier_points.add(len(P) - 1)
        for b, p in zip(sp.bezier_points, P): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
        o = bpy.data.objects.new(c.name, c); s.cc.objects.link(o); o.hide_render = True; q = bpy.data.objects.new(f'{s.ma}_may_quay_chay', bpy.data.cameras.new('may_quay_chay')); s.cc.objects.link(q); q.data.lens = lens; q.data.clip_start = .02; q.data.clip_end = 20000; N = nhin if isinstance(nhin[0], (tuple, list, Vector)) else [nhin] * len(P); n = len(P) - 1; P, N = [Vector(p) for p in P], [Vector(p) for p in N]
        def cr(A, t): i = min(int(t * n), n - 1); u = t * n - i; a, b, c_, d = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, n)]; return (b * 2 + (c_ - a) * u + (a * 2 - b * 5 + c_ * 4 - d) * u * u + (b * 3 - a - c_ * 3 + d) * u ** 3) * .5
        q.rotation_mode = 'QUATERNION'; cu = None
        for f in range(1, khung + 1, 3): t = (f - 1) / (khung - 1); t = t * t * (3 - 2 * t); q.location = cr(P, t); e = (cr(N, t) - q.location).to_track_quat('-Z', 'Y'); e = -e if cu and e.dot(cu) < 0 else e; cu = e.copy(); q.rotation_quaternion = e; q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_quaternion', frame=f)
        s.sc.frame_start, s.sc.frame_end = 1, khung; s.mqc = q; return q
    def may(s, i, loc, nhin, lens=28):
        q = bpy.data.objects.new(f'{s.ma}_goc_{i}', bpy.data.cameras.new(f'goc_{i}')); s.cc.objects.link(q); q.location = loc; q.rotation_euler = (Vector(nhin) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); q.data.lens = lens; q.data.clip_start = .02; q.data.clip_end = 20000; return q
    def xong(s, fast=False, goc=(), note=None, nguon='', phoi=0.0, phoi3=None, spp=12, an=()):
        """goc = 3 góc [(vị trí, điểm nhìn, tiêu cự, mức sáng)]; phoi3 = bù sáng theo mức."""
        out = s.d / 'v2'; out.mkdir(exist_ok=True); sc = s.sc; bpy.context.view_layer.update(); bad = [n for n, m in s.old.items() if n in sc.objects and any(abs(a - b) > 1e-4 for r0, r1 in zip([tuple(r) for r in sc.objects[n].matrix_world], m) for a, b in zip(r0, r1))]; assert not bad, ('đổi vị trí', bad[:5]); chua = [o.name for o in s.v1 if o.name not in s.done and o.type != 'EMPTY']; tr = s.tri(); dc = {}
        for o in s.dat_: dc[o.instance_collection.name[4:]] = dc.get(o.instance_collection.name[4:], 0) + 1
        tk = {m: sum(len(p.vertices) - 2 for o in c.objects if o.type == 'MESH' and not o.hide_render for p in o.data.polygons) for m, c in s.kho.items()}; tt = tr + sum(tk[m] * n for m, n in dc.items()); lo, hi = s.dims([o for o in s.v1 + s.new if o.type == 'MESH' and not o.hide_render])
        if fast == 'kiem': print('V2_KIEM', s.ma, 'lưới riêng', tr, 'kể cả đạo cụ', tt, 'v1', [round(q, 1) for q in s.size0[1] - s.size0[0]], 'v2', [round(q, 1) for q in hi - lo], 'đạo cụ', len(s.dat_), 'thiếu V2', s.thieu, 'chưa', len(chua), [n[9:] for n in chua[:8]], flush=True); return
        for o in s.aux: o.hide_render = True
        for n in an: bpy.data.objects[n].hide_render = True
        cy = sc.cycles; sc.render.engine = 'CYCLES'; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .07; cy.adaptive_min_samples = 4; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 3; cy.sample_clamp_direct = 20; cy.caustics_reflective = cy.caustics_refractive = False; cy.volume_bounces = 0; cy.volume_max_steps = 64; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = phoi; sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_percentage = 100; sc.render.film_transparent = False; sc.unit_settings.system = 'METRIC'
        C = [s.may(i + 1, g[0], g[1], g[2]) for i, g in enumerate(goc)]; tm = {}; E3 = phoi3 or (phoi,) * 3
        def chup(q, muc_, f, w, h, n, tat=()):   # tat: các quận tắt đèn riêng cho ảnh này
            for k in range(1, 5):
                if f'quan_{k}' in sc: sc[f'quan_{k}'] = 0.0 if k in tat else 1.0
            sc['muc_sang'] = muc_; sc.update_tag(); sc.frame_set(sc.frame_current); sc.view_settings.exposure = E3[muc_ - 1]; sc.camera = q; sc.render.resolution_x, sc.render.resolution_y = w, h; cy.samples = n; sc.render.filepath = str(f); t0 = time.monotonic(); bpy.ops.render.render(write_still=True); tm[Path(f).name] = round(time.monotonic() - t0, 1)
        if fast == 'xem':
            X = Path(os.environ['XEM'])
            for i in [int(k) for k in os.environ.get('XEM_GOC', '0,1,2').split(',')]: chup(C[i], int(os.environ.get('XEM_MUC', goc[i][3])), X / f'{s.ma}-goc-{i + 1}.png', 640, 360, 6, goc[i][4] if len(goc[i]) > 4 else ())
            print('V2_XEM', s.ma, tr, tt, tm, 'RAM', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True); return
        tat0 = goc[0][4] if len(goc[0]) > 4 else (); anh_ = ['preview.png'] + [f'goc-{i + 1:02d}.png' for i in range(1, len(C))]
        for i, n in enumerate(anh_): chup(C[i], goc[i][3], out / n, 960 if i == 0 else 800, 540 if i == 0 else 450, spp, goc[i][4] if len(goc[i]) > 4 else ())
        for m, n in ((1, 'sang-1-ngay.png'), (2, 'sang-2-hoang-hon.png'), (3, 'sang-3-dem.png')): chup(C[0], m, out / n, 640, 360, max(6, spp - 3), tat0)
        clip = None
        if getattr(s, 'mqc', None):
            tmp = Path(tempfile.mkdtemp(prefix=s.ma)); N = sc.frame_end
            for i in range(12): sc.frame_set(1 + round((N - 1) * i / 11)); chup(s.mqc, goc[0][3], tmp / f'{i + 1:02d}.png', 400, 225, 6, tat0); tm.pop(f'{i + 1:02d}.png')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '1', '-i', str(tmp / '%02d.png'), '-frames:v', '1', '-vf', 'tile=4x3:padding=4', '-q:v', '3', str(out / 'duong-may.jpg')], check=True); shutil.rmtree(tmp); clip = 'duong-may.jpg'; sc.frame_set(1)
        for k in range(1, 5):   # lưu đúng trạng thái của góc chính
            if f'quan_{k}' in sc: sc[f'quan_{k}'] = 0.0 if k in tat0 else 1.0
        sc['muc_sang'] = goc[0][3]; sc.update_tag(); sc.frame_set(1); sc.view_settings.exposure = E3[goc[0][3] - 1]; sc.camera = C[0]; sc.render.resolution_x, sc.render.resolution_y = 960, 540; cy.samples = 24; sc.render.filepath = '//preview.png'; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{s.ma}.blend'), compress=True); ram = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
        j = dict(ma=s.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac_luoi_rieng=tr, tam_giac_ke_ca_dao_cu_nhan_ban=tt, kich_thuoc_v2_m=[round(q, 2) for q in hi - lo], object_v1_giu_ten=len(s.v1), object_v1_chua_thay_luoi=chua, object_them=len(s.new), dao_cu_kho=dc, dao_cu_con_o_v1=s.thieu, muc_sang='Scene["muc_sang"]: 1 ngày, 2 hoàng hôn, 3 đêm', bu_sang_theo_muc=list(E3), duong_may=f'{s.ma}_may_quay_chay, khung 1–{sc.frame_end}' if clip else None, tep=anh_ + ['sang-1-ngay.png', 'sang-2-hoang-hon.png', 'sang-3-dem.png'] + ([clip] if clip else []) + [f'{s.ma}.blend'], nguon=nguon or 'Dựng mới bằng mã trong dự án, giữ tên và vị trí object V1; đạo cụ là tài sản V2 của chính kho này', giay_phep='Thuộc chủ dự án', cong_cu='Blender ' + bpy.app.version_string + ', Cycles CPU, OpenImageDenoise', seed=int(s.ma[-3:]), giay_render=tm, ram_dinh_mib=ram, gioi_han_ram_mib=5120, lenh=f'blender -b --factory-startup -P cong-cu/v2/canh/nen_canh.py -- {s.ma}')
        if note: j['ghi_chu'] = note
        (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n'); print('V2_CANH', s.ma, tr, tt, 'RAM', ram, 'đạo cụ V1', s.thieu, 'chưa', len(chua), round(sum(tm.values())), 's', flush=True)

if __name__ == '__main__':
    import nen_canh as G
    a = sys.argv[sys.argv.index('--') + 1:]; fast = 'kiem' if '--kiem' in a else 'xem' if '--xem' in a else False; BANG = {}
    for f in sorted(HERE.glob('khu_*.py')):
        m = importlib.import_module(f.stem); BANG.update({int(n[1:]): getattr(m, n) for n in dir(m) if n[0] == 'c' and n[1:].isdigit()})
    for ma in [x for x in a if x.startswith('CANH-')]:
        try: random.seed(int(ma[-3:])); D = G.Canh(ma); kw = BANG[int(ma[-3:])](D) or {}; D.xong(fast, **kw)
        except Exception as e:
            import traceback; traceback.print_exc(); print('V2_LOI', ma, repr(e)[:200], flush=True)
