"""Nền V1 cho năm máy trước đây ghi Lỗi: MAY-052, 053, 057, 065, 069. Mỗi máy là một bảng bộ phận theo mét, đáy đúng z = 0, mặt trước về -Y.
blender -b --factory-startup -P cong-cu/khuon/xe_bo_sung.py -- MAY-052 <thư mục giao> [MAY-053 <thư mục> ...]"""
import bpy, sys, math, json, random
from pathlib import Path
from mathutils import Vector, Matrix
R = math.radians
MAU = dict(thep=(.30, .31, .32), toi=(.055, .057, .062), cam=(.46, .19, .06), trang=(.66, .67, .66), kinh=(.10, .20, .25), vang=(.60, .42, .08), do=(.40, .09, .06), xanh=(.10, .22, .30), reu=(.13, .22, .07), dat=(.17, .11, .065), dong=(.40, .20, .09), den=(1, .70, .32))
D2 = (-1, 1)

def m052():
    P = [('box', 'san_tram', (0, 0, .34), (1.9, 1.9, .12), 'thep'), ('cyl', 'tru_quay', (0, .15, 1.0), .15, 1.20, 'Z', 'toi'), ('cyl', 'mam_quay', (0, .15, 1.62), .32, .10, 'Z', 'thep'), ('bat', 'chao_thep', (0, .10, 2.55), 1.25, .42, 'thep'), ('cyl', 'loa_thu', (0, -.88, 2.80), .085, .24, 'Y', 'dong'), ('cyl', 'tay_quay_ngang', (.42, -.12, 1.28), .22, .045, 'X', 'do'), ('box', 'ghe_nguoi_truc', (.62, .62, .78), (.42, .42, .16), 'toi'), ('cyl', 'chan_ghe', (.62, .62, .55), .05, .34, 'Z', 'thep'), ('box', 'hop_man_hinh', (-.58, -.52, 1.06), (.54, .46, .46), 'xanh'), ('box', 'chan_hop_man_hinh', (-.58, -.52, .62), (.40, .34, .44), 'thep'), ('box', 'gia_phao_sang', (-.45, .80, .62), (.92, .22, .44), 'thep'), ('box', 'binh_dien', (.62, -.62, .52), (.44, .26, .24), 'toi'), ('cyl', 'cuon_cap', (.62, -.20, .56), .16, .20, 'X', 'cam'), ('ong', 'cot_do_gio', [(-.86, .86, .40), (-.86, .86, 2.30)], .020, 'thep')]
    P += [('box', 'van_truot', (s * .82, -.05, .065), (.17, 2.30, .05), 'cam') for s in D2] + [('box', 'chan_van', (s * .82, y, .185), (.09, .30, .19), 'toi') for s in D2 for y in (-.70, .70)] + [('ong', 'chan_loa', [(a * 1.05, -.18, 2.62 + b), (a * .05, -.84, 2.80)], .016, 'thep') for a, b in ((-1, -.1), (1, -.1), (0, 1.02))]
    return P + [('cyl', 'ong_phao_sang', (-.84 + .156 * i, .80, 1.02), .052, .56, 'Z', 'do') for i in range(6)]
def m053():
    P = [('box', 'than_voi', (0, .6, 3.05), (5.0, 10.6, 2.3), 'trang'), ('box', 'dau_voi', (0, -5.7, 3.9), (3.6, 2.8, 3.0), 'trang'), ('box', 'kinh_buong_lai', (0, -7.12, 4.75), (2.7, .10, .85), 'kinh'), ('ong', 'voi_thoi_tuyet', [(0, -7.0, 3.7), (0, -7.9, 3.45), (0, -8.6, 4.2), (0, -9.0, 5.4), (0, -9.7, 6.2)], .42, 'trang'), ('box', 'luoi_ui_tuyet', (0, -8.35, 1.15), (7.2, .40, 2.1), 'cam'), ('box', 'nha_kinh', (0, 1.9, 5.3), (4.5, 7.4, 2.2), 'kinh'), ('cyl', 'mai_vom_nha_kinh', (0, 1.9, 6.35), 2.2, 7.4, 'Y', 'kinh'), ('box', 'khoang_may_sau', (0, 6.2, 3.3), (4.2, 1.1, 2.5), 'thep'), ('ong', 'duoi_cap', [(0, 6.7, 3.4), (0, 7.4, 3.1), (0, 7.7, 2.0)], .09, 'toi')]
    P += [('box', 'khung_xich', (s * 2.75, y, .95), (1.5, 4.7, 1.9), 'toi') for s in D2 for y in (-3.1, 3.1)] + [('ong', 'nga_hut_nhiet', [(s * 1.25, -6.9, 3.0), (s * 1.55, -8.0, 2.55), (s * 1.60, -9.2, 2.7), (s * 1.30, -10.2, 3.5)], .23, 'dong') for s in D2] + [('box', 'tai_voi', (s * 2.45, -5.3, 4.2), (.22, 1.9, 2.4), 'trang') for s in D2] + [('cyl', 'mat_den_pha', (s * 1.35, -7.15, 3.75), .24, .16, 'Y', 'den') for s in D2] + [('cyl', 'ong_xa', (s * 1.7, 5.9, 5.3), .17, 1.9, 'Z', 'toi') for s in D2]
    return P + [('box', 'thang_leo', (s * 2.62, -2.2, 3.0), (.10, .60, 2.2), 'thep') for s in D2]
def m057():
    P = [('non', 'mui_khoan', (0, -8.1, 2.15), 2.0, .18, 4.2, 'thep'), ('cyl', 'co_khoan', (0, -5.65, 2.15), 1.45, .75, 'Y', 'toi'), ('box', 'buong_lai', (0, -4.0, 4.05), (1.6, 2.0, .75), 'cam'), ('box', 'mang_thai_dat', (0, 9.6, 1.9), (1.0, 2.0, .5), 'thep')]
    Y = (-3.75, -.15, 3.45, 7.05); P += [('cyl', 'dot_than', (0, y, 2.15), 1.72, 3.05, 'Y', 'cam') for y in Y] + [('cyl', 'khop_noi_dot', (0, (a + b) / 2, 2.15), 1.36, .55, 'Y', 'toi') for a, b in zip(Y, Y[1:])] + [('box', 'xich_dot', (s * 1.20, y, .42), (.70, 2.80, .84), 'toi') for y in Y for s in D2]
    P += [('box', 'chan_kep', (s * 1.90, y, 2.15), (.36, 1.10, 1.10), 'thep') for y in Y[1:] for s in D2] + [('cyl', 'den_mat', (s * .62, -5.30, 3.45), .17, .16, 'Y', 'den') for s in D2]
    return P + [('ong', 'ria_cam_bien', [(s * 1.35, -5.45, z), (s * 2.0, -6.0, z + d), (s * 2.55, -6.2, z + 2.2 * d)], .025, 'toi') for s in D2 for z, d in ((2.75, .16), (2.35, .0), (1.95, -.14))]
def m065():
    P = [('box', 'than_dau_may', (0, 2.1, 2.45), (3.0, 14.4, 2.7), 'xanh'), ('mui', 'mui_nhon', (0, -7.35, 2.05), (2.9, 4.5, 2.5), 'xanh'), ('box', 'kinh_lai', (0, -5.35, 3.25), (2.2, .9, .7), 'kinh'), ('box', 'khung_gam', (0, 1.2, 1.02), (2.5, 15.6, .22), 'toi'), ('box', 'luoi_gat', (0, -8.6, .52), (2.4, .7, .60), 'cam'), ('box', 'moc_noi', (0, 9.55, .98), (.34, .70, .34), 'toi'), ('box', 'cua_gio_noc', (0, 4.6, 3.88), (1.7, 5.2, .22), 'toi'), ('box', 'vach_set', (0, 1.0, 2.35), (3.04, 9.0, .36), 'vang'), ('ong', 'ong_hoi_phanh_dut', [(-1.18, -3.6, .95), (-1.42, -3.4, .62), (-1.40, -3.0, .34), (-1.44, -2.7, .20)], .035, 'toi'), ('cyl', 'dia_phanh_vo', (-1.02, -4.75, .46), .34, .05, 'X', 'do')]
    Y = (-5.85, -3.65, 6.10, 8.30); P += [('box', 'gia_chuyen', (0, y, .66), (2.05, 3.5, .36), 'thep') for y in (-4.75, 7.2)] + [('cyl', 'banh_ray', (s * .76, y, .46), .46, .13, 'X', 'thep') for y in Y for s in D2] + [('cyl', 'truc_banh', (0, y, .46), .085, 1.70, 'X', 'toi') for y in Y] + [('box', 'ma_phanh', (s * .76, y + .50, .50), (.12, .09, .34), 'do') for y in Y for s in D2]
    return P + [('cyl', 'den_pha', (x, -9.0 + abs(x) * .35, 1.75), .15, .14, 'Y', 'den') for x in (-.75, 0, .75)] + [('box', 'cua_so_hong', (s * 1.51, y, 3.05), (.05, 1.1, .60), 'kinh') for s in D2 for y in (-1.2, 1.2)]
def m069():
    P = [('box', 'nguc_da', (0, 0, 82), (40, 26, 34), 'thep'), ('box', 'chau', (0, 0, 57), (28, 20, 14), 'toi'), ('box', 'dau', (0, -12, 107), (14, 14, 14), 'thep'), ('box', 'khe_mat', (0, -19.2, 108), (9, .8, 1.8), 'den'), ('doi', 'nui_dat_lung', (0, 14, 86), (52, 30, 58), 'dat'), ('doi', 'tham_rung_lung', (0, 17, 92), (46, 27, 50), 'reu')]
    for s in D2: P += [('cau', 'vai', (s * 27, 0, 94), (18, 20, 18), 'thep'), ('cyl', 'tay_tren', (s * 31, 0, 78), 5.5, 22, 'Z', 'toi'), ('cau', 'khuyu', (s * 32, -1, 65), (12, 12, 12), 'thep'), ('box', 'cang_tay', (s * 33, -3, 49), (12, 13, 26), 'thep'), ('box', 'ban_tay', (s * 33, -4, 32), (9, 10, 12), 'toi'), ('cyl', 'dui', (s * 10, 0, 43), 7, 20, 'Z', 'thep'), ('cau', 'goi', (s * 11, -2, 32), (14, 14, 13), 'toi'), ('box', 'ong_chan', (s * 12, 0, 17), (14, 15, 24), 'thep'), ('box', 'ban_chan', (s * 12, -4, 3.2), (17, 27, 6.4), 'toi')]
    return P
BANG = {'MAY-052': (m052, 3.4), 'MAY-053': (m053, 15.0), 'MAY-057': (m057, 17.0), 'MAY-065': (m065, 15.5), 'MAY-069': (m069, 118.0)}

def dung(ma, ra):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ra = Path(ra); ra.mkdir(parents=True, exist_ok=True); random.seed(int(ma[-3:])); bang, co = BANG[ma]
    kho = bpy.data.collections.new(ma); sc.collection.children.link(kho); g = bpy.data.objects.new(f'{ma}_asset_root', None); kho.objects.link(g); VL = {}
    def vl(t):
        if t not in VL:
            m = bpy.data.materials.new(f'{ma}_{t}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*MAU[t], 1); b.inputs['Roughness'].default_value = .18 if t == 'kinh' else .62; b.inputs['Metallic'].default_value = .5 if t in ('thep', 'toi', 'dong') else 0
            if t == 'den': b.inputs['Emission Color'].default_value = (*MAU[t], 1); b.inputs['Emission Strength'].default_value = 5
            VL[t] = m
        return VL[t]
    dem, OB = {}, []
    def them(ten, vs, fs, c, mau, tron=False):
        d = bpy.data.meshes.new(f'{ma}_{ten}'); d.from_pydata([Vector(v) for v in vs], [], fs); d.update(); d.materials.append(vl(mau)); tron and d.polygons.foreach_set('use_smooth', [True] * len(d.polygons)); i = dem.get(ten, 0); dem[ten] = i + 1; o = bpy.data.objects.new(f'{ma}_{ten}' + (f'.{i:03d}' if i else ''), d); kho.objects.link(o); o.location = c; o.parent = g; OB.append(o); return o
    def luoi(n, m, f, kin=True): return [f(i / n, j / m) for j in range(m + 1) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)] + ([tuple(range(n))[::-1], tuple(m * n + i for i in range(n))] if kin else [])
    TR = {'X': lambda a, b, h: (h, a, b), 'Y': lambda a, b, h: (b, h, a), 'Z': lambda a, b, h: (a, b, h)}
    for p in bang():
        k, ten, c = p[0], p[1], p[2]
        if k == 'box': d, mau = p[3], p[4]; x, y, z = (v / 2 for v in d); o = them(ten, [(a * x, b * y, e * z) for e in D2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, mau); q = o.modifiers.new('bo', 'BEVEL'); q.width = min(d) * .10; q.segments = 2
        elif k == 'cyl': r, h, ax, mau = p[3:7]; them(ten, *luoi(28, 1, lambda u, v: TR[ax](math.cos(math.tau * u) * r, math.sin(math.tau * u) * r, (v - .5) * h)), c, mau)
        elif k == 'non': r, r2, h, mau = p[3:7]; them(ten, *luoi(32, 6, lambda u, v: TR['Y'](math.cos(math.tau * u) * (r2 + (r - r2) * v), math.sin(math.tau * u) * (r2 + (r - r2) * v), (v - .5) * h)), c, mau)
        elif k == 'cau': d, mau = p[3], p[4]; them(ten, *luoi(24, 12, lambda u, v: (math.cos(math.tau * u) * math.sin(math.pi * (.02 + .96 * v)) * d[0] / 2, math.sin(math.tau * u) * math.sin(math.pi * (.02 + .96 * v)) * d[1] / 2, -math.cos(math.pi * (.02 + .96 * v)) * d[2] / 2)), c, mau, True)
        elif k == 'doi': d, mau = p[3], p[4]; them(ten, *luoi(28, 14, lambda u, v: (lambda a, b, n: (math.cos(a) * math.sin(b) * d[0] / 2 * n, math.sin(a) * math.sin(b) * d[1] / 2 * n, -math.cos(b) * d[2] / 2 * n))(math.tau * u, math.pi * (.02 + .96 * v), 1 + .07 * math.sin(u * 31) * math.sin(v * 17) + .04 * math.sin(u * 57 + v * 23))), c, mau)
        elif k == 'bat': r, sau, mau = p[3:6]; o = them(ten, *luoi(40, 8, lambda u, v: (math.cos(math.tau * u) * r * max(.02, v), -sau * v * v, math.sin(math.tau * u) * r * max(.02, v)), False), c, mau, True); q = o.modifiers.new('day', 'SOLIDIFY'); q.thickness = .03; o.rotation_euler = (R(-12), 0, 0)
        elif k == 'mui': d, mau = p[3], p[4]; them(ten, *luoi(20, 8, lambda u, v: (lambda a, w: (math.copysign(abs(math.cos(a)) ** .55, math.cos(a)) * d[0] / 2 * w, (v - .5) * d[1], math.copysign(abs(math.sin(a)) ** .55, math.sin(a)) * d[2] / 2 * w - (1 - w) * d[2] * .28))(math.tau * u, .10 + .90 * math.sin(v * math.pi / 2) ** .8)), c, mau, True)
        elif k == 'ong':
            r, mau = p[3], p[4]; Q = [Vector(q) for q in c]; g0 = Q[0]
            for _ in range(2 if len(Q) > 2 else 0): Q = [Q[0]] + [w for a, b in zip(Q, Q[1:]) for w in (a.lerp(b, .25), a.lerp(b, .75))] + [Q[-1]]
            n = len(Q); vs = []
            for i, q in enumerate(Q): t = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized(); a = t.orthogonal().normalized() if i == 0 else (a - t * a.dot(t)).normalized(); b = t.cross(a); vs += [q - g0 + (a * math.cos(math.tau * j / 12) + b * math.sin(math.tau * j / 12)) * r for j in range(12)]
            them(ten, vs, [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(n - 1) for j in range(12)] + [tuple(range(12))[::-1], tuple((n - 1) * 12 + j for j in range(12))], g0, mau, True)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.evaluated_get(dg).matrix_world @ v.co for o in OB for v in o.evaluated_get(dg).data.vertices]; lo, hi = Vector([min(q[i] for q in P) for i in range(3)]), Vector([max(q[i] for q in P) for i in range(3)])
    for o in OB: o.location.z -= lo.z   # đáy chạm đúng sàn
    hi.z -= lo.z; san = bpy.data.meshes.new(f'{ma}_san_thu'); w = 110 * max(1, co / 12); san.from_pydata([(-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new(f'{ma}_nen'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.30, .32, .34, 1); san.materials.append(m); so = bpy.data.objects.new(f'{ma}_san_thu', san); so.location.z = -.0005 * co; sc.collection.objects.link(so)
    c = (lo + hi) / 2; c.z = hi.z / 2; cam = bpy.data.objects.new(f'{ma}_camera', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60; cam.data.clip_end = 6000; d_ = Vector((.62, -.72, .30)).normalized() * max(math.hypot(hi.x - lo.x, hi.y - lo.y) / .6 * 1.08, (hi.z + .30 * math.hypot(hi.x - lo.x, hi.y - lo.y)) / .3375 * 1.06); cam.location = c + d_; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for i, (v, e) in enumerate((((.6, -.9, 1.1), 2.6), ((-1, -.3, .6), 1.0), ((.2, 1, .9), 1.6))): l = bpy.data.lights.new(f'{ma}_den_{i}', 'SUN'); l.energy = e; l.angle = .25; q = bpy.data.objects.new(l.name, l); q.rotation_euler = (Vector((0, 0, 0)) - Vector(v)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
    w = bpy.data.worlds.new('nen'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .33, .37, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100; sc.unit_settings.system = 'METRIC'; sc.view_settings.view_transform = 'AgX'
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(ra / f'{ma}.blend'), compress=True); sc.render.filepath = str(ra / 'preview.png'); bpy.ops.render.render(write_still=True); tr = sum(len(f.vertices) - 2 for o in OB for f in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    (ra / f'{ma}.py').write_text(f'"""Nền V1 {ma}: chạy bằng Blender, dựng lại đúng thư mục này."""\nfrom pathlib import Path\nimport runpy\np = Path(__file__).resolve()\nrunpy.run_path(str(p.parents[3] / "cong-cu/khuon/xe_bo_sung.py"))["dung"](p.stem, p.parent)\n')
    st = ra / 'status.json'; cu = json.loads(st.read_text()) if st.exists() else {}; cu.update(ma=ma, cap='V1', trang_thai='Chờ QA', seed=int(ma[-3:]), tam_giac=tr, kich_thuoc_m=[round(hi[i] - lo[i], 2) for i in range(3)], nguon='Tự dựng bằng mã trong dự án: cong-cu/khuon/xe_bo_sung.py', giay_phep='Tài sản thuộc dự án; không dùng nguồn ngoài.', loi_con_lai=['Bản thô V1: khối đơn giản, chi tiết để V2'], phien_ban_cong_cu='Blender ' + bpy.app.version_string); cu.pop('qa', None); st.write_text(json.dumps(cu, ensure_ascii=False, indent=2) + '\n'); print('V1_BO_SUNG', ma, cu['kich_thuoc_m'], tr, len(OB), flush=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for c, d in zip(a[::2], a[1::2]): dung(c, d)
