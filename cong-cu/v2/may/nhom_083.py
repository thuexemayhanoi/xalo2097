"""MAY-083: tàu chiến Mặt Trăng 90 m (phim 47, 51, 53): thân nêm vá từ thiết bị mỏ cũ, xám bụi, đèn vàng nhỏ; hai biến thể."""
from nhom_081 import *
from nhom_059 import gian, lan_can, thang
from nhom_057 import _dem_mat
from nhom_081 import _N

ZB = [(-45, 3.7), (-41, 1.8), (-34, 0), (30, 0), (42, 3.4), (45.2, 4.4)]; ZT = [(-45, 5.2), (-41, 6.6), (-31, 8.1), (-19, 9.8), (31, 9.4), (43, 7.6), (45.2, 6.8)]
def noi(P, y):
    for (a, p), (b, q) in zip(P, P[1:]):
        if y <= b: return p + (q - p) * max(0, (y - a) / (b - a))
    return P[-1][1]
def m083(D):
    _dem_mat(D); son = lambda c, s, t, **k: D.paint(c, tuple(min(1, q * 1.40 + .02) for q in c), **{**dict(lot=(.075, .072, .068), rough=.66, ban=.80, xuoc=.42, gi=.10, tl=.085, seed=83 + s, ten=t, coat=0, chip=-.05), **k})
    XA, XS, XN, CA, GA = son((.185, .183, .178), .1, 'vo_xam_bui'), son((.105, .106, .108), .2, 'vo_xam_sam'), son((.265, .258, .240), .3, 'vo_xam_nhat'), son((.300, .175, .060), .4, 'son_may_mo', gi=.30), son((.052, .052, .053), .5, 'khung_gam', chip=-.08); D.chung_goc(XA, XS, XN, CA, GA)
    TB, AM, DV, DC, TOI, CS, CH = D.tron('thep_bac', (.34, .335, .325), .40, .9), D.tron('cua_vang', (1, .62, .25), .4, 0, 1.9), D.tron('den_vang_nho', (1, .62, .22), .35, 0, 9.0), D.tron('lua_dong_co', (1, .70, .36), .4, 0, 3.2), D.tron('khe_toi', (.010, .010, .011), .8), D.tron('cao_su', (.028, .027, .026), .9), D.tron('chu_son', (.50, .48, .43), .85)
    for i, m in enumerate((XA, XS, XN, CA, GA, TB, CS)): phu_bui(D, m, (.150, .146, .140), .50, .70, .07, .16, 2.3 * i)
    MM = [XA, XS, XN, CA, GA, TB, AM, DV, DC, TOI, CS, CH]
    BT = [o for o in D.v1 if o.hide_render]
    for o in BT: o.hide_viewport = False
    bpy.context.view_layer.update()
    for o in BT: D.old[o.name] = [tuple(r) for r in o.matrix_world]
    khop2 = []
    def tau(bt):
        cua = (lambda g: [o for o in D.nhom(g) if (o in BT) == (bt == 1)]); rnd = random.Random(830 + bt); W = (7.9, 7.0)[bt]; hau = '_bt2' if bt else ''; moi = []; thay = lambda t, L, goc=34: D.thay(t, L, *MM, goc=goc)
        def them(t, L, goc=34): o = D.them(t + hau, L, *MM, goc=goc); o.hide_render = bt == 1; moi.append(o); return o
        w = lambda y: W * (1 - .34 * max(0, min(1, (-y - 30) / 15)) - .18 * max(0, min(1, (y - 33) / 12))); zb, zt = lambda y: noi(ZB, y), lambda y: noi(ZT, y); zm = lambda y: zb(y) + (zt(y) - zb(y)) * .50; H = lambda y: zt(y) - zb(y)
        def vanh(y, x0=None):   # nửa mặt cắt bên phải, từ đáy lên nóc: vát hông, rãnh kỹ thuật giữa thân
            a, h, b, c, m = w(y), H(y), zb(y), zt(y), zm(y); r = min(1, h / 6); P = [(a - 1.7 * r, b), (a, b + 1.5 * r), (a, m - .75 * r), (a - .8 * r, m - .5 * r), (a - .8 * r, m + .5 * r), (a, m + .75 * r), (a, c - 1.2 * r), (a - 1.5 * r, c)]; return P if x0 is None else [(x0, b + .5)] + P + [(x0, c - .3)]
        MU = -35.5; Y_ = [MU + (45.2 - MU) * i / 38 for i in range(39)]; L = Luoi(); V = []
        for y in Y_: P = vanh(y); V += [Vector((x, y, z)) for x, z in P] + [Vector((-x, y, z)) for x, z in P[::-1]]
        n = 16; mat = lambda j: 9 if j in (3, 11) else 4 if j in (2, 4, 10, 12) else 1 if j in (15, 0, 14) else 0
        for j in range(n): L.raw(V, [(n * i + j, n * i + n + j, n * i + n + (j + 1) % n, n * i + (j + 1) % n) for i in range(38)], mat(j))
        L.raw(V, [tuple(range(n)), tuple(38 * n + j for j in range(n))[::-1]], 4)
        # vỏ vá từng tấm: mỗi tấm dày mỏng, màu xám khác nhau, hở khe
        def tam(f, k, d): Q = [f(a, b, d) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] + [f(a, b, 0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; L.raw(Q, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], k)
        mau = lambda: rnd.choice((0, 0, 0, 1, 2, 2, 1, 3 if rnd.random() < .35 else 0)); ho = .05
        for s in (-1, 1):
            for lo_, hi_ in ((1, 2), (5, 6)):
                y = MU + .2
                while y < 44.4:
                    l = rnd.choice((1.6, 2.4, 3.2, 4.6)); y1 = min(45.0, y + l); m = rnd.choice((1, 2, 2, 3))
                    for q in range(m):
                        if rnd.random() < .10: continue
                        f = lambda a, b, d, y=y, y1=y1, q=q, m=m: (lambda yy, P: Vector((s * (P[lo_][0] + (P[hi_][0] - P[lo_][0]) * (q + ho + b * (1 - 2 * ho)) / m + d), yy, P[lo_][1] + (P[hi_][1] - P[lo_][1]) * (q + ho + b * (1 - 2 * ho)) / m)))(y + ho + (y1 - y - 2 * ho) * a, vanh(y + (y1 - y) * a)); (tam if s < 0 else (lambda f, k, d: tam(lambda a, b, e: f(1 - a, b, e), k, d)))(f, mau(), rnd.choice((.05, .08, .14)))
                    y = y1
            for lo_, hi_ in ((6, 7), (0, 1)):   # mặt vát trên và vát đáy
                y = MU + .2
                while y < 44.4:
                    l = rnd.choice((2.4, 3.6, 5.0)); y1 = min(45.0, y + l); nn = Vector((s * .7, 0, .7 if lo_ == 6 else -.7)); f = lambda a, b, d, y=y, y1=y1: (lambda yy, P: Vector((s * (P[lo_][0] + (P[hi_][0] - P[lo_][0]) * (.06 + .88 * b)), yy, P[lo_][1] + (P[hi_][1] - P[lo_][1]) * (.06 + .88 * b))) + nn * d)(y + ho + (y1 - y - 2 * ho) * a, vanh(y + (y1 - y) * a)); (tam if s < 0 else (lambda f, k, d: tam(lambda a, b, e: f(1 - a, b, e), k, d)))(f, mau(), .06); y = y1
        for c_ in range(4):
            y = MU + .2
            while y < 44.4:
                l = rnd.choice((2.0, 3.0, 4.2)); y1 = min(45.0, y + l); f = lambda a, b, d, y=y, y1=y1: (lambda yy: Vector(((w(yy) - 1.55) * (-1 + (c_ + ho * .6 + b * (1 - 1.2 * ho)) / 2), yy, zt(yy) + d)))(y + ho + (y1 - y - 2 * ho) * a); (tam(f, mau(), rnd.choice((.04, .07, .10))) if rnd.random() > .08 else None); y = y1
        # rãnh hông: ống, tủ điện, đèn vàng nhỏ
        for s in (-1, 1):
            for dz, r, k in ((-.30, .13, 5), (.02, .09, 3), (.27, .11, 4)): L.tube([Vector((s * (w(y) - .60), y, zm(y) + dz * min(1, H(y) / 6))) for y in Y_[::2]], r, 6, k, cap=False)
            for i in range(30): y = MU + 1.5 + 2.62 * i; x = s * (w(y) - .52); (L.box((x, y, zm(y)), (.42, rnd.uniform(.4, 1.2), .72), .04, 1, None, rnd.choice((1, 3, 4, 2))) if rnd.random() < .5 else None); L.box((s * (w(y) - .02), y + 1.2, zm(y) + .80), (.10, .20, .12), 0, 1, None, 7)
        # đồ mỏ cũ gắn thân: xích xe xúc làm càng đáp, lốp xe ben làm đệm, cánh tản nhiệt
        for s in (-1, 1):
            for y0 in ((-24, 17) if bt == 0 else (-20, 2, 22)):
                xx = s * (W - .75); P = [Vector((xx, y0 + a, z)) for a, z in ((-4.2, .55), (-3.6, .16), (3.6, .16), (4.2, .55), (4.2, 1.15), (3.6, 1.62), (-3.6, 1.62), (-4.2, 1.15))]; per = []
                for a, b in zip(P, P[1:] + P[:1]): m = max(1, round((b - a).length / .52)); per += [(a.lerp(b, (i + .5) / m), (b - a).normalized()) for i in range(m)]
                for p, d in per: L.box(p, (1.25, .46, .13), 0, 1, (math.degrees(math.atan2(d.z, d.y)), 0, 0), 4)
                L.box((xx, y0, .90), (.75, 7.4, .85), .06, 1, None, 3); [L.cyl((xx, y0 + a, .88), .52 if abs(a) > 3 else .30, 1.05, 'X', 14, .03, 5) for a in (-3.7, -2.4, -1.2, 0, 1.2, 2.4, 3.7)]
            for y in ((-12.2, -4.2, 4.0, 28.6) if bt == 0 else (-30.5, -11, 12.2, 31)): L.lathe([(.75, .45), (.95, .52), (1.35, .46), (1.5, .28), (1.5, -.28), (1.35, -.46), (.75, -.45)], (s * (w(y) + .42), y, 2.35), 'X', 22, 10); L.lathe([(0, .10), (.30, .14), (.36, .05), (.70, .05), (.78, .36)], (s * (w(y) + .42), y, 2.35), 'X' if s > 0 else '-X', 16, 3); [L.tube([(s * (w(y) + .15), y + e * .5, 3.75), (s * (w(y) + .2), y + e * .9, 5.4)], .05, 5, 5) for e in (-1, 1)]
            [L.box((s * (w(y) + .35), y, zm(y) - 1.35 * min(1, H(y) / 6)), (.75, .09, 1.35), 0, 1, None, 5 if i % 5 else 3) for i, y in enumerate([33.6 + .42 * i for i in range(14)])]
        # động cơ đuôi
        for x, z, r in ((-3.4, 5.5, 1.15), (0, 5.6, 1.35), (3.4, 5.5, 1.15)) if bt == 0 else ((-2.0, 5.6, 1.35), (2.0, 5.6, 1.35)): L.lathe([(r * .5, -.6), (r * .62, .0), (r * .82, .55), (r * 1.0, 1.35), (r * 1.04, 1.75), (r * .97, 1.75), (r * .90, 1.3), (r * .60, .45), (0, .35)], (x, 45.0, z), 'Y', 28, 5); L.lathe([(0, .52), (r * .55, .56)], (x, 45.0, z), 'Y', 20, 8); L.ring((x, 45.35, z), r * .95, .10, 'Y', 28, 6, 4); [L.tube([(x + r * 1.15 * math.cos(a), 44.9, z + r * 1.15 * math.sin(a)), (x + r * .98 * math.cos(a), 46.2, z + r * .98 * math.sin(a))], .05, 5, 3) for a in [math.tau * i / 6 for i in range(6)]]
        for i in range(46 if bt == 0 else 60):   # hộp máy vụn trên boong, tránh nắp hầm và bồn
            y = rnd.uniform(-33, 43); x = rnd.choice((-1, 1)) * rnd.uniform(.2, w(y) - 2.0)
            if (-14 < y < 5 and abs(x) < 6) or (17 < y < 32 and abs(x) < 4.6) or (y > 5 and abs(x) > 3.6): continue
            d = (rnd.uniform(.4, 1.5), rnd.uniform(.5, 2.2), rnd.uniform(.25, .9)); L.box((x, y, zt(y) + d[2] / 2), d, .04, 1, None, rnd.choice((0, 1, 2, 3, 4))); (L.cyl((x, y, zt(y) + d[2] + .12), min(d[:2]) * .32, .24, 'Z', 12, .02, 5) if rnd.random() < .5 else None)
        if bt == 0:   # mũi chẻ đôi ôm bánh gầu
            for s in (-1, 1):
                YM = [MU - 9.7 * i / 8 for i in range(9)]; V = []
                for y in YM: V += [Vector((s * x, y, z)) for x, z in vanh(y, 1.75)]
                n2 = 10; [L.raw(V, [((n2 * i + j, n2 * i + n2 + j, n2 * i + n2 + (j + 1) % n2, n2 * i + (j + 1) % n2) if s < 0 else (n2 * i + (j + 1) % n2, n2 * i + n2 + (j + 1) % n2, n2 * i + n2 + j, n2 * i + j)) for i in range(8)], 9 if j == 4 else 4 if j in (3, 5, 9) else 1 if j in (0, 8) else (0, 2)[(j + (s > 0)) % 2]) for j in range(n2)]; L.raw(V, [tuple(80 + j for j in range(n2))[::s]], 4); L.box((s * 2.3, -41.2, 4.35), (1.3, 1.9, 1.9), .12, 2, None, 3); [L.hexb((s * 1.62, -41.2 + .6 * math.cos(a), 4.35 + .6 * math.sin(a)), .10, .10, '-X' if s > 0 else 'X', 5, False) for a in [math.tau * i / 6 for i in range(6)]]
                for i1, i2, chia_ in ((2, 3, 2), (6, 7, 2), (7, 8, 1), (8, 9, 2), (1, 2, 1)):   # tấm vỏ mũi
                    y = MU - .15
                    while y > MU - 9.3:
                        l = rnd.choice((1.3, 1.9, 2.6)); y1 = max(MU - 9.6, y - l)
                        for q in range(chia_):
                            if rnd.random() < .08: continue
                            def f(a, b, d, y=y, y1=y1, q=q): yy = y1 + .04 + (y - y1 - .08) * a; P = vanh(yy, 1.75); u = (q + .05 + .90 * b) / chia_; e = Vector((P[i2][0] - P[i1][0], 0, P[i2][1] - P[i1][1])); nn = Vector((e.z, 0, -e.x)).normalized(); v = Vector((P[i1][0], 0, P[i1][1])) + e * u + nn * d; return Vector((s * v.x, yy, v.z))
                            (tam if s < 0 else (lambda f, k, d: tam(lambda a, b, e: f(1 - a, b, e), k, d)))(f, mau(), rnd.choice((.05, .08, .12)))
                        y = y1
                [L.prism([(-45.9 + .0, zb(-45) + .4 + .55 * i), (-45.0, zb(-45) + .15 + .55 * i), (-45.0, zb(-45) + .65 + .55 * i)], .5, (s * 3.4, 0, 0), MX, .03, 5, 1) for i in range(2)]
        thay(cua('than_mo_sua')[0].name, L, 30)
        if bt == 0:
            C = Vector((0, -41.2, 4.35)); L = Luoi(); L.lathe([(0, -1.05), (.85, -1.05), (.95, -.85), (.95, -.55), (2.0, -.42), (2.75, -.62), (2.9, -.62), (2.9, .62), (2.75, .62), (2.0, .42), (.95, .55), (.95, .85), (.85, 1.05), (0, 1.05)], tuple(C), 'X', 40, 3); [L.cyl(C + Vector((s * .47, 1.45 * math.cos(a), 1.45 * math.sin(a))), .34, .12, 'X', 14, .02, 9) for s in (-1, 1) for a in [math.tau * i / 9 for i in range(9)]]
            g = Luoi(); g.prism([(2.75, -.55), (3.15, -.62), (3.75, -.20), (3.62, .30), (3.42, .02), (3.10, .28), (2.75, .45)], 2.3, (0, 0, 0), MX, .03, 1, 1); [g.prism([(3.60, -.30), (3.80, -.12), (3.72, .52), (3.60, .42)], .26, (-.92 + .46 * i, 0, 0), MX, .02, 5, 1) for i in range(5)]; [L.nhap(g, None, Matrix.Translation(C) @ Matrix.Rotation(math.tau * i / 10, 4, 'X')) for i in range(10)]; bg = them('banh_gau', L); khop2.append(('X', D.xoay('banh_gau', tuple(C), 'X', [bg], lambda t: -216 * t)))
        else:
            C = Vector((0, -35.5, 4.35)); L = Luoi(); L.lathe([(0, .6), (3.35, .6), (3.55, .3), (3.55, -.9), (3.2, -1.3), (2.6, -3.6), (1.75, -6.2), (.8, -8.9), (.25, -10.0), (0, -10.15)], tuple(C), 'Y', 44, 3); rk = lambda q: 3.25 - 2.95 * q ** 1.15
            for c_ in range(3):
                V, F = [], []
                for i in range(61): q = i / 60; a = math.tau * (c_ / 3 + 1.55 * q); r = rk(q); y = C.y - 1.2 - 8.6 * q; e = Vector((math.cos(a), 0, math.sin(a))); V += [Vector((0, y, C.z)) + e * (r - .12), Vector((0, y - .22, C.z)) + e * (r + .50 * (1 - .6 * q)), Vector((0, y + .30, C.z)) + e * (r - .10)]
                L.raw(V, [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1) for i in range(60)] + [(3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2) for i in range(60)], 5)
                for i in range(2, 58, 5): q = i / 60; a = math.tau * (c_ / 3 + 1.55 * q); e = Vector((math.cos(a), 0, math.sin(a))); p = Vector((0, C.y - 1.35 - 8.6 * q, C.z)) + e * (rk(q) + .42 * (1 - .6 * q)); L.lathe([(.16, 0), (.12, .20), (.02, .42), (0, .43)], p, tuple((e + Vector((0, -.7, 0))).normalized()), 7, 4)
            mk = them('mui_khoan', L); khop2.append(('Y', D.xoay('mui_khoan', tuple(C), 'Y', [mk], lambda t: 300 * t)))
        # ===== phần giữ tên V1
        for i, q in enumerate(cua('tam_vo_dan')):   # thành thùng xe ben cũ hàn làm giáp hông
            c = D.bb(q)[0]; s = 1 if c.x > 0 else -1; x = s * (w(c.y) + .20); zz = zb(c.y) + H(c.y) * (.77 if i % 2 else .235); hh = 2.3 if i % 2 else 2.2; L = Luoi(); L.box((x, c.y, zz), (.22, 4.7, hh), .05, 1, None, (3, 2, 0, 1)[(i * 3 + i // 4) % 4]); [L.box((x + s * .15, c.y - 1.85 + .925 * j, zz), (.14, .20, hh - .25), .02, 1, None, (1, 1, 4, 0)[(i * 3 + i // 4) % 4]) for j in range(5)]; [L.box((x + s * .12, c.y, zz + e * (hh / 2 - .10)), (.16, 4.7, .16), .02, 1, None, 4) for e in (-1, 1)]; [L.hexb((x + s * .11, c.y + a * 2.2, zz + b * (hh / 2 - .35)), .07, .06, 'X' if s > 0 else '-X', 5, False) for a in (-1, 1) for b in (-1, 1)]; thay(q.name, L)
        for i, q in enumerate(cua('khe_kinh_do')):   # ô cửa sáng vàng có khung bảo vệ
            c = D.bb(q)[0]; s = 1 if c.x > 0 else -1; y = c.y - 2.05; z = zb(y) + H(y) * (.86 if c.z > 6.5 else .655); x = s * (w(y) + .10); L = Luoi(); L.box((x, y, z), (.26, 1.30, .42), .04, 1, None, 4); L.box((x + s * .115, y, z), (.06, 1.06, .20), 0, 1, None, 6 if rnd.random() < .78 else 9); [L.box((x + s * .15, y + a, z), (.05, .05, .30), 0, 1, None, 4) for a in (-.27, .27)]; thay(q.name, L)
        for i, q in enumerate(cua('danh_dau_manh_mo')):   # nắp hầm quặng gấp nếp
            c = D.bb(q)[0]; s = 1 if c.x > 0 else -1; giua = -15 < c.y < 6; bx = w(c.y) - 1.9; ax_ = 5.55 if giua else 1.6; bx = max(bx, ax_ + .5); L = Luoi(); y0, y1 = c.y - 3.7, c.y + 3.7; zc = lambda y: zt(y); m = 7
            for y in (y0, y1): L.box((s * (ax_ + bx) / 2, y, zc(y) + .22), (bx - ax_ + .3, .22, .52), .03, 1, None, 4)
            for x in (ax_, bx): L.raw([Vector((s * x + a, y, zc(y) + h)) for y in (y0, y1) for a, h in ((-.12, -.05), (.12, -.05), (.12, .46), (-.12, .46))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], 4)
            for j in range(m): ya, yb = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m; ym = (ya + yb) / 2; xs = (s * (ax_ + .1), s * (bx - .1)); V = [Vector((x, y, zc(y) + h)) for x in xs for y, h in ((ya + .03, .44), (ym, .74), (yb - .03, .44))]; L.raw(V, [(0, 1, 4, 3)[::s], (1, 2, 5, 4)[::s], (0, 2, 1)[::s], (3, 4, 5)[::s]], (2, 0, 1, 3)[(i + (j == 3) * 2) % 4]); L.tube([V[1], V[4]], .05, 5, 5)
            [L.box((s * (bx + .28), y0 + 1.2 + 2.5 * j, zc(y0 + 1.2 + 2.5 * j) + .3), (.5, .34, .5), .03, 1, None, 3) for j in range(3)]; thay(q.name, L)
        for q in cua('vien_canh_son_mo'):   # dây đèn vàng chạy dọc mép boong
            s = 1 if D.bb(q)[0].x > 0 else -1; L = Luoi(); f = lambda y: Vector((s * (w(y) + .16), y, zt(y) - 1.05 * min(1, H(y) / 6))); L.tube([f(-34 + 2.4 * i) for i in range(31)], .055, 5, 5, cap=False); [(L.box(f(-33.4 + 2.0 * i), (.16, .30, .20), .02, 1, None, 4), L.ell(f(-33.4 + 2.0 * i) + Vector((s * .11, 0, 0)), (.12, .18, .14), None, 7, 8, 5)) for i in range(37)]; thay(q.name, L)
        for i, q in enumerate(sorted(cua('cam_hung_khoang_tho_mo'), key=lambda q: D.bb(q)[0].x)):   # bồn chở quặng, khí nén
            c = D.bb(q)[0]; m_ = len(cua('cam_hung_khoang_tho_mo')); r = 1.42 if bt == 0 else 1.02; x = (i - (m_ - 1) / 2) * (r * 2 + .30); z = zt(c.y) + r + .28; L = Luoi(); L.lathe([(0, -6.9), (r * .55, -6.75), (r * .88, -6.35), (r, -5.8), (r, 5.8), (r * .88, 6.35), (r * .55, 6.75), (0, 6.9)], (x, c.y, z), 'Y', 30, (2, 3, 0, 1, 2)[i % 5]); [L.ring((x, c.y + a, z), r + .03, .075, 'Y', 30, 5, 4) for a in (-5.4, -3.6, -1.8, 0, 1.8, 3.6, 5.4)]; [L.prism([(-r * .95, -r - .25), (r * .95, -r - .25), (r * .82, -r * .45), (-r * .82, -r * .45)], .34, (x, c.y + a, z), Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))), .02, 4, 1) for a in (-4.5, 0, 4.5)]; L.cyl((x, c.y - 2.7, z + r + .1), .34, .26, 'Z', 16, .03, 5); L.tube(smooth([Vector(p) for p in ((x, c.y - 2.7, z + r + .2), (x, c.y - 4.6, z + r + .30), (x + .2, c.y - 6.6, z + r * .5), (x + .2, c.y - 7.4, zt(c.y - 7) + .2))], 3), .10, 7, 5); L.box((x, c.y - 6.98, z), (.5, .12, .5), .02, 1, None, 7 if i % 2 else 3); thay(q.name, L)
        # ===== đài chỉ huy ghép từ buồng lái máy xúc
        yb = 24.5; z0 = zt(yb); L = Luoi(); L.box((0, yb, z0 + .5), (7.6, 9.4, 1.1), .10, 2, None, 1); L.box((0, yb + 2.2, z0 + 1.65), (5.2, 4.6, 1.4), .10, 2, None, 0)
        for x, y, z, sx, sy, sz, k in ((0, yb - 2.5, z0 + 2.25, 2.7, 2.6, 2.4, 3), (-2.65, yb - 1.9, z0 + 1.95, 2.0, 2.3, 1.9, 2), (2.65, yb - 1.9, z0 + 1.95, 2.0, 2.3, 1.9, 0), (0, yb + 2.6, z0 + 2.95, 3.2, 2.2, 1.3, 2)):
            L.box((x, y, z), (sx, sy, sz), .10, 2, None, k); L.box((x, y - sy / 2 - .01, z + sz * .10), (sx - .34, .05, sz * .52), .02, 1, None, 6); [L.box((x + e * (sx / 2 + .01), y, z + sz * .10), (.05, sy - .5, sz * .46), .02, 1, None, 6 if e < 0 else 9) for e in (-1, 1)]; [L.box((x + a * sx, y - sy / 2 - .045, z + sz * .10), (.06, .05, sz * .56), 0, 1, None, 4) for a in (-.17, .17)]; L.box((x, y, z + sz / 2 + .05), (sx + .3, sy + .3, .12), .03, 1, None, 4); [L.ell((x + a * sx * .36, y - sy / 2 - .16, z + sz / 2 + .02), (.26, .16, .22), None, 7, 10, 6) for a in (-1, 1)]
        lan_can(L, [(-3.7, yb + 4.6, z0 + 1.05), (-3.7, yb + 1, z0 + 1.05), (-3.7, yb - 3.6, z0 + 1.05), (-2, yb - 4.5, z0 + 1.05), (0, yb - 4.6, z0 + 1.05), (2, yb - 4.5, z0 + 1.05), (3.7, yb - 3.6, z0 + 1.05), (3.7, yb + 1, z0 + 1.05), (3.7, yb + 4.6, z0 + 1.05)], 5); [L.tube([(x, yb + 3.4, z0 + 3.6), (x, yb + 3.4, z0 + h)], .05, 6, 5) for x, h in ((-1.2, 5.6), (1.3, 4.9))]; L.box((-1.2, yb + 3.4, z0 + 5.6), (.14, .14, .18), 0, 1, None, 7)
        for s in (-1, 1): lan_can(L, [(s * (w(y) - 1.62), y, zt(y) + .04) for y in [-30 + 3.0 * i for i in range(24)]], 5)
        kx = 5.0 if bt == 0 else 4.3   # băng tải quặng dọc boong
        for sg in ((1,) if bt == 0 else (-1, 1)):
            gian(L, sg * (kx - .75), sg * (kx + .75), zt(30) + .35, zt(30) + 1.45, 6.5, 40.5, 'Y', 15, .075, .045, 3, 4, cheo=1, seg=5); L.box((sg * kx, 23.5, zt(30) + 1.42), (1.25, 34.4, .07), 0, 1, None, 10); [L.ell((sg * (kx + rnd.uniform(-.3, .3)), 7.5 + 1.15 * i, zt(30) + 1.5), (.9, 1.0, .45), None, rnd.choice((1, 2)), 7, 4) for i in range(28)]; [L.box((sg * kx, y, (zt(y) + zt(30) + .35) / 2), (1.7, .16, max(.1, zt(30) + .5 - zt(y))), 0, 1, None, 4) for y in (10, 18, 26, 34, 39)]
        for s in (-1, 1):
            cuon(L, ('HẠM 12', 'HẠM 27')[bt], .85, lambda u, v, o, s=s: Vector((s * (3.815 + o), yb + s * (u - 1.9), z0 + .22 + v)), 11, .01, 6)
            y0 = -40.6 if bt == 0 else -33.6; bang = lambda y, h, o, s=s: (lambda P: Vector((s * (P[6][0] + (P[7][0] - P[6][0]) * h + o), y, P[6][1] + (P[7][1] - P[6][1]) * h)))(vanh(y, 1.75)); L.raw([bang(y, h, o) for o in (.12, .20) for y, h in ((y0 - .3, .06), (y0 + 2.6, .06), (y0 + 2.6, .94), (y0 - .3, .94))], [(4, 5, 6, 7)[::s], (0, 1, 5, 4)[::s], (1, 2, 6, 5)[::s], (2, 3, 7, 6)[::s], (3, 0, 4, 7)[::s]], 3); cuon(L, ('12', '27')[bt], 1.15, lambda u, v, o, s=s: bang(y0 + (.45 + u if s > 0 else 1.95 - u), .20 + v / 1.9, .205 + o), 11, .008, 7)
        them('dai_chi_huy', L)
        L = Luoi(); p = Vector((0, yb + 2.6, z0 + 3.65)); L.cyl(p + Z * .25, .16, .6, 'Z', 12, .02, 5); L.grid(14, 5, lambda u, v: p + Vector((-1.7 + 3.4 * u, -.55 * (1 - (2 * u - 1) ** 2) * 1.0 + .35, .55 + .95 * v - .0)), 4); L.grid(14, 5, lambda u, v: p + Vector((1.7 - 3.4 * u, -.55 * (1 - (2 * u - 1) ** 2) + .40, .55 + .95 * v)), 0); L.tube([p + Vector((0, .3, 1.0)), p + Vector((0, -.95, 1.0))], .04, 6, 5); L.box(p + Vector((0, -.95, 1.0)), (.3, .15, .3), .03, 1, None, 3); rd = them('ra_da', L, 50); khop2.append(D.xoay('ra_da' + hau, tuple(p), 'Z', [rd], lambda t: 360 * t))
        if bt == 0:   # tay máy xúc gập trên boong: bệ xoay, cần, tay gầu, gầu
            q0 = Vector((-4.6, 13.5, zt(13.5))); q1, q2, q3 = q0 + Vector((0, -.6, 1.25)), q0 + Vector((0, 8.2, 2.35)), q0 + Vector((0, 13.6, .95)); L = Luoi(); L.cyl(q0 + Z * .25, 1.35, .5, 'Z', 28, .04, 4); L.box(q0 + Vector((0, .2, 1.0)), (2.0, 3.0, 1.1), .12, 2, None, 3); L.box(q0 + Vector((-.3, 1.5, 1.35)), (1.3, .9, .7), .06, 1, None, 1); be = them('tay_xuc_be', L)
            def can(L, a, b, h0, h1, w_, k): u = (b - a).normalized(); v = u.cross(X).normalized(); m = a.lerp(b, .42); P = [(a - v * h0 * .5), (m - v * h1 * .62), (b - v * h0 * .4), (b + v * h0 * .4), (m + v * h1 * .5), (a + v * h0 * .5)]; V = [p + X * s * w_ / 2 for s in (-1, 1) for p in P]; L.raw(V, [(0, 1, 4, 5), (1, 2, 3, 4), (11, 10, 7, 6), (10, 9, 8, 7)] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)], k)
            L = Luoi(); can(L, q1, q2, .6, 1.0, .62, 3); [L.cyl(p, .28, .95, 'X', 14, .03, 5) for p in (q1, q2)]; [L.tube([q1 + Vector((s * .45, 1.2, -.35)), q1.lerp(q2, .45) + Vector((s * .45, 0, -.2))], .12, 9, 4) for s in (-1, 1)]; [L.tube([q1.lerp(q2, .36) + Vector((s * .45, 0, -.24)), q1.lerp(q2, .50) + Vector((s * .45, 0, -.15))], .075, 8, 5) for s in (-1, 1)]; cg = them('tay_xuc_can', L)
            L = Luoi(); can(L, q2 - (q3 - q2).normalized() * .8, q3, .55, .75, .5, 2); L.cyl(q3, .22, .9, 'X', 12, .02, 5); L.tube([q2 + Vector((0, -1.8, .55)), q2 + Vector((0, .4, .75))], .10, 8, 5); tg = them('tay_xuc_tay', L); L = Luoi(); L.prism([(0, .15), (.55, .30), (1.35, .05), (1.45, -.55), (.95, -.62), (.25, -.50)], 1.7, tuple(q3), MX, .05, 3, 1); [L.prism([(1.38, -.40), (1.46, -.60), (1.0, -.98)], .16, tuple(q3 + X * (-.7 + .35 * i)), MX, .01, 5, 1) for i in range(5)]; gg = them('tay_xuc_gau', L)
            nh = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, t / .35))) * (1 - (lambda x: x * x * (3 - 2 * x))(max(0, min(1, (t - .65) / .33)))); e1 = D.xoay('tay_xuc_xoay', tuple(q0), 'Z', [be], lambda t: 62 * nh(t)); e2 = D.xoay('tay_xuc_can', tuple(q1), 'X', [cg], lambda t: 26 * nh(t), e1); e3 = D.xoay('tay_xuc_tay', tuple(q2), 'X', [tg], lambda t: -38 * nh(t), e2); D.xoay('tay_xuc_gau', tuple(q3), 'X', [gg], lambda t: -40 * nh(t), e3)
        for s in (-1, 1):   # đèn soi mũi
            p = Vector((s * (w(-32) - 2.2), -32, zt(-32) + .1)); L = Luoi(); L.cyl(p + Z * .3, .14, .7, 'Z', 12, .02, 4); L.lathe([(0, -.45), (.32, -.40), (.44, -.1), (.50, .25), (.46, .30), (.42, .2), (0, .16)], p + Z * .95, '-Y', 22, 1); L.lathe([(0, .24), (.25, .23), (.42, .18)], p + Z * .95, '-Y', 20, 7); [L.box(p + Vector((e * .54, 0, .78)), (.07, .22, .55), .01, 1, None, 4) for e in (-1, 1)]; o = them(f'den_soi_{"trai" if s < 0 else "phai"}', L); D.xoay(f'den_soi_{"trai" if s < 0 else "phai"}{hau}', tuple(p), 'Z', [o], lambda t, s=s: s * 32 * math.sin(math.tau * t))
        return moi
    m1 = tau(0); m2 = tau(1); A_ = [o for o in D.v1 if o not in BT and o.type != 'EMPTY'] + m1; B_ = [o for o in D.v1 + D.new if (o in BT and o.type != 'EMPTY') or o in m2 or (o.name.endswith('_luoi_v2') and o.parent in BT)]
    A_ += [o for o in D.new if o.name.endswith('_luoi_v2') and o.parent not in BT]
    for o in B_: o.hide_render = True
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); print('V2_BT2', sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in B_ if o.type == 'MESH'), flush=True)
    def truoc(n, q):
        b = n == 'goc-04.png'
        for o in A_: o.hide_render = b
        for o in B_: o.hide_render = not b
        if n == 'preview.png':
            for o in B_: o.hide_viewport = True
        else:
            for o in B_: o.hide_viewport = False
    def clip(t): a = R(-24 + 232 * t); return (76 * math.sin(a), -86 * math.cos(a), 15 + 11 * math.sin(math.pi * t)), (0, -4 * math.cos(a), 5), 30
    return dict(may={'preview.png': ((-34, -80, 13), (0, -13, 5), 38), 'goc-02.png': ((60, -50, 30), (0, -9, 3), 30), 'goc-03.png': ((-42, 86, 17), (0, 15, 5), 36), 'goc-04.png': ((34, -80, 13), (0, -13, 5), 38), 'can-canh.png': ((-15, -60, 8.5), (.5, -38.5, 5), 38), 'clip': clip}, khung=48, truoc=truoc, moc=(('nang_tay_xuc', .02),), note='Hai biến thể trong một file: bien_the_mo_1 mũi bánh gầu, 3 bồn, tay máy xúc; bien_the_mo_2 thân hẹp hơn, mũi khoan, 5 bồn, hai băng tải (goc-04). Bật tắt bằng hide_render của từng nhóm. Khớp: bánh gầu, mũi khoan, ra đa, bệ xoay và ba đốt tay xúc, đèn soi mũi.')
