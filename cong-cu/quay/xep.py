"""Xếp một cảnh quay từ tờ khai JSON, lưu thành .blend tạm cho moc.py và lop.py, kèm ảnh phác.
blender -b --factory-startup -P xep.py -- to_khai.json ra.blend [phac.png]
Vật động (người, xe chạy) mang thuộc tính 'dong' = 1; còn lại là tĩnh."""
import bpy, sys, json, glob, os, math, time
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; K = json.load(open(A[0])); t0 = time.time(); GOC = os.getcwd()
def tim(ma, cap='v2'): return glob.glob(f'{GOC}/tai-san/{ma.split("-")[0]}/{ma}-*/{cap}/{ma}.blend')[0]
bpy.ops.wm.open_mainfile(filepath=tim(K['canh'])); sc = bpy.context.scene; r = sc.render
fps = K.get('fps', 24); n = round(K['giay'] * fps); sc.frame_start, sc.frame_end, r.fps = 1, n, fps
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
    with bpy.data.libraries.load(tim(ma, v.get('cap', 'v2')), link=False) as (a, b): b.objects = list(a.objects)
    moi = [o for o in b.objects if o]; giu = []
    for o in moi:
        if o.type in ('LIGHT', 'CAMERA') or any(x in o.name for x in BO) or o.name.split('.')[0] in ('box', 'nen', 'san', 'phong') or any(x in o.name for x in v.get('bo', [])): bpy.data.objects.remove(o, do_unlink=True)
        else: giu.append(o)
    e = bpy.data.objects.new('dat_' + v.get('ten', ma), None); sc.collection.objects.link(e); T = set(giu)
    for o in giu:
        sc.collection.objects.link(o)
        if o.parent not in T: o.parent = e
        o['dong'] = 1 if v.get('dong') else 0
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
    if e.animation_data and v.get('deu', True):
        for c in e.animation_data.action.fcurves:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    return e, giu
for v in K.get('vat', []):
    e, g = nap(v); print('NAP', v['ma'], len(g), 'vật')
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
    L = bpy.data.lights.new('den_phim', l.get('loai', 'AREA')); L.energy = l['w']; L.color = l.get('mau', [1, 1, 1]); o = bpy.data.objects.new('den_phim', L); sc.collection.objects.link(o); o.location = l['vt']
    if L.type == 'AREA': L.size = l.get('co', 1)
    if L.type == 'SPOT': L.spot_size = math.radians(l.get('goc', 60)); L.spot_blend = .6; L.shadow_soft_size = l.get('co', .1)
    o.rotation_euler = (Vector(l.get('nhin', [0, 0, 0])) - o.location).to_track_quat('-Z', 'Y').to_euler()
for m in bpy.data.materials:  # đèn pha Trâu Sắt luôn vàng ấm; he_sang chỉnh vật liệu tự sáng theo tên
    for x in (m.node_tree.nodes if m.node_tree else []):
        if x.type not in ('EMISSION', 'BSDF_PRINCIPLED'): continue
        s, c = (x.inputs[1], x.inputs[0]) if x.type == 'EMISSION' else (x.inputs['Emission Strength'], x.inputs['Emission Color'])
        if 'mat_den_pha' in m.name:
            for l in list(s.links): m.node_tree.links.remove(l)
            s.default_value = K.get('pha', 4); c.default_value = (1, .42, .1, 1)
        for ten, he in K.get('he_sang', {}).items():
            if ten in m.name and not s.is_linked: s.default_value *= he
for ten, he in K.get('den_goc', {}).items():
    for o in sc.objects:
        if o.type == 'LIGHT' and ten in o.name: o.data.energy *= he
if 'expo' in K: sc.view_settings.exposure = K['expo']
if 'troi' in K and sc.world and sc.world.node_tree:
    for x in sc.world.node_tree.nodes:
        if x.type == 'BACKGROUND': x.inputs[1].default_value *= K['troi']
bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=False); print('XEP', round(time.time() - t0, 1), 'giây', n, 'khung')
if len(A) > 2:
    c = sc.cycles; r.engine = 'CYCLES'; c.device = 'CPU'; c.samples = 6; c.use_denoising = True; c.max_bounces = 3; r.use_compositing = False; r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100; r.use_persistent_data = True
    for i, f in enumerate((1, n)):
        sc.frame_set(f); r.filepath = A[2].replace('.png', f'_{i}.png'); a = time.time(); bpy.ops.render.render(write_still=True); print('PHAC', f, round(time.time() - a, 1))
