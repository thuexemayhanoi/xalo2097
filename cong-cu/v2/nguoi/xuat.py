"""Phòng chụp, ảnh nghiệm thu, clip và ghi file cho nhân vật V2."""
import re, os, shutil, subprocess, tempfile, time, resource
from nen_ng import *
from nen_ng import _nut
from bieu_cam import BIEU_CAM, KHAU_HINH, doc

class Phong:
    """Nền xám trung tính, ba đèn cố định; các vật tên NG_nen_* chỉ để chụp."""
    def __init__(s, N, cao=1.75):
        s.N, s.sc = N, N.sc; sc = s.sc; s.cao = cao; sc.cycles.sample_clamp_direct = 5; sc.cycles.sample_clamp_indirect = 2; s.den = []; w = bpy.data.worlds.new('NG_nen_troi'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.30, .33, .37, 1); bg.inputs[1].default_value = .42
        V, F = [], []; n = 20; pf = [(-8, 0)] + [(2.2 + 1.6 * math.sin(i / n * math.pi / 2), 1.6 - 1.6 * math.cos(i / n * math.pi / 2)) for i in range(n + 1)] + [(3.8, 7)]
        for y, z in pf: V += [(-14, y, z), (14, y, z)]
        for i in range(len(pf) - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        me = bpy.data.meshes.new('NG_nen_phong'); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; m = bpy.data.materials.new('NG_nen_xam'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.17, .185, .20, 1); b.inputs['Roughness'].default_value = .8; me.materials.append(m); s.san = bpy.data.objects.new('NG_nen_phong', me); sc.collection.objects.link(s.san)
        r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.resolution_percentage = 100; r.fps = 24; r.threads_mode = 'AUTO'; bpy.context.scene.cycles_curves.shape = 'RIBBONS'
        s.cam = bpy.data.objects.new('NG_nen_may_quay', bpy.data.cameras.new('NG_nen_may_quay')); sc.collection.objects.link(s.cam); sc.camera = s.cam; s.tm = {}
    def sang(s, p, co, manh=1.0):
        """Đèn theo cỡ khung: co là nửa chiều cao vùng nhìn."""
        for o in s.den: d = o.data; bpy.data.objects.remove(o); bpy.data.lights.remove(d)
        s.den = []; k = co * co
        for ten, e, v, z, c in (('chinh', 150, (-2.0, -2.5, 2.1), 1.5, (1, .90, .80)), ('phu', 48, (2.5, -2.0, .8), 2.0, (.70, .83, 1)), ('vien', 170, (1.5, 2.3, 2.2), 1.0, (1, .80, .60)), ('vien_lanh', 70, (-2.2, 1.8, 1.5), 1.0, (.62, .80, 1))) + ((('hat_vanh', 62 * s.N.vanh, (-.7, -2.4, -1.5) if co < .5 else (-.5, -2.6, .1), 1.6, (1, .93, .85)),) if getattr(s.N, 'vanh', 0) else ()): d = bpy.data.lights.new('NG_nen_' + ten, 'AREA'); d.energy = e * k * manh; d.size = z * co; d.color = c; o = bpy.data.objects.new(d.name, d); s.sc.collection.objects.link(o); o.location = Vector(p) + Vector(v) * co; o.rotation_euler = (Vector(p) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.den.append(o)
    def ngam(s, p, xa, az, el, lens, f=0):
        s.san.rotation_euler.z = R(az); s.san.location = (p[0], p[1], 0)
        a, e = R(az), R(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); s.cam.location = Vector(p) + d * xa; s.cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.cam.data.lens = lens; s.cam.data.dof.use_dof = f > 0; s.cam.data.dof.focus_distance = xa; s.cam.data.dof.aperture_fstop = f or 8
    def chup(s, f, w, h, spp): t = time.monotonic(); r = s.sc.render; r.resolution_x, r.resolution_y = w, h; s.sc.cycles.samples = spp; r.filepath = str(f); bpy.ops.render.render(write_still=True); s.tm[Path(f).name] = round(time.monotonic() - t, 1)
    def dau(s): bpy.context.view_layer.update(); return s.N.diem('head') + Vector((0, -.045, .040)) * s.N.rig.scale.x
    def mat_(s, az=9, el=2, xa=.98, lens=85, f=0, manh=1.0): p = s.dau(); s.sang(p, .30, manh); s.ngam(p, xa, az, el, lens, f)
    def than(s, az=-24, el=5, lens=60, manh=1.0, xa=None): p = Vector((s.N.rig.location.x, s.N.rig.location.y, s.cao * .515)); s.sang(p, 1.0, manh); s.ngam(p, xa or s.cao * (2.05 if s.sc.render.resolution_y > s.sc.render.resolution_x else 3.55) * lens / 60, az, el, lens)
def ghep(fs, out, cot, nhan=None, co=None):
    from PIL import Image, ImageDraw, ImageFont
def ghep_ff(fs, out, cot, q=3):
    """Ghép ảnh thành bảng bằng FFmpeg (Python của Blender không có Pillow)."""
    t = Path(tempfile.mkdtemp()); [shutil.copy(f, t / f'{i:03d}.png') for i, f in enumerate(fs)]; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(t / '%03d.png'), '-vf', f'tile={cot}x{math.ceil(len(fs) / cot)}:padding=6:margin=6:color=0x20242a', '-frames:v', '1', '-q:v', str(q), str(out)], check=True); shutil.rmtree(t)
def nhe_anh(tran=2048, q=94):
    """Thu ảnh lớn và gói lại dạng JPEG để file nhẹ dưới 50 MB."""
    t = Path(tempfile.mkdtemp())
    for i, im in enumerate(list(bpy.data.images)):
        if im.source != 'FILE' or not im.users or not im.size[0]: continue
        cs = im.colorspace_settings.name; a = im.channels == 4 and im.depth in (32, 64); w, h = im.size
        if a and any(x in im.name.lower() for x in ('hair', 'short', 'bob', 'long', 'brow', 'lash', 'pony', 'braid', 'eye')):
            if not im.packed_file: im.pack()   # ảnh có độ trong suốt: giữ PNG, vẫn phải gói để mở được ở máy khác
            continue
        if max(w, h) > tran: im.scale(w * tran // max(w, h), h * tran // max(w, h))
        f = t / f'{i}.jpg'; im.file_format = 'JPEG'; im.save(filepath=str(f), quality=q); im.filepath = str(f); im.source = 'FILE'; im.reload(); im.colorspace_settings.name = cs; im.pack(); im.filepath = '//' + im.name.split('.')[0] + '.jpg'
    shutil.rmtree(t); ho = [im.name for im in bpy.data.images if im.source == 'FILE' and im.users and im.size[0] and not im.packed_file]; assert not ho, ('ảnh chưa gói', ho)

THOAI = 'Trâu Sắt ơi, mình về nhà thôi. Còn xăng, còn đường, thì còn đi được.'
def ghe(P):
    """Thùng gỗ làm ghế thử dáng ngồi, chỉ để chụp."""
    from nen import Luoi
    L = Luoi(); L.box((0, .47, .225), (.52, .42, .45), .012, 2, None, 0); [L.box((0, .47 + e * .213, z), (.54, .016, .10), .004, 1, None, 1) for e in (-1, 1) for z in (.07, .225, .38)]; me = bpy.data.meshes.new('NG_nen_ghe'); me.from_pydata([tuple(v) for v in L.v], [], L.f); me.polygons.foreach_set('material_index', L.k)
    for c in ((.24, .15, .085), (.33, .215, .125)): m = bpy.data.materials.new('NG_nen_go'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .8; me.materials.append(m)
    o = bpy.data.objects.new('NG_nen_ghe', me); P.sc.collection.objects.link(o); return o
def phim(tmp, out, r=12): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(r), '-i', str(tmp / '%04d.png'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '24', str(out)], check=True)
def do_truot(N, ik, f0, n):
    """Đo trượt chân: quãng dời của điểm tì trong lúc bàn chân chạm đất."""
    sc = N.sc; tr = 0.; ch = 0.; cu = {}
    for f in range(f0, f0 + n + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        for sd in 'LR':
            p = N.rig.matrix_world @ N.rig.pose.bones['toe2-1.' + sd].head; e = ik.E[sd][0].matrix_world.translation; a = N.rig.matrix_world @ N.rig.pose.bones['foot.' + sd].head; ch = max(ch, (a - e).length)
            if sd in cu and cu[sd][1] < .035 and p.z < .035: tr = max(tr, math.hypot(p.x - cu[sd][0].x, p.y - cu[sd][0].y)) if abs(cu[sd][1] - p.z) < .004 else tr
            cu[sd] = (p.copy(), p.z)
    return round(tr * 1000, 2), round(ch * 1000, 2)

def mu_toc(N, tran=760):
    """Khối tóc thấp cho bản nhẹ: bọc các sợi tóc bằng khối đặc rồi giảm mặt, gắn vào đầu."""
    X = []
    for o in N.rig.children_recursive:
        if o.type == 'CURVES' and 'toc' in o.name and not o.hide_render: a = np.empty(len(o.data.points) * 3, np.float32); o.data.position_data.foreach_get('vector', a); X.append(a.reshape(-1, 3))
    if not X: return None
    X = np.concatenate(X); X = X[np.random.default_rng(1).choice(len(X), min(len(X), 45000), replace=False)]; me = bpy.data.meshes.new('NG_tam_toc'); me.from_pydata([Vector(p) for p in X], [], []); q = bpy.data.objects.new('NG_tam_toc', me); N.sc.collection.objects.link(q); g = bpy.data.node_groups.new('NG_boc_toc', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = g.nodes; k = g.links
    a, b, c, d, e = n.new('NodeGroupInput'), n.new('GeometryNodeMeshToPoints'), n.new('GeometryNodePointsToVolume'), n.new('GeometryNodeVolumeToMesh'), n.new('NodeGroupOutput'); c.resolution_mode = d.resolution_mode = 'VOXEL_SIZE' if hasattr(c, 'resolution_mode') else None; c.inputs['Voxel Size'].default_value = .0034; c.inputs['Radius'].default_value = .0062; c.inputs['Density'].default_value = 1; d.inputs['Voxel Size'].default_value = .0042; d.inputs['Threshold'].default_value = .1
    k.new(a.outputs[0], b.inputs[0]); k.new(b.outputs[0], c.inputs[0]); k.new(c.outputs[0], d.inputs[0]); k.new(d.outputs[0], e.inputs[0]); m = q.modifiers.new('boc', 'NODES'); m.node_group = g; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); M2 = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data = M2; x = q.modifiers.new('min', 'SMOOTH'); x.factor = .5; x.iterations = 4; t = sum(len(p.vertices) - 2 for p in M2.polygons); x = q.modifiers.new('giam', 'DECIMATE'); x.ratio = min(1, tran / max(1, t)); bpy.context.view_layer.update(); M3 = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); q.data = M3; bpy.data.node_groups.remove(g)
    cu = next(o for o in N.rig.children_recursive if o.type == 'CURVES' and 'toc' in o.name).data.materials[0]; mau = tuple(cu.diffuse_color[:3]); mt = bpy.data.materials.new(f'{N.ma}_toc_nhe'); mt.use_nodes = True; bs = mt.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*[v * 1.15 for v in mau], 1); bs.inputs['Roughness'].default_value = .62; bs.inputs['Specular IOR Level'].default_value = .25; M3.materials.clear(); M3.materials.append(mt); print('TOC_NHE', N.ma, t, '->', sum(len(p.vertices) - 2 for p in M3.polygons), flush=True); v = q.vertex_groups.new(name='head'); v.add(range(len(M3.vertices)), 1., 'REPLACE'); return q
def ban_nhe(N, ten, tran=12000):
    """Bản nhẹ cho đám đông: gộp thân, đồ, tóc nền thành một lưới, giảm mặt, giữ trọng số xương; không cơ mặt, không tóc sợi."""
    vl = bpy.context.view_layer; L = []; tam = []
    for o in N.rig.children_recursive:
        if o.type != 'MESH' or o.hide_render or any(k in o.name for k in ('teeth', 'tongue', 'eyelashes')): continue
        tat = [m for m in o.modifiers if m.show_viewport and m.type in ('ARMATURE', 'SUBSURF')]; [setattr(m, 'show_viewport', False) for m in tat]; vl.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), preserve_all_data_layers=True, depsgraph=vl.depsgraph); [setattr(m, 'show_viewport', True) for m in tat]; q = bpy.data.objects.new('NG_tam', me); N.sc.collection.objects.link(q)
        if o.parent_type == 'BONE': g = q.vertex_groups.new(name=o.parent_bone); g.add(range(len(me.vertices)), 1.0, 'REPLACE'); me.transform(N.rig.data.bones[o.parent_bone].matrix_local @ Matrix.Translation((0, N.rig.data.bones[o.parent_bone].length, 0)) @ o.matrix_parent_inverse @ o.matrix_basis)
        else: [q.vertex_groups.new(name=g.name) for g in o.vertex_groups if g.name not in q.vertex_groups]
        L.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; vl.objects.active = L[0]; bpy.ops.object.join(); q = vl.objects.active; q.name = q.data.name = ten; n = sum(len(p.vertices) - 2 for p in q.data.polygons); m = q.modifiers.new('giam', 'DECIMATE'); m.ratio = min(1, tran / n); bpy.ops.object.modifier_apply(modifier='giam'); tc = mu_toc(N)
    if tc: bpy.ops.object.select_all(action='DESELECT'); tc.select_set(True); q.select_set(True); vl.objects.active = q; bpy.ops.object.join()
    [setattr(p, 'use_smooth', True) for p in q.data.polygons]; [q.data.attributes.remove(a) for a in [a for a in q.data.attributes if a.name in ('da_rau_',)]]
    for g in [g for g in q.vertex_groups if g.name not in N.rig.data.bones]: q.vertex_groups.remove(g)
    for sl in q.material_slots:   # lưới thưa làm độ cong nhảy loạn: bỏ lớp bạc màu theo gờ
        if not sl.material or not sl.material.use_nodes: continue
        m = sl.material = sl.material.copy(); L_ = m.node_tree.links
        for l in [l for l in L_ if l.from_socket.name == 'Pointiness']: t = l.to_socket; L_.remove(l); t.default_value = .5
    q.parent = N.rig; a = q.modifiers.new('xuong', 'ARMATURE'); a.object = N.rig; q.hide_render = q.hide_viewport = True; return sum(len(p.vertices) - 2 for p in q.data.polygons), q
def bang_bo_che(ten):
    """Bảng 15 biểu cảm khi bỏ món che mặt (tên chứa `ten`), để kiểm miệng và má."""
    def lam(P, out):
        an = [o for o in P.N.rig.children_recursive if ten in o.name and not o.hide_render]; T = Path(tempfile.mkdtemp()); fs = []; [setattr(o, 'hide_render', True) for o in an]
        for t, bc in BIEU_CAM.items(): P.N.mat(bc); P.mat_(az=9); P.chup(T / f'{t}.png', 300, 325, 8); fs.append(T / f'{t}.png')
        P.N.mat({}); [setattr(o, 'hide_render', False) for o in an]; ghep_ff(fs, out / 'bieu-cam-15-bo-mat-na.jpg', 5); shutil.rmtree(T)
    return lam
def giao(N, d, mac=None, bo=(('Trang phục chính', 1),), spec=None, dien=None, thoai=THOAI, cao=1.74, xem=False, note=None, bo_goc=1, anh_mat=9, nhe=False, them_anh=None, net=None):
    """Xuất đủ bộ V2 cho một nhân vật hoặc một nhóm biến thể vào thư mục v2/."""
    import chuyen_dong as CD
    Ls = N if isinstance(N, list) else [N]; N = Ls[0]; nh = len(Ls) > 1; ma = N.ma[:9]; out = d / 'v2'; out.mkdir(exist_ok=True); [khoa_hoa_van(q) for q in Ls]; t0 = time.monotonic(); sc = N.sc; P = Phong(N, cao); T = Path(tempfile.mkdtemp()); mac = mac or (lambda i: None); mac(bo_goc); xg = sum(q.rig.location.x for q in Ls) / len(Ls); CAO = []; bpy.context.view_layer.update()
    for q in Ls:
        lo, hi = 1e9, -1e9; dg = bpy.context.evaluated_depsgraph_get()
        for o in q.rig.children_recursive:
            if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg).data; a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', a); a = a.reshape(-1, 3); mw = np.array(o.matrix_world); z = a @ mw[2, :3] + mw[2, 3]; lo, hi = min(lo, z.min()), max(hi, z.max())
        CAO.append(round(float(hi - lo), 3))
    cao = P.cao = max(CAO); cr = (640, 540) if nh else (960, 540); rs = lambda w, h: (setattr(sc.render, 'resolution_x', w), setattr(sc.render, 'resolution_y', h))
    if net: [q.mat(BIEU_CAM[net]) for q in Ls]   # nét mặt thường ngày của nhân vật trong ảnh giới thiệu
    if nh: p = Vector((xg, 0, cao * .53)); P.sang(p, 1.25); P.ngam(p, cao * 2.55, -14, 4, 50); P.chup(out / 'preview.png', 960, 640, 18)
    else: p = Vector((0, -.02, cao * .80)); P.sang(p, .62); P.ngam(p, 2.55, -22, 3, 62, 5.6); P.chup(out / 'preview.png', 960, 540, 18)
    fs = []
    for i, q in enumerate(Ls): P.N = q; P.mat_(az=anh_mat if not nh else (12, -14, 18, -10)[i % 4], xa=1.02, f=9); f = T / f'cm{i}.png'; P.chup(f, *((800, 800) if not nh else (560, 560)), 20); fs.append(f)
    ghep_ff(fs, out / 'can-mat.png', len(fs)) if nh else shutil.copy(fs[0], out / 'can-mat.png'); P.N = N; fs = []
    for i in range(8):
        if nh: p = Vector((xg, 0, cao * .515)); P.sang(p, 1.25); P.ngam(p, cao * 2.75, 45 * i, 4, 60); P.chup(T / f'x{i}.png', 560, 470, 9)
        else: rs(360, 600); P.than(az=45 * i, el=4); P.chup(T / f'x{i}.png', 360, 600, 9)
        fs.append(T / f'x{i}.png')
    ghep_ff(fs, out / 'xoay-8-goc.jpg', 4); fs = []
    if len(bo) > 1:
        for i, (ten, k) in enumerate(bo): mac(k); rs(400, 660); P.than(az=-22 if i % 2 else 22); P.chup(T / f'b{i}.png', 400, 660, 10); fs.append(T / f'b{i}.png')
        ghep_ff(fs, out / 'trang-phuc.jpg', len(bo)); mac(bo_goc); fs = []
    if net: [q.mat({}) for q in Ls]
    if them_anh: them_anh(P, out)
    for i, q in enumerate(Ls):   # mỗi người trong nhóm một bảng 15 biểu cảm
        P.N = q; fs = []
        for t, bc in BIEU_CAM.items(): q.mat(bc); P.mat_(az=9); f = T / f'm{i}{t}.png'; P.chup(f, *((360, 390) if not nh else (250, 270)), 9 if not nh else 7); fs.append(f)
        q.mat({}); ghep_ff(fs, out / ('bieu-cam-15.jpg' if not nh else f'bieu-cam-15-ban-{i + 1}.jpg'), 5)
    P.N = N; fs = []
    for t in KHAU_HINH:
        if t == 'nghi': continue
        N.mat(KHAU_HINH[t]); P.mat_(az=9, xa=.62); P.chup(T / f'k{t}.png', 280, 280, 7); fs.append(T / f'k{t}.png')
    ghep_ff(fs, out / 'khau-hinh.jpg', 8); N.mat({})
    dien = dien or [(0, 'binh_thuong', 1, .1), (.6, 'mim_cuoi', 1, .5), (1.5, 'cuoi_lon', .9, .3), (2.5, 'ngac_nhien', 1, .16), (3.3, 'so', 1, .25), (4.2, 'buon', 1, .6), (5.1, 'quyet_tam', 1, .45), (5.7, 'binh_thuong', 1, .4), (9.3, 'mim_cuoi', .9, .4)]; TR, CH, IK = [], [], []
    for i, q in enumerate(Ls):
        CD.dien_mat(q, 1, 10, dien, [(5.95, thoai)] if thoai else (), seed=1 + i); ik = CD.ChanIK(q); IK.append(ik); CD.dang_dung(q, 240); y0 = q.rig.location.copy(); q.rig.keyframe_insert('location', frame=240)
        for b in q.rig.pose.bones:
            if b.name.startswith(('spine', 'neck', 'head', 'clavicle', 'upperarm', 'lowerarm', 'wrist', 'toe', 'root')): b.rotation_mode = 'QUATERNION'; b.keyframe_insert('rotation_quaternion', frame=1); b.keyframe_insert('rotation_quaternion', frame=240)
        r = q.rig.pose.bones['root']; [r.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion') for f in (1, 240)]; ik.bat(0, 1); ik.bat(0, 240); ik.bat(1, 261); q.rig.location = y0; CD.di(q, ik, 261, 52, nhip=(26, 28, 27)[i % 3], sai=(.60, .54, .57)[i % 3] * CAO[i] / 1.78, tay=(1., .8, .9)[i % 3]); q.rig.location = y0; q.rig.keyframe_insert('location', frame=331)
        for sd in 'LR': ik.dat(sd, (0, 0, 0), 0, 331)
        CD.dang_dung(q, 330); CD.ngoi(q, ik, 331, 60, cao=getattr(q, 'cao_ghe', .45), lui=.36 * getattr(q, 'cao_ghe', .45) / .45, kieu=i + int(re.sub(r'\D', '', ma)[-3:] or 1) - 1)
        for c in [c for x in (q.rig, ik.E['L'][0], ik.E['R'][0]) for c in x.animation_data.action.fcurves] + list(q.body.data.shape_keys.animation_data.action.fcurves):
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
        if getattr(q, 'run', 0):   # tay run: nhiễu nhỏ, nhanh trên cổ tay và ngón
            for c in q.rig.animation_data.action.fcurves:
                if any(f'"{b}' in c.data_path for b in ('wrist.', 'finger2-1.', 'finger3-1.', 'finger4-1.', 'lowerarm02.')) and c.array_index: m = c.modifiers.new('NOISE'); m.scale = 3.2; m.strength = .055 * q.run; m.phase = __import__('zlib').crc32(c.data_path.encode()) % 97 + c.array_index * 7; m.depth = 1
            q.rig['run_tay'] = q.run
        sc.frame_set(1); a, b = do_truot(q, ik, 261, 52); TR.append(a); CH.append(b)
    sc.frame_start, sc.frame_end = 1, 391; [sc.timeline_markers.new(t, frame=f) for t, f in (('bieu_cam_10s', 1), ('di_bo', 261), ('ngoi_xuong', 331))]; sc.frame_set(1); tr, ch = max(TR), max(CH)
    if xem != 'tinh':
        q = T / 'mat'; q.mkdir(); w = 480
        for i, f in enumerate(range(1, 241, 2)): sc.frame_set(f); (P.mat_(az=10, xa=1.18) if i == 0 else None); P.chup(q / f'{i:04d}.png', w, w, 7)
        phim(q, out / 'bieu-cam-10s.mp4'); q = T / 'di'; q.mkdir(); i = 0; W, Hh, xa, le = (720, 440, 6.0, -52) if nh else (560, 480, 4.6, -58)
        for f in range(261, 313, 2): sc.frame_set(f); y = N.rig.location.y; p = Vector((xg, y, cao * .52)); P.sang(p, 1.0 if not nh else 1.3); P.ngam(p, xa, le, 5, 52); P.san.location = (0, 0, 0); P.chup(q / f'{i:04d}.png', W, Hh, 6); i += 1
        gs = [ghe(P) for _ in Ls]
        for g, k in zip(gs, Ls): g.location.x = k.rig.location.x; g.location.y = 0; h_ = getattr(k, 'cao_ghe', .45) / .45; g.scale = (.92, h_, h_)
        for f in list(range(331, 392, 2)) + [391] * 5: sc.frame_set(f); p = Vector((xg, .1, cao * .45)); (P.sang(p, 1.0 if not nh else 1.3), P.ngam(p, xa * .96, -48 if not nh else -30, 6, 52)) if f == 331 else None; (P.chup(q / f'{i:04d}.png', W, Hh, 6) if f < 391 or not (q / 'cuoi').exists() else shutil.copy(q / f'{i - 1:04d}.png', q / f'{i:04d}.png')); (q / 'cuoi').touch() if f == 391 else None; i += 1
        phim(q, out / 'di-ngoi.mp4', 12); [setattr(g, 'hide_render', True) for g in gs]
    sc.frame_set(1); mac(bo_goc); NH = []
    if nhe:
        for i, q in enumerate(Ls):
            q.rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); n, o = ban_nhe(q, f'{ma}_nhe_{i + getattr(q, "so_dau", 1)}'); q.rig.data.pose_position = 'POSE'; NH.append((n, o)); c = bpy.data.collections.get(f'{ma}_ban_nhe' + getattr(q, 'chu_goi', '')) or bpy.data.collections.new(f'{ma}_ban_nhe' + getattr(q, 'chu_goi', ''))
            if c.name not in sc.collection.children: sc.collection.children.link(c)
            [k.objects.unlink(o) for k in list(o.users_collection)]; c.objects.link(o)
        an = [(o, o.hide_render) for q in Ls for o in q.rig.children_recursive]; [setattr(o, 'hide_render', True) for o, _ in an]; [setattr(o, 'hide_render', False) for _, o in NH]; sc.frame_set(275); p = Vector((xg, N.rig.location.y, cao * .49)); P.sang(p, 1.25); P.ngam(p, cao * 3.25, -20, 4, 50); P.chup(out / 'ban-nhe-dam-dong.png', 960, 540, 10); [setattr(o, 'hide_render', h) for o, h in an]; sc.frame_set(1)
    rs(720, 1200); P.N = N; P.than(az=-24); sc.cycles.samples = 24; sc.render.filepath = '//preview.png'
    tri = [sum(len(p.vertices) - 2 for o in q.rig.children_recursive if o.type == 'MESH' and not o.hide_render for p in o.data.polygons) for q in Ls]; SO = []
    for q, h in zip(Ls, CAO): A, B = moc_mat(q); k = q.rig.scale.x; SO.append(dict(chieu_cao_m=h, khoang_cach_mat_mm=round((A - B).length * k * 1000, 1), do_cao_mat_m=round((A.z + B.z) / 2 * k + q.rig.location.z, 3), bo_xuong=q.rig.name))
    S_ = dict(ma=ma, khoa_ngoai_hinh=spec or ([q.thong_so for q in Ls] if nh else getattr(N, 'thong_so', {})), so_do=SO if nh else SO[0], trang_phuc=[t for t, _ in bo], bieu_cam=BIEU_CAM, khau_hinh=KHAU_HINH, dong_thoi_gian=dict(bieu_cam_10s=[1, 240], di_bo=[261, 313], ngoi_xuong=[331, 391]), thoai_thu=thoai, do_dong=dict(truot_ban_chan_mm=tr, sai_khoa_co_chan_mm=ch))
    (out / 'spec.json').write_text(json.dumps(S_, ensure_ascii=False, indent=2) + '\n'); nhe_anh(1024 if nh else 2048); [setattr(m, 'use_fake_user', False) for m in bpy.data.materials]; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{ma}.blend'), compress=True); mb = (out / f'{ma}.blend').stat().st_size / 1e6
    te = sorted(p.name for p in out.iterdir() if p.suffix in ('.png', '.jpg', '.mp4', '.blend', '.json')); j = dict(ma=ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, so_ban=len(Ls), tam_giac_luoi_goc=tri if nh else tri[0], chieu_cao_m=CAO if nh else CAO[0], xuong=len(N.rig.data.bones), co_mat=len(DON_VI), bieu_cam=len(BIEU_CAM), khau_hinh=len(KHAU_HINH) - 1, trang_phuc=len(bo) if not nh else len(Ls), soi_toc=[len(q.toc.data.curves) if getattr(q, 'toc', None) else 0 for q in Ls], truot_ban_chan_mm=tr, sai_khoa_co_chan_mm=ch, blend_mb=round(mb, 1), tep=te, nguon='Nền thân, xương, da, mắt, răng, kiểu tóc và quần áo nền: MakeHuman CC0 qua công cụ MPFB2 bản 3dd4b202; tóc sợi, phụ kiện, vật liệu và chuyển động dựng bằng mã trong dự án', giay_phep='CC0 (MakeHuman) và phần tự dựng thuộc chủ dự án', cong_cu='Blender ' + bpy.app.version_string + ', Cycles CPU, OpenImageDenoise', giay_render=round(sum(P.tm.values())), tong_giay=round(time.monotonic() - t0), ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), lenh=f'MPFB_NHA=... cong-cu/v2/nguoi/chay.sh cong-cu/v2/nguoi/chay_ng.py {ma}')
    if NH: j['ban_nhe_tam_giac'] = [n for n, _ in NH]
    if note: j['ghi_chu'] = note
    j['seed'] = sum(map(ord, ma)); j['seed_ghi_chu'] = 'Hạt giống lấy từ mã; các hạt riêng của vải, tóc, dáng đi là số cố định trong script'
    (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n'); shutil.rmtree(T); print('V2_NG', ma, 'cao', CAO, 'tam giác', tri, 'nhẹ', [n for n, _ in NH], 'trượt', TR, 'khoá', CH, 'MB', j['blend_mb'], 'giây', j['tong_giay'], flush=True)
