"""Phòng chụp, ảnh nghiệm thu, clip và ghi file cho nhân vật V2."""
import os, shutil, subprocess, tempfile, time, resource
from nen_ng import *
from nen_ng import _nut
from bieu_cam import BIEU_CAM, KHAU_HINH, doc

class Phong:
    """Nền xám trung tính, ba đèn cố định; các vật tên NG_nen_* chỉ để chụp."""
    def __init__(s, N, cao=1.75):
        s.N, s.sc = N, N.sc; sc = s.sc; s.cao = cao; s.den = []; w = bpy.data.worlds.new('NG_nen_troi'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.30, .33, .37, 1); bg.inputs[1].default_value = .42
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
        for ten, e, v, z, c in (('chinh', 150, (-2.0, -2.5, 2.1), 1.5, (1, .90, .80)), ('phu', 48, (2.5, -2.0, .8), 2.0, (.70, .83, 1)), ('vien', 170, (1.5, 2.3, 2.2), 1.0, (1, .80, .60)), ('vien_lanh', 70, (-2.2, 1.8, 1.5), 1.0, (.62, .80, 1))): d = bpy.data.lights.new('NG_nen_' + ten, 'AREA'); d.energy = e * k * manh; d.size = z * co; d.color = c; o = bpy.data.objects.new(d.name, d); s.sc.collection.objects.link(o); o.location = Vector(p) + Vector(v) * co; o.rotation_euler = (Vector(p) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.den.append(o)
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
        if a and any(x in im.name.lower() for x in ('hair', 'short', 'bob', 'long', 'brow', 'lash', 'pony', 'braid', 'eye')): continue
        if max(w, h) > tran: im.scale(w * tran // max(w, h), h * tran // max(w, h))
        f = t / f'{i}.jpg'; im.file_format = 'JPEG'; im.save(filepath=str(f), quality=q); im.filepath = str(f); im.source = 'FILE'; im.reload(); im.colorspace_settings.name = cs; im.pack(); im.filepath = '//' + im.name.split('.')[0] + '.jpg'
    shutil.rmtree(t)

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

def giao(N, d, mac=None, bo=(('Trang phục chính', 1),), spec=None, dien=None, thoai=THOAI, cao=1.74, xem=False, note=None, bo_goc=1, anh_mat=9):
    """Xuất đủ bộ V2 cho một nhân vật vào thư mục v2/."""
    import chuyen_dong as CD
    out = d / 'v2'; out.mkdir(exist_ok=True); khoa_hoa_van(N); t0 = time.monotonic(); sc = N.sc; P = Phong(N, cao); T = Path(tempfile.mkdtemp()); mac = mac or (lambda i: None); mac(bo_goc)
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3); dg = bpy.context.evaluated_depsgraph_get()
    for o in N.rig.children_recursive:
        if o.type == 'MESH' and not o.hide_render:
            for v in o.evaluated_get(dg).data.vertices: p = o.matrix_world @ v.co; lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    cao = P.cao = hi.z
    p = Vector((0, -.02, cao * .80)); P.sang(p, .62); P.ngam(p, 2.55, -22, 3, 62, 5.6); P.chup(out / 'preview.png', 960, 540, 18); P.mat_(az=anh_mat, xa=1.02, f=9); P.chup(out / 'can-mat.png', 800, 800, 20)
    fs = []
    for i in range(8): sc.render.resolution_x, sc.render.resolution_y = 360, 600; P.than(az=45 * i, el=4); P.chup(T / f'x{i}.png', 360, 600, 9); fs.append(T / f'x{i}.png')
    ghep_ff(fs, out / 'xoay-8-goc.jpg', 4); fs = []
    if len(bo) > 1:
        for i, (ten, k) in enumerate(bo): mac(k); sc.render.resolution_x, sc.render.resolution_y = 400, 660; P.than(az=-22 if i % 2 else 22); P.chup(T / f'b{i}.png', 400, 660, 10); fs.append(T / f'b{i}.png')
        ghep_ff(fs, out / 'trang-phuc.jpg', len(bo)); mac(bo_goc); fs = []
    for t, bc in BIEU_CAM.items(): N.mat(bc); P.mat_(az=9); P.chup(T / f'm{t}.png', 360, 390, 9); fs.append(T / f'm{t}.png')
    ghep_ff(fs, out / 'bieu-cam-15.jpg', 5); fs = []
    for t in KHAU_HINH:
        if t == 'nghi': continue
        N.mat(KHAU_HINH[t]); P.mat_(az=9, xa=.62); P.chup(T / f'k{t}.png', 280, 280, 7); fs.append(T / f'k{t}.png')
    ghep_ff(fs, out / 'khau-hinh.jpg', 8); N.mat({})
    dien = dien or [(0, 'binh_thuong', 1, .1), (.6, 'mim_cuoi', 1, .5), (1.5, 'cuoi_lon', .9, .3), (2.5, 'ngac_nhien', 1, .16), (3.3, 'so', 1, .25), (4.2, 'buon', 1, .6), (5.1, 'quyet_tam', 1, .45), (5.7, 'binh_thuong', 1, .4), (9.3, 'mim_cuoi', .9, .4)]
    CD.dien_mat(N, 1, 10, dien, [(5.95, thoai)] if thoai else ()); ik = CD.ChanIK(N); CD.dang_dung(N, 240); y0 = N.rig.location.copy(); N.rig.keyframe_insert('location', frame=240)
    for b in N.rig.pose.bones:
        if b.name not in ('root',) and (b.name.startswith(('spine', 'neck', 'head', 'clavicle', 'upperarm', 'lowerarm', 'wrist', 'toe')) or b.name == 'root'): b.rotation_mode = 'QUATERNION'; b.keyframe_insert('rotation_quaternion', frame=1); b.keyframe_insert('rotation_quaternion', frame=240)
    r = N.rig.pose.bones['root']; r.rotation_mode = 'QUATERNION'; [r.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion') for f in (1, 240)]; ik.bat(0, 1); ik.bat(0, 240); ik.bat(1, 261); N.rig.location = y0; CD.di(N, ik, 261, 52); N.rig.location = y0; N.rig.keyframe_insert('location', frame=331)
    for sd in 'LR': ik.dat(sd, (0, 0, 0), 0, 331)
    CD.dang_dung(N, 330); CD.ngoi(N, ik, 331, 60); sc.frame_start, sc.frame_end = 1, 391
    for t, f in (('bieu_cam_10s', 1), ('di_bo', 261), ('ngoi_xuong', 331)): sc.timeline_markers.new(t, frame=f)
    for c in [c for x in (N.rig, ik.E['L'][0], ik.E['R'][0]) for c in x.animation_data.action.fcurves] + list(N.body.data.shape_keys.animation_data.action.fcurves):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    sc.frame_set(1); tr, ch = do_truot(N, ik, 261, 52)
    if xem != 'tinh':
        q = T / 'mat'; q.mkdir()
        for i, f in enumerate(range(1, 241, 2)): sc.frame_set(f); (P.mat_(az=10, xa=1.18) if i == 0 else None); P.chup(q / f'{i:04d}.png', 480, 480, 7)
        phim(q, out / 'bieu-cam-10s.mp4'); q = T / 'di'; q.mkdir(); i = 0
        for f in range(261, 313, 2): sc.frame_set(f); y = N.rig.location.y; p = Vector((0, y, cao * .52)); P.sang(p, 1.0); P.ngam(p, 4.6, -58, 5, 52); P.san.location = (0, 0, 0); P.chup(q / f'{i:04d}.png', 560, 480, 6); i += 1
        g = ghe(P)
        for f in list(range(331, 392, 2)) + [391] * 5: sc.frame_set(f); p = Vector((0, .1, cao * .45)); (P.sang(p, 1.0), P.ngam(p, 4.4, -48, 6, 52)) if f == 331 else None; (P.chup(q / f'{i:04d}.png', 560, 480, 6) if f < 391 or not (q / 'cuoi').exists() else shutil.copy(q / f'{i - 1:04d}.png', q / f'{i:04d}.png')); (q / 'cuoi').touch() if f == 391 else None; i += 1
        phim(q, out / 'di-ngoi.mp4'); g.hide_render = True
    sc.frame_set(1); mac(bo_goc); P.than(az=-24); sc.render.resolution_x, sc.render.resolution_y = 720, 1200; sc.cycles.samples = 24; sc.render.filepath = '//preview.png'
    tri = sum(len(p.vertices) - 2 for o in [N.body] + list(N.rig.children) if o.type == 'MESH' and not o.hide_render for p in o.data.polygons); A, B = moc_mat(N); k = N.rig.scale.x
    S_ = dict(ma=N.ma, khoa_ngoai_hinh=spec or {}, so_do=dict(chieu_cao_m=round(hi.z - lo.z, 3), khoang_cach_mat_mm=round((A - B).length * k * 1000, 1), do_cao_mat_m=round((A.z + B.z) / 2 * k, 3)), trang_phuc=[t for t, _ in bo], bieu_cam=BIEU_CAM, khau_hinh=KHAU_HINH, dong_thoi_gian=dict(bieu_cam_10s=[1, 240], di_bo=[261, 313], ngoi_xuong=[331, 391]), thoai_thu=thoai, do_dong=dict(truot_ban_chan_mm=tr, sai_khoa_co_chan_mm=ch))
    (out / 'spec.json').write_text(json.dumps(S_, ensure_ascii=False, indent=2) + '\n'); nhe_anh(); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{N.ma}.blend'), compress=True); mb = (out / f'{N.ma}.blend').stat().st_size / 1e6
    te = sorted(p.name for p in out.iterdir() if p.suffix in ('.png', '.jpg', '.mp4', '.blend', '.json')); j = dict(ma=N.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac_luoi_goc=tri, chieu_cao_m=S_['so_do']['chieu_cao_m'], xuong=len(N.rig.data.bones), co_mat=len(DON_VI), bieu_cam=len(BIEU_CAM), khau_hinh=len(KHAU_HINH) - 1, trang_phuc=len(bo), soi_toc=len(N.toc.data.curves) if getattr(N, 'toc', None) else 0, truot_ban_chan_mm=tr, sai_khoa_co_chan_mm=ch, blend_mb=round(mb, 1), tep=te, nguon='Nền thân, xương, da, mắt, răng, kiểu tóc và quần áo nền: MakeHuman CC0 qua công cụ MPFB2 bản 3dd4b202; tóc sợi, găng, khăn, kính, dây lưng, vật liệu và chuyển động dựng bằng mã trong dự án', giay_phep='CC0 (MakeHuman) và phần tự dựng thuộc chủ dự án', cong_cu='Blender ' + bpy.app.version_string + ', Cycles CPU, OpenImageDenoise', giay_render=round(sum(P.tm.values())), tong_giay=round(time.monotonic() - t0), ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), lenh=f'MPFB_NHA=... cong-cu/v2/nguoi/chay.sh cong-cu/v2/nguoi/chay_ng.py {N.ma}')
    if note: j['ghi_chu'] = note
    (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n'); shutil.rmtree(T); print('V2_NG', N.ma, 'cao', j['chieu_cao_m'], 'tam giác', tri, 'trượt', tr, 'khoá', ch, 'MB', j['blend_mb'], 'giây', j['tong_giay'], flush=True)
