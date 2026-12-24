"""MAY-075: trạm vũ trụ cũ (phim 45, 46, 51): lõi, đài quan sát, sáu nhánh giàn mang mô-đun và cánh pin; tách từng nhánh, vỏ vỡ theo mảnh."""
from nhom_083 import *
from nhom_057 import _dem_mat
from nhom_081 import _N, T

def m075(D):
    _dem_mat(D); rnd = random.Random(75); son = lambda c, s, t, **k: D.paint(c, tuple(min(1, q * 1.30 + .03) for q in c), **{**dict(lot=(.095, .088, .080), rough=.58, ban=.74, xuoc=.45, gi=.16, tl=.24, seed=75 + s, ten=t, coat=0, chip=-.05), **k})
    TR, XA, XS, CA, GA = son((.36, .355, .335), .1, 'vo_trang_cu'), son((.215, .220, .222), .2, 'vo_xam'), son((.105, .108, .112), .3, 'vo_xam_sam'), son((.340, .160, .042), .4, 'vo_cam_bac', gi=.30), son((.055, .056, .058), .5, 'khung_gam', chip=-.08); D.chung_goc(TR, XA, XS, CA, GA)
    TB, AM, DV, DO, TOI = D.tron('thep_bac', (.36, .355, .345), .38, .9), D.tron('cua_am', (1, .66, .30), .4, 0, 2.6), D.tron('den_vang_nho', (1, .62, .22), .35, 0, 9.0), D.tron('den_do', (1, .06, .02), .35, 0, 7.0), D.tron('khe_toi', (.012, .012, .013), .8); LA = D.paint((.48, .30, .085), (.60, .40, .14), rough=.30, ban=.35, xuoc=.4, gi=0, tl=1.1, seed=75.6, ten='la_cach_nhiet', coat=.05, chip=-.05); NT = D.tron('long_trong', (.20, .185, .160), .75); TH = D.tron('thung_do', (.120, .165, .160), .7); CH = D.tron('chu_son', (.055, .058, .062), .8)
    PIN = D.tron('te_bao_pin', (.012, .026, .075), .16, .35); PIN2 = D.tron('te_bao_pin_cu', (.022, .034, .060), .38, .2); MM = [TR, XA, XS, CA, GA, TB, AM, DV, DO, TOI, LA, NT, TH, PIN, PIN2, CH]; thay = lambda t, L, goc=34: D.thay(t, L, *MM, goc=goc); them = lambda t, L, goc=34: D.them(t, L, *MM, goc=goc)
    nhe = lambda x: x * x * (3 - 2 * x); kep = lambda x: max(0., min(1., x)); theo = lambda cha, con: (lambda t: cha(t).inverted() @ con(t))
    def coc(L, p, ax, r, k=5, k2=4):   # vòng khớp nối có vấu kẹp
        L.lathe([(r * .80, -.18), (r, -.18), (r * 1.06, -.10), (r * 1.06, .10), (r, .18), (r * .80, .18), (r * .80, -.18)], p, ax, 28, k); q = (X if ax == 'X' else Vector(ax)).to_track_quat('Z', 'Y').to_matrix(); [L.box(Vector(p) + q @ Vector((r * 1.10 * math.cos(a), r * 1.10 * math.sin(a), 0)), (.20, .30, .34), .03, 1, q.to_4x4().to_3x3() @ Matrix.Rotation(a, 3, 'Z'), k2) for a in [math.tau * i / 8 for i in range(8)]]
    # ===== lõi trục X
    ZC = 13.12; L = Luoi(); PC = [(0, -9.52), (1.0, -9.52), (1.05, -9.3), (1.5, -9.0), (2.05, -8.7), (2.45, -8.2), (2.52, -7.8), (2.52, 7.8), (2.45, 8.2), (2.05, 8.7), (1.5, 9.0), (1.05, 9.3), (1.0, 9.52), (0, 9.52)]; L.lathe(PC, (0, 0, ZC), 'X', 48, 1)
    fc = lambda x, a, o=0.: Vector((x, (2.52 + o) * math.sin(a), ZC + (2.52 + o) * math.cos(a)))
    x = -7.7
    while x < 7.5:
        l = rnd.choice((1.1, 1.6, 2.2)); x1 = min(7.7, x + l); n = rnd.choice((7, 8, 9)); a0 = rnd.random()
        for i in range(n):
            if rnd.random() < .10: continue
            g = lambda u, v, d, i=i, x=x, x1=x1, n=n, a0=a0: fc(x + .05 + (x1 - x - .1) * v, a0 + math.tau * (i + .025 + .95 * u) / n, d); k = rnd.choice((0, 0, 0, 1, 1, 2, 3)); d = rnd.choice((.05, .08)); m = 4; V = [g(j / m, v, d) for v in (0, 1) for j in range(m + 1)] + [g(j / m, v, 0) for v in (0, 1) for j in range(m + 1)]; q = m + 1; L.raw(V, [(j, q + j, q + j + 1, j + 1) for j in range(m)] + [(2 * q + j, j, j + 1, 2 * q + j + 1) for j in range(m)] + [(q + j, 3 * q + j, 3 * q + j + 1, q + j + 1) for j in range(m)] + [(0, 2 * q, 3 * q, q), (m, q + m, 3 * q + m, 2 * q + m)], k)
        x = x1
    [L.ring((x, 0, ZC), 2.62, .10, 'X', 48, 6, 4) for x in (-7.75, -4.1, 0, 4.1, 7.75)]; [coc(L, (s * 9.5, 0, ZC), 'X', 1.18) for s in (-1, 1)]
    for s in (-1, 1):
        for i in range(7): p = fc(-5.6 + 1.85 * i, s * math.pi / 2, .10); L.lathe([(.26, 0), (.36, 0), (.37, .06), (.27, .07)], p, (0, s, 0), 18, 4); L.lathe([(0, .02), (.27, .03)], p, (0, s, 0), 18, 6 if rnd.random() < .7 else 9)
        [L.tube([fc(x, s * a, .22) for x in (-7.2, -3, 1, 5, 7.2)], r, 7, k) for a, r, k in (((1.05, .10, 5), (1.14, .06, 3), (2.15, .12, 4)) if s > 0 else ((.70, .10, 5), (.61, .06, 3), (2.15, .12, 4)))]
    ab = lambda v: -(math.pi / 2 - .30 - v / 2.6); L.grid(6, 5, lambda u, v: fc(-.12 - 3.86 * u, ab(1.15 * v), .125), 0); L.raw([fc(x, ab(v), o) for o in (.0, .125) for x, v in ((-3.98, 0), (-.12, 0), (-.12, 1.15), (-3.98, 1.15))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 4); cuon(L, 'TRẠM SỐ 9', .70, lambda u, v, o: fc(-2.05 + u, ab(.55 + v), .13 + o), 15, .01, 6); L.cyl((0, 0, 10.35), 2.6, 1.7, 'Z', 36, .12, 2); L.cyl((0, 0, 9.45), 1.7, .5, 'Z', 30, .06, 4); L.ring((0, 0, 10.35), 2.66, .12, 'Z', 40, 6, 3); L.cyl((0, 0, 15.45), 2.1, .5, 'Z', 32, .05, 4); [L.box((2.62 * math.cos(a), 2.62 * math.sin(a), 10.35), (.10, .34, .30), .02, 1, (0, 0, math.degrees(a)), 6) for a in [math.tau * i / 14 for i in range(14)]]; [L.lathe([(0, -.5), (.62, -.45), (.80, 0), (.62, .45), (0, .5)], (x, y, ZC + 2.95), 'X', 18, k) for x, y, k in ((-6.2, .7, 10), (-6.2, -.7, 0), (6.4, .6, 10))]; thay('modul_Mesh_29', L)
    # ===== đài quan sát tròn trên nóc
    L = Luoi(); L.lathe([(0, 15.42), (3.2, 15.42), (3.75, 15.56), (3.98, 15.78), (3.98, 16.24), (3.80, 16.42), (3.35, 16.52), (3.1, 16.55), (3.0, 16.72), (2.2, 17.15), (1.1, 17.38), (0, 17.42)], (0, 0, 0), 'Z', 60, 3); L.ring((0, 0, 15.82), 4.02, .055, 'Z', 60, 5, 4); L.ring((0, 0, 16.22), 4.02, .055, 'Z', 60, 5, 4); [L.tube([Vector((r * math.cos(a), r * math.sin(a), z)) for r, z in ((3.05, 16.74), (2.2, 17.19), (1.1, 17.42))], .05, 5, 4) for a in [math.tau * i / 12 for i in range(12)]]; [L.box((3.45 * math.cos(a), 3.45 * math.sin(a), 16.56), (.4, .55, .16), .03, 1, (0, 0, math.degrees(a)), rnd.choice((1, 2, 0))) for a in [math.tau * i / 10 + .2 for i in range(10)]]; L.cyl((0, 0, 17.5), .5, .25, 'Z', 20, .04, 5); vq = thay('vong_quan_sat', L)
    for i, q in enumerate(D.nhom('den_cua_so')): c = D.bb(q)[0]; d = Vector((c.x, c.y, 0)).normalized(); M3 = Matrix((d, Z.cross(d), Z)).transposed(); L = Luoi(); L.box(d * 4.0 + Z * 16.02, (.14, 1.12, .34), .03, 1, M3, 4); L.box(d * 4.045 + Z * 16.02, (.08, .96, .20), 0, 1, M3, 6 if i % 5 != 3 else 9); [L.box(d * 4.07 + Z * 16.02 + Z.cross(d) * e, (.06, .05, .24), 0, 1, M3, 4) for e in (-.18, .18)]; thay(q.name, L)
    p = Vector((0, 0, 17.62)); L = Luoi(); L.tube([p, p + Z * .9], .09, 8, 5); f = lambda u, v: p + Z * 1.5 + Vector((1.45 * v * math.cos(math.tau * u), .62 * v * v - .35, 1.45 * v * math.sin(math.tau * u))) ; L.grid(30, 5, lambda u, v: f(u, .04 + .96 * v), 0, closeu=True); L.grid(30, 5, lambda u, v: f(1 - u, .04 + .96 * v) + Vector((0, .05, 0)) * -1, 1, closeu=True); [L.tube([f(a, .9), p + Z * 1.5 + Vector((0, .95, 0))], .03, 5, 5) for a in (0, .33, .67)]; L.box(p + Z * 1.5 + Vector((0, .95, 0)), (.2, .2, .2), .02, 1, None, 3); chao = them('chao_vien_thong', L, 50); L = Luoi(); [L.tube([(x, y, 17.0), (x, y, 17.0 + h)], .035, 5, 5) for x, y, h in ((1.7, .6, 2.6), (-1.5, -.9, 1.9))]; [L.ell((x, y, 17.0 + h), (.14, .14, .14), None, 8, 8, 5) for x, y, h in ((1.7, .6, 2.6), (-1.5, -.9, 1.9))]; them('cot_an_ten', L)
    L = Luoi(); L.lathe([(0, .21), (1.4, .21), (1.9, .15), (2.05, .06), (2.05, 0), (0, 0)], (0, 0, 0), 'Z', 48, 4); L.ring((0, 0, .16), 1.55, .05, 'Z', 44, 5, 3); thay('de_mo_hinh', L); L = Luoi(); L.lathe([(.42, .20), (.30, .5), (.16, 1.4), (.13, 8.6), (.30, 9.2), (0, 9.2)], (0, 0, 0), 'Z', 20, 4); thay('tru_tiem_canh', L)
    # ===== sáu nhánh
    def ban_kinh(k, a, v):
        r = 2.24; dau = min(1, min(v, 1 - v) / .10); r *= .80 + .20 * math.sqrt(max(0, 1 - (1 - dau) ** 2))
        if k == 2: r *= .80 + .20 * abs(math.sin(math.tau * v)) ** .6
        if k == 3: r *= 1 - .36 * nhe(kep((v - .45) / .5))
        if k == 5: q = (a % (math.pi / 4)) - math.pi / 8; r *= math.cos(math.pi / 8) / math.cos(q) * 1.03
        return r
    cum = []
    for k in range(6):
        e = D.o(f'khoi_thao_roi_{k}'); c = D.bb(D.nhom('modul_Mesh_14')[k])[0]; ng = Vector((c.x, c.y, 0)).normalized(); az = math.atan2(ng.y, ng.x); Rz_ = Matrix.Rotation(az, 4, 'Z'); r1 = (Vector((c.x, c.y, 0)).length - 2.15); r0 = 9.75 if k in (0, 3) else 3.75 if k in (1, 2) else 2.7; rg = r0 + (r1 - r0) * (.42 if k in (0, 3) else .50); M = Matrix.Translation((0, 0, c.z)) @ Rz_
        def gian_doan(a, b, rach):   # nửa giàn, ống đi lại trong lòng; đầu rách ở chỗ đứt
            g = Luoi(); n = max(2, round((b - a) / 1.45)); gian(g, -.95, .95, -1.0, 1.0, a, b, 'X', n, .085, .05, 5, 4, cheo=1, seg=4); g.lathe([(.62, a), (.62, b)], (0, 0, 0), 'X', 18, 2); [g.ring((a + (b - a) * (i + .5) / (2 * n), 0, 0), .64, .07, 'X', 14, 4, 1) for i in range(2 * n)]; [g.tube([(a, y, z), (b, y, z)], .06, 6, q) for y, z, q in ((.78, .55, 3), (.78, .30, 5), (-.78, -.5, 10))]
            for i in range(n): (g.box((a + (b - a) * (i + .5) / n, (1.12, -1.12)[i % 2], rnd.uniform(-.3, .3)), (.8, .34, .9), .04, 1, None, rnd.choice((0, 3, 1, 10))) if rnd.random() < .75 else None)
            x, s = (b, 1) if rach > 0 else (a, -1); [g.tube(smooth([Vector((x - s * .1, y, z)), Vector((x + s * rnd.uniform(.15, .3), y * 1.05, z * 1.02)), Vector((x + s * rnd.uniform(.3, .5), y * rnd.uniform(.8, 1.3), z * rnd.uniform(.8, 1.3)))], 2), .06, 5, 4) for y in (-.95, .95) for z in (-1, 1)]; [g.tube(smooth([Vector((x - s * .1, y, z)), Vector((x + s * .25, y + .1, z - .1)), Vector((x + s * .45, y - .05, z - .35))], 2), .03, 4, q) for y, z, q in ((.4, .2, 3), (-.3, .35, 9), (.1, -.4, 10), (-.45, -.1, 9))]; return g
        L = Luoi(); L.nhap(gian_doan(r0, rg - .30, 1), None, M); coc(L, M @ Vector((r0 + .05, 0, 0)), tuple(ng), .95); goc_ = them(f'goc_gian_{k}', L)
        L = Luoi(); L.nhap(gian_doan(rg + .30, r1, -1), None, M); coc(L, M @ Vector((r1 - .1, 0, 0)), tuple(ng), 1.0); thay(D.nhom('modul_Mesh_42')[k].name, L)
        # khung xương và ruột mô-đun
        L = Luoi(); y0, y1 = c.y - 5.27, c.y + 5.27; P = lambda a, v, o=0.: Vector((c.x + (ban_kinh(k, a, v) + o) * math.sin(a), y0 + .35 + (y1 - y0 - .7) * v, c.z + (ban_kinh(k, a, v) + o) * math.cos(a)))
        for v in (.03, .19, .35, .50, .65, .81, .97): L.tube([P(math.tau * i / 20, v, -.24) for i in range(20)], .075, 5, 5, closed=True)
        for i in range(10): L.tube([P(math.tau * i / 10 + .15, v, -.22) for v in (.03, .19, .35, .5, .65, .81, .97)], .055, 5, 4, cap=False)
        L.box((c.x, c.y, c.z - 1.05), (3.2, 9.2, .12), .02, 1, None, 11)
        for i in range(9): y = y0 + 1.2 + 1.0 * i; [L.box((c.x + s * 1.25, y, c.z - .25 + rnd.uniform(-.1, .1)), (.7, rnd.uniform(.5, .9), rnd.uniform(1.0, 1.5)), 0, 1, None, rnd.choice((11, 12, 3, 1))) for s in (-1, 1) if rnd.random() < .85]; L.box((c.x, y, c.z + 1.45), (.5, .62, .07), .01, 1, None, 6 if i % 3 != 1 else 9)
        [L.tube(smooth([Vector((c.x + x, y0 + .8, c.z + z)), Vector((c.x + x * .9, c.y, c.z + z - .08)), Vector((c.x + x, y1 - .8, c.z + z))], 3), .07, 6, q) for x, z, q in ((.9, 1.25, 3), (-.9, 1.3, 5), (.3, -1.45, 10))]
        for s, y in ((-1, y0), (1, y1)):   # hai đầu: đáy vòm, cổng ghép, đèn, vòi chỉnh hướng
            rr = ban_kinh(k, 0, 0 if s < 0 else 1); L.lathe([(rr * .98, -.42), (rr, -.30), (rr * .86, -.05), (rr * .62, .10), (.72, .14), (.72, .34), (.60, .36), (.56, .12), (0, .10)], (c.x, y, c.z), (0, s, 0), 36, (0, 1, 3, 0, 1, 2)[k]); L.ring((c.x, y - s * .30, c.z), rr * 1.0, .09, 'Y', 36, 5, 4); [L.box((c.x + .66 * math.cos(a), y + s * .32, c.z + .66 * math.sin(a)), (.16, .14, .16), 0, 1, None, 5) for a in [math.tau * i / 6 for i in range(6)]]
            for a in (.7, 2.44): p = Vector((c.x + rr * .95 * math.cos(a), y - s * .05, c.z + rr * .95 * math.sin(a))); L.box(p, (.42, .42, .34), .05, 1, None, 2); [L.lathe([(.05, 0), (.13, .16), (.10, .16), (0, .04)], p + Vector((dx * .22, 0, .0)), (dx, 0, .2), 10, 5) for dx in (-1, 1)]
            L.ell((c.x, y + s * .16, c.z - rr * .80), (.16, .10, .16), None, 8 if s > 0 else 7, 8, 5)
        if k == 3: L.lathe([(.9, 0), (1.35, .55), (1.42, .60), (1.42, .75), (1.2, .78), (1.05, .5)], (c.x, y1 + .3, c.z), 'Y', 30, 3)
        if k == 5: [L.box((c.x, y0 - .75, c.z + z), (3.4, .9, .06), 0, 1, None, 5 if i % 3 else 3) for i, z in enumerate((-1.05, -.7, -.35, .35, .7, 1.05))]
        o_ = D.nhom('modul_Mesh_14')[k]; thay(o_.name, L)
        # vỏ vỡ thành mảnh: mỗi ô vỏ thuộc hạt gần nhất, mép răng cưa có độ dày
        nu, nv, ns = 32, 16, 7; hat = [(rnd.random(), (i % 2 + rnd.uniform(.25, .75)) / 2) for i in range(ns)]; o0 = Vector((k * 7.3, 1.7, 3.1)); lop = lambda i, j: min(range(ns), key=lambda h: math.hypot(min(abs(u_ - hat[h][0]), 1 - abs(u_ - hat[h][0])) * 14, (v_ - hat[h][1]) * 9.8) + 1.0 * _N.noise(Vector((u_ * 9, v_ * 9, h * 3.7)) + o0)) if (u_ := (i + .5) / nu, v_ := (j + .5) / nv) else 0
        LP = [[lop(i, j) for i in range(nu)] for j in range(nv)]; mb = {}; mc = lambda i, j: mb.setdefault((i // 4, j // 3), rnd.choice(((0, 0, 0, 1, 3), (1, 1, 0, 2, 0), (10, 10, 0, 2, 1), (3, 0, 0, 1, 0), (0, 0, 1, 2, 0), (1, 2, 3, 2, 1))[k]))
        for h in range(ns):
            O = [(i, j) for j in range(nv) for i in range(nu) if LP[j][i] == h]
            if len(O) < 6: continue
            L = Luoi(); V, idx, F = [], {}, {}
            def vt(i, j, t_):
                key = (i % nu, j, t_)
                if key not in idx: idx[key] = len(V); V.append(P(math.tau * i / nu, j / nv, -.13 if t_ else 0))
                return idx[key]
            for i, j in O:
                F.setdefault(mc(i, j), []).append((vt(i, j, 0), vt(i, j + 1, 0), vt(i + 1, j + 1, 0), vt(i + 1, j, 0))); F.setdefault(11, []).append((vt(i, j, 1), vt(i + 1, j, 1), vt(i + 1, j + 1, 1), vt(i, j + 1, 1)))
                for (di, dj), (a, b) in {(-1, 0): ((i, j), (i, j + 1)), (1, 0): ((i + 1, j + 1), (i + 1, j)), (0, -1): ((i + 1, j), (i, j)), (0, 1): ((i, j + 1), (i + 1, j + 1))}.items():
                    ii, jj = (i + di) % nu, j + dj
                    if not 0 <= jj < nv or LP[jj][ii] != h: F.setdefault(4, []).append((vt(*b, 0), vt(*a, 0), vt(*a, 1), vt(*b, 1)))
            for kk, FF in F.items(): L.raw(V, FF, kk)
            for i, j in O:   # cửa sổ, nẹp nối tấm, tay bám
                a, v = math.tau * (i + .5) / nu, (j + .5) / nv; p = P(a, v, .0); n_ = Vector((math.sin(a), 0, math.cos(a))); cs = (k in (0, 4) and j % 3 == 1 and i % 4 == 2 and i not in (14, 18)) or (k == 1 and j % 2 == 1 and i % 8 in (1, 2, 6) and n_.z > -.3)
                if cs: L.lathe([(.17, -.02), (.25, -.02), (.26, .05), (.18, .06)], p, tuple(n_), 14, 4); L.lathe([(0, .025), (.18, .03)], p, tuple(n_), 14, 6 if rnd.random() < .72 else 9)
                elif i % 8 == 0 and j % 3 == 0: L.box(p + n_ * .03, (.10, .55, .10), .01, 1, (0, math.degrees(a), 0), 5)
                if LP[j][(i + 1) % nu] == h and i % 4 == 3: L.tube([P(math.tau * (i + 1) / nu, j / nv, .012), P(math.tau * (i + 1) / nu, (j + 1) / nv, .012)], .018, 4, 4, cap=False)
                if j + 1 < nv and LP[j + 1][i] == h and j % 3 == 2: L.tube([P(math.tau * i / nu, (j + 1) / nv, .012), P(math.tau * (i + 1) / nu, (j + 1) / nv, .012)], .018, 4, 4, cap=False)
            o = them(f'manh_vo_{k}_{h}', L); tam_ = sum((P(math.tau * (i + .5) / nu, (j + .5) / nv) for i, j in O), Vector()) / len(O); cum.append((k, o, tam_, c))
        # cánh pin: khung, tế bào, vài ô vỡ; cột đỡ và dây chằng nằm ở hai đường cong V1
        PN = [q for q in D.nhom('modul_Mesh_12') if q.parent == e]; DC_ = [q for q in D.nhom('vien_tam_xanh') if q.parent == e]
        for i, q in enumerate(sorted(PN, key=lambda q: D.bb(q)[0].dot(Y if k in (0, 3) else X))):
            s = -1 if i == 0 else 1; ax, ay = (Y * s, X) if k in (0, 3) else (X * s, Y); g0 = c + ax * (5.27 if k in (0, 3) else 2.24) + Z * (0 if k in (0, 3) else .6); nz = (Z + ay * .22 * (1 if k % 2 else -1)).normalized(); ay = nz.cross(ax).normalized(); f = lambda u, v, o=0., g0=g0, ax=ax, ay=ay, nz=nz: g0 + ax * (1.5 + 8.2 * u) + ay * (-2.25 + 4.5 * v) + nz * o; L = Luoi(); hb = lambda u0, u1, v0, v1, o0_, o1_, kk: L.raw([f(u, v, o) for o in (o0_, o1_) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], ([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] if ax.cross(ay).dot(nz) > 0 else [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)]), kk)
            [hb(0, 1, v - .012, v + .012, -.07, .07, 5) for v in (0, .5, 1)]; [hb(u - .006, u + .006, 0, 1, -.06, .06, 5) for u in (0, .25, .5, .75, 1)]
            for a in range(8):
                for b in range(4):
                    if rnd.random() < .06: continue
                    hb(.012 + a * .124, .012 + a * .124 + .112, .022 + b * .241, .022 + b * .241 + .225, -.02, .025, 13 if rnd.random() < .82 else 14)
            hb(.0, 1, .49, .51, -.20, -.07, 4); thay(q.name, L); dq = sorted((d for d in DC_ if (D.bb(d)[0] - c).dot(ax) > 0), key=lambda d: d.name)
            for j, d in enumerate(dq):
                L = Luoi()
                if j % 2 == 0: L.tube([g0 - ax * .15, f(0, .5, -.05)], .13, 10, 5); L.ring(g0 + ax * .5, .20, .06, 'Y' if k in (0, 3) else 'X', 14, 5, 3); L.box(f(-.02, .5, -.05), (.4, .4, .3), .04, 1, None, 4)
                else: [L.tube([g0 + ax * .25, f(.0, v, 0)], .035, 5, 5) for v in (.02, .98)]; [L.tube([g0 + ax * .2 + Z * .1, f(.25, v, .05)], .018, 4, 4) for v in (.02, .98)]
                thay(d.name, L)
        # chuyển động: đứt giàn, nhánh trôi ra và lật chậm
        t0 = (.16, .30, .22, .36, .26, .20)[k]; tr = Vector((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 1)).normalized(); go = (13, -10, 16, -14, 11, -12)[k]; dz = (.8, 1.6, 1.2, -.6, -1.4, -1.8)[k]; gt = M @ Vector((rg, 0, 0))
        def S_(t, t0=t0, tr=tr, go=go, dz=dz, ng=ng, c=c, gt=gt): q = kep((t - t0) / (1 - t0)); q = q * q * .35 + q * .65 if q > 0 else 0; return T(c + ng * 6.5 * q + Z * dz * q) @ Matrix.Rotation(R(go * q), 4, tr) @ T(-c)
        D.tu_do(e, S_); cum = [(a, o, p, q) if len((a, o, p, q)) == 4 and a != k else (k, o, p, q) for a, o, p, q in cum]
        for a, o, p, cc in [x for x in cum if x[0] == k and not x[1].parent]:
            n_ = Vector((p.x - cc.x, (p.y - cc.y) * .35, p.z - cc.z)); n_ = n_.normalized() if n_.length > .2 else Z; t1 = t0 + rnd.uniform(.10, .30); vv = rnd.uniform(1.8, 4.4); tx = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(); w_ = rnd.uniform(25, 85) * rnd.choice((-1, 1)); lc = lambda t, p=p, n_=n_, t1=t1, vv=vv, tx=tx, w_=w_, S_=S_: (lambda q: S_(t) @ T(p + n_ * vv * q) @ Matrix.Rotation(R(w_ * q), 4, tx) @ T(-p))(kep((t - t1) / (1 - t1))); em = khop_trong(D, o.name[8:], p); em.empty_display_size = .5; D.tu_do(em, theo(S_, lc), e); D.gan(o, em)
    D.xoay('chao', (0, 0, 17.6), 'Z', [chao], lambda t: 200 * t)
    return dict(goc=((-28, 24), (40, 20), (152, 30), (70, 4)), can=((13.5, -10.0, 12.0), .30, 24, 14), lens=50, khung=60, moc=(('dut_nhanh_1', .16), ('vo_vo', .30)), note='Lành lặn ở khung 1. Sáu nhánh (khoi_thao_roi_0..5) đứt giữa giàn, trôi ra và lật chậm; vỏ mỗi mô-đun vỡ thành tối đa 7 mảnh, lộ khung xương và ruột sáng đèn. Cột và đế dưới lõi chỉ để trưng bày, ẩn khi vào phim. Khớp: 6 nhánh, các mảnh vỏ, chảo viễn thông.')
