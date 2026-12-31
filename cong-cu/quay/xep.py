"""Xếp một cảnh quay từ tờ khai JSON, lưu thành .blend tạm cho moc.py và lop.py, kèm ảnh phác.
blender -b --factory-startup -P xep.py -- to_khai.json ra.blend [phac.png]
Vật động (người, xe chạy) mang thuộc tính 'dong' = 1; còn lại là tĩnh."""
import bpy, sys, json, glob, os, math, time
from mathutils import Vector, Matrix
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd() + '/cong-cu/quay']
import dien as DX
A = sys.argv[sys.argv.index('--') + 1:]; K = json.load(open(A[0])); t0 = time.time(); GOC = os.getcwd()
def tim(ma, cap='v2', nguoi=0): return glob.glob(f'{GOC}/tai-san/{ma.split("-")[0]}/{ma}-*/{"" if nguoi < 4 else "them-b/" if nguoi < 7 else "them-c/"}{cap}/{ma}.blend')[0]
bpy.ops.wm.open_mainfile(filepath=tim(K['canh'])); sc = bpy.context.scene; r = sc.render
fps = K.get('fps', 24); n = round(K['giay'] * fps); sc.frame_start, sc.frame_end, r.fps = 1, n, fps
DONG_TAC = {'deu': lambda t: t, 'em': lambda t: t * t * (3 - 2 * t), 'roi': lambda t: t * t, 'ham': lambda t: 1 - (1 - t) ** 3, 'nay': lambda t: 1 - math.exp(-5.5 * t) * math.cos(11 * t), 'cat': lambda t: 0}
def bay(o, B, goc=(0, 0, 0)):
    """Khóa chuyển động: [[khung, x, y, z, xoay x, xoay y, xoay z, kiểu], ...]; kiểu là cách đi TỚI khóa đó: deu, em, roi, ham, nay, cat."""
    B = [list(b) + [0] * (7 - len(b)) if len(b) < 7 else list(b) for b in B]; o.rotation_mode = 'XYZ'
    for f in range(1, n + 1):
        a = [b for b in B if b[0] <= f]; c = [b for b in B if b[0] > f]
        if not a: v = B[0][1:7]
        elif not c: v = a[-1][1:7]
        else: t = DONG_TAC[c[0][7] if len(c[0]) > 7 else 'em']((f - a[-1][0]) / (c[0][0] - a[-1][0])); v = [p + (q - p) * t for p, q in zip(a[-1][1:7], c[0][1:7])]
        o.location = [p + q for p, q in zip(goc, v)]; o.rotation_euler = [math.radians(x) for x in v[3:]]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def an_hien(L, V):
    """Ẩn hiện theo khung [[khung, 0|1], ...]"""
    for o in L:
        for f, v in V:
            for ch in ('hide_render', 'hide_viewport'): setattr(o, ch, not v); o.keyframe_insert(ch, frame=f)
        for c in o.animation_data.action.fcurves:
            if 'hide' in c.data_path:
                for k in c.keyframe_points: k.interpolation = 'CONSTANT'
for ch, gt in K.get('sc', {}).items(): sc[ch] = gt
for ch, V in K.get('sc_khoa', {}).items():
    for f, v in V: sc[ch] = float(v); sc.keyframe_insert(f'["{ch}"]', frame=f)
for o in list(sc.objects):
    if any(b in o.name for b in K.get('hien', [])): o.driver_remove('hide_render'); o.hide_render = o.hide_viewport = False
for o in list(sc.objects):
    if any(b in o.name for b in K.get('bo', [])): bpy.data.objects.remove(o, do_unlink=True)
BO = ('_camera', '_cam', 'NG_nen', 'may_quay', '_phong', 'san_xoay', 'ong_kinh')
def dien(giu, v):
    """Diễn xuất thêm: mat_tinh = giữ miệng khép, hai mắt chớp cùng nhịp; dau = [[khung, quay, gật, nghiêng], ...] cộng vào đầu và cổ, độ."""
    if v.get('mat_tinh'):
        for o in giu:
            k = o.data.shape_keys if o.type == 'MESH' else None; c = {x.data_path: x for x in k.animation_data.action.fcurves} if k and k.animation_data and k.animation_data.action else {}
            for p, x in c.items():
                if 'mouth' in p or 'jaw' in p or 'cheek' in p or 'nose' in p: x.mute = True; k.path_resolve(p.rsplit('.', 1)[0]).value = 0
                elif 'eyebrows' in p:
                    for q in x.keyframe_points: q.co.y *= .4; q.handle_left.y *= .4; q.handle_right.y *= .4
                elif 'right' in p and p.replace('right', 'left') in c:
                    L = c[p.replace('right', 'left')]; x.keyframe_points.clear(); x.keyframe_points.add(len(L.keyframe_points))
                    for q, w in zip(x.keyframe_points, L.keyframe_points): q.co = w.co; q.interpolation = w.interpolation; q.handle_left_type = q.handle_right_type = 'AUTO_CLAMPED'
                    x.update()
    if v.get('dau'):
        rig = next(o for o in giu if o.type == 'ARMATURE')
        for ten, he in (('neck01', .15), ('neck02', .2), ('head', .65)):
            if ten not in rig.pose.bones: print('THIEU XUONG', ten); continue
            m = bpy.data.objects.new('quay_' + ten, None); sc.collection.objects.link(m); m.rotation_mode = 'YXZ'
            for f, y, x, z in v['dau']: m.rotation_euler = [math.radians(a) * he for a in (x, y, z)]; m.keyframe_insert('rotation_euler', frame=f)
            c = rig.pose.bones[ten].constraints.new('COPY_ROTATION'); c.target = m; c.mix_mode = 'AFTER'; c.owner_space = c.target_space = 'LOCAL'
def nap(v):
    ma = v['ma']; truoc = set(bpy.data.objects)
    ng = v.get('nguoi', 0); hop_le = (lambda x: True) if not ng else (lambda x: x.startswith((f'{ma}_{ng}_', f'{ma}_nhe_{ng}')) or x == f'{ma}_rig_{ng}' or not x.startswith(ma))   # đám đông: chỉ lấy người thứ ng
    with bpy.data.libraries.load(tim(ma, v.get('cap', 'v2'), ng), link=False) as (a, b): b.objects = [x for x in a.objects if hop_le(x) and (('_nhe_' in x or '_rig_' in x or '_ik_chan_' in x or x[:-1].endswith('_goi_')) if v.get('nhe') else '_nhe_' not in x)]
    moi = [o for o in b.objects if o]; giu = []
    for o in moi:
        if o.type in ('LIGHT', 'CAMERA') or any(x in o.name for x in BO) or o.name.split('.')[0] in ('box', 'nen', 'san', 'phong') or any(x in o.name for x in v.get('bo', [])): bpy.data.objects.remove(o, do_unlink=True)
        else: giu.append(o)
    if ng:   # vật không mang mã (tóc, khăn) chỉ giữ khi thuộc đúng người
        def cha_goc(o):
            while o.parent: o = o.parent
            return o
        for o in list(giu):
            if not o.name.startswith(ma) and cha_goc(o).name.split('.')[0] != f'{ma}_rig_{ng}': giu.remove(o); bpy.data.objects.remove(o, do_unlink=True)
        giu = [o for o in giu if o.name.split('.')[0] in bpy.data.objects or True]; v.setdefault('dien', {}).setdefault('ten_rig', '_rig_')
        for o in giu:
            if '_nhe_' in o.name: o.hide_render = o.hide_viewport = False
    e = bpy.data.objects.new('dat_' + v.get('ten', ma), None); sc.collection.objects.link(e); T = set(giu)
    for o in giu:
        sc.collection.objects.link(o)
        if o.parent not in T: o.parent = e
        o['dong'] = 1 if v.get('dong') else 0
        if v.get('chi') and not any(x in o.name for x in v['chi']) and o.type == 'MESH': o.hide_render = True; o.driver_remove('hide_render')
    lech = v.get('lech_khung', 0)
    for a in {o.animation_data.action for o in giu if o.animation_data and o.animation_data.action} | {o.data.shape_keys.animation_data.action for o in giu if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data and o.data.shape_keys.animation_data.action}:
        for c in a.fcurves:
            for k in c.keyframe_points: k.co.x -= lech; k.handle_left.x -= lech; k.handle_right.x -= lech
    for o in giu:
        for ch, gt in v.get('thuoc_tinh', {}).items():
            if ch in o.keys(): o[ch] = gt
    dien(giu, v)
    D = v.get('di') or [[1] + v['vt'] + [v.get('xoay', 0)]]
    for f, x, y, z, g in D:
        e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(g)); s = v.get('ti_le', 1); e.scale = (s, s, s)
        if len(D) > 1: e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
    if 'xoay3' in v: e.rotation_euler = [math.radians(a) for a in v['xoay3']]
    if 'bay' in v: bay(e, v['bay'])
    if 'an_hien' in v: an_hien([o for o in giu if o.type != 'EMPTY'], v['an_hien'])
    if e.animation_data and 'bay' not in v and v.get('deu', True):
        for c in e.animation_data.action.fcurves:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    if 'dien' in v:
        Q = []
        if len(D) > 1:
            for f in range(1, n + 1): sc.frame_set(f); Q.append(e.location.copy())
        qd = [0.]
        for a, b in zip(Q, Q[1:]): qd.append(qd[-1] + (b - a).length / v.get('ti_le', 1))
        KHO[v.get('ten', ma)] = DX.dien_canh(giu, e, v['dien'], n, (lambda f: qd[f - 1]) if Q else None)
    if 'gan' in v:   # gắn vào tay: vt = [dọc ngón, ra khỏi lòng, ngang], xoay theo hệ bàn tay
        g = v['gan']; rig = KHO[g['ai']]; s = g.get('tay', 'R'); B = rig.data.bones; _, d, p = DX.ngon_truc(B, 3, s); w = B['wrist.' + s].matrix_local; c = e.constraints.new('COPY_TRANSFORMS'); m = bpy.data.objects.new('nam_' + v.get('ten', ma), None); sc.collection.objects.link(m)
        m.parent = rig; m.parent_type = 'BONE'; m.parent_bone = 'wrist.' + s; ty = rig.scale.x; T4 = w.inverted() @ (Matrix.Translation(w.translation) @ DX.khung_xoay(d, p).to_4x4() @ Matrix.LocRotScale(Vector(g['vt']) / ty, DX.Quaternion() if 'xoay' not in g else __import__('mathutils').Euler([math.radians(a) for a in g['xoay']]).to_quaternion(), Vector((1, 1, 1)) / ty * v.get('ti_le', 1)))
        m.matrix_parent_inverse = Matrix.Translation((0, -B['wrist.' + s].length, 0)); m.matrix_basis = T4; c.target = m
    if 'len_dau' in v:   # mũ, mặt nạ đội lên đầu: vt là dời thêm, mét
        rig = KHO[v['len_dau']]; b = rig.data.bones['head']; m = bpy.data.objects.new('doi_' + v.get('ten', ma), None); sc.collection.objects.link(m); m.parent = rig; m.parent_type = 'BONE'; m.parent_bone = 'head'; ty = rig.scale.x; lo = min((o.matrix_world @ Vector(q)).z for o in giu if o.type == 'MESH' for q in o.bound_box) if giu else 0; g = (b.head_local + b.tail_local) / 2
        m.matrix_parent_inverse = Matrix.Translation((0, -b.length, 0)); m.matrix_basis = b.matrix_local.inverted() @ Matrix.Translation(Vector((g.x, b.head_local.y, b.head_local.z)) + Vector(v['vt']) / ty) @ Matrix.Rotation(math.radians(v.get('xoay', 0)), 4, 'Z') @ Matrix.Scale(v.get('ti_le', 1) / ty, 4); c = e.constraints.new('COPY_TRANSFORMS'); c.target = m
    return e, giu
KHO = {}
for v in K.get('vat', []):
    e, g = nap(v); print('NAP', v['ma'], len(g), 'vật')
for q in K.get('canh_vat', []):   # vật có sẵn trong bối cảnh được phép chuyển động: ten, tam (tâm xoay), bay, an_hien, dong
    L = [o for o in sc.objects if any(x in o.name for x in q['ten'])]; print('CANH_VAT', q['ten'], len(L))
    if 'bay' in q:
        t = Vector(q.get('tam', (0, 0, 0))); m = bpy.data.objects.new('truc_' + q['ten'][0], None); sc.collection.objects.link(m); m.location = t; bpy.context.view_layer.update()
        for o in L:
            if o.parent in L: continue
            w = o.matrix_world.copy(); o.parent = m; o.matrix_parent_inverse = m.matrix_world.inverted(); o.matrix_world = w
        bay(m, q['bay'], t)
    if 'an_hien' in q: an_hien(L, q['an_hien'])
    for o in L: o['dong'] = q.get('dong', 0)
if K.get('rieng'):   # đồ dựng riêng của phim: phim/phim-XX/rieng.py, mỗi mục [tên hàm, {tham số}]
    import importlib.util; sp = importlib.util.spec_from_file_location('rieng', K.get('tep_rieng', 'phim/phim-01/rieng.py')); RG = importlib.util.module_from_spec(sp); sp.loader.exec_module(RG); RG.n, RG.bay, RG.an_hien, RG.KHO, RG.nap = n, bay, an_hien, KHO, nap
    for ten, ts in K['rieng']: getattr(RG, ten)(**ts); print('RIENG', ten)
bpy.context.view_layer.update()
C = bpy.data.cameras.new('cam_phim'); cam = bpy.data.objects.new('cam_phim', C); sc.collection.objects.link(cam); sc.camera = cam
M = K['may']; C.lens = M.get('lens', 35); C.clip_start = .05; C.clip_end = 5000; q = None
muot = lambda t: t * t * (3 - 2 * t)
for f in range(1, n + 1):
    t = (f - 1) / max(n - 1, 1); t = muot(t) if M.get('em', True) else t
    p = Vector(M['tu']).lerp(Vector(M.get('den', M['tu'])), t); d = Vector(M['nhin_tu']).lerp(Vector(M.get('nhin_den', M['nhin_tu'])), t)
    z = (d - p).to_track_quat('-Z', 'Y').to_euler('XYZ', q) if q else (d - p).to_track_quat('-Z', 'Y').to_euler()
    q = z; cam.location = p; cam.rotation_euler = z; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    if 'lens_den' in M: C.lens = M.get('lens', 35) + (M['lens_den'] - M.get('lens', 35)) * t; C.keyframe_insert('lens', frame=f)
for l in K.get('den', []):
    L = bpy.data.lights.new('den_phim', l.get('loai', 'AREA')); L.energy = l['w']; L.color = l.get('mau', [1, 1, 1]); o = bpy.data.objects.new(l.get('ten', 'den_phim'), L); sc.collection.objects.link(o); o.location = l['vt']
    if L.type == 'AREA': L.size = l.get('co', 1)
    if L.type == 'SPOT': L.spot_size = math.radians(l.get('goc', 60)); L.spot_blend = .6; L.shadow_soft_size = l.get('co', .1)
    o.rotation_euler = (Vector(l.get('nhin', [0, 0, 0])) - o.location).to_track_quat('-Z', 'Y').to_euler()
for m in bpy.data.materials:  # đèn pha Trâu Sắt luôn vàng ấm; he_sang chỉnh vật liệu tự sáng theo tên
    for x in (m.node_tree.nodes if m.node_tree else []):
        if x.type not in ('EMISSION', 'BSDF_PRINCIPLED'): continue
        s, c = (x.inputs[1], x.inputs[0]) if x.type == 'EMISSION' else (x.inputs['Emission Strength'], x.inputs['Emission Color'])
        if 'mat_den_pha' in m.name:
            for l in list(s.links): m.node_tree.links.remove(l)
            s.default_value = K.get('pha', 1.4); c.default_value = (1, .42, .1, 1)
        for ten, he in K.get('he_sang', {}).items():
            if ten in m.name and not s.is_linked: s.default_value *= he
sc.frame_set(1); bpy.context.view_layer.update()
for ten, he in K.get('den_goc', {}).items():
    for o in sc.objects:
        if o.type == 'LIGHT' and ten in o.name:
            w = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.energy; o.data.driver_remove('energy'); o.data.energy = w * he
for ten, V in K.get('den_khoa', {}).items():   # đèn đổi sáng theo khung: tên → [[khung, hệ số]]
    for o in sc.objects:
        if o.type == 'LIGHT' and ten in o.name:
            w = o.data.energy; o.data.driver_remove('energy')
            for f, h in V: o.data.energy = w * h; o.data.keyframe_insert('energy', frame=f)
for ten, V in K.get('sang_khoa', {}).items():   # vật liệu tự sáng đổi theo khung
    for m in bpy.data.materials:
        for x in (m.node_tree.nodes if m.node_tree and ten in m.name else []):
            i = x.inputs[1] if x.type == 'EMISSION' else x.inputs['Emission Strength'] if x.type == 'BSDF_PRINCIPLED' else None
            if i and not i.is_linked:
                w = i.default_value
                for f, h in V: i.default_value = w * h; i.keyframe_insert('default_value', frame=f)
if 'expo' in K: sc.view_settings.exposure = K['expo']
if 'troi' in K and sc.world and sc.world.node_tree:
    for x in sc.world.node_tree.nodes:
        if x.type == 'BACKGROUND': x.inputs[1].default_value *= K['troi']
import nhe; m_ = K['may']; nhe.nhe(K.get('giu_noi', min(math.dist(m_['tu'], m_['nhin_tu']), math.dist(m_['den'], m_['nhin_den'])) < 1.))   # cận cảnh dưới 1 m giữ đủ nổi khối
bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=False); print('XEP', round(time.time() - t0, 1), 'giây', n, 'khung')
if len(A) > 2:
    c = sc.cycles; r.engine = 'CYCLES'; c.device = 'CPU'; c.samples = int(os.environ.get('SPP', 6)); c.use_denoising = True; c.max_bounces = 3; r.use_compositing = False; r.resolution_x, r.resolution_y, r.resolution_percentage = *map(int, os.environ.get('CO', '640x360').split('x')), 100; r.use_persistent_data = True
    for i, f in enumerate(K.get('phac') or (1, n)):
        sc.frame_set(f); r.filepath = A[2].replace('.png', f'_{i}.png'); a = time.time(); bpy.ops.render.render(write_still=True); print('PHAC', f, round(time.time() - a, 1))
