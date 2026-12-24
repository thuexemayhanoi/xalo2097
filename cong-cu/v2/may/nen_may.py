"""Bộ dựng xe, robot V2 (≤150.000 tam giác): thay lưới trong object V1, thêm khớp điều khiển, chụp 4 góc, clip xoay.
blender -b --factory-startup -P cong-cu/v2/may/nen_may.py -- MAY-010 ... [--kiem dựng thử|--nhanh]"""
import bpy, os, sys, json, math, time, resource, importlib, random, subprocess, tempfile, shutil
from pathlib import Path
from mathutils import Vector, Matrix
HERE = Path(__file__).resolve().parent
for q in (HERE, HERE.parent / 'dc', HERE.parent / 'vl'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
sys.dont_write_bytecode = True
import nen, bang_mau
from nen import Luoi, DaoCu, R
MX = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))  # đa giác (y, z) đùn theo x
TRAN = 150000

class May(DaoCu):
    def __init__(s, ma):
        super().__init__(ma); bo = [o for o in s.v1 if o.name.endswith(('_san_thu', '_box_nen')) or (o.type == 'MESH' and max(o.dimensions) > 90 and min(o.dimensions) < .2 and s.ma not in ('MAY-076', 'MAY-080'))]
        s.v1 = [o for o in s.v1 if o not in bo]; s.aux += bo; s.size0 = s.dims([o for o in s.v1 if not o.hide_render and o.type != 'EMPTY']); s.tl = 1.0; s.khop = []
        for o in s.v1:
            if o.hide_render: s.done.add(o.name)
        for o in s.sc.objects:   # hoạt hình V1 vẫn giữ trong file, chỉ không gán để khớp V2 không bị kéo lệch
            if o.type != 'ARMATURE' and o.animation_data and o.animation_data.action: a = o.animation_data.action; a.use_fake_user = True; W = o.matrix_basis.copy(); o.animation_data.action = None; o.matrix_basis = W
    def o(s, ten): return bpy.data.objects.get(f'{s.ma}_{ten}')
    def nhom(s, goc):
        """Các object V1 cùng tên gốc, xếp theo số."""
        import re
        return sorted((o for o in s.v1 if re.fullmatch(re.escape(f'{s.ma}_{goc}') + r'(\.\d+|_\d+)*', o.name)), key=lambda o: (len(o.name), o.name))
    def bb(s, o): lo, hi = s.dims([o]); return (lo + hi) / 2, lo, hi
    def gan(s, o, cha):
        the = lambda q: (the(q.parent) @ q.matrix_parent_inverse if q.parent else Matrix.Identity(4)) @ q.matrix_basis   # tính thẳng, không chờ Blender cập nhật
        W = the(o); o.parent = cha; o.matrix_parent_inverse = s._M0(cha).inverted(); o.matrix_basis = W
    def _goc(s, e): return Vector(e['goc_khop'])
    def _M0(s, e): m = e.get('goc_M'); return Matrix([m[i * 4:i * 4 + 4] for i in range(4)]) if m else Matrix.Translation(s._goc(e))
    def tu_do(s, e, fn, cha=None):
        """Dùng một EMPTY có sẵn làm khớp tự do (dời, xoay, co giãn): fn(t) là ma trận biến đổi so với dáng gốc, fn(0) = đơn vị."""
        W = e.matrix_world.copy(); e['goc_khop'] = tuple(W.translation); e['goc_M'] = [c for h in W for c in h]
        for c in e.children: c.matrix_parent_inverse = W.inverted() @ (W @ c.matrix_parent_inverse)
        if cha: e.parent = cha; e.matrix_parent_inverse = s._M0(cha).inverted(); e.matrix_basis = W
        s.khop.append((e, 'M', fn)); return e
    def xoay(s, ten, goc, truc, obs, fn, cha=None):
        """Khớp: EMPTY đặt tại tâm quay, fn(t) là độ quay theo thời gian 0..1 (fn(0) = 0). Truyền truc dạng ('Y','T') để trượt theo mét."""
        e = bpy.data.objects.new(f'{s.ma}_khop_{ten}', None); s.col.objects.link(e); e.empty_display_size = .2; e['goc_khop'] = tuple(goc); e.location = Vector(goc)
        if cha: e.parent = cha; e.matrix_parent_inverse = s._M0(cha).inverted()
        for o in obs: s.gan(o, e)
        s.khop.append((e, truc, fn)); return e
    def chung_goc(s, *mats):
        """Vết bẩn, gỉ tính theo chỗ đứng lúc nghỉ của từng vật trong cả máy: mảnh giống nhau không lặp vết, và vết đi theo mảnh khi khớp quay."""
        s.bam_vat = True
        for m in mats:
            t = m.node_tree.nodes['THONG_SO'].node_tree; N, K = t.nodes, t.links
            for n in [n for n in N if n.type == 'TEX_COORD']:
                L = [l.to_socket for l in n.outputs['Object'].links]
                if not L: continue
                g = N.new('ShaderNodeCombineXYZ'); d0 = None
                for i, x in enumerate('xyz'):
                    q = N.new('ShaderNodeAttribute'); q.attribute_type = 'OBJECT'; q.attribute_name = 'vt_' + x; v = N.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; K.new(n.outputs['Object'], v.inputs[0]); K.new(q.outputs['Vector'], v.inputs[1]); K.new(v.outputs['Value'], g.inputs[i])
                q = N.new('ShaderNodeAttribute'); q.attribute_type = 'OBJECT'; q.attribute_name = 'vt_t'; c = N.new('ShaderNodeVectorMath'); K.new(g.outputs[0], c.inputs[0]); K.new(q.outputs['Vector'], c.inputs[1]); [K.new(c.outputs[0], x) for x in L]
    def ghi_cho_dung(s):
        """Ghi ma trận lúc nghỉ vào từng vật cho chung_goc đọc."""
        for o in s.sc.objects:
            if o.type in ('MESH', 'CURVE', 'FONT'):
                for i, x in enumerate('xyz'): o['vt_' + x] = tuple(float(v) for v in o.matrix_world[i][:3])
                o['vt_t'] = tuple(float(v) for v in o.matrix_world.translation)
    def khoa(s, N):
        """Ghi khóa hoạt hình thử khớp vào file, khung 1 là dáng gốc."""
        for e, tr, fn in s.khop:
            if tr == 'M':
                M0 = s._M0(e); e.rotation_mode = 'QUATERNION'; cu = None
                for f in range(1, N + 1):
                    l, q, c = (fn((f - 1) / (N - 1)) @ M0).decompose(); q = -q if cu and q.dot(cu) < 0 else q; cu = q; e.location = l; e.rotation_quaternion = q; e.scale = c; [e.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion', 'scale')]
                continue
            tt = isinstance(tr, tuple); i = 'XYZ'.index(tr[0]); g = s._goc(e)
            for f in range(1, N + 1):
                t = (f - 1) / (N - 1); q = fn(t)
                if tt: v = [0, 0, 0]; v[i] = q; e.location = g + Vector(v); e.keyframe_insert('location', index=i, frame=f)
                else: e.rotation_euler[i] = R(q); e.keyframe_insert('rotation_euler', index=i, frame=f)
        s.sc.frame_start, s.sc.frame_end = 1, N; s.sc.frame_set(1); bpy.context.view_layer.update()
    def ve_goc(s):
        """Mọi vật và khớp còn đứng riêng thì gắn vào gốc của máy, giữ nguyên chỗ: dời gốc là dời cả máy."""
        g = s.sc.objects.get(f'{s.ma}_asset_root') or next((o for o in s.v1 if o.type == 'EMPTY' and not o.parent and o.children and ('root' in o.name or 'goc' in o.name)), None)
        if not g or g.parent: return
        nha = set(); [nha.update((o, *o.children_recursive)) for o in (g,)]; I = g.matrix_world.inverted()
        for o in list(s.v1) + s.new + [e for e, _, _ in s.khop if isinstance(e, bpy.types.Object)]:
            if o not in nha and o.parent is None and o is not g and o not in s.xem: o.parent = g; o.matrix_parent_inverse = I
        bpy.context.view_layer.update()
    def gioi_han(s, N=24):
        """Ghi giới hạn khớp vào file theo khoảng chuyển động đã thử; bánh lăn tròn thì để tự do."""
        for e, tr, fn in s.khop:
            if not e.parent or tr == 'M': continue
            tt = isinstance(tr, tuple); x = tr[0].lower(); q = [fn(i / (N * 4)) for i in range(N * 4 + 1)]; a, b = min(q), max(q)
            if not tt:
                e.lock_rotation = tuple(j != 'XYZ'.index(tr[0]) for j in range(3))   # bánh và khớp chỉ quay quanh trục của nó
                if b - a >= 180 or (x == 'y' and max(abs(a), abs(b)) > 89): e['gioi_han_do'] = (round(a, 1), round(b, 1)); continue
            c = e.constraints.new('LIMIT_LOCATION' if tt else 'LIMIT_ROTATION'); c.name = 'gioi_han_khop'; c.owner_space = 'LOCAL'; k = s._goc(e)['XYZ'.index(tr[0])] if tt else 0; f = (lambda v: k + v) if tt else R
            if tt: setattr(c, f'use_min_{x}', True); setattr(c, f'use_max_{x}', True)
            else: setattr(c, f'use_limit_{x}', True)
            setattr(c, f'min_{x}', f(a)); setattr(c, f'max_{x}', f(b))
    def xong(s, fast=False, goc=((-35, 12), (38, 12), (148, 16), (90, 5)), can=None, note=None, phong=1.0, khung=24, lens=55, nguon='', trai=1.0, thu=None, canh_nen=None, truoc=None, cao_clip=12, moc=None, may=None, clip0=0, cham=1):
        out = s.d / 'v2'; out.mkdir(exist_ok=True); bpy.context.view_layer.update(); sc = s.sc; s.ve_goc(); s.gioi_han(); bpy.context.view_layer.update()
        bad = [n for n, m in s.old.items() if any(abs(a - b) > 1e-4 for r0, r1 in zip([tuple(r) for r in sc.objects[n].matrix_world], m) for a, b in zip(r0, r1))]; assert not bad, ('đổi vị trí', bad[:5])
        tr = s.tri(); vis = [o for o in s.v1 + s.new if not o.hide_render]; lo, hi = s.dims([o for o in vis if o.type == 'MESH']); lo0, hi0 = s.size0; sc.unit_settings.system = 'METRIC'; chua = [o.name for o in s.v1 if o.name not in s.done and o.type != 'EMPTY']
        if fast == 'kiem':
            print('V2_KIEM', s.ma, tr, 'QUA' if tr > TRAN else '', 'v1', [round(q, 2) for q in hi0 - lo0], 'v2', [round(q, 2) for q in hi - lo], 'day', round(lo.z, 4), 'khop', len(s.khop), 'chưa', len(chua), [n[8:] for n in chua[:8]], flush=True)
            if os.environ.get('RA'): import ra_roi; ra_roi.ra(s)
            return
        import van_bam; s.ghi_cho_dung() if getattr(s, 'bam_vat', False) else None; s.tho_go(); van_bam.bam(s.v1 + s.new)
        for o in s.aux: o.hide_render = True
        c = (lo + hi) / 2; rad = (hi - lo).length / 2; S = rad / .82; B, cam = bang_mau.stage(s.ma, S); bpy.data.objects.remove(cam)
        san = bpy.data.objects.new(f'{s.ma}_v2_san_xoay', None); B.col.objects.link(san); san.location = (c.x, c.y, 0); az0 = goc[0][0]
        for o in s.xem: B.col.objects.link(o)
        for q in [q for q in B.col.objects if q not in s.xem and q is not san]: q.location.z += lo.z - getattr(s, 'ha', 0) - (.0002 if 'phong_nen' in q.name else 0); q.parent = san
        pts = []
        for o in vis:
            if o.type == 'MESH': st = max(1, len(o.data.vertices) // 40); pts += [o.matrix_world @ o.data.vertices[i].co for i in range(0, len(o.data.vertices), st)] + [o.matrix_world @ Vector(q) for q in o.bound_box]
        def cams(name, az, el, tgt, r, ln):
            q = bpy.data.objects.new(f'{s.ma}_v2_{name}', bpy.data.cameras.new(name)); B.col.objects.link(q); q.data.lens = ln; dist = r / math.sin(math.atan(18 / ln * 9 / 16)) * .98; a, e = R(az), R(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); q.location = Vector(tgt) + d * dist; q.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); q.data.clip_start = .002 * S; q.data.clip_end = 80 * S; return q
        def fit(q, P0, margin):
            hx = 18 / q.data.lens; hy = hx * 9 / 16; M = q.rotation_euler.to_matrix().transposed(); P = [M @ p for p in P0]; cx, cy_ = (min(p.x for p in P) + max(p.x for p in P)) / 2, (min(p.y for p in P) + max(p.y for p in P)) / 2
            for _ in range(6):
                dist = max(max(abs(p.x - cx) / hx / margin + p.z, abs(p.y - cy_) / hy / margin + p.z) for p in P); u = [((p.x - cx) / (dist - p.z), (p.y - cy_) / (dist - p.z)) for p in P]; mx = (max(a for a, _ in u) + min(a for a, _ in u)) / 2; my = (max(b for _, b in u) + min(b for _, b in u)) / 2; zc = sum(p.z for p in P) / len(P); cx += mx * (dist - zc); cy_ += my * (dist - zc)
            q.location = M.transposed() @ Vector((cx, cy_, dist))
        C = []
        for i, (az, el) in enumerate(goc[:4]):
            q = cams(f'camera_{i + 1}', az, el, c, rad, lens); fit(q, pts, .88 * phong)
            while q.location.z < lo.z - getattr(s, 'ha', 0) + .10 * rad and el < 30:   # máy quay không được chui xuống dưới sàn
                el += 1.5; d = Vector((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))); q.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); fit(q, pts, .88 * phong)
            C.append((q, ('preview.png', 'goc-02.png', 'goc-03.png', 'goc-04.png')[i], az))
        t = can or (c, .42); t = json.loads(os.environ['XEM_MAY']) if os.environ.get('XEM_MAY') else t; q = cams('camera_can', t[2] if len(t) > 2 else az0 + 15, t[3] if len(t) > 3 else 8, t[0], rad * t[1], 70); C.append((q, 'can-canh.png', t[2] if len(t) > 2 else az0 + 15))
        dat_ = lambda q, p, d, ln: (setattr(q, 'location', Vector(p)), setattr(q, 'rotation_euler', (Vector(d) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()), setattr(q.data, 'lens', ln))
        if may:   # món rất dài: đặt máy quay bằng tay để thân lùi xa theo phối cảnh thay vì thu cả đoàn thành một vạch
            for i, (q, n, az) in enumerate(C):
                if n in may: p, d, ln = may[n]; dat_(q, p, d, ln); q.data.clip_start = .05; q.data.clip_end = 4000; C[i] = (q, n, math.degrees(math.atan2(p[0] - d[0], -(p[1] - d[1]))))
            az0 = C[0][2] - may.get('nen', 0)   # 'nen': xoay thêm phông nền (độ) khi ống kính rộng nhìn quá mép phông
        N = khung * NHIP if s.khop else 0
        if canh_nen: canh_nen(s, B, san)
        if truoc is None: truoc = lambda n, q: None
        if N: s.khoa(N)
        sc.timeline_markers.clear(); [sc.timeline_markers.new(n, frame=max(1, round(1 + f * (N - 1)))) for n, f in (moc or ())]
        sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .09; cy.adaptive_min_samples = 4; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transparent_max_bounces = 10; cy.sample_clamp_indirect = 5; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'
        try: sc.view_settings.look = 'AgX - Medium High Contrast'
        except TypeError: pass
        sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_percentage = 100; sc.render.film_transparent = False; tm = {}
        if fast == 'xem':  # hai ảnh nhỏ vào thư mục nháp, không đụng v2/
            for q, n, az in ((C[int(os.environ['XEM_SO'])],) if os.environ.get('XEM_SO') else (C[-1],) if os.environ.get('XEM_CAN') else (C[0],) if os.environ.get("XEM_1") else C if canh_nen else (C[0], C[2])): truoc(n, q); san.rotation_euler.z = R(az - az0); sc.camera = q; sc.render.resolution_x, sc.render.resolution_y = 640, 360; cy.samples = 5; sc.render.filepath = str(Path(os.environ['XEM']) / f'{s.ma}-{n}'); bpy.ops.render.render(write_still=True)
            if not os.environ.get("XEM_1") and not os.environ.get('XEM_CAN') and any(x == 'M' or abs(f(.5)) > 1 or (isinstance(x, tuple) and abs(f(.5)) > .01) for _, x, f in s.khop):  # dáng khớp mở hết giữa clip
                truoc('preview.png', C[0][0]); t_ = float(os.environ.get('XEM_T', '.5')); s.khoa(41 if t_ != .5 else 3); sc.frame_set(round(1 + 40 * t_) if t_ != .5 else 2); q, n, az = C[int(os.environ.get('XEM_GOC', '0'))]; san.rotation_euler.z = R(az - az0); sc.camera = q; q.data.lens *= .8; sc.render.filepath = str(Path(os.environ['XEM']) / f'{s.ma}-khop'); bpy.ops.render.render(write_still=True)
            print('V2_XEM', s.ma, tr, flush=True); return
        for q, n, az in C:
            if CHI_LUU or fast and n in ('goc-02.png', 'goc-04.png'): continue
            truoc(n, q); t0 = time.monotonic(); san.rotation_euler.z = R(az - az0); sc.camera = q; sc.render.resolution_x, sc.render.resolution_y = (960, 540) if n in ('preview.png', 'can-canh.png') else (800, 450); cy.samples = 7 if fast else 11; sc.render.filepath = str(out / n); bpy.ops.render.render(write_still=True); tm[n] = round(time.monotonic() - t0, 2)
        clip = None; truoc('preview.png', C[0][0])
        if N and not fast and not CHI_LUU:
            tmp = Path(tempfile.mkdtemp(prefix=s.ma)); q = cams('camera_xoay', az0, cao_clip, c, rad, lens); mid = []
            for f in (1, N // 4, N // 2, 3 * N // 4):
                sc.frame_set(f); bpy.context.view_layer.update()
                for o in vis:
                    if o.type == 'MESH': mid += [o.matrix_world @ Vector(b) for b in o.bound_box]
            r_ = max((Vector((p.x - c.x, p.y - c.y, 0))).length for p in mid); zt = max(p.z for p in mid); fit(q, [Vector((c.x + r_ * math.cos(a), c.y + r_ * math.sin(a), z)) for a in [math.tau * i / 16 for i in range(16)] for z in (lo.z, zt)], .94); W = q.matrix_world.copy() if False else None; san.rotation_euler.z = 0; q.parent = san; q.matrix_parent_inverse = Matrix.Translation(san.location).inverted()
            if may and 'clip' in may: q.parent = None; q.data.clip_start = .05; q.data.clip_end = 4000
            for f in range(1, N + 1):
                if may and 'clip' in may: dat_(q, *may['clip']((f - 1) / (N - 1))); [q.keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler')]
                else: gi_ = getattr(s, 'giu', 0); san.rotation_euler.z = R(-340 * max(0, ((f - 1) / (N - 1) - gi_) / (1 - gi_))) * trai + R(clip0) + R(may.get('nen', 0) if may else 0); san.keyframe_insert('rotation_euler', index=2, frame=f)
            sc.camera = q; sc.render.resolution_x, sc.render.resolution_y = 480, 270; cy.samples = 6; t0 = time.monotonic()
            for f in range(1, N + 1): sc.frame_set(f); sc.render.filepath = str(tmp / f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(8 * NHIP), '-i', str(tmp / '%04d.png'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '24', str(out / 'turn.mp4')], check=True); tm['turn.mp4'] = round(time.monotonic() - t0, 1); clip = 'turn.mp4'
            for i, f in enumerate((1, N // 3, 2 * N // 3, N)): shutil.copy(tmp / f'{f:04d}.png', out / f'khop-{i + 1}.png') if thu else None
            shutil.rmtree(tmp); sc.frame_set(1)
            if cham > 1:   # giãn khoá trong file cho đúng nhịp của clip: vật lớn cử động chậm
                for a in bpy.data.actions:
                    if a.use_fake_user: continue
                    for fc in a.fcurves:
                        for kp in fc.keyframe_points: x = 1 + (kp.co.x - 1) * cham; d = x - kp.co.x; kp.co.x = x; kp.handle_left.x += d; kp.handle_right.x += d
                        fc.update()
                for mk in sc.timeline_markers: mk.frame = 1 + (mk.frame - 1) * cham
                sc.frame_end = 1 + (N - 1) * cham; sc.frame_set(1)
        san.rotation_euler.z = 0; sc.camera = C[0][0]; sc.render.resolution_x, sc.render.resolution_y = 1120, 630; cy.samples = 26; sc.render.filepath = '//preview.png'; ten_vl = sorted({m.name for m in s.mats.values() if m.users}); bpy.ops.outliner.orphans_purge(do_recursive=True)
        bpy.context.preferences.filepaths.save_version = 0
        if not fast: bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{s.ma}.blend'), compress=True)
        ds = lambda a, b: [round(x, 3) for x in (b - a)]
        j = dict(ma=s.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac=tr, gioi_han_tam_giac=TRAN, kich_thuoc_v1_m=ds(lo0, hi0), kich_thuoc_v2_m=ds(lo, hi), object_v1_giu_ten=len(s.v1), object_v1_chua_thay_luoi=chua, object_them=len(s.new), khop=[e.name for e, _, _ in s.khop], tep=['preview.png', 'goc-02.png', 'goc-03.png', 'goc-04.png', 'can-canh.png'] + ([clip] if clip else []) + [f'{s.ma}.blend'], vat_lieu=ten_vl, nguon=nguon or 'Dựng mới bằng mã trong dự án, giữ tên và vị trí object của bản V1', giay_phep='Thuộc chủ dự án', cong_cu='Blender ' + bpy.app.version_string + ', Cycles CPU, OpenImageDenoise', seed=int(s.ma[-3:]), giay_render=tm, ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), lenh=f'blender -b --factory-startup -P cong-cu/v2/may/nen_may.py -- {s.ma}')
        if note: j['ghi_chu'] = note
        if not fast and not CHI_LUU: (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n')
        print('V2_MAY', s.ma, tr, 'v1', j['kich_thuoc_v1_m'], 'v2', j['kich_thuoc_v2_m'], 'khớp', len(s.khop), 'chưa', len(chua), round(sum(tm.values())), 's', flush=True)

CHI_LUU = os.environ.get('CHI_LUU') == '1'   # chỉ dựng lại và lưu tệp .blend, giữ ảnh, clip và hồ sơ đang có
NHIP = int(os.environ.get('NHIP', '1'))   # 2: clip khớp 16 hình mỗi giây, lâu gấp đôi
BANG = {}
def dang_ky(mod):
    for n in dir(mod):
        if n.startswith('m') and n[1:].isdigit(): BANG[int(n[1:])] = getattr(mod, n)
if __name__ == '__main__':
    import nen_may as G
    a = sys.argv[sys.argv.index('--') + 1:]; fast = 'kiem' if '--kiem' in a else 'xem' if '--xem' in a else '--nhanh' in a
    for f in sorted(HERE.glob('nhom_*.py')): G.dang_ky(importlib.import_module(f.stem))
    for ma in [x for x in a if x.startswith('MAY-')]:
        try: random.seed(int(ma[-3:])); D = G.May(ma); kw = G.BANG[int(ma[-3:])](D) or {}; D.xong(fast, **kw)
        except Exception as e:
            import traceback; traceback.print_exc(); print('V2_LOI', ma, repr(e)[:200], flush=True)
