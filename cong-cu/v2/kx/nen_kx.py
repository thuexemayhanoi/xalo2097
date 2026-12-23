"""Bộ dựng kỹ xảo V2: mô phỏng → bộ nhớ đệm VDB/Alembic dùng lại, hai lớp render (nền, hiệu ứng có alpha), hai biến thể, clip 5 giây.
blender -b --factory-startup -P cong-cu/v2/kx/nen_kx.py -- KX-002 ... [--kiem dựng thử|--xem vài khung]"""
import bpy, os, sys, json, math, time, resource, importlib, random, subprocess, tempfile, shutil
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
HERE = Path(__file__).resolve().parent
for q in (HERE, HERE.parent / 'canh', HERE.parent / 'may', HERE.parent / 'dc', HERE.parent / 'vl'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
sys.dont_write_bytecode = True
import nen, bang_mau
from nen import Luoi, DaoCu, R, ROOT
from nen_canh import Canh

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
    def vao(s, o, k, che=True):
        s.cf[k if k in s.cf else 'a'].objects.link(o); o.parent = s.goc; s.chon(o, k); s.new.append(o); return o
    # ---- khói, lửa từ mô phỏng
    def npz(s, k):
        s.ck.mkdir(parents=True, exist_ok=True); f = s.ck / f'mo-phong-{k}.npz'  # bản nén gọn, đổi lại thành VDB được bất cứ lúc nào
        if not f.exists(): subprocess.run([os.environ.get('PY3', 'python3'), str(HERE / 'mo_phong.py'), s.ma, k, str(f)], check=True, env={**{a: b for a, b in os.environ.items() if not a.startswith(('PYTHON', 'BLENDER'))}})
        return np.load(f)
    def khoi(s, k, vl, ten='khoi', lap=False, xoay=0, tl=1.0, loc=(0, 0, 0), tu=None, toi=None):
        """Đổi .npz thành dãy VDB (nửa độ chính xác) rồi gắn vào cảnh."""
        import pyopenvdb as vdb
        if toi: loc = Vector(toi) - Matrix.Rotation(R(xoay), 3, 'Z') @ Vector(tu) * tl  # điểm nguồn tu của mô phỏng đặt đúng vào toi của cảnh
        z = s.npz(k); D, H = z['d'], z['h']; dx = float(z['dx']); goc = z['goc']; p = s.ck / k; p.mkdir(parents=True, exist_ok=True); [q.unlink() for q in p.glob('*.vdb')]; T = vdb.createLinearTransform(voxelSize=dx); T.translate(tuple(float(g) + dx / 2 for g in goc))
        for f in range(len(D)):
            G = []
            for A, n in ((D, 'density'), (H, 'flame')):
                if not A.size: continue
                g = vdb.FloatGrid(); g.copyFromArray(A[f].astype(np.float32) / 63, tolerance=0.0); g.prune(); g.name = n; g.transform = T; g.saveFloatAsHalf = True; g.gridClass = vdb.GridClass.FOG_VOLUME; G.append(g)
            vdb.write(str(p / f'{f + 1:04d}.vdb'), grids=G)
        v = bpy.data.volumes.new(f'{s.ma}_{ten}_{k}'); v.filepath = str(p / '0001.vdb'); v.is_sequence = True; v.frame_start = 1; v.frame_duration = len(D); v.sequence_mode = 'REPEAT' if lap else 'EXTEND'; v.materials.append(vl); v.render.space = 'OBJECT'; v.render.step_size = 0; o = bpy.data.objects.new(v.name, v); s.vao(o, k); o.scale = (tl,) * 3; o.rotation_euler.z = R(xoay); o.location = loc; s.dem_[k] = s.dem_.get(k, 0) + sum(q.stat().st_size for q in p.glob('*.vdb')); return o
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
        if lua:
            a2 = N.new('ShaderNodeAttribute'); a2.attribute_name = 'flame'; h = mt('MAXIMUM', mt('SUBTRACT', mt('MULTIPLY', a2.outputs['Fac'], 1 + mon * .8), mt('MULTIPLY', r.outputs[0], mon)), 0.0); cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
            for i, (t, c) in enumerate(lua[1]):
                q = e[i] if i < 2 else e.new(t); q.position = t; q.color = (*c, 1)
            K.new(h, cr.inputs[0]); K.new(cr.outputs[0], pv.inputs['Emission Color']); w = mt('MULTIPLY', mt('POWER', h, 1.35), lua[0]); w.node.name = 'do_sang'; K.new(w, pv.inputs['Emission Strength'])
        K.new(pv.outputs[0], out.inputs['Volume']); return m
    # ---- hạt: lưới thay đổi từng khung, lưu Alembic
    def hat(s, k, ten, khung, vl, mau=None):
        """khung(f) → (đỉnh, mặt, sáng mỗi đỉnh 0..1); ghi một tệp .abc rồi nạp lại."""
        me = bpy.data.meshes.new('tam_hat'); o = bpy.data.objects.new(f'{s.ma}_{ten}_{k}', me); s.sc.collection.objects.link(o); F_ = s.sc.frame_end; s.ck.mkdir(parents=True, exist_ok=True); p = s.ck / f'{ten}-{k}.abc'
        def dung(sc, dg=None):
            v, f, c = khung(sc.frame_current); me.clear_geometry(); v = np.asarray(v, np.float32).reshape(-1, 3); f = np.asarray(f, np.int32); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); n = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, n, dtype=np.int32)); a = me.color_attributes.new('sang', 'BYTE_COLOR', 'CORNER'); q = np.asarray(c, np.float32)[f.ravel()]; a.data.foreach_set('color', np.stack([q, q, q, np.ones_like(q)], 1).ravel()); me.update()
        H = bpy.app.handlers.frame_change_pre; H.append(dung); s.sc.frame_set(1); [x.select_set(False) for x in bpy.context.view_layer.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.wm.alembic_export(filepath=str(p), start=1, end=F_, selected=True, flatten=True, uvs=False, normals=False, vcolors=True, face_sets=False, export_hair=False, export_particles=False, as_background_job=False, evaluation_mode='VIEWPORT'); H.remove(dung); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        truoc = set(bpy.data.objects); bpy.ops.wm.alembic_import(filepath=str(p), as_background_job=False, set_frame_range=False); q = next(x for x in bpy.data.objects if x not in truoc and x.type == 'MESH')
        for c in list(q.users_collection): c.objects.unlink(q)
        q.name = f'{s.ma}_{ten}_{k}'; q.data.materials.clear(); q.data.materials.append(vl); s.vao(q, k); s.dem_[k] = s.dem_.get(k, 0) + p.stat().st_size; s.hat_.append(q); return q
    def vl_sang(s, ten, moc, manh):
        """Hạt phát sáng: thuộc tính 'sang' chọn màu trên dải moc và độ chói."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); a = N.new('ShaderNodeVertexColor'); a.layer_name = 'sang'; r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        for i, (t, c) in enumerate(moc): q = e[i] if i < 2 else e.new(t); q.position = t; q.color = (*c, 1)
        K.new(a.outputs[0], r.inputs[0]); w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.name = 'do_sang'; w.inputs[1].default_value = manh; K.new(a.outputs[0], w.inputs[0]); x = N.new('ShaderNodeEmission'); K.new(r.outputs[0], x.inputs[0]); K.new(w.outputs[0], x.inputs[1]); K.new(x.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
    @staticmethod
    def vet(P, V, w, dai, sang, canh=3):
        """Hạt thành vệt mảnh: P đầu, V vận tốc, dai hệ số kéo đuôi; lăng trụ canh cạnh thuôn về đuôi."""
        P, V = np.asarray(P, float), np.asarray(V, float); n = len(P)
        if not n: P = np.array([[0, 0, -9.]]); V = np.array([[0, 0, 1.]]); sang = np.array([0.]); w = np.array([1e-5]); n = 1
        w = np.broadcast_to(np.asarray(w, float), (n,)); sang = np.asarray(sang, float); L = np.linalg.norm(V, axis=1, keepdims=True) + 1e-9; d = V / L; a = np.cross(d, np.where(np.abs(d[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); g = np.maximum(L * dai, w[:, None] * 1.2); vs = []
        for q, r, z in ((0, .55, .35), (0, 1.0, 0), (-1, .12, -1)):
            for i in range(canh): t = math.tau * i / canh; vs.append(P + d * (g * (z if z < 0 else z * 0) + w[:, None] * (z if z > 0 else 0)) + (a * math.cos(t) + b * math.sin(t)) * w[:, None] * r)
        v = np.stack(vs, 1).reshape(-1, 3); m = 3 * canh; f = []
        for j in range(2): f += [(j * canh + i, j * canh + (i + 1) % canh, (j + 1) * canh + (i + 1) % canh, (j + 1) * canh + i) for i in range(canh)]
        f = (np.arange(n)[:, None, None] * m + np.array(f)[None]).reshape(-1, 4); c = np.stack([sang] * canh + [sang] * canh + [sang * .25] * canh, 1).reshape(-1); return v, f, np.clip(c, 0, 1)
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
            nt = m.node_tree; N, K = nt.nodes, nt.links; cu = o.inputs['Surface'].links[0].from_socket; b = N.new('ShaderNodeBsdfDiffuse'); b.name = 'nhe_mau'; b.inputs[0].default_value = (*[float(min(.9, max(0, x))) for x in c[:3]], 1); lp = N.new('ShaderNodeLightPath'); lp.name = 'nhe_toa_do'; at = N.new('ShaderNodeAttribute'); at.attribute_type = 'VIEW_LAYER'; at.attribute_name = 'day_du'; f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; K.new(lp.outputs['Is Camera Ray'], f.inputs[0]); K.new(at.outputs['Fac'], f.inputs[1]); x = N.new('ShaderNodeMixShader'); K.new(f.outputs[0], x.inputs[0]); K.new(b.outputs[0], x.inputs[1]); K.new(cu, x.inputs[2]); K.new(x.outputs[0], o.inputs['Surface'])
    def lop(s, spp, spn):
        s.vl_nen_ = set(); s.nhe()
        sc = s.sc; sc.view_layers[0].name = 'Nen'; a = sc.view_layers['Nen']; b = sc.view_layers.new('HieuUng'); a.samples, b.samples = spn, spp; nen_ = {s.cs.name}
        for vl in (a, b):
            for lc in vl.layer_collection.children:
                n = lc.name
                if n in [c.name for c in s.cf.values()]: lc.indirect_only = vl is a
                elif n == s.cs.name: lc.holdout = vl is b
                elif n == s.cx.name: lc.exclude = vl is b and not s.san_khoet
            vl['day_du'] = 1.0 if vl is a else 0.0; vl.use_pass_combined = True; vl.cycles.denoising_store_passes = False
        sc.use_nodes = True; nt = sc.node_tree; N, K = nt.nodes, nt.links; N.clear(); r1 = N.new('CompositorNodeRLayers'); r1.layer = 'Nen'; r1.name = 'lop_nen'; r2 = N.new('CompositorNodeRLayers'); r2.layer = 'HieuUng'; r2.name = 'lop_hieu_ung'; ov = N.new('CompositorNodeAlphaOver'); K.new(r1.outputs[0], ov.inputs[1]); ra = ov.outputs[0]
        dn = N.new('CompositorNodeDenoise'); dn.name = 'khu_nhieu_alpha'; dn.prefilter = 'NONE'; dn.use_hdr = False; K.new(r2.outputs['Alpha'], dn.inputs['Image']); bw = N.new('CompositorNodeRGBToBW'); K.new(dn.outputs[0], bw.inputs[0]); sa = N.new('CompositorNodeSetAlpha'); sa.mode = 'REPLACE_ALPHA'; K.new(r2.outputs[0], sa.inputs[0]); K.new(bw.outputs[0], sa.inputs[1]); K.new(sa.outputs[0], ov.inputs[2])  # kênh alpha của khói cũng khử nhiễu
        if s.choi: g = N.new('CompositorNodeGlare'); g.glare_type = 'FOG_GLOW'; g.quality = 'MEDIUM'; g.threshold = s.choi[0]; g.size = s.choi[1]; g.mix = s.choi[2]; g.name = 'quang_sang'; K.new(ra, g.inputs[0]); ra = g.outputs[0]
        c = N.new('CompositorNodeComposite'); K.new(ra, c.inputs[0]); fo = N.new('CompositorNodeOutputFile'); fo.name = 'xuat_alpha'; fo.format.file_format = 'PNG'; fo.format.color_mode = 'RGBA'; fo.format.color_depth = '8'; fo.file_slots[0].path = 'fx-'; K.new(sa.outputs[0], fo.inputs[0]); s.fo = fo; [setattr(n, 'location', (i * 260, 0)) for i, n in enumerate(N)]
    choi = None; san_khoet = False  # san_khoet: hiệu ứng chui xuống dưới sàn nên sàn phải khoét
    def xong(s, fast=False, goc=None, note=None, nguon='', phoi=0.0, spp=10, spn=4, anh=(48, 90), canh2=None, buoc_a=2, buoc_b=2, vsteps=192, nay=0, co=(480, 270), buoc_tich=2.5):
        """goc = (vị trí, điểm nhìn, tiêu cự); anh = hai khung làm ảnh tĩnh."""
        out = s.d / 'v2'; out.mkdir(exist_ok=True); sc = s.sc; q = s.may(1, *goc); s.lop(spp, spn); cy = sc.cycles; sc.render.engine = 'CYCLES'; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .08; cy.adaptive_min_samples = 4; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 24; cy.volume_bounces = nay; cy.volume_max_steps = vsteps; cy.volume_step_rate = buoc_tich; cy.sample_clamp_indirect = 3; cy.caustics_reflective = cy.caustics_refractive = False; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = phoi; sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_percentage = 100; sc.render.film_transparent = True; sc.unit_settings.system = 'METRIC'; sc.camera = q; tm = []; tam = Path(tempfile.mkdtemp(prefix=s.ma)); s.fo.base_path = str(tam)
        def chup(f, ra, bt, w, h, n=None):
            sc['bien_the'] = bt; sc.update_tag(); sc.frame_set(f); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_layers['HieuUng'].samples = n or spp; sc.render.filepath = str(ra); t0 = time.monotonic(); bpy.ops.render.render(write_still=True); tm.append(round(time.monotonic() - t0, 2)); return tam / f'fx-{f:04d}.png'
        if fast == 'kiem': print('V2_KIEM', s.ma, 'lưới', s.tri(), 'cache KB', {k: round(v / 1024) for k, v in s.dem_.items()}, 'đạo cụ', len(s.dat_), 'thiếu', s.thieu, flush=True); shutil.rmtree(tam); return
        if fast == 'xem':
            X = Path(os.environ['XEM'])
            for i, (f, bt) in enumerate(eval(os.environ.get('XEM_KX', '((30,1),(75,1),(115,1),(75,2))'))): a = chup(f, X / f'{s.ma}-{i + 1}.png', bt, *co); shutil.copy(a, X / f'{s.ma}-{i + 1}-alpha.png')
            print('V2_XEM', s.ma, tm, 'cache KB', {k: round(v / 1024) for k, v in s.dem_.items()}, 'RAM', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True); shutil.rmtree(tam); return
        N = sc.frame_end
        for k, bt, b in [('a', 1, buoc_a), ('b', 2, buoc_b), ('c', 3, buoc_b)][:len(s.bt)]:
            p = tam / k; p.mkdir(); al = tam / f'{k}-alpha'; al.mkdir()
            for i, f in enumerate(range(1, N + 1, b)): shutil.move(chup(f, p / f'{i + 1:04d}.png', bt, *co), al / f'{i + 1:04d}.png')
            fr = str(24 // b); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-i', str(p / '%04d.png'), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out / f'clip-{k}.mp4')], check=True)
            if k == 'a':
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fr, '-i', str(al / '%04d.png'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-crf', '24', '-b:v', '0', '-threads', '2', str(out / 'lop-alpha.webm')], check=True)
        chup(anh[0], out / 'preview.png', 1, 960, 540, spp * 2); shutil.move(tam / f'fx-{anh[0]:04d}.png', out / 'fx-alpha.png'); [chup(anh[1], out / f'bien-the-{k}.png', i + 2, 960, 540, spp * 2) for i, k in enumerate(s.bt[1:])]; s.fo.mute = True; sc.render.use_compositing = True
        sc['bien_the'] = 1; sc.update_tag(); sc.frame_set(anh[0]); sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.render.filepath = '//khung-'; s.fo.base_path = '//lop-alpha/'; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{s.ma}.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); ram = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1); shutil.rmtree(tam)
        j = dict(ma=s.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac_boi_canh=s.tri(), lop=dict(Nen='bối cảnh nhận ánh sáng và bóng của hiệu ứng', HieuUng='chỉ hiệu ứng, nền khoét trong suốt, xuất RGBA'), bien_the=dict(chon='Scene["bien_the"]: 1 là a, 2 là b'), bo_nho_dem={k: f'{round(v / 1048576, 2)} MB' for k, v in s.dem_.items()}, goc_dat=f'{s.ma}_goc (kéo để đặt hiệu ứng vào cảnh khác)', khung=f'1–{N} ở 24 khung/giây', tep=['preview.png', 'bien-the-b.png', 'fx-alpha.png', 'clip-a.mp4', 'clip-b.mp4', 'lop-alpha.webm', f'{s.ma}.blend'] + (['cache/'] if s.dem_ else []), object_v1='giữ nguyên tên trong file, ẩn khi render', dao_cu_con_o_v1=s.thieu, nguon=nguon or 'Tự mô phỏng và dựng bằng mã trong dự án', giay_phep='Thuộc chủ dự án', cong_cu='Blender ' + bpy.app.version_string + ', Cycles CPU, OpenImageDenoise; mô phỏng numpy + scipy', seed=int(s.ma[-3:]), giay_moi_khung=round(sum(tm) / len(tm), 2), tong_giay_render=round(sum(tm)), ram_dinh_mib=ram, loi_con_lai=[], cap_nhat=time.strftime('%Y-%m-%d'))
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
