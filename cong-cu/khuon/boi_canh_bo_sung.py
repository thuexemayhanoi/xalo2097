"""Năm bối cảnh chiếu phim V1 làm bù sau vòng đầu: CANH-007, 008, 011, 019, 028. Tạo hình hư cấu, tự dựng."""
from pathlib import Path
from mathutils import Vector, Matrix, noise
from math import pi, sin, cos, tan, radians as R, hypot, exp, atan2
import bpy, random, time, resource, json, sys

MO_TA = {
    'CANH-007': 'Bãi phế liệu: ba núi xe ép, lò nung có ống khói, cầu trục nam châm chạy trên hai đường ray, cổng và nhà cân, một mảnh vỏ tàu lạ vừa rơi.',
    'CANH-008': 'Cầu cạn dài 300 m, mười nhịp 30 m, mỗi nhịp chia sẵn bốn mảnh; ba nhịp giữa đang gãy, xe còn trên cầu.',
    'CANH-011': 'Đèo núi tuyết: đường cua tay áo bám sườn, vực một bên, trạm gác nhỏ có chảo ra đa trên đỉnh.',
    'CANH-019': 'Xa lộ đắp cao chạy dọc đáy biển khô, vách bờ cũ một bên, ba xác tàu mắc cạn, hải đăng xa.',
    'CANH-028': 'Mặt biển mở: nửa gần êm, nửa xa động có sóng lớn, dải sương sát chân trời, phao tiêu. Mực nước trung bình z = 8 m.'}

def duong_deo(t):
    """Tim đường đèo theo t từ 0 đến 1: ba khúc cua tay áo leo từ z 6 lên z 70."""
    n = 4; k = min(n - 1, int(t * n)); u = t * n - k; d = 1 if k % 2 == 0 else -1
    x = d * (-95 + 190 * (u * u * (3 - 2 * u))); y = -95 + 44 * (k + max(0, (u - .72) / .28) ** 2 * .5 + min(1, u / .28) ** .5 * .5 - .5) ; return Vector((x, y, 6 + 64 * t))
def cao_deo(x, y):
    """Sườn núi dốc dần về phía sau, có gân đá; bậc đường được san phẳng khi dựng."""
    s = (y + 150) / 300; h = 4 + 92 * max(0, s) ** 1.25 + 9 * noise.fractal(Vector((x * .012, y * .012, 3.1)), 1, 2, 4) * (.3 + s); return max(0, h * (1 - .30 * max(0, (abs(x) - 120) / 90)))

def dung(ma, d):
    t0 = time.monotonic(); d = Path(d); d.mkdir(parents=True, exist_ok=True); k = int(ma[-3:]); r = random.Random(20970900 + k)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'
    def col(n): c = bpy.data.collections.new(f'{ma}_{n}'); s.collection.children.link(c); return c
    model, stage = col('kien_truc'), col('anh_sang_va_mau'); goc = bpy.data.objects.new(f'{ma}_goc', None); model.objects.link(goc)
    def vl(n, c, ro=.7, me=0, gl=0):
        m = bpy.data.materials.new(f'{ma}_{n}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = gl; return m
    def luoi(n, V, F, m, loc=(0, 0, 0), rot=None, c=None, tron=False):
        me = bpy.data.meshes.new(f'{ma}_{n}'); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.materials.append(m); o = bpy.data.objects.new(f'{ma}_{n}', me); (c or model).objects.link(o); o.location = loc
        if rot is not None: o.rotation_euler = rot
        if not c: o.parent = goc
        if tron: [setattr(p, 'use_smooth', True) for p in me.polygons]
        return o
    HOP = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    def hop(n, p, kt, m, rot=None, c=None): x, y, z = (v / 2 for v in kt); return luoi(n, [(a * x, b * y, e * z) for e in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], HOP, m, p, rot, c)
    def tru(n, p, r0, r1, h, m, seg=24, rot=None): V = [(q * cos(2 * pi * i / seg), q * sin(2 * pi * i / seg), z) for q, z in ((r0, 0), (r1, h)) for i in range(seg)]; return luoi(n, V, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))], m, p, rot)
    def mat(n, f, x0, x1, y0, y1, nx, ny, m, tron=True): V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]; V = [(x, y, f(x, y)) for x, y, _ in V]; return luoi(n, V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, tron=tron)
    def dai(n, P, rong, day, m, them=0):
        V = []; F = []
        for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]); t.z = 0; t.normalize(); q = Vector((-t.y, t.x, 0)); V += [p + q * (e * rong / 2 + them) + Vector((0, 0, z)) for z in (0, -day) for e in (-1, 1)]
        for i in range(len(P) - 1): a, b = 4 * i, 4 * i + 4; F += [(a, a + 1, b + 1, b)[::-1], (a + 2, b + 2, b + 3, a + 3)[::-1], (a, b, b + 2, a + 2)[::-1], (a + 1, a + 3, b + 3, b + 1)[::-1]]
        F += [(0, 2, 3, 1)[::-1], tuple(4 * len(P) - 4 + i for i in (0, 1, 3, 2))[::-1]]; return luoi(n, V, F, m)
    thep, gi, cam, toi, vang, bt = vl('thep', (.20, .21, .22), .5, .6), vl('gi', (.26, .11, .045), .85), vl('cam', (.62, .20, .035), .6), vl('toi', (.03, .032, .035), .8), vl('den_am', (1, .62, .24), .5, 0, 5), vl('be_tong', (.34, .335, .32), .9)
    if k == 7:
        hop('nen_bai', (0, 0, .15), (170, 150, .30), vl('dat_dau', (.12, .095, .075), .95)); mau = [vl(f'xe_ep_{i}', c, .6, .3) for i, c in enumerate(((.42, .10, .05), (.13, .20, .26), (.40, .36, .27), (.10, .10, .11), (.45, .30, .07)))]
        for a, (cx, cy, nx, ny, nz) in enumerate(((-48, 28, 6, 9, 11), (44, 34, 6, 8, 9), (-52, -34, 5, 6, 6))):
            for z in range(nz):
                for i in range(max(1, nx - z // 2)):
                    for j in range(max(1, ny - z * ny // (nz + 1))): r.random() < .93 and hop('khoi_xe_ep', (cx + (i - (nx - z // 2 - 1) / 2) * 4.7 + r.uniform(-.25, .25), cy + (j - (ny - z * ny // (nz + 1) - 1) / 2) * 2.15 + r.uniform(-.15, .15), .30 + .48 + z * .95), (4.3, 1.85, .93), r.choice(mau), (0, 0, R(r.uniform(-5, 5))))
        tru('lo_nung', (12, 50, .30), 6.0, 5.2, 11, gi, 32); tru('co_lo_nung', (12, 50, 11.3), 5.2, 2.2, 4.5, thep, 32); tru('ong_khoi_lo', (12, 50, 15.8), 1.5, 1.15, 21, thep, 24); hop('mieng_lo', (12, 44.2, 2.6), (3.4, .8, 2.6), vang)
        for e in (-1, 1): hop('ray_cau_truc', (e * 17, -2, .42), (.34, 126, .24), thep); [hop('chan_cau_truc', (e * 17, -8 + b * 4.2, 8.4), (.75, .75, 15.8), cam) for b in (-1, 1)]; hop('gam_chan_cau', (e * 17, -8, 1.0), (1.1, 10.6, 1.1), thep)
        [hop('dam_cau_truc', (0, -8 + b * 1.7, 17.1), (41, .9, 1.7), cam) for b in (-1, 1)]; hop('xe_con_cau_truc', (5, -8, 18.5), (3.2, 4.6, 1.2), thep); tru('cap_nam_cham', (5, -8, 9.3), .07, .07, 8.6, toi, 8); tru('nam_cham', (5, -8, 8.4), 1.9, 1.5, .95, thep, 32); hop('ca_bin_cau', (13.4, -8, 15.0), (2.2, 2.4, 2.3), thep)
        o = luoi('manh_tau_roi', [Vector((x, y, z)) for x, y, z in ((-7, -2, 0), (6, -3.2, 0), (8.5, 1.5, 0), (-4, 3.4, 0), (-3, -1.2, 9.5), (4.5, -1.8, 13.5), (5.2, .9, 12.0), (-2, 1.6, 8.0))], HOP, vl('vo_trang', (.78, .80, .82), .35), (2, 12, 1.75), (R(9), R(-6), R(24)))
        [hop('cot_cong', (e * 7.5, -70, 4.3), (.9, .9, 8), gi) for e in (-1, 1)]; hop('bien_cong', (0, -70, 7.7), (15.9, .4, 1.9), cam); [hop('hang_rao', (e * 46, -70, 1.7), (75, .16, 2.8), gi) for e in (-1, 1)]; hop('nha_can_xe', (15, -58, 1.95), (6, 4.2, 3.3), thep); hop('ban_can', (0, -56, .36), (4.2, 14, .12), bt); cam_, tam_, span, pw = (118, -168, 104), (0, 2, 8), 196, 5.2
    if k == 8:
        hop('mat_dat', (0, 0, .15), (330, 90, .30), vl('dat_xam', (.16, .15, .135), .95)); hop('duong_duoi_cau', (45, 0, .34), (13, 90, .08), toi); mau = [vl(f'xe_{i}', c, .4, .3) for i, c in enumerate(((.50, .09, .05), (.12, .24, .36), (.55, .52, .45), (.60, .38, .06)))]; Zc = 18.0
        roi = {4: (-3.2, 9), 5: (-9.5, -15), 6: (-4.6, -8)}; hop('nen_dap_trai', (-157.5, 0, 8.6), (15, 24, 16.6), bt); hop('nen_dap_phai', (157.5, 0, 8.6), (15, 24, 16.6), bt)
        for i in range(11):
            x = -150 + 30 * i; ng = i in (5, 6); [tru('cot_tru', (x, e * 5.2, .30), 1.15, 1.15, (9.5 if ng and e > 0 else 14.6), bt, 20) for e in (-1, 1)]; hop('xa_mu', (x, 0, 15.6 if not ng else 12.4), (2.6, 17, 1.7), bt, None if not ng else (R(16 if i == 5 else -11), 0, 0))
        for i in range(10):
            x = -135 + 30 * i; dz, g = roi.get(i, (0, 0))
            for j in range(4): u = -11.25 + 7.5 * j; q = u * sin(R(-g)); hop(f'nhip_{i + 1:02d}_manh', (x + u * cos(R(g)), r.uniform(-.25, .25) if dz else 0, Zc - .7 + dz + q + (r.uniform(-.5, .3) if dz else 0)), (7.36, 17.4, 1.35), bt, (R(r.uniform(-5, 5)) if dz else 0, R(g + r.uniform(-4, 4)) if dz else 0, R(r.uniform(-3, 3)) if dz else 0)); (not dz) and [hop('lan_can', (x + u, e * 8.45, Zc + .5), (7.3, .26, 1.0), bt) for e in (-1, 1)]
        for i in range(24): x = r.choice((r.uniform(-140, -34), r.uniform(66, 140))); y = r.choice((-5.8, -2.1, 2.1, 5.8)) + r.uniform(-.3, .3); hop('xe_tren_cau', (x, y, Zc + .72), (4.4, 1.8, 1.4), r.choice(mau), (0, 0, R(r.uniform(-9, 9))))
        [hop('tang_vo', (r.uniform(-18, 62), r.uniform(-20, 20), .30 + z / 2), (r.uniform(1.5, 5), r.uniform(1.2, 3.6), z), bt, (0, 0, r.uniform(0, 3))) for z in [r.uniform(.5, 1.8) for _ in range(26)]]; cam_, tam_, span, pw = (150, -260, 120), (6, 0, 8), 345, 8
    if k == 11:
        hop('de_nui', (0, 0, 1.3), (420, 300, 2.6), vl('da_nen', (.10, .105, .115), .9))
        P = [duong_deo(i / 160) for i in range(161)]
        def h(x, y):
            z = cao_deo(x, y); q = min(P, key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2); a = hypot(q.x - x, q.y - y); t = max(0, min(1, (a - 6) / 15)); t = t * t * (3 - 2 * t); return max(0, q.z * (1 - t) + z * t)
        mat('suon_nui_tuyet', h, -210, 210, -150, 150, 140, 100, vl('tuyet', (.74, .79, .86), .8)); dai('mat_duong_deo', [p + Vector((0, 0, .32)) for p in P], 8.4, .3, vl('nhua_duong', (.055, .06, .066), .8))
        for i in range(2, 160, 2): p, q = P[i], P[i + 1]; t = (q - p); t.z = 0; t.normalize(); n = Vector((-t.y, t.x, 0)); n = n if n.y < 0 else -n; hop('coc_lan_can', p + n * 4.7 + Vector((0, 0, .85)), (.22, .22, 1.2), cam)
        zt = h(8, 118); hop('san_tram_gac', (8, 118, zt + .4), (20, 14, 1.4), bt); hop('tram_gac', (4, 119, zt + 3.0), (7.5, 5.5, 3.8), gi); hop('cua_so_tram', (4, 116.2, zt + 3.4), (4.6, .1, 1.3), vang); tru('cot_ra_da', (13, 119, zt + 1.1), .32, .22, 7.5, thep, 12); V = [(2.7 * q * cos(2 * pi * i / 24), .62 * q * q, 2.7 * q * sin(2 * pi * i / 24)) for q in (.05, .4, .7, 1) for i in range(24)]; luoi('chao_ra_da', V, [(j * 24 + i, j * 24 + (i + 1) % 24, (j + 1) * 24 + (i + 1) % 24, (j + 1) * 24 + i) for j in range(3) for i in range(24)], cam, (13, 118.4, zt + 9.4), (R(20), 0, R(180))); [tru('mom_da', (x, y, h(x, y) - 1), z * .6, z * .12, z, vl('da', (.11, .115, .125), .9), 7) for x, y, z in [(r.uniform(-190, 190), r.uniform(-60, 140), r.uniform(4, 13)) for _ in range(40)] if min(hypot(p.x - x, p.y - y) for p in P) > 14 and hypot(x - 8, y - 118) > 22]; cam_, tam_, span, pw = (150, -330, 250), (0, 8, 46), 470, 11
    if k == 19:
        f = lambda x, y: max(0, 3.0 + 1.3 * noise.fractal(Vector((x * .016, y * .016, 7)), 1, 2, 4) + (22 * max(0, min(1, (x - 95) / 40)) ** 1.5 if x > 95 else 0)); mat('day_bien_kho', f, -260, 200, -300, 300, 115, 150, vl('muoi_bun', (.44, .36, .27), .95)); Q = [Vector((34 + 26 * sin(y * .0105), y, 8.2)) for y in range(-300, 301, 6)]; dai('nen_duong_dap', [q - Vector((0, 0, .30)) for q in Q], 19, 7.6, vl('ta_luy', (.30, .25, .19), .95)); dai('mat_duong', Q, 13.5, .30, vl('nhua', (.075, .072, .068), .85))
        for i in range(1, 100, 2): p, q = Q[i], Q[i + 1]; [hop('coc_tieu', (p.x + e * 7.2, p.y, 8.65), (.2, .2, .95), cam) for e in (-1, 1)]
        def tau(p, dai_, rong, cao, g, ng):
            st = [(-.5, .35, .25), (-.42, .92, .02), (-.1, 1, 0), (.25, .96, 0), (.42, .55, .04), (.5, .05, .30)]; V = [];
            for u, w, z0 in st: V += [(a * rong / 2 * w * b, u * dai_, cao * (z0 + (1 - z0) * c)) for a, b, c in ((-1, 1, 1), (-1, .86, .35), (-1, .25, 0), (1, .25, 0), (1, .86, .35), (1, 1, 1))]
            F = [(6 * i + j, 6 * i + (j + 1) % 6, 6 * i + 6 + (j + 1) % 6, 6 * i + 6 + j) for i in range(5) for j in range(6)] + [tuple(range(6))[::-1], tuple(range(30, 36))]; luoi('xac_tau', V, F, gi, p, (R(ng * .2), R(ng), R(g))); M = Matrix.Translation(p) @ Matrix.Rotation(R(g), 4, 'Z') @ Matrix.Rotation(R(ng), 4, 'Y'); hop('lau_tau', M @ Vector((0, -dai_ * .30, cao + rong * .22)), (rong * .72, dai_ * .15, rong * .5), thep, (0, R(ng), R(g)))
        tau((-62, 40, 4.3), 92, 17, 13, 24, 11); tau((-118, -96, 3.5), 58, 12, 9, -38, -17); tau((-36, 176, 3.0), 44, 9.5, 7, 70, 14); tru('hai_dang', (128, 170, 21), 4.2, 2.8, 26, vl('voi', (.62, .60, .55), .85), 24); tru('den_hai_dang', (128, 170, 47), 2.0, 2.0, 3.4, vang, 20); cam_, tam_, span, pw = (-330, -400, 230), (-14, 20, 8), 440, 11
    if k == 28:
        def song(x, y, a): return sum(q * sin((x * cos(R(g)) + y * sin(R(g))) * 2 * pi / l + f0) for q, g, l, f0 in ((.9, 96, 74, 0), (.62, 71, 47, 1.7), (.40, 124, 29, 3.1), (.22, 88, 17, .6))) * a
        bien = lambda x, y: 8 + song(x, y, .16 + 1.75 * max(0, min(1, (y + 40) / 260)) ** 1.4); xanh = vl('nuoc_em', (.035, .13, .15), .42); mat('mat_bien_em', bien, -400, 400, -400, 0, 200, 100, xanh); mat('mat_bien_dong', bien, -400, 400, 0, 400, 200, 100, vl('nuoc_dong', (.02, .07, .095), .42)); hop('day_khoi_nuoc', (0, 0, 1.0), (800, 800, 2.0), vl('nuoc_sau', (.008, .03, .042), .3))
        for i in range(3): V = [(-400, 0, 0), (400, 0, 0), (400, 0, 12 + 8 * i), (-400, 0, 12 + 8 * i)]; o = luoi('dai_suong', V, [(0, 1, 2, 3)], vl(f'suong_{i}', (.62, .68, .71), 1), (0, 330 + 24 * i, 8)); b = o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .30
        tru('phao_tieu', (-38, -120, 7.2), 1.5, 1.5, 1.7, cam, 24); tru('thap_phao_tieu', (-38, -120, 8.9), .95, .30, 3.6, cam, 8); tru('den_phao_tieu', (-38, -120, 12.5), .22, .22, .4, vang, 12); cam_, tam_, span, pw = (-230, -620, 260), (0, 0, 6), 600, 15
    nen = hop('san_xam_trung_bay', (0, 0, -.11), (2600, 2600, .2), vl('san_xam', (.30, .31, .32), .9), None, stage); dich = Vector(tam_)
    for n, p, e, c, kt in (('chu', (-10, -13, 20), 5200, (1, .86, .70), 11), ('phu', (14, -6, 12), 2400, (.66, .78, 1), 10), ('vien', (3, 18, 13), 4200, (.68, .80, 1), 14)):
        L = bpy.data.lights.new(f'{ma}_{n}', 'AREA'); L.energy = e * pw ** 2; L.color = c; L.size = kt * pw; o = bpy.data.objects.new(L.name, L); stage.objects.link(o); o.location = Vector(p) * pw; o.rotation_euler = (dich - o.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new(f'{ma}_nen'); w.use_nodes = True; s.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (.24, .27, .31, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
    ca = bpy.data.cameras.new(f'{ma}_camera'); o = bpy.data.objects.new(f'{ma}_may_anh', ca); stage.objects.link(o); s.camera = o; o.location = cam_; ca.type = 'ORTHO'; ca.ortho_scale = span; ca.clip_end = 14000; o.rotation_euler = (dich - o.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 640, 360; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.image_settings.file_format = 'PNG'; s.render.filepath = '//preview.png'; bpy.context.preferences.filepaths.save_version = 0
    bpy.context.view_layer.update(); O = [o for o in model.objects if o.type == 'MESH']; Q = [o.matrix_world @ Vector(c) for o in O for c in o.bound_box]; lo, hi = ([f(q[i] for q in Q) for i in range(3)] for f in (min, max)); tg = sum(len(p.vertices) - 2 for o in O for p in o.data.polygons)
    bpy.ops.wm.save_as_mainfile(filepath=str(d / f'{ma}.blend'), compress=True); bpy.ops.render.render(write_still=True)
    (d / f'{ma}.py').write_text(f'from pathlib import Path\nimport runpy\np = Path(__file__).resolve()\nrunpy.run_path(str(p.parents[3] / "cong-cu/khuon/boi_canh_bo_sung.py"))["dung"](p.stem, p.parent)\n')
    st = json.loads((d / 'status.json').read_text()) if (d / 'status.json').exists() else {}; st.update(ma=ma, cap='V1', trang_thai=st.get('trang_thai', 'Lỗi') if st.get('trang_thai') != 'Đạt' else 'Đạt', seed=20970900 + k, tam_giac=tg, nguon='Tự dựng bằng mã trong cong-cu/khuon/boi_canh_bo_sung.py. ' + MO_TA[ma], giay_phep='Thuộc chủ dự án', phien_ban_cong_cu='Blender ' + bpy.app.version_string, loi_con_lai=['Bản khối V1, chưa có vật liệu và đồ kể chuyện'], cap_nhat=time.strftime('%Y-%m-%d', time.gmtime()), metrics=dict(giay=round(time.monotonic() - t0, 1), ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), min_z=round(lo[2], 3), rong_m=round(hi[0] - lo[0], 1), dai_m=round(hi[1] - lo[1], 1), cao_m=round(hi[2] - lo[2], 1)))
    st['qa'] = 'Dựng lại nền V1, chờ người kiểm độc lập.' if st['trang_thai'] != 'Đạt' else st.get('qa', ''); (d / 'status.json').write_text(json.dumps(st, ensure_ascii=False, indent=2) + '\n'); print('V1_CANH', ma, tg, [round(v, 1) for v in lo], [round(v, 1) for v in hi], flush=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for c, p in zip(a[::2], a[1::2]): dung(c, p)
