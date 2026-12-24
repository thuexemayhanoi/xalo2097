"""MAY-059: cẩu cổng tự đi Ông Tướng cao 60 m (phim 25), đang treo một căn nhà container dưới móc."""
from nhom_063 import *
from nhom_057 import _dem_mat

def gian(L, a0, a1, b0, b1, c0, c1, truc, n, r, rd, k, kd, mat='AaBb', cheo=2, seg=7):
    """Giàn thép hộp: bốn thanh cánh chạy theo trục, khung ngang và thanh chéo từng khoang. mat: mặt nào có thanh chéo (A/a hai mặt vuông góc trục a, B/b hai mặt vuông góc trục b)."""
    f = {'Z': lambda a, b, c: Vector((a, b, c)), 'X': lambda a, b, c: Vector((c, a, b)), 'Y': lambda a, b, c: Vector((a, c, b))}[truc]; [L.tube([f(a, b, c0), f(a, b, c1)], r, seg + 2, k) for a in (a0, a1) for b in (b0, b1)]; C = [c0 + (c1 - c0) * i / n for i in range(n + 1)]
    for i, c in enumerate(C):
        for m, p, q in (('A', (a0, b0), (a0, b1)), ('a', (a1, b0), (a1, b1)), ('B', (a0, b0), (a1, b0)), ('b', (a0, b1), (a1, b1))):
            L.tube([f(*p, c), f(*q, c)], rd * 1.15, seg - 1, k, cap=False)
            if m in mat and i < n: [L.tube([f(*u, c), f(*v, C[i + 1])], rd, seg - 2, kd, cap=False) for u, v in (((p, q), (q, p)) if cheo == 2 else ((p, q) if i % 2 else (q, p),))]

def thang(L, p, huong, ngang, z0, z1, k, long=True, r=.035):
    """Thang đứng có lồng bảo vệ; p: chân thang, huong: véctơ chìa ra ngoài, ngang: véctơ dọc bậc."""
    p, h, g = Vector(p), Vector(huong), Vector(ngang); [L.tube([p + g * e * .28 + Z * z0, p + g * e * .28 + Z * z1], r, 5, k) for e in (-1, 1)]; n = int((z1 - z0) / .62); [L.tube([p - g * .28 + Z * (z0 + .62 * i), p + g * .28 + Z * (z0 + .62 * i)], r * .6, 4, k, cap=False) for i in range(1, n)]
    if long: m = int((z1 - z0 - 2.4) / 2.1); [L.tube([p + g * .42 * math.cos(a) + h * (.12 + .75 * math.sin(a)) + Z * (z0 + 2.4 + 2.1 * i) for a in [math.pi * j / 6 for j in range(7)]], r * .7, 4, k, cap=False) for i in range(m + 1)]; [L.tube([p + g * .42 * math.cos(a) + h * (.12 + .75 * math.sin(a)) + Z * (z0 + 2.4), p + g * .42 * math.cos(a) + h * (.12 + .75 * math.sin(a)) + Z * (z0 + 2.4 + 2.1 * m)], r * .6, 4, k, cap=False) for a in (math.pi * .25, math.pi * .5, math.pi * .75)]

def lan_can(L, P, k, cao=1.1, r=.035, k2=None):
    """Lan can theo đường gấp khúc P: cột, tay vịn, hai dây giữa."""
    P = [Vector(p) for p in P]; [L.tube([p, p + Z * cao], r, 5, k) for p in P]; [L.tube([p + Z * h for p in P], r * (1 if h == cao else .7), 4, k if k2 is None else k2, cap=False) for h in (cao, cao * .52)]

def m059(D):  # cẩu cổng Ông Tướng: bốn chân giàn đứng trên cụm bánh lái được, dầm hộp giàn 26 m, xe con chạy ngang, quân cờ TƯỚNG làm biển hiệu, nhà container treo dưới móc
    _dem_mat(D); rnd = random.Random(59); B = bo_xuong(D, ((.090, .105, .115), (.17, .185, .19)), 59.0, gi=.42, ban=.55); pc = lambda c, s, t, **k: D.paint(c, tuple(min(1, q * 1.4 + .03) for q in c), **{**dict(lot=(.17, .075, .040), rough=.60, ban=.68, xuoc=.65, gi=.68, tl=.07, seed=59 + s, ten=t, coat=0, chip=.008), **k})
    VA = pc((.430, .235, .035), .1, 'cau_vang_dat'); VS = pc((.300, .165, .030), .2, 'cau_vang_sam'); XT = pc((.075, .110, .125), .3, 'cau_xam_than'); GO = pc((.400, .240, .100), .4, 'quan_co_go', lot=(.12, .06, .03), gi=0, tl=.3); DO = pc((.330, .030, .018), .5, 'quan_co_do', gi=.1, tl=.3); NH = pc((.045, .200, .190), .6, 'nha_xanh', tl=.35); am = D.tron('cua_am', (1, .62, .28), .4, 0, 3.2); pha = D.tron('den_pha', (1, .90, .72), .3, 0, 9.0); den_do = D.tron('den_canh_bao', (1, .05, .02), .35, 0, 7.0); den_ = B['toi']
    # ===== cụm bánh: 16 bánh lốp gai to, mâm lõm, moay ơ bu lông; mỗi cụm lái được
    src = {}
    for q in D.nhom('lop_banh'):
        c, lo, hi = D.bb(q); r = (hi.z - lo.z) / 2; w = (hi.x - lo.x) / 2
        if 'l' not in src:
            L = Luoi(); L.lathe([(1.12, -w * .80), (1.30, -w * .92), (1.60, -w), (1.78, -w * .86), (1.80, -w * .5), (1.80, w * .5), (1.78, w * .86), (1.60, w), (1.30, w * .92), (1.12, w * .80)], tuple(c), 'X', 40, 0)
            for i in range(26):
                a = math.tau * i / 26
                for e in (-1, 1): a_ = a + (.12 if e > 0 else 0); M_ = Matrix.Rotation(a_, 3, 'X'); L.box(tuple(c + M_ @ Vector((e * w * .47, 0, r - .06))), (w * .86, .20, .12), 0, 1, M_ @ Matrix.Rotation(e * .42, 3, 'Z'), 0)
            src['l'] = D.thay(q.name, L, B['cao'], goc=34)
        else: dung_chung(D, q, src['l'])
    for ten in ('mam', 'loi_mam'):
        for q in D.nhom(ten):
            c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1; kh = (ten, s)
            if kh in src: dung_chung(D, q, src[kh]); continue
            L = Luoi(); ax = 'X' if s > 0 else '-X'; p = (c.x - s * .04, c.y, c.z)
            if ten == 'mam': L.lathe([(1.14, -.12), (1.14, .06), (1.06, .08), (1.02, -.02), (.66, -.22), (.52, -.20)], p, ax, 36, 0); [L.lathe([(0, .012), (.085, .008), (.085, -.05)], (p[0] - s * .13, c.y + .84 * math.cos(a), c.z + .84 * math.sin(a)), ax, 10, 1) for a in [math.tau * i / 10 for i in range(10)]]
            else: L.lathe([(.54, -.22), (.52, -.02), (.40, .06), (.22, .10), (0, .11)], p, ax, 26, 0); [L.hexb((p[0] + s * .03, c.y + .45 * math.cos(a), c.z + .45 * math.sin(a)), .045, .05, (s, 0, 0), 1, False) for a in [math.tau * i / 10 for i in range(10)]]
            src[kh] = D.thay(q.name, L, *((VS, B['toi']) if ten == 'mam' else (B['gam'], B['thep'])), goc=36)
    BE = D.nhom('be_banh'); CO = D.nhom('cot_cong')
    for i, q in enumerate(BE):   # khung cụm bánh hộp thép, chắn bùn, bộ giảm chấn, tủ điện
        c, lo, hi = D.bb(q); L = Luoi(); sx = 1 if c.x > 0 else -1
        if i == 0:
            cx, cy = c.x, c.y; L.box((cx, cy, 3.55), (1.02, 6.6, .95), .08, 2, None, 0); L.box((cx, cy, 4.18), (3.4, 3.2, .62), .10, 2, None, 0); L.cyl((cx, cy, 4.45), 1.62, .30, 'Z', 40, .03, 1); [L.hexb((cx + 1.48 * math.cos(a), cy + 1.48 * math.sin(a), 4.58), .07, .07, 'Z', 3, False) for a in [math.tau * j / 16 for j in range(16)]]
            for e in (-1, 1):
                y = cy + e * 1.85; L.box((cx, y, 2.55), (.96, 1.05, 1.5), .08, 2, None, 0); L.cyl((cx, y, 1.89), .34, 3.0, 'X', 20, .02, 1)
                for x in (cx - 1.10, cx + 1.10): L.grid(5, 14, lambda u, v: Vector((x - .72 + 1.44 * u, y + 2.12 * math.cos(R(12 + 156 * v)), 1.89 + 2.12 * math.sin(R(12 + 156 * v)))), 2); L.grid(5, 14, lambda u, v: Vector((x + .72 - 1.44 * u, y + 2.08 * math.cos(R(12 + 156 * v)), 1.89 + 2.08 * math.sin(R(12 + 156 * v)))), 1); [L.tube([(x + a * .5, y, 3.95), (cx + (x - cx) * .3, y, 4.05)], .06, 6, 1) for a in (-1, 1)]
                [L.cyl((cx + a * .30, cy + e * .95, 3.0), .13, 1.3, 'Z', 14, .01, 3) for a in (-1, 1)]; [L.cyl((cx + a * .30, cy + e * .95, 2.6), .19, .9, 'Z', 14, .01, 1) for a in (-1, 1)]
            [L.box((cx + a * .55, cy + e * 3.28, 3.55), (.24, .10, .95), 0, 1, (0, 24, 0), 4) for a in (-1.6, -.8, 0, .8, 1.6) for e in (-1, 1) if abs(a) < 1]; [(L.box((cx + a * .34, cy + e * 3.36, 3.55), (.24, .12, .20), .03, 2, None, 5)) for a in (-1, 1) for e in (-1, 1)]; b0 = D.thay(q.name, L, VA, B['gam'], VS, B['crom'], den_, pha, goc=36)
        else: dung_chung(D, q, b0)
    # ===== bốn chân: đế bọc thép có cửa, thân giàn, thang lồng
    for i, q in enumerate(CO):
        c, lo, hi = D.bb(q)
        if i: dung_chung(D, q, k0); continue
        cx, cy = c.x, c.y; L = Luoi(); w, d = 1.30, 1.26; L.prism([(p.x, p.y) for p in bo_goc([(-1.32, -1.28), (1.32, -1.28), (1.32, 1.28), (-1.32, 1.28)], .22, 2)], 9.4, (cx, cy, 9.35), Matrix.Identity(3), .04, 0, 0); [L.prism([(p.x, p.y) for p in bo_goc([(-1.36, -1.32), (1.36, -1.32), (1.36, 1.32), (-1.36, 1.32)], .24, 2)], .26, (cx, cy, z), Matrix.Identity(3), .03, 1, 1) for z in (4.78, 9.3, 14.0)]
        for e in (-1, 1):
            L.box((cx, cy + e * 1.29, 6.2), (.95, .08, 2.05), .05, 2, None, 1); L.ring((cx + .3, cy + e * 1.36, 6.2), .10, .02, 'Y', 12, 5, 3); L.box((cx, cy + e * 1.30, 11.6), (1.5, .06, 1.3), .05, 2, None, 4); [L.box((cx - .5 + .25 * j, cy + e * 1.335, 11.6), (.10, .03, 1.1), 0, 1, (0, 0, 24), 1) for j in range(5)]; soc_cheo(L, lambda u, v, e=e: Vector((cx + e * 1.338, cy + e * u, 8.05 + v)), 2.02, 1.9, .24, .48, 5); L.box((cx + e * 1.325, cy, 8.05), (.02, 2.06, 1.94), 0, 1, None, 0); L.box((cx + e * 1.31, cy, 12.0), (.06, 1.5, 2.6), .05, 2, None, 4)
        gian(L, cx - 1.18, cx + 1.18, cy - 1.14, cy + 1.14, 14.1, 52.2, 'Z', 13, .165, .070, 0, 2); [L.box((cx + a * 1.18, cy + b * 1.14, 14.1 + 38.1 * j / 13), (.42, .42, .34), .03, 1, None, 1) for a in (-1, 1) for b in (-1, 1) for j in range(1, 13)]; k0 = D.thay(q.name, L, VA, B['gam'], VS, B['thep'], XT, den_, goc=36)
    # lưới chắn: sàn nghỉ và lan can quanh chân, mỗi 8,4 m một tầng; giằng cổng trên
    s0 = None
    for q in D.nhom('luoi_tam_chan'):
        c, lo, hi = D.bb(q)
        if s0: dung_chung(D, q, s0); continue
        z = lo.z + .55 + (8.4 if False else 0); cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2; L = Luoi(); w = 1.95; [L.box((cx + a * 1.62, cy, z), (.62, 3.9, .06), 0, 1, None, 0) for a in (-1, 1)]; [L.box((cx, cy + b * 1.62, z), (2.64, .62, .06), 0, 1, None, 0) for b in (-1, 1)]; lan_can(L, [(cx + a * w, cy + b * w, z) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))], 1); s0 = D.thay(q.name, L, B['gam'], VS, goc=36)
    g0 = None
    for q in D.nhom('giang_chan'):
        c, lo, hi = D.bb(q)
        if g0: dung_chung(D, q, g0); continue
        L = Luoi(); x = c.x; [L.tube([(x + a * 2.14, c.y - 1.55, 54.85), (x + a * 2.14, c.y - 1.55, 55.95)], .04, 5, 0) for a in (-1, 1)]; [L.tube([(x + a * 2.14, c.y - 1.575, z), (x + a * 2.14, c.y + 1.575, z)], .04, 4, 0, cap=False) for a in (-1, 1) for z in (55.95, 55.42)]; L.box((x, c.y - 1.55, 53.1), (4.52, .16, 3.0), .02, 1, None, 1); g0 = D.thay(q.name, L, B['gam'], VS, goc=36)
    for i, q in enumerate(D.nhom('vai_gong')):   # dầm vai hộp dọc hai bên
        c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1
        if i: dung_chung(D, q, v0); continue
        L = Luoi(); L.box((c.x, 0, 53.1), (4.3, 24.2, 2.9), .10, 2, None, 0); [L.box((c.x, 0, z), (4.66, 24.4, .16), .02, 1, None, 1) for z in (51.55, 54.68)]; [L.lathe([(.36, .0), (.46, .0), (.46, .06), (.36, .06)], (c.x + a * 2.15, -9.45 + 3.15 * j, 53.1), 'X' if a > 0 else '-X', 20, 1) for a in (-1, 1) for j in range(7)]; [L.lathe([(0, .012), (.36, .012)], (c.x + a * 2.15, -9.45 + 3.15 * j, 53.1), 'X' if a > 0 else '-X', 20, 2) for a in (-1, 1) for j in range(7)]; v0 = D.thay(q.name, L, VA, VS, den_, goc=36)
    # dầm chính: hai dầm hộp song song, giàn mái, lối đi, đèn pha, đèn đỏ
    L = Luoi()
    for s in (-1, 1): L.box((0, s * 1.75, 55.65), (25.8, .95, 2.8), .06, 2, None, 0); [L.box((0, s * 1.75, z), (25.9, 1.20, .14), .02, 1, None, 1) for z in (54.27, 57.05)]; [L.box((-12.2 + 2.03 * j, s * 2.24, 55.65), (.12, .05, 2.6), 0, 1, None, 1) for j in range(13)]; [L.tube([(-12.2 + 2.03 * j, s * 2.6, 57.12), (-12.2 + 2.03 * j, s * 2.6, 58.2)], .035, 5, 2) for j in range(13)]; [L.tube([(-12.2, s * 2.6, z), (12.2, s * 2.6, z)], .035, 4, 2, cap=False) for z in (58.2, 57.68)]; L.box((0, s * 2.35, 57.10), (24.6, .60, .05), 0, 1, None, 2); [(L.box((x, s * 2.42, 54.50), (.62, .26, .46), .05, 2, (s * 28, 0, 0), 2), L.box((x, s * 2.50, 54.36), (.52, .06, .34), .02, 1, (s * 28 + 62 * s, 0, 0), 3)) for x in (-9.2, -3.1, 3.1, 9.2)]
    gian(L, -1.35, 1.35, 57.78, 59.7, -11.8, 11.8, 'X', 10, .13, .065, 0, 1, mat='AaBb', cheo=1); [L.tube([(x, s * 1.62, 57.1), (x, s * 1.40, 57.8)], .07, 6, 1) for x in (-11.8, -7.08, -2.36, 2.36, 7.08, 11.8) for s in (-1, 1)]; L.box((4.6, 0, 58.78), (4.6, 2.3, 1.76), .06, 2, None, 4); [L.box((4.6 + a, s * 1.17, 58.85), (.9, .06, .8), .03, 1, None, 5) for a in (-1.3, 0, 1.3) for s in (-1, 1)]; [(L.cyl((x, 0, 59.76), .05, .12, 'Z', 8, 0, 2), L.lathe([(.11, 59.72), (.12, 59.80), (.10, 59.94), (.05, 60.0), (0, 60.0)], (x, 0, 0), 'Z', 14, 6)) for x in (-11.6, 11.6)]; [L.box((e * 12.95, 0, 55.65), (.10, 4.4, 2.6), .02, 1, None, 1) for e in (-1, 1)]; [L.box((e * 13.02, -1.6 + .8 * j, 55.65), (.02, .34, 2.4), 0, 1, (34, 0, 0), 7) for e in (-1, 1) for j in range(5)]
    [L.tube([(x, 0, 56.95), (x, 0, 56.95)], .01, 3, 1) for x in ()]; [L.box((0, s * 1.2, 57.17), (24.4, .14, .12), 0, 1, None, 2) for s in (-1, 1)]; D.thay('dam_ngang', L, VA, VS, B['gam'], pha, XT, am, den_do, den_, goc=36)
    VG = vl_vet_gi(D, day_=2.2); L = Luoi(); rv = random.Random(591)
    for q in CO:
        c, lo, hi = D.bb(q); cx, cy = (11.3 if c.x > 0 else -11.3), (10.35 if c.y > 0 else -10.35)
        for u, n in ((X, Y), (-X, -Y), (Y, -X), (-Y, X)):
            for z, h, k in ((13.85, 3.2, 3), (9.15, 1.0, 1), (4.62, .5, 0)): [vet_chay(L, Vector((cx, cy, z)) + n * (1.325 if abs(n.x) > .5 else 1.285) + u * rv.uniform(-.75, .75), u, n, rv.uniform(.35, .9), h * rv.uniform(.5, 1), rv) for _ in range(k)]
    for s in (-1, 1):
        for a in (-1, 1): [vet_chay(L, (s * 11.26 + a * 2.155, -11.0 + 2.2 * j + rv.uniform(-.6, .6), 54.55), (0, 1, 0), (a, 0, 0), rv.uniform(.4, 1.1), rv.uniform(.8, 2.4), rv) for j in range(11)]
        [vet_chay(L, (-11.2 + 2.03 * j + rv.uniform(-.3, .3), s * 2.232, 56.95), (1, 0, 0), (0, s, 0), rv.uniform(.35, .9), rv.uniform(.8, 2.2), rv) for j in range(12)]
    D.them('vet_gi_chay', L, VG, goc=60)
    # cabin lái treo, kính sàn
    L = Luoi(); x0, x1, ya, yb = -7.7, -4.9, -3.5, -2.1; cx, cy = (x0 + x1) / 2, (ya + yb) / 2; L.box((cx, cy, 53.42), (2.9, 1.55, .28), .06, 2, None, 0); L.box((cx, yb - .04, 52.3), (2.8, .08, 2.5), .02, 1, None, 0); [L.box((x, cy, 51.45), (.08, 1.4, .8), .02, 1, None, 0) for x in (x0 + .04, x1 - .04)]; L.box((cx, cy, 51.09), (2.8, 1.4, .10), .02, 1, None, 1); L.box((cx, ya + .05, 51.55), (2.8, .08, 1.0), .02, 1, None, 0); [L.box((x, ya + .06, 52.5), (.10, .10, 1.7), .01, 1, None, 0) for x in (x0 + .05, cx - .45, cx + .45, x1 - .05)]; [L.box((x, cy, 53.95), (.22, .9, .9), .02, 1, None, 1) for x in (x0 + .5, x1 - .5)]; L.box((cx, cy + .25, 51.75), (.62, .55, .14), .05, 2, None, 2); L.box((cx, cy + .52, 52.2), (.62, .12, .85), .05, 2, None, 2); L.box((cx, cy - .35, 51.75), (1.7, .28, .65), .05, 2, None, 1); L.box((cx, yb - .12, 53.0), (2.2, .05, .12), 0, 1, None, 3); L.box((x1 - .5, ya - .06, 53.62), (.5, .3, .22), .03, 1, None, 1); D.thay('cabin_cau', L, DO, B['gam'], B['cao'], am, goc=38)
    L = Luoi(); c, lo, hi = D.bb(D.o('kinh_cabin_cau')); W3 = (hi.x - lo.x) / 3; [L.box((lo.x + W3 * (i + .5), ya + .03, 52.6), (W3 - .10, .03, 1.42), 0, 1, None, 0) for i in range(3)]; [L.box((x, cy - .1, 52.6), (.03, 1.0, 1.42), 0, 1, None, 0) for x in (x0 + .04, x1 - .04)]; D.thay('kinh_cabin_cau', L, B['kinh'], goc=40)
    # quân cờ TƯỚNG: đĩa gỗ viền đỏ đường kính 5,9 m, treo trên khung thép
    L = Luoi(); o = Vector((0, -3.30, 49.0)); L.lathe([(0, -.02), (2.30, -.02), (2.34, .03), (2.50, .03), (2.54, -.02), (2.72, -.02), (2.92, -.10), (2.98, -.24), (2.92, -.42), (2.72, -.50), (0, -.50)], tuple(o), '-Y', 72, 0); L.ring(tuple(o - Y * .03), 2.42, .085, 'Y', 72, 7, 1); L.text('TƯỚNG', 1.10, (0, o.y - .035, o.z - .62), (90, 0, 0), 1, .06, min_=8); L.text('ÔNG', .66, (0, o.y - .035, o.z + 1.02), (90, 0, 0), 1, .05, min_=8); L.text('SỐ 09', .34, (0, o.y - .035, o.z - 1.55), (90, 0, 0), 1, .04, min_=8)
    [L.tube([(x, -2.75, 51.3 if abs(x) > 1 else 51.9), (x, -2.2, 54.3)], .10, 8, 2) for x in (-1.7, 1.7)]; [L.tube([(e * 1.7, -2.72, 51.3), (-e * 1.7, -2.72, 47.0)], .08, 7, 2) for e in (-1, 1)]; [L.tube([(e * 2.2, -2.72, 50.6), (e * 4.1, -.1, 52.0), (e * 4.1, -.1, 54.3)], .09, 7, 2) for e in (-1, 1)]; L.tube([(-4.1, -.1, 52.0), (4.1, -.1, 52.0)], .09, 7, 2); [L.lathe([(.10, 0), (.13, .02), (.13, .10), (0, .16)], (2.72 * math.cos(a) * .955, o.y + .02, o.z + 2.72 * math.sin(a) * .955), '-Y', 10, 3) for a in [math.tau * i / 20 for i in range(20)]]
    D.thay('Mesh_1', L, GO, DO, B['gam'], am, goc=38)
    # ===== giằng chân dưới: dầm nối, phòng máy phát, giằng chéo, thang lên tới dầm vai
    L = Luoi()
    for s in (-1, 1):
        x = s * 11.3; [L.box((x, 0, z), (1.1, 18.2, h), .05, 1, None, 0) for z, h in ((9.3, 1.3),)]; [L.tube([(x + a * .8, e * 9.2, 14.8), (x + a * .8, 0, 24.8)], .16, 8, 1) for a in (-1, 1) for e in (-1, 1)]; [L.tube([(x + a * .8, e * 9.2, 34.8), (x + a * .8, 0, 24.8)], .16, 8, 1) for a in (-1, 1) for e in (-1, 1)]; L.box((x, 0, 24.8), (2.1, 1.1, 1.1), .08, 2, None, 0); [L.tube([(x + a * .8, e * 9.2, 34.8), (x + a * .8, 0, 44.8)], .16, 8, 1) for a in (-1, 1) for e in (-1, 1)]; [L.tube([(x + a * .8, e * 9.2, 51.6), (x + a * .8, 0, 44.8)], .16, 8, 1) for a in (-1, 1) for e in (-1, 1)]; L.box((x, 0, 44.8), (2.1, 1.1, 1.1), .08, 2, None, 0)
        [L.box((x, y, 10.02), (1.9, 6.6, .08), 0, 1, None, 2) for y in (0,)]; lan_can(L, [(x + s * .92, -3.2 + 1.6 * i, 10.05) for i in range(5)], 2); lan_can(L, [(x - s * .92, -3.2 + 1.6 * i, 10.05) for i in range(5)], 2)
        thang(L, (x + s * 1.52, -10.4, 0), (s, 0, 0), (0, 1, 0), 4.9, 7.2, 2, False); thang(L, (x, 11.9, 0), (0, 1, 0), (1, 0, 0), 14.3, 54.6, 2)
    L.box((-11.3, .2, 11.35), (1.7, 5.0, 2.5), .08, 2, None, 3); [L.box((-11.3 - .87, -1.5 + .85 * i, 11.4), (.05, .55, 1.5), .02, 1, None, 4) for i in range(5)]; [L.box((-11.3 - .90, -1.5 + .85 * i, 10.85 + .22 * j), (.04, .5, .10), 0, 1, (0, 30, 0), 2) for i in range(5) for j in range(6)]; [L.tube([(-11.3, 1.0 + .7 * i, 12.6), (-11.3, 1.0 + .7 * i, 14.2), (-11.6, 1.0 + .7 * i, 14.5)], .13, 10, 5) for i in range(2)]; L.box((11.3, 0, 11.0), (1.4, 2.4, 1.8), .06, 2, None, 3); L.box((11.3 + .72, 0, 11.2), (.05, 1.4, .5), .02, 1, None, 6); D.them('giang_chan_duoi', L, VA, VS, B['gam'], XT, den_, B['gi'], am, goc=36)
    # ===== xe con, cáp, móc, nhà container treo
    e_xe = bpy.data.objects.new(f'{D.ma}_khop_xe_con', None); D.col.objects.link(e_xe); e_xe.location = (0, 0, 57.4); bpy.context.view_layer.update(); D.tu_do(e_xe, lambda t: Matrix.Translation((3.6 * math.sin(math.tau * t), 0, 0)))
    L = Luoi(); L.box((0, 0, 57.36), (3.0, 2.7, .24), .03, 1, None, 0); [L.cyl((x, y, 57.36), .24, .16, 'Y', 18, .02, 1) for x in (-1.1, 1.1) for y in (-1.2, 1.2)]; [L.cyl((x, 0, 57.0), .42, 1.9, 'Y', 26, .02, 2) for x in (-.62, .62)]; [L.ring((x, -.85 + .10 * i, 57.0), .43, .045, 'Y', 26, 5, 1) for x in (-.62, .62) for i in range(18)]; [L.box((0, e * 1.04, 57.0), (2.3, .12, 1.0), .04, 1, None, 0) for e in (-1, 1)]; [L.tube([(a, b, 56.7), (a * .5, b, 53.3)], .05, 6, 1) for a in (-.42, .42) for b in (-.32, .32)]; xe = D.them('xe_con', L, XT, B['thep'], B['gam'], goc=38); D.gan(xe, e_xe)
    q = D.o('cau_diem') or D.nhom('cau_diem')[0]; hm = lambda t: 5.5 * math.sin(math.tau * t) * math.sin(math.pi * t); L = Luoi(); [L.tube([(a * .21, b * .32, 21.4), (a * .21, b * .32, 53.4)], .050, 6, 0, cap=False) for a in (-1, 1) for b in (-1, 1)]; D.thay('day_trang_tri', L, B['cao'] if False else B['gam'], goc=60)
    e_cap = bpy.data.objects.new(f'{D.ma}_khop_cap', None); D.col.objects.link(e_cap); e_cap.location = (0, 0, 53.4); bpy.context.view_layer.update(); D.tu_do(e_cap, lambda t: Matrix.Translation((0, 0, 53.4)) @ Matrix.Diagonal((1, 1, (32.0 - hm(t)) / 32.0, 1)) @ Matrix.Translation((0, 0, -53.4)), e_xe); D.gan(D.o('day_trang_tri'), e_cap)
    L = Luoi(); [L.prism([(p.x, p.y) for p in bo_goc([(-.52, 20.0), (.52, 20.0), (.46, 21.5), (.22, 21.8), (-.22, 21.8), (-.46, 21.5)], .10, 3)], .10, (0, y, 0), Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))), .02, 0, 1) for y in (-.52, -.10, .10, .52)]; [L.cyl((0, y, 21.0), .42, .16, 'Y', 28, .03, 1) for y in (-.31, .31)]; L.cyl((0, 0, 21.0), .11, 1.25, 'Y', 14, .01, 1); [L.box((0, y * .585, 20.6), (.16, .03, 1.1), 0, 1, (0, 30, 0), 2) for y in (-1, 1)]; L.cyl((0, 0, 19.95), .17, .5, 'Z', 16, .02, 1); L.tube(smooth([Vector((0, 0, 19.8)), Vector((0, 0, 19.35)), Vector((.32, 0, 19.0)), Vector((.28, 0, 18.55)), Vector((-.10, 0, 18.35)), Vector((-.42, 0, 18.62)), Vector((-.40, 0, 18.95))], 4), .115, 10, 1); D.thay('dau_can_tinh', L, VA, B['thep'], den_, goc=40)
    e_moc = bpy.data.objects.new(f'{D.ma}_khop_moc', None); D.col.objects.link(e_moc); e_moc.location = (0, 0, 21.4); bpy.context.view_layer.update(); D.tu_do(e_moc, lambda t: Matrix.Translation((0, 0, hm(t))), e_xe); D.gan(D.o('dau_can_tinh'), e_moc)
    L = Luoi(); zt = 17.0; hx, hy, hz = 3.03, 1.22, 1.30; zc = zt - 1.75 - hz   # nhà container 6 m: cửa sổ sáng, cửa ra ban công, bồn nước, dây phơi
    [L.tube([(0, 0, 18.42), (a * 2.7, b * 1.05, zt - 1.72)], .035, 5, 1) for a in (-1, 1) for b in (-1, 1)]
    [L.box((a * (hx - .08), b * (hy - .08), zc), (.16, .16, 2 * hz), .01, 1, None, 0) for a in (-1, 1) for b in (-1, 1)]; [L.box((0, b * (hy - .06), zc + e * (hz - .08)), (2 * hx, .12, .16), .01, 1, None, 0) for b in (-1, 1) for e in (-1, 1)]; [L.box((a * (hx - .06), 0, zc + e * (hz - .08)), (.12, 2 * hy, .16), .01, 1, None, 0) for a in (-1, 1) for e in (-1, 1)]; [L.box((a * (hx - .08), b * (hy - .08), zc + e * (hz - .08)), (.22, .22, .20), .015, 1, None, 1) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
    def vach(p0, p1, no, n_):
        t = p1 - p0; Q = [p0 + t * (j / n_) + no * (.03 if j % 4 in (1, 2) else -.03) for j in range(n_ + 1)]; m = len(Q); L.raw([v + Z * z for z in (-hz + .15, hz - .15) for v in Q], [(j, j + 1, j + 1 + m, j + m) for j in range(m - 1)], 0)
    c = Vector((0, 0, zc)); vach(c + Vector((-hx + .15, -hy + .07, 0)), c + Vector((hx - .15, -hy + .07, 0)), -Y, 60); vach(c + Vector((hx - .15, hy - .07, 0)), c + Vector((-hx + .15, hy - .07, 0)), Y, 60); vach(c + Vector((hx - .07, -hy + .15, 0)), c + Vector((hx - .07, hy - .15, 0)), X, 24); vach(c + Vector((-hx + .07, hy - .15, 0)), c + Vector((-hx + .07, -hy + .15, 0)), -X, 24); [L.box((0, 0, zc + e * (hz - .05)), (2 * hx - .1, 2 * hy - .1, .06), 0, 1, None, 0) for e in (-1, 1)]
    for x, w in ((-1.75, 1.15), (1.95, 1.0)): L.box((x, -hy - .02, zc + .15), (w + .16, .10, .96), .02, 1, None, 1); L.box((x, -hy - .06, zc + .15), (w, .05, .80), .01, 1, None, 2); L.box((x, -hy - .09, zc + .15), (.05, .04, .80), 0, 1, None, 1); L.box((x, -hy - .22, zc + .72), (w + .3, .46, .04), 0, 1, (24, 0, 0), 3)
    L.box((.15, -hy - .03, zc - .18), (.86, .08, 1.96), .02, 1, None, 4); L.box((.15, -hy - .60, zc - hz + .02), (3.0, 1.2, .08), .01, 1, None, 1); lan_can(L, [(-1.30, -hy - .05, zc - hz + .05), (-1.30, -hy - 1.18, zc - hz + .05), (.15, -hy - 1.18, zc - hz + .05), (1.60, -hy - 1.18, zc - hz + .05), (1.60, -hy - .05, zc - hz + .05)], 1, .95, .025); [L.box((1.15 + .0, -hy - .95, zc - hz + .28), (.5, .34, .36), .03, 1, None, 3)]; L.lathe([(0, 0), (.52, 0), (.54, .05), (.54, .95), (.40, 1.10), (0, 1.14)], (-1.9, .3, zc + hz), 'Z', 24, 5); [L.tube([(x, .75, zc + hz), (x, .75, zc + hz + .95)], .03, 5, 1) for x in (.1, 2.6)]; L.tube([(.1, .75, zc + hz + .9), (1.35, .75, zc + hz + .82), (2.6, .75, zc + hz + .9)], .012, 4, 1)
    for i, (x, w, k_) in enumerate(((.45, .42, 3), (.98, .50, 6), (1.55, .38, 4), (2.12, .46, 3))): L.grid(5, 4, lambda u, v: Vector((x - w / 2 + w * u, .75 + .05 * math.sin(u * 7 + i) * v, zc + hz + .84 - .62 * v)), k_); L.grid(5, 4, lambda u, v: Vector((x + w / 2 - w * u, .755 + .05 * math.sin((1 - u) * 7 + i) * v, zc + hz + .84 - .62 * v)), k_)
    nh = D.them('nha_container_treo', L, NH, B['gam'], am, DO, VA, B['va'], GO, goc=36); D.gan(nh, e_moc)
    # khớp: bốn cụm bánh lái, 16 bánh quay
    LB, MM, LO = D.nhom('lop_banh'), D.nhom('mam'), D.nhom('loi_mam')
    for i, q in enumerate(BE):
        c = D.bb(q)[0]; f = lambda t, i=i: (1 if c.y < 0 else -1) * 0 + 22 * math.sin(math.tau * t) * (1 if i in (0, 2) else -1); e = D.xoay(f'cum_banh_{i + 1}', (c.x, c.y, 4.4), 'Z', [q], f); con = [w for w in (*LB, *MM, *LO) if (D.bb(w)[0] - c).length < 6]
        for y in sorted({round(D.bb(w)[0].y, 1) for w in con}):
            for sx in (-1, 1):
                nh_ = [w for w in con if abs(D.bb(w)[0].y - y) < .3 and (D.bb(w)[0].x - c.x) * sx > 0]
                if nh_: D.xoay(f'banh_{i + 1}_{"truoc" if y < c.y else "sau"}_{"trai" if sx < 0 else "phai"}', (c.x + sx * 1.1, D.bb(nh_[0])[0].y, 1.89), 'X', nh_, lambda t: 360 * t, e)
    D.chung_goc(*[m for m in {id(m): m for m in [VA, VS, B['gam'], XT]}.values() if 'THONG_SO' in m.node_tree.nodes])
    return dict(may={'nen': -24, 'preview.png': ((-39, -67, 3.0), (1.0, 0, 28.6), 23.5), 'goc-02.png': ((50, -58, 5), (0, 0, 28.6), 23.5), 'goc-03.png': ((37, 68, 7), (0, 0, 28.6), 23.5), 'goc-04.png': ((-12, -27, 8.5), (1.5, 0, 10.5), 26), 'can-canh.png': ((-16, -27, 41), (-2.2, 0, 52.2), 34)}, lens=30, khung=48, note='Cẩu cổng 60 m. Khớp: 4 cụm bánh lái, 16 bánh quay, xe con chạy ngang, cáp co giãn, móc nâng hạ nhà container 6 m.')
