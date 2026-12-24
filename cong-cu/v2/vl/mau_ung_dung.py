"""Mẫu ứng dụng cho bảng thử vật liệu: lốp, khung kính, tường, mặt đất, đá, thân cây, vải phủ, tóc sợi, chóa đèn, màn hình."""
import bpy, math, random
from mathutils import Vector, noise
from bang_mau import simple
R90 = math.radians(90)

def cone(B, x, y, h=.45, z=0.0):  # cọc tiêu cao 45 cm: thước tỉ lệ thật
    s = 1 / B.S; o = simple(B.code + '_v2_coc_cam', (.62, .10, .012), .5); w = simple(B.code + '_v2_coc_trang', (.62, .62, .60), .5); a, b = [], []
    pr = [(.145, 0), (.145, .02), (.10, .025), (.022, h), (0, h)]
    me = B.grid(40, len(pr) - 1, lambda u, v: (pr[round(v * 4)][0] * s * math.cos(u * math.tau), pr[round(v * 4)][0] * s * math.sin(u * math.tau), pr[round(v * 4)][1] * s)); q = B.link('coc_tieu', me, o, (x, y, z)); 
    r1, r2 = .072, .056; me = B.grid(40, 1, lambda u, v: ((r1 + (r2 - r1) * v) * s * math.cos(u * math.tau), (r1 + (r2 - r1) * v) * s * math.sin(u * math.tau), (.19 + .09 * v) * s)); B.link('coc_vach', me, w, (x, y, z), smooth=True)

def tyre(B, c, d):  # lốp xe tải thật: hông tròn, khối gai lệch, hai lốp mới và bẩn
    for k, (m, x, y, R, W, lean) in enumerate(((d, 1.02, .42, .50, .30, 0), (c, .92, -.42, .36, .26, 1))):
        prof = [(.54, .30), (.56, .46), (.70, .52), (.88, .50), (.955, .42), (.965, .30), (.965, 0)]; prof = prof + [(a, -b) for a, b in prof[-2::-1]]; L = [0]
        for i in range(1, len(prof)): L.append(L[-1] + math.dist((prof[i][0] * R, prof[i][1] * W), (prof[i - 1][0] * R, prof[i - 1][1] * W)))
        def P(u, v): j = round(v * (len(prof) - 1)); r, w = prof[j]; a = u * math.tau; return (r * R * math.cos(a), w * W, r * R * math.sin(a))
        me = B.grid(144, len(prof) - 1, P, lambda u, v: (u * math.tau * R, L[round(v * (len(prof) - 1))])); rot = (0, 0, math.radians(18)) if not lean else (R90, 0, 0); loc = (x, y, R) if not lean else (x, y, W * .5)
        o = B.link(f'lop_{k}', me, m, loc, rot, True); q = o.modifiers.new('Tròn', 'SUBSURF'); q.levels = q.render_levels = 1
        n = 34; vs, fs = [], []
        for i in range(n):
            for row, (w0, w1, off) in enumerate(((-.47, -.27, 0), (-.22, -.02, .5), (.02, .22, 0), (.27, .47, .5))):
                a0 = (i + off + .09) / n * math.tau; a1 = a0 + .80 / n * math.tau; sk = .016 * (1 if row % 2 else -1); b = len(vs); lo, hi = .93 * R, (1.0 if abs(w0 + w1) < .5 else .985) * R
                for r, e in ((lo, 0), (hi - .004, 0), (hi, .006)):
                    for a, w in ((a0 + sk + e, w0 + e), (a1 + sk - e, w0 + e), (a1 - sk - e, w1 - e), (a0 - sk + e, w1 - e)): vs.append((r * math.cos(a), w * W, r * math.sin(a)))
                for t in (0, 4): fs += [(b + t + j, b + t + (j + 1) % 4, b + t + 4 + (j + 1) % 4, b + t + 4 + j) for j in range(4)]
                fs.append((b + 8, b + 9, b + 10, b + 11))
        me = bpy.data.meshes.new('gai'); me.from_pydata([Vector(v) * B.S for v in vs], [], fs); me.validate(); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); B.link(f'gai_{k}', me, m, loc, rot)
        rim = simple(B.code + f'_v2_vanh_{k}', (.25, .25, .255), .4, .9); B.cyl(f'vanh_{k}', loc, .55 * R, .40 * W, rim, (R90 + rot[0], 0, rot[2]) if not lean else (0, 0, 0), 64, .006); B.cyl(f'moay_{k}', loc, .20 * R, .62 * W, rim, (R90, 0, rot[2]) if not lean else (0, 0, 0), 32, .006)

def pane(B, c, d):  # hai ô kính trong khung thép; phía sau là thanh màu và chữ số để đọc độ trong
    fr = simple(B.code + '_v2_khung', (.045, .047, .05), .5, .6); L, H = .52, .43
    for i, col in enumerate(((.55, .09, .01), (.60, .42, .05), (.04, .25, .32), (.55, .55, .53), (.30, .05, .03))): B.box(f'thanh_mau_{i}', (.52 + i * .215, .78, .46), (.105, .05, .92), simple(B.code + f'_v2_mau_{i}', col, .6), .01)
    for k, (m, loc, tilt) in enumerate(((d, (.95, .34, .50), 84), (c, (.95, -.40, .27), 52))):
        o = B.box(f'kinh_{k}', loc, (2 * L, 2 * H if k == 0 else 1.6 * H, .014), m, .003, (math.radians(tilt), 0, 0)); h = H if k == 0 else .8 * H; rx = Vector((0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt))))
        for q in (-1, 1): B.box(f'khung_n_{k}{q}', Vector(loc) + rx * q * (h + .015), (2 * L + .08, .045, .05), fr, .008, (math.radians(tilt), 0, 0)); B.box(f'khung_d_{k}{q}', Vector(loc) + Vector((q * (L + .015), 0, 0)), (.045, 2 * h, .05), fr, .008, (math.radians(tilt), 0, 0))
    B.box('vat_sau', (.95, .02, .10), (.5, .10, .2), simple(B.code + '_v2_hop_cam', (.55, .11, .015), .5), .02)

def _patch(B, m, name, x0, x1, y0, y1, amp, sc, nx=120, ny=90, seed=0, lift=0.0, fn=None):
    """Mảng đất có thành dày, bề mặt gồ ghề thật; tọa độ vật thể liên tục để hai nửa nối nhau."""
    S = B.S
    def z(x, y):
        if fn: return fn(x * S, y * S) / S + .07 + lift
        return (noise.fractal(Vector((x * S * sc, y * S * sc, seed)), 1.0, 2.1, 5) * amp) / S + .07 + lift
    def P(u, v): x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * v; return (x, y, z(x, y))
    o = B.link(name, B.grid(nx, ny, P), m, smooth=True); sk = simple(B.code + '_v2_thanh', (.05, .05, .052), .8)
    for i, (a, b, n) in enumerate((((x0, y0), (x1, y0), nx), ((x1, y0), (x1, y1), ny), ((x0, y0), (x0, y1), ny))): B.link(f'{name}_thanh_{i}', B.grid(n, 1, lambda u, v: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) * v)), sk)
    return z
def flat(B, c, d): z = _patch(B, c, 'nen_sach', .28, .955, -.80, .85, 0, 1, 2, 2); _patch(B, d, 'nen_ban', .955, 1.63, -.80, .85, 0, 1, 2, 2); cone(B, .52, .52, z=.07)
def bang_ho(B, c, d):
    """Mặt hồ đóng băng: bể nước tối, bóng con vật bơi dưới tấm băng để thấy độ trong."""
    toi = simple(B.code + '_v2_day_ho', (.14, .40, .44), .9); ca = simple(B.code + '_v2_bong_vat', (.004, .008, .010), .8); th = simple(B.code + '_v2_thanh_be', (.05, .055, .06), .6)
    B.box('day_ho', (.955, .02, .006), (1.36, 1.66, .010), toi, 0); [B.box(f'thanh_{i}', q, k, th, .004) for i, (q, k) in enumerate((((.265, .02, .055), (.03, 1.70, .11)), ((1.645, .02, .055), (.03, 1.70, .11)), ((.955, -.825, .055), (1.41, .03, .11)), ((.955, .865, .055), (1.41, .03, .11))))]
    def than(u, v): a = u * math.tau; r = .100 * math.sin(math.pi * v) ** .75 * (1 - .62 * v) + .004; t = (v - .5) * 1.02; return (.955 + t * .90 + .30 * r * math.cos(a) * 0, .06 + .10 * math.sin(v * 4.4) + r * math.cos(a) * 1.0, .040 + r * .22 * math.sin(a))
    B.link('bong_con_vat', B.grid(28, 40, than, close_u=True), ca, smooth=True); [B.link(f'vay_{i}', B.grid(10, 6, lambda u, v, a=a, s_=s_, g=g: (.955 + (a - .5) * .92 + .16 * v * g + .10 * (u - .5) * (1 - v), .06 + .10 * math.sin(a * 4.4) + s_ * (.05 + .20 * v), .036)), ca) for i, (a, s_, g) in enumerate(((.30, 1, .9), (.30, -1, .9), (.66, 1, .8), (.66, -1, .8)))]
    for n, m, x0, x1 in (('nen_sach', c, .28, .955), ('nen_ban', d, .955, 1.63)): B.link(n, B.grid(2, 2, lambda u, v: (x0 + (x1 - x0) * u, -.81 + 1.66 * v, .100)), m)
    cone(B, .52, .60, z=.100)
def rough(B, c, d, amp=.05, sc=.8): z = _patch(B, c, 'nen_sach', .28, .955, -.80, .85, amp, sc); _patch(B, d, 'nen_ban', .955, 1.63, -.80, .85, amp, sc); cone(B, .52, .52, z=z(.52, .52) - .01 / B.S)
def drift(B, c, d): rough(B, c, d, .16, .45)
def dune(B, c, d): rough(B, c, d, .20, .38)
def wall(B, c, d):  # tường đứng nửa sạch nửa bẩn, bệ ngang phía trước
    B.box('tuong_sach', (.62, .42, .62), (.67, .14, 1.24), c, .004); B.box('tuong_ban', (1.29, .42, .62), (.67, .14, 1.24), d, .004); B.box('be', (.95, -.34, .11), (1.34, .56, .22), c, .010); cone(B, 1.36, .12)
def tower(B, c, d):  # khối nhà kính thu nhỏ đúng tỉ lệ ô kính
    B.box('thap_1', (.72, .30, .70), (.52, .5, 1.4), c, 0); B.box('thap_2', (1.28, .46, .52), (.50, .5, 1.04), d, 0); B.box('thap_3', (1.12, -.36, .20), (.8, .44, .4), d, 0)
def crate(B, c, d):  # vách ván, thùng gỗ ghép ván
    B.box('vach', (.95, .46, .60), (1.34, .035, 1.2), d, .003)
    for i, (x, m) in enumerate(((.66, c), (1.27, d))): B.box(f'thung_{i}', (x, -.32 + .1 * i, .24), (.5, .46, .48), m, .006, (0, 0, math.radians(8 - 20 * i)))
    for i in range(3): B.box(f'nep_{i}', (.66, -.575, .07 + i * .17), (.53, .025, .06), c, .004, (0, R90 * 0, math.radians(8)))
def rock(B, c, d):
    for k, (m, x, y, r, sd, sq) in enumerate(((d, 1.08, .34, .60, 3, 1.05), (c, .70, -.46, .33, 9, .75), (c, 1.40, -.42, .22, 5, .8))):
        def P(u, v):
            a, b = u * math.tau, (v - .5) * math.pi; n = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); q = n * 1.25 + Vector((sd, sd * 2, 0)); f = 1 + .42 * noise.fractal(q * .9, 1, 2, 3); cell = noise.voronoi(q * 1.55)[0]; f += .20 * (cell[1] - cell[0]) + .035 * noise.fractal(q * 6, .8, 2, 4); return (n.x * r * f, n.y * r * f, max(-.02, n.z * r * f * sq + r * .52))
        B.link(f'da_{k}', B.grid(260, 130, P), m, (x, y, 0), smooth=True)
    cone(B, .47, .10)
def sea(B, c, d):
    def f(x, y): return .16 * math.sin(.9 * y + 1.2 * math.sin(.35 * x) + .3 * x) + .07 * math.sin(2.1 * x + 1.4 * y) + .05 * noise.fractal(Vector((x * .6, y * .6, 3)), 1, 2, 4)
    _patch(B, c, 'bien_lang', .28, .955, -.80, .85, 0, 1, fn=lambda x, y: .35 * f(x, y)); _patch(B, d, 'bien_dong', .955, 1.63, -.80, .85, 0, 1, fn=lambda x, y: (.35 + 1.0 * min(1, max(0, (x / B.S - .955) / .12))) * f(x, y)); cone(B, .52, .52, z=.05)
def trunk(B, c, d):  # thân cây bạnh gốc và khúc gỗ đổ
    def T(R, H, sd, flare):
        def P(u, v): a = u * math.tau; r = R * (1 + flare * math.exp(-v * 7) * (1 + .55 * math.sin(a * 5 + sd)) + .10 * noise.fractal(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, v * 2 + sd)), 1, 2, 4)); return (r * math.cos(a), r * math.sin(a), v * H)
        return P
    B.link('than_cay', B.grid(180, 120, T(.27, 1.32, 1, .75)), d, (1.12, .36, 0), smooth=True); o = B.link('khuc_do', B.grid(140, 100, T(.15, 1.05, 4, 0)), c, (.42, -.46, .16), (0, R90, math.radians(8)), True); cone(B, .52, .25)
def drape(B, c, d):  # vải phủ trên khối tròn, nếp rủ thật; UV mét theo tấm vải phẳng
    for k, (m, x, y, R, H, n, sd) in enumerate(((d, 1.06, .32, .36, .78, 9, 1), (c, .84, -.50, .24, .30, 7, 4))):
        ext = R + H * .96
        def P(u, v):
            px, py = (u - .5) * 2 * ext, (v - .5) * 2 * ext; r = math.hypot(px, py) + 1e-6; a = math.atan2(py, px); L = ext; r = min(r, L * 1.0) if r < L else L + (r - L) * .0; t = max(0, r - R); cap = min(r, R); w = 1 - math.exp(-t * 5 / max(H, .3)); fold = math.sin(a * n + .8 * math.sin(a * 3 + sd) + sd) ; rr = cap * (1 - .0) + w * (.10 + .075 * fold + .03 * math.sin(a * n * 2 + 2)) * (H / .78) ** .5; z = H - (cap / R) ** 4 * .035 - max(0, t - .02) * (1 - .05 * fold) + .012 * noise.noise(Vector((px * 6, py * 6, sd))); return (rr * math.cos(a), rr * math.sin(a), max(.004 + .004 * fold, z))
        B.link(f'vai_phu_{k}', B.grid(300, 300, P, lambda u, v: ((u - .5) * 2 * ext, (v - .5) * 2 * ext)), m, (x, y, 0), smooth=True)
def skin_form(B, c, d):  # khối cẳng tay và nắm: chỉ để đọc da, không phải người thật
    for k, (m, y, z, R) in enumerate(((d, .28, .30, .27), (c, -.42, .20, .19))):
        def P(u, v): a = u * math.tau; t = v * 2 - 1; r = R * (.92 - .16 * t + .10 * math.sin(v * 5.2 + .6) + .05 * math.cos(a * 2 + 1.3 * t) + .02 * noise.fractal(Vector((math.cos(a) * 2, math.sin(a) * 2, v * 4 + k)), 1, 2, 3)) * (1 - max(0, abs(t) - .80) ** 2 * 18); return (r * math.cos(a) * .92, r * math.sin(a), t * .66)
        B.link(f'cang_tay_{k}', B.grid(200, 160, P), m, (.96, y, z + .02), (0, R90, math.radians(6 - 12 * k)), True)
def hair(B, c, d):  # lọn tóc dài và mảng râu bằng sợi Cycles thật
    S = B.S; rnd = random.Random(11); base = simple(B.code + '_v2_da_dau', (.19, .10, .065), .6)
    def strands(name, m, items, r0, r1):
        n = len(items); k = len(items[0]); h = bpy.data.hair_curves.new(B.code + '_v2_' + name); h.add_curves([k] * n); P, Rr = [], []
        for pts in items:
            for i, q in enumerate(pts): P += [q[0] * S, q[1] * S, q[2] * S]; Rr.append((r0 + (r1 - r0) * (i / (k - 1)) ** 1.5))
        h.points.foreach_set('position', P); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', Rr); h.materials.append(m); o = bpy.data.objects.new(B.code + '_v2_' + name, h); B.col.objects.link(o); return o
    for j, (m, y0, z0, W, H, n) in enumerate(((d, .34, 1.12, .52, 1.05, 5200), (c, -.40, .52, .36, .50, 3200))):
        locks = [(rnd.uniform(-W, W), rnd.uniform(-.06, .06), rnd.uniform(0, 6.28), rnd.uniform(.02, .055), rnd.uniform(.86, 1.0)) for _ in range(46)]; it = []
        for i in range(n):
            L = locks[i % 46]; ox, oy = rnd.gauss(0, .026), rnd.gauss(0, .024); ln = H * L[4] * rnd.uniform(.86, 1.0); fly = rnd.random() < .05; pts = []
            for t in range(15): q = t / 14; w = math.sin(q * 5.5 + L[2]) * L[3] * q; cl = 1 - .60 * q; f = (rnd.uniform(-.02, .02) if fly else 0) * q; pts.append((.95 + L[0] * (1 - .10 * q) + ox * cl + w + f * 3, y0 + L[1] + oy * cl - .10 * math.sin(q * 2.2) + .3 * w + f, z0 - ln * q + .05 * math.sin(min(1, q * 6) * math.pi) * .6))
            it.append(pts)
        strands(f'loc_toc_{j}', m, it, .000055, .000018); B.box(f'thanh_do_{j}', (.95, y0 + .02, z0 + .005), (2 * W + .12, .16, .05), base, .02)
def lamp(B, c, d):  # hai chóa đèn tròn có vành và lưng, một sáng một bám bẩn
    ring = simple(B.code + '_v2_vanh_den', (.20, .20, .205), .32, .95); body = simple(B.code + '_v2_vo_den', (.33, .075, .012), .55); s = 1 / B.S; R = .115 * s
    for k, (m, x, y, z) in enumerate(((c, .62, .18, .62), (d, 1.28, .18, .62))):
        def P(u, v): a = u * math.tau; r = R * v; return (r * math.cos(a), -.030 * s * math.cos(v * R90) , r * math.sin(a))
        def UV(u, v): a = u * math.tau; return (R * v * math.cos(a), R * v * math.sin(a))
        B.link(f'mat_den_{k}', B.grid(96, 24, P, UV), m, (x, y - .02 * s, z), smooth=True); o = B.link(f'vanh_{k}', B.grid(96, 16, lambda u, v: ((R * 1.05 + .013 * s * math.cos(v * math.tau)) * math.cos(u * math.tau), .020 * s * math.sin(v * math.tau), (R * 1.05 + .013 * s * math.cos(v * math.tau)) * math.sin(u * math.tau))), ring, (x, y - .02 * s, z), smooth=True)
        B.cyl(f'lung_{k}', (x, y + .05 * s, z), R * 1.08, .14 * s, body, (R90, 0, 0), 64, .01); l = bpy.data.lights.new(f'{B.code}_v2_toa_{k}', 'SPOT'); l.energy = 9 if k == 0 else 4; l.color = (1, .62, .26); l.spot_size = math.radians(95); l.spot_blend = .8; l.shadow_soft_size = .08; q = bpy.data.objects.new(l.name, l); B.col.objects.link(q); q.location = Vector((x, y - .07 * s, z)) * B.S; q.rotation_euler = (math.radians(62), 0, 0)
    B.box('go_den', (.95, .42, .62), (1.34, .12, .60), body, .03)
def strip(B, c, d):  # tấm vỏ trắng có khe sáng liền, chia nửa sạch nửa bẩn, và cột đứng
    B.box('vo_sach', (.62, .34, .52), (.66, .10, 1.04), c, .025); B.box('vo_ban', (1.29, .34, .52), (.66, .10, 1.04), d, .025); B.cyl('tru', (.95, -.42, .24), .17, .48, c, (0, 0, 0), 96, .02)
def screen(B, c, d):  # bảng Lõi 40 x 25 cm có khung kim loại, một nghiêng trên bàn
    fr = simple(B.code + '_v2_khung_man', (.06, .062, .066), .42, .85); s = 1 / B.S
    for k, (m, loc, t, q) in enumerate(((c, (.95, .36, .56), 84, 1.0), (d, (.95, -.42, .20), 30, .84))):
        R = (math.radians(t), 0, 0); w, h = .40 * s * q, .25 * s * q; B.link(f'man_hinh_{k}', B.grid(2, 2, lambda u, v: ((u - .5) * w, (v - .5) * h, 0), lambda u, v: ((u - .5) * .40 * s, (v - .5) * .25 * s)), m, loc, R); n = Vector((0, 0, 1)); n.rotate(__import__('mathutils').Euler(R)); B.box(f'khung_man_{k}', Vector(loc) - n * .032, (w + .09, h + .09, .05), fr, .014, R)
        up = Vector((0, 1, 0)); up.rotate(__import__('mathutils').Euler(R))
        for g in (-1, 1): B.box(f'nep_n_{k}{g}', Vector(loc) + up * g * (h / 2 + .022), (w + .09, .044, .03), fr, .008, R); B.box(f'nep_d_{k}{g}', Vector(loc) + Vector((g * (w / 2 + .022), 0, 0)), (.044, h, .03), fr, .008, R)
