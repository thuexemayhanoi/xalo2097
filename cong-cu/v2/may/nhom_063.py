"""MAY-063: chiến hạm Rồng Rỉ (phim 34, 37), 30 container hàn thành tàu, mũi thép tấm mặt rồng. Không có vũ khí: chỉ có đèn pha, giàn móc kéo, tời."""
from nhom_064 import *
from nhom_057 import _dem_mat

def m063(D):
    _dem_mat(D); rnd = random.Random(63); B = bo_xuong(D, ((.150, .050, .028), (.250, .105, .055)), 63.0, gi=.60, ban=.60); pc = lambda c, s, t, **k: D.paint(c, tuple(min(1, q * 1.4 + .03) for q in c), **{**dict(lot=(.17, .075, .040), rough=.62, ban=.84, xuoc=.40, gi=.66, tl=.26, seed=63 + s, ten=t, coat=0, chip=-.03), **k})
    CM = [pc((.205, .052, .032), .1, 'vo_do_gach'), pc((.048, .115, .108), .2, 'vo_xanh_ket'), pc((.255, .160, .052), .3, 'vo_vang_dat'), pc((.170, .180, .180), .4, 'vo_xam'), pc((.036, .062, .108), .5, 'vo_xanh_bien')]; VT = pc((.185, .060, .032), .6, 'vo_tau_do_ri', lot=(.075, .034, .022), chip=-.05, tl=.22); VT2 = pc((.125, .046, .030), .7, 'vo_tau_nau', lot=(.24, .20, .17), chip=-.07, tl=.22); DL = pc((.470, .440, .370), .8, 'dai_lai_kem', lot=(.36, .33, .28), chip=-.075, gi=.30, ban=.80, tl=.20); SA = pc((.105, .060, .045), .9, 'san_tau', chip=-.05); RG = D.vl('007', .6, .9, .25, .5, 63.3); am = D.tron('den_am', (1, .60, .24), .4, 0, 3.0); mat = D.tron('mat_ho_phach', (1, .50, .10), .35, 0, 9.0)
    zb = lambda y: 2.2 * max(0, (y - 10.5) / 4.7) ** 1.7; ys = lambda z: -14.0 - 4.5 * (max(0, z) / 5.15) ** .75; kep = lambda a, b, c: max(b, min(c, a))
    def hb(y, z):
        b = zb(y); zz = max(0, (z - b) / (5.15 - b) * 5.15); u = kep((y - ys(z)) / 8.2, 0, 1); return 3.34 * (.66 + .34 * min(1, zz / 1.25) ** .55) * (1 - (1 - u) ** 2.1) ** .85 * (1 - .10 * max(0, (y - 11) / 4.2) ** 2)
    def P(y, z, s, o=0):
        z = max(z, zb(y) + .03); y = max(y, ys(z) + .004); p = Vector((s * hb(y, z), y, z)); e = .05; n = (Vector((s * hb(y + e, z), y + e, z)) - p).cross(Vector((s * hb(y, z + e), y, z + e)) - p); n = (n if n.x * s > 0 else -n).normalized() if n.length > 1e-9 else X * s; return p + n * o
    def tam(L, y0, y1, z0, z1, s, k, o=.035, a=5, b=3, xien=0):   # tấm thép ốp cong theo thân, có bề dày
        g = [[(y0 + (y1 - y0) * i / a + xien * (j / b - .5), z0 + (z1 - z0) * j / b) for i in range(a + 1)] for j in range(b + 1)]; m = a + 1; V = [P(y, z, s, o) for r in g for y, z in r] + [P(y, z, s, -.01) for r in g for y, z in r]; n = m * (b + 1); f = 1 if s > 0 else -1
        F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)[::f] for j in range(b) for i in range(a)]; vong = [i for i in range(m)] + [j * m + a for j in range(1, b + 1)] + [b * m + i for i in range(a - 1, -1, -1)] + [j * m for j in range(b - 1, 0, -1)]; F += [(p, p + n, q + n, q)[::f] for p, q in zip(vong, vong[1:] + vong[:1])]; L.raw(V, F, k)
    han = lambda L, ds, s, k, o=.03, r=.022: L.tube([P(y, z, s, o) for y, z in ds], r, 4, k, cap=False)
    dinh = lambda L, y, z, s, k, o=.05: L.box(P(y, z, s, o), (.045, .06, .06), 0, 1, None, k)
    # ===== vỏ ngoài: thân đáy và mũi, ốp thép tấm chồng mép
    L = Luoi(); FJ = [0, .035, .10, .20, .32, .5, .7, .86, 1]; ny = 40; m = ny + 1
    for s in (-1, 1):
        V = []
        for fj in FJ: z0 = 5.15 * fj; a = ys(z0); V += [(lambda y, z: Vector((s * hb(y, z), y, z)))(a + (15.2 - a) * (i / ny) ** 1.35, zb(a + (15.2 - a) * (i / ny) ** 1.35) + (5.15 - zb(a + (15.2 - a) * (i / ny) ** 1.35)) * fj) for i in range(m)]
        k0 = len(V); V += [(0, V[i][1], V[i][2]) for i in range(m)]; f = 1 if s > 0 else -1; L.raw(V, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)[::f] for j in range(len(FJ) - 1) for i in range(ny)] + [(k0 + i, k0 + i + 1, i + 1, i)[::f] for i in range(ny)] + [], 0); L.raw([(0, 15.2, zb(15.2))] + [V[j * m + ny] for j in range(len(FJ))] + [(0, 15.2, 5.15)], [tuple(range(len(FJ) + 2))[::f]], 0)
        L.box((s * 1.30, 15.225, 3.9), (1.7, .05, 1.5), .01, 1, (0, s * 2, 0), 2); [L.box((s * 1.30 + a * .78, 15.26, 3.9 + b * .67), (.07, .04, .07), 0, 1, None, 4) for a in (-1, -.33, .33, 1) for b in (-1, 1)]; L.tube([(s * 2.75, 15.24, 3.15), (s * 2.75, 15.24, 5.1)], .03, 5, 4); L.tube([(s * 2.35, 15.24, 3.15), (s * 2.35, 15.24, 5.1)], .03, 5, 4); [L.tube([(s * 2.35, 15.25, 3.27 + .32 * q), (s * 2.75, 15.25, 3.27 + .32 * q)], .02, 5, 4) for q in range(6)]
        for z0, z1, y1 in ((.10, 1.45, -8.9), (1.35, 2.20, -9.4), (2.80, 4.02, -9.4), (3.92, 5.12, -9.4)):
            y = ys((z0 + z1) / 2) - .35; i = 0
            while y < y1 - .3:
                w = rnd.uniform(1.3, 2.3); ye = min(y1, y + w); ye = y1 if y1 - ye < .8 else ye; tam(L, y - .05, ye + .05, z0, z1, s, rnd.choice((0, 0, 1, 2, 3)), .030 + .014 * (i % 2)); [dinh(L, y + .10 + (ye - y - .2) * q / 4, z, s, 4, .055) for q in range(5) for z in (z0 + .09, z1 - .09) if y + .1 > ys(z)]; han(L, [(ye + .05, z0 + (z1 - z0) * q / 4) for q in range(5)], s, 4, .045); y = ye; i += 1
        y = -8.9
        while y < 12.0: ye = min(12.3, y + rnd.uniform(1.9, 3.0)); tam(L, y, ye + .06, zb((y + ye) / 2) + .16, 1.42, s, rnd.choice((0, 0, 1, 2)), .030 + .012 * rnd.random(), 4, 3); [dinh(L, y + .12 + (ye - y - .24) * q / 5, 1.33, s, 4) for q in range(6)]; y = ye
        for y, z, w, h in ((-10.9, 3.6, 1.0, .7), (-13.4, 1.2, .8, .6), (6.3, .9, 1.1, .5), (12.0, 3.0, .9, .9)): tam(L, y, y + w, z, z + h, s, 3, .075, 3, 2, .12); han(L, [(y - .02 + .0, z), (y + w, z), (y + w + .06, z + h), (y + .06, z + h), (y - .02, z)], s, 4, .07, .026)
    D.thay('vo_lon_ghen_mui', L, VT, VT2, B['gi'], B['va'], B['thep'], goc=38)
    # ===== mũi mặt rồng: mắt đèn, mày thép, hàm răng cưa, sừng ống, vây tấm
    L = Luoi()
    for s in (-1, 1):
        n = 12; ya = ys(2.5); tam(L, ya, -12.55, 2.19, 2.81, s, 3, .045, n, 2); han(L, [(ya + (-12.5 - ya) * i / 12, 2.83) for i in range(13)], s, 1, .07, .05); han(L, [(ya + (-12.5 - ya) * i / 12, 2.17) for i in range(13)], s, 1, .07, .05)
        for i in range(8):
            for dau, z0, dz, dy in ((1, 2.83, -.50, 0), (-1, 2.17, .36, .20)):
                y = ys(z0) + .30 + .44 * i + dy
                if y > -12.75: continue
                a, b, c = P(y - .19, z0, s, .10), P(y + .19, z0, s, .10), P(y + .03, z0 + dz * (1 - .05 * i), s, .13); nn = (P(y, z0, s, 1) - P(y, z0, s, 0)); V = [a, b, c, a - nn * .06, b - nn * .06, c - nn * .06]; L.raw(V, [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)] if (b - a).cross(c - a).dot(nn) > 0 else [(2, 1, 0), (1, 4, 3, 0), (2, 5, 4, 1), (0, 3, 5, 2)], 2)
        c = P(-15.0, 4.12, s, .06); nn = (P(-15.0, 4.12, s, 1) - P(-15.0, 4.12, s, 0)).normalized(); M_ = nn.to_track_quat('Z', 'Y').to_matrix(); ds = lambda pr, seg, k: L.lathe(pr, tuple(c), tuple(nn), seg, k)
        ds([(.44, -.10), (.50, -.05), (.50, .10), (.42, .16), (.38, .10), (.38, .02)], 30, 1); ds([(0, .10), (.18, .095), (.34, .05), (.385, .03)], 30, 4); [L.box(tuple(c + nn * .15 + (M_ @ Vector((x, 0, 0)))), (.03, .84, .03), .006, 1, M_, 1) for x in (-.13, .13)]
        for q in ((-15.95, 4.60, -14.1, 4.92, .20), (-15.75, 3.45, -14.4, 3.60, .10)):   # mày trên, gờ dưới mắt
            y0, z0, y1, z1, h = q; V = [P(y0 + (y1 - y0) * i / 6, z0 + (z1 - z0) * (i / 6) ** 1.4 + (h if j else 0), s, .34 * math.sin(math.pi * (.15 + .75 * i / 6)) + (.05 if j else .02)) for j in (0, 1) for i in range(7)] + [P(y0 + (y1 - y0) * i / 6, z0 + (z1 - z0) * (i / 6) ** 1.4 + h + .10, s, .0) for i in range(7)] + [P(y0 + (y1 - y0) * i / 6, z0 + (z1 - z0) * (i / 6) ** 1.4 - .06, s, .0) for i in range(7)]; f = 1 if s > 0 else -1; L.raw(V, [(r * 7 + i, r * 7 + i + 1, t_ * 7 + i + 1, t_ * 7 + i)[::f] for r, t_ in ((3, 0), (0, 1), (1, 2)) for i in range(6)], 0)
        L.lathe([(.10, -.05), (.17, .0), (.17, .16), (.12, .17), (.11, .02), (0, .0)], tuple(P(-17.0, 4.55, s, .02)), tuple((P(-17.0, 4.55, s, 1) - P(-17.0, 4.55, s, 0)).normalized()), 18, 1)   # lỗ mũi: ống thông gió
        ds_ = smooth([Vector((s * 1.45, -14.6, 5.0)), Vector((s * 1.95, -14.3, 5.9)), Vector((s * 2.35, -13.3, 6.9)), Vector((s * 2.45, -12.0, 7.6)), Vector((s * 2.30, -10.9, 8.3))], 4); N = len(ds_) - 1
        def sung(u, v): i = min(N - 1, int(v * N)); p = ds_[i].lerp(ds_[i + 1], v * N - i); t_ = (ds_[i + 1] - ds_[i]).normalized(); e1 = t_.cross(X).normalized(); e2 = t_.cross(e1); r = .27 * (1 - v) ** .75 + .012; r *= 1 + .07 * (int(v * 18) % 2); return p + (e1 * math.cos(math.tau * u) + e2 * math.sin(math.tau * u)) * r
        L.grid(16, 36, sung, 5, closeu=True); L.lathe([(.36, -.12), (.36, .04), (.29, .10), (.26, .10)], tuple(ds_[0]), tuple((ds_[1] - ds_[0]).normalized()), 20, 1)
        for i in range(7):   # vây tấm dựng dọc mép mũi
            y = -16.5 + .82 * i; h = .55 + .25 * math.sin(math.pi * (i + .5) / 7); a, b = P(y, 5.10, s, .02), P(y + .66, 5.10, s, .02); c = (a + b) / 2 + Vector((s * .16, .42, h)); d = X * s * .05; V = [a, b, c, a + d, b + d, c + d]; L.raw(V, [(3, 4, 5), (2, 1, 0), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)] if (b - a).cross(c - a).x * s > 0 else [(5, 4, 3), (0, 1, 2), (3, 4, 1, 0), (4, 5, 2, 1), (5, 3, 0, 2)], 0)
        cuon(L, 'RỒNG RỈ', .74, lambda u, v, o, s=s: P(-11.12 + s * u, 3.14 + v, s, .088 + o), 6, .012, 6)
    L.tube([Vector((0, ys(z) - .05, z)) for z in [.14 + 5.0 * i / 14 for i in range(15)]], .12, 8, 1); L.tube([Vector((0, -18.1, 5.1)), Vector((0, -18.35, 5.5)), Vector((0, -18.2, 5.9))], .07, 8, 2)
    D.thay('mui_thep_hu_cau', L, B['va'], B['gam'], RG, B['toi'], mat, B['gi'], B['chu'], goc=40)
    # ===== thân gốc: hai tầng vách container hàn chắp mỗi bên, trụ góc, tai góc, mối hàn, lốp đệm
    L = Luoi(); CO = [-9.45 + 4.0 * i for i in range(7)]; mv = [[rnd.randrange(5) for _ in range(12)] for _ in range(2)]
    for r in range(2):
        for i in range(12):
            if i % 6 and mv[r][i] == mv[r][i - 1]: mv[r][i] = (mv[r][i] + 2) % 5
    for si, s in enumerate((-1, 1)):
        f = 1 if s > 0 else -1
        for i in range(6):
            for r, (z0, z1) in enumerate(((1.42, 3.24), (3.28, 5.10))):
                a, b = CO[i] + .03, CO[i + 1] - .03; km = mv[r][si * 6 + i]; PY = []; q = a + .13; j = 0
                while q < b - .12: PY.append((q, .095 if j % 4 in (1, 2) else .045)); q += (.085, .10, .085, .10)[j % 4]; j += 1
                PY.append((b - .12, .045)); lom = (rnd.uniform(a + .8, b - .8), rnd.uniform(.05, .10)); V = [P(y, z, s, o - lom[1] * math.exp(-((y - lom[0]) / .5) ** 2 - ((z - z0 - .9) / .45) ** 2)) for z in (z0 + .12, (z0 * 2 + z1) / 3, (z0 + z1 * 2) / 3, z1 - .10) for y, o in PY]; m = len(PY); L.raw(V, [(k * m + j, k * m + j + 1, (k + 1) * m + j + 1, (k + 1) * m + j)[::f] for k in range(3) for j in range(m - 1)], km)
                for z, h in ((z0 + .06, .13), (z1 - .05, .11)): tam(L, a, b, z - h / 2, z + h / 2, s, km, .125, 4, 1)
                for y in (a + .07, b - .07): tam(L, y - .07, y + .07, z0, z1, s, km, .125, 1, 2); [L.box(P(y, z, s, .11), (.09, .17, .13), .012, 1, None, 6) for z in (z0 + .06, z1 - .06)]; [L.box(P(y, z, s, .156), (.02, .07, .05), 0, 1, None, 7) for z in (z0 + .06, z1 - .06)]
            [L.box(P(CO[i] + (0 if i else .03), z, s, .13), (.06, .10, .22), .01, 1, (rnd.uniform(-20, 20), 0, 0), 6) for z in (1.9, 2.6, 3.26, 3.9, 4.6)]
        for i in range(3): y = (-7.4, 0.6, 8.6)[i]; c = P(y + 2, 4.15, s, .14); L.box(c, (.05, 1.0, .46), .03, 2, None, 6); L.box(c + X * s * .02, (.05, .84, .30), .02, 1, None, 8); [L.box(c + X * s * .05 + Y * (-.28 + .14 * q), (.03, .025, .34), 0, 1, None, 6) for q in range(5)]   # ô kính nhỏ có song, đèn trong
        for i in range(5): y = -7.45 + 4.9 * i; c = P(y, 2.15, s, .30); L.ring(tuple(c), .38, .15, 'X', 22, 9, 9); [L.tube([c + Vector((0, e * .10, .42)), P(y + e * .18, 3.6, s, .20), P(y + e * .22, 5.12, s, .16)], .018, 5, 6) for e in (-1, 1)]
    D.thay('thanh_tau_goc', L, *CM, B['gi'], B['gam'], B['toi'], am, B['cao'], goc=36)
    # sàn: tấm ghép, cọc buộc, neo, xích
    L = Luoi(); YS = [-18.2, -17.4, -16.4, -15.2, -14, -12.6, -11, -9, -4, 1, 6, 11, 13, 15.2]; L.raw([(s * (hb(y, 5.12) + .04), y, 5.16) for y in YS for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(YS) - 1)], 0); [L.box((0, y, 5.17), (2 * hb(y, 5.12) - .3, .06, .05), 0, 1, None, 1) for y in (-15.8, -14.2, -12.6, -11.0)]; [(L.cyl((s * x, y, 5.36), .10, .38, 'Z', 16, .02, 1), L.cyl((s * x, y, 5.53), .14, .06, 'Z', 16, .01, 1)) for s in (-1, 1) for x, y in ((1.7, -13.2), (1.7, -12.7), (2.7, 14.9))]
    [L.tube([P(-10.3 + 1.0 * i, 5.13, s, .12) for i in range(26)], .075, 8, 2) for s in (-1, 1)]; [L.ring((.0 + .0, -16.9 + .13 * i, 5.24), .085, .024, 'X' if i % 2 else 'Z', 9, 4, 1) for i in range(16)]; [L.box((0, y, 5.60 if y > 14.6 else 5.3), (5.6, .06, .8), .01, 1, None, 0) for y in (15.05,)]
    [(L.cyl((x, y, 5.55), .29, .78, 'Z', 20, .02, k), [L.ring((x, y, z), .292, .014, 'Z', 20, 4, k) for z in (5.4, 5.7)]) for x, y, k in ((-2.3, -11.2, 2), (-1.75, -11.0, 3), (2.35, -11.1, 2))]; D.thay('san_thung_trang_tri', L, SA, B['gi'], CM[0], CM[1], goc=38)
    for q in D.nhom('vien_man_tau'):   # lan can hai bên
        s = 1 if D.bb(q)[0].x > 0 else -1; L = Luoi(); YY = [-10.2 + 1.35 * i for i in range(19)]; [L.tube([P(y, 5.12, s, .06), P(y, 5.12, s, .06) + Z * .86], .020, 5, 0) for y in YY]; [L.tube([P(y, 5.12, s, .06) + Z * h + (Z * -.02 if i % 2 else Z * 0) for i, y in enumerate(YY)], r, 5, 1) for h, r in ((.86, .022), (.46, .012))]; D.thay(q.name, L, B['gam'], B['gi'], goc=40)
    # ===== 30 container trên boong
    CT = D.nhom('container_han'); GA = D.nhom('gan_container'); src = {}; tam_ct = [D.bb(q)[0] for q in CT]; mc = {}
    for i, q in enumerate(CT):
        c, lo, hi = D.bb(q); w, d, h = hi - lo; hx, hy, hz = w / 2, d / 2, h / 2; kieu = ('kin', 'cua_so', 'ho')[(0, 0, 1, 0, 1, 0, 0, 2, 0, 0)[i % 10]]; mc[i] = (i * 2 + i // 3 + (i // 7)) % 5
        if kieu in src: dung_chung(D, q, src[kieu]); doi_mau(q, {0: CM[mc[i]]}); continue
        L = Luoi(); [L.box((c.x + a * (hx - .05), c.y + b * (hy - .05), c.z), (.10, .10, h - .02), 0, 1, None, 0) for a in (-1, 1) for b in (-1, 1)]; [L.box((c.x, c.y + b * (hy - .045), c.z + e * (hz - .05)), (w - .1, .09, .10), 0, 1, None, 0) for b in (-1, 1) for e in (-1, 1)]; [L.box((c.x + a * (hx - .045), c.y, c.z + e * (hz - .05)), (.09, d - .1, .10), 0, 1, None, 0) for a in (-1, 1) for e in (-1, 1)]; [L.box((c.x + a * (hx - .05), c.y + b * (hy - .05), c.z + e * (hz - .05)), (.13, .13, .12), .012, 1, None, 1) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
        def song(p0, p1, no, n_):   # vách tôn sóng giữa hai điểm, pháp tuyến no
            Q = []; t = p1 - p0
            for j in range(n_ + 1): Q.append((p0 + t * (j / n_)) + no * (.022 if j % 4 in (1, 2) else -.022))
            m = len(Q); L.raw([v + Z * z for z in (-hz + .10, hz - .10) for v in Q], [(j, j + 1, j + 1 + m, j + m) for j in range(m - 1)], 0)
        song(c + Vector((hx - .06, -hy + .1, 0)), c + Vector((hx - .06, hy - .1, 0)), X, 28); song(c + Vector((-hx + .06, hy - .1, 0)), c + Vector((-hx + .06, -hy + .1, 0)), -X, 28); song(c + Vector((hx - .1, hy - .06, 0)), c + Vector((-hx + .1, hy - .06, 0)), Y, 24); L.box((c.x, c.y - hy + .055, c.z), (w - .18, .03, h - .18), 0, 1, None, 0)
        if kieu != 'ho': n = 28; L.raw([(c.x + x, c.y - hy + .09 + (d - .18) * j / n, c.z + hz - .035 + (.016 if j % 4 in (1, 2) else -.016)) for j in range(n + 1) for x in (-hx + .09, hx - .09)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], 0)
        else: L.raw([(c.x + x, c.y + y, c.z + .45) for x, y in ((-hx + .1, -hy + .1), (hx - .1, -hy + .1), (hx - .1, hy - .1), (-hx + .1, hy - .1))], [(0, 1, 2, 3)], 3); [L.ring((c.x + x, c.y + y, c.z + hz - .02 - k * .22), .34, .12, 'Z', 18, 7, 4) for x, y in ((-.42, -.5), (.42, -.5), (-.42, .45), (.42, .45)) for k in (0, 1)]   # container hở chất lốp
        if kieu == 'cua_so': [(L.box((c.x + a * (hx - .02), c.y, c.z + .25), (.07, 1.1, .46), .02, 1, None, 1), L.box((c.x + a * (hx + .012), c.y, c.z + .25), (.03, .92, .30), .01, 1, None, 2), [L.box((c.x + a * (hx + .032), c.y - .3 + .2 * k, c.z + .25), (.02, .025, .34), 0, 1, None, 1) for k in range(4)]) for a in (-1, 1)]
        src[kieu] = D.thay(q.name, L, CM[mc[i]], B['gam'], am, B['toi'], B['cao'], goc=36)
    g0 = None
    for q in GA:
        c, lo, hi = D.bb(q); i = min(range(30), key=lambda j: abs(tam_ct[j].x - c.x) * 3 + abs(tam_ct[j].y - 1.19 - c.y) + abs(tam_ct[j].z - c.z)); 
        if g0 is None: h = hi.z - lo.z; g0 = D.thay(q.name, Luoi().prism([(-.055, .03), (-.030, -.035), (.030, -.035), (.055, .03)], h, (c.x, c.y, c.z), Matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1))), 0, 0, 0), CM[mc[i]], goc=36)
        else: dung_chung(D, q, g0); doi_mau(q, {0: CM[mc[i]]})
    # dầm kê hàn dưới những hàng container nằm cao hơn mặt boong, vệt gỉ chảy từ mép nóc và góc
    z_b = 5.16; L = Luoi(); LV = Luoi(); rv = random.Random(631)
    for h_ in range(10):
        c, lo, hi = D.bb(CT[3 * h_]); g = lo.z - z_b
        if g > .05:
            for e in (-1, 1): y = c.y + e * .78; L.box((0, y, lo.z - g / 2), (6.1, .05, g - .04), 0, 1, None, 0); [L.box((0, y, z), (6.2, .20, .035), 0, 1, None, 0) for z in (lo.z - .02, lo.z - g + .02)]; [L.box((x, y, lo.z - g / 2), (.035, .18, g - .06), 0, 1, None, 0) for x in (-3.0, -2.0, -1.03, 0, 1.03, 2.0, 3.0)]; [L.box((s * 3.02, y, lo.z - .02), (.10, .26, .12), .01, 1, None, 1) for s in (-1, 1)]
    c, lo, hi = D.bb(CT[24]); [L.box((x, c.y, hi.z + .075), (.16, hi.y - lo.y - .1, .17), .01, 1, None, 0) for x in (-1.9, -.65, .65, 1.9)]
    from mathutils.bvhtree import BVHTree
    for i, q in enumerate(CT):   # vệt gỉ bám đúng mặt vách thật, kể cả vách móp
        c, lo, hi = D.bb(q); W = q.matrix_world; cay = BVHTree.FromPolygons([W @ v.co for v in q.data.vertices], [tuple(f.vertices) for f in q.data.polygons])
        def vet(p, u, n, w, h):
            T_ = Luoi(); vet_chay(T_, p, u, n, w, h, rv); n, u = Vector(n), Vector(u)
            for a in range(len(T_.v)): v = Vector(T_.v[a]); g_ = [x for x in (cay.ray_cast(v + u * d + n * .4, -n, .9)[0] for d in (-.09, -.05, 0, .05, .09)) if x]; T_.v[a] = v + n * (max(x.dot(n) for x in g_) - v.dot(n) + .005) if g_ else v - n * .06
            LV.nhap(T_)
        for s in (-1, 1):
            if (s > 0) == (i % 3 == 2) and i % 3 != 1: [vet((c.x + s * (hi.x - lo.x) / 2 + s * .002, c.y + rv.uniform(-.85, .85), hi.z - .10), (0, 1, 0), (s, 0, 0), rv.uniform(.22, .55), rv.uniform(.4, 1.6)) for _ in range(3)]
        for e in (-1, 1): vet((c.x + rv.uniform(-.6, .6), c.y + e * ((hi.y - lo.y) / 2 + .002), hi.z - .10), (1, 0, 0), (0, e, 0), rv.uniform(.25, .6), rv.uniform(.4, 1.5))
    D.them('dam_ke_container', L, B['gi'], B['gam'], goc=36); D.them('vet_gi_chay', LV, vl_vet_gi(D), goc=60)
    L = Luoi()   # chằng buộc: thanh giằng chéo, dây xích, bản mã hàn giữa các container
    for s in (-1, 1):
        for i in range(10):
            c = tam_ct[3 * i + (2 if s > 0 else 0)]; x = s * 3.10; y0, y1 = c.y - 1.05, c.y + 1.05; [L.box((x + s * .012, (y0 + y1) / 2, c.z), (.024, 2.75, .055), 0, 1, (e * 41, 0, 0), 0) for e in ((-1, 1) if i % 3 == 0 else (1,) if i % 3 == 1 else ())]; L.box((x - s * .02, c.y + 1.19, c.z - .3), (.05, .42, .5), .008, 1, (rnd.uniform(-9, 9), 0, 0), 1)
    [L.box((x, tam_ct[3 * i].y - .6 + 1.2 * (i % 2), max(tam_ct[3 * i].z, 6.2) + 1.02), (.34, .5, .03), .006, 1, (0, 0, rnd.uniform(-9, 9)), 1) for i in range(8) for x in (-1.035, 1.035)]; D.them('chang_buoc', L, B['gam'], B['va'], goc=38)
    # ===== đài lái
    L = Luoi(); x1 = 2.18; L.box((0, 12.42, 8.42), (2 * x1, 3.86, 1.96), .03, 1, None, 0); [L.tube([(s * 1.7, 8.5, 8.0), (s * 1.7, 8.5, 9.36)], .09, 10, 1) for s in (-1, 1)]; [L.tube([(s * 1.7, 8.6, 8.1), (s * 1.7, 10.4, 9.3)], .06, 8, 1) for s in (-1, 1)]; L.box((0, 10.9, 9.40), (4.9, 7.0, .10), .02, 1, None, 1)
    for s in (-1, 1):
        for y in (11.5, 13.3): L.lathe([(.0, .02), (.19, .02), (.19, .05), (.25, .05), (.25, .0)], (s * (x1 - .01), y, 8.75), 'X' if s > 0 else '-X', 22, 1); L.lathe([(0, .035), (.19, .03)], (s * (x1 - .01), y, 8.75), 'X' if s > 0 else '-X', 22, 2)
        L.box((s * (x1 + .02), 12.4, 8.40), (.05, .72, 1.6), .03, 2, None, 3); L.ring((s * (x1 + .07), 12.4, 8.5), .13, .018, 'X', 16, 5, 1); YY = [7.5, 9.0, 10.5, 12.0, 13.4, 14.35]; [L.tube([(s * 2.42, y, 9.42), (s * 2.42, y, 10.25)], .018, 5, 1) for y in YY]; [L.tube([(s * 2.42, 7.5, z), (s * 2.42, 14.35, z)], .018, 5, 1) for z in (10.25, 9.85)]
        [L.tube([(s * 2.30 + e, 14.5, 5.4), (s * 2.30 + e, 14.5, 9.4)], .022, 6, 1) for e in (-.2, .2)]; [L.tube([(s * 2.30 - .2, 14.5, 5.6 + .32 * i), (s * 2.30 + .2, 14.5, 5.6 + .32 * i)], .015, 5, 1) for i in range(12)]
    D.thay('san_ca_bin', L, DL, B['gam'], am, CM[1], goc=36)
    L = Luoi(); xw = 2.0; zf, zk, zt = 9.45, 10.20, 11.18; yb, yt = 8.05, 7.62   # buồng lái: kính nghiêng về trước
    L.box((0, 12.35, (zf + zt) / 2), (2 * xw, 3.9, zt - zf), .04, 2, None, 0); [L.box((s * (xw - .03), 9.3, (zf + zk) / 2), (.06, 2.5, zk - zf), 0, 1, None, 0) for s in (-1, 1)]; L.box((0, yb, (zf + zk) / 2), (2 * xw, .06, zk - zf), 0, 1, None, 0); L.box((0, 9.0, zf - .01), (2 * xw, 2.2, .05), 0, 1, None, 1)
    tru = lambda x, k=0: L.tube([(x, yb, zk), (x, yt, zt)], .045, 6, k); [tru(-xw + .03 + (2 * xw - .06) * i / 5) for i in range(6)]; [L.tube([(s * (xw - .03), y, zk), (s * (xw - .03), y, zt)], .045, 6, 0) for s in (-1, 1) for y in (9.2, 10.4)]; L.box((0, 9.35, zt + .07), (4.5, 4.5, .12), .03, 2, None, 2); L.prism([(p.x, p.y) for p in bo_goc([(7.10, zt + .02), (7.10, zt + .10), (7.6, zt + .24), (11.4, zt + .24), (11.4, zt)], .03, 2)], 4.5, (0, 0, 0), MX, .01, 1, 2)
    L.box((0, 8.6, 10.12), (2.6, .55, .10), .02, 1, None, 1); L.box((0, 8.75, 9.75), (2.4, .35, .65), .02, 1, None, 1); L.ring((0, 9.05, 10.25), .26, .022, 'Y', 20, 6, 3); [L.box((-1.0 + .4 * i, 8.52, 10.19), (.26, .16, .03), .006, 1, None, 4) for i in range(6)]; [L.box((s * (xw + .01), 12.6, 10.35), (.05, 1.6, .5), .02, 1, None, 1) for s in (-1, 1)]; [L.box((s * (xw + .035), 11.95 + .22 * i, 10.35), (.02, .12, .42), 0, 1, (0, 0, 24), 1) for s in (-1, 1) for i in range(7)]
    D.thay('ca_bin_tau', L, DL, B['gam'], VT, B['thep'], am, goc=36)
    LV, LG, rc = Luoi(), Luoi(), random.Random(632)   # vách cabin: đường hàn ghép tấm, gỉ chảy từ mép nóc, từ đường hàn và bu lông
    for ten in ('ca_bin_tau', 'san_ca_bin'):
        o_ = D.o(ten); c, lo, hi = D.bb(o_); W = o_.matrix_world; cay = BVHTree.FromPolygons([W @ v.co for v in o_.data.vertices], [tuple(f.vertices) for f in o_.data.polygons if o_.data.materials[f.material_index] == DL])
        for n, u in ((X, Y), (-X, Y), (Y, X), (-Y, X)):
            w0, w1 = lo.dot(u), hi.dot(u); far = max(lo.dot(n), hi.dot(n)) + .6; cham = lambda a, z: cay.ray_cast(u * a + n * far + Z * z + (c - u * c.dot(u) - n * c.dot(n) - Z * c.z) * 0, -n, 4.5)
            def day(ds):   # nối những điểm nằm trên cùng một vách phẳng
                d = []
                for a, z in ds + [(None, None)]:
                    h = cham(a, z) if a is not None else (None, None); ok = h[0] and h[1].dot(n) > .96 and (not d or abs(h[0].dot(n) - d[-1].dot(n)) < .02)
                    if ok: d.append(h[0] + n * .002)
                    else:
                        if len(d) > 2: LG.tube([d[0], d[-1]], .011, 5, 0, cap=False)
                        d = [h[0] + n * .002] if h[0] and h[1].dot(n) > .96 else []
            m = max(1, int((w1 - w0) / 1.55)); [day([(w0 + (w1 - w0) * i / m, lo.z + .06 + (hi.z - lo.z - .12) * j / 60) for j in range(61)]) for i in range(1, m)]; [day([(w0 + .03 + (w1 - w0 - .06) * j / 80, z) for j in range(81)]) for z in (lo.z + (hi.z - lo.z) * .30, lo.z + (hi.z - lo.z) * .72)]
            for _ in range(int((w1 - w0) * 3.2)):
                a = rc.uniform(w0 + .1, w1 - .1); z = rc.choice((hi.z - .06, hi.z - .06, lo.z + (hi.z - lo.z) * .72, lo.z + (hi.z - lo.z) * .30, rc.uniform(lo.z + .8, hi.z - .2)))
                while z > lo.z + .5 and not cham(a, z)[0]: z -= .12
                h = cham(a, z)
                if not h[0] or h[1].dot(n) < .96: continue
                T_ = Luoi(); vet_chay(T_, h[0] - Z * .01, u, n, rc.uniform(.10, .55), rc.uniform(.25, 1.25), rc)
                if all((lambda g_: g_[0] and abs(g_[0].dot(n) - h[0].dot(n)) < .03)(cay.ray_cast(Vector(v) + n * .3, -n, .6)) for v in T_.v): LV.nhap(T_)
    D.them('duong_han_ca_bin', LG, DL, goc=60); D.them('vet_gi_ca_bin', LV, vl_vet_gi(D, 'vet_gi_vach'), goc=60)
    L = Luoi(); n = 5
    for i in range(n): a, b = -xw + .03 + (2 * xw - .06) * i / n + .04, -xw + .03 + (2 * xw - .06) * (i + 1) / n - .04; L.raw([(a, yb, zk), (b, yb, zk), (b, yt, zt), (a, yt, zt)], [(0, 1, 2, 3)], 0)
    [L.raw([(s * (xw - .03), y0, zk), (s * (xw - .03), y1, zk), (s * (xw - .03), y1, zt), (s * (xw - .03), y0 if y0 > 8.2 else yt + .05, zt)], [(0, 1, 2, 3)[::1 if s > 0 else -1]], 0) for s in (-1, 1) for y0, y1 in ((8.08, 9.15), (9.25, 10.35))]; D.thay('kinh_tau', L, B['kinh'], goc=46)
    for q in D.nhom('lo_ong_tho_trang_tri'):   # hai ống khói vá, miệng ám muội
        c, lo, hi = D.bb(q); x, y = c.x, c.y; L = Luoi(); L.lathe([(.50, 11.05), (.50, 11.5), (.46, 11.6), (.44, 13.6), (.52, 13.75), (.55, 14.30), (.50, 14.40), (.46, 14.30), (.42, 13.8), (0, 13.5)], (x, y, 0), 'Z', 34, 0); [L.lathe([(.465, -.05), (.49, -.04), (.49, .04), (.465, .05)], (x, y, z), 'Z', 34, 1) for z in (11.75, 12.5, 13.2)]; L.lathe([(.462, 13.02), (.470, 13.05), (.470, 13.5), (.455, 13.55)], (x, y, 0), 'Z', 34, 2); s = 1 if x > 0 else -1; L.box((x + s * .455, y, 12.15), (.03, .5, .42), .01, 1, (7, 0, 0), 3); [L.tube([(x + s * .5, y - .1, 11.4 + 0 * e), (x + s * .52, y + e * .14, 12.4), (x + s * .52, y + e * .14, 14.0)], .016, 5, 1) for e in (-1, 1)]; [L.tube([(x + s * .52, y - .14, 11.8 + .28 * i), (x + s * .52, y + .14, 11.8 + .28 * i)], .012, 4, 1) for i in range(8)]; D.thay(q.name, L, B['gi'], B['gam'], CM[2], B['va'], goc=38)
    # ===== phần chuyển động
    L = Luoi(); [L.tube([(s * .55, 9.7, 11.40), (0, 9.7, 13.5)], .035, 7, 0) for s in (-1, 1)]; L.tube([(0, 10.5, 11.40), (0, 9.7, 13.5)], .035, 7, 0); [L.tube([(-.55 * (1 - k), 9.7, 11.4 + 2.1 * k), (.55 * (1 - k), 9.7, 11.4 + 2.1 * k)], .018, 5, 0) for k in (.25, .5, .75)]; L.cyl((0, 9.7, 13.54), .12, .12, 'Z', 16, .01, 0); [L.tube([(s * 1.9, 9.6, 11.4), (s * 1.9, 9.6, 13.2 + .3 * s)], .012, 5, 0) for s in (-1, 1)]; D.them('cot_ra_da', L, B['gam'], goc=40)
    L = Luoi(); L.cyl((0, 9.7, 13.68), .10, .18, 'Z', 16, .01, 0); L.prism([(p.x, p.y) for p in bo_goc([(-.10, 13.76), (.12, 13.76), (.08, 14.02), (-.06, 14.02)], .02, 3)], 2.3, (0, 9.7, 0), MX, .02, 2, 1); L.box((0, 9.585, 13.89), (2.1, .012, .10), 0, 1, None, 2); rd = D.them('ra_da_quay', L, B['gam'], B['son2'], CM[2], goc=40); D.xoay('ra_da', (0, 9.7, 13.7), 'Z', [rd], lambda t: 720 * t)
    for s in (-1, 1):   # hai đèn pha trên nóc đài lái, quay quét
        g = Vector((s * 1.55, 7.75, 11.50)); L = Luoi(); L.cyl(tuple(g - Z * .01), .12, .20, 'Z', 16, .01, 0); L.box(tuple(g + Z * .07), (.62, .13, .045), .01, 1, None, 0); [L.box(tuple(g + Vector((e * .29, 0, .29))), (.04, .12, .48), .01, 1, None, 0) for e in (-1, 1)]; c = g + Z * .42; L.lathe([(.27, -.02), (.29, .0), (.29, .10), (.24, .36), (.12, .46), (0, .48)], tuple(c - Y * .22), 'Y', 28, 1); L.lathe([(0, .10), (.14, .085), (.26, .01)], tuple(c - Y * .22), 'Y', 24, 2); L.lathe([(0, .0), (.12, .004), (.265, .014)], tuple(c - Y * .225), 'Y', 24, 3); o = D.them(f'den_pha_{"trai" if s < 0 else "phai"}', L, B['gam'], VT, B['am'], B['trong'], goc=44); D.xoay(f'den_pha_{"trai" if s < 0 else "phai"}', tuple(g), 'Z', [o], lambda t, s=s: s * 34 * math.sin(math.tau * t))
    g = Vector((0, -11.7, 5.35)); L = Luoi(); dau = Vector((0, -16.0, 8.55)); [L.tube([g + X * s * 1.15, dau + X * s * .16], .095, 10, 0) for s in (-1, 1)]; [L.tube([(g + X * -1.15).lerp(dau - X * .16, k), (g + X * 1.15).lerp(dau + X * .16, k)], .05, 8, 0) for k in (.28, .55, .8)]; [L.tube([(g + X * -e * 1.15).lerp(dau - X * e * .16, a), (g + X * e * 1.15).lerp(dau + X * e * .16, b)], .028, 6, 0) for e in (-1, 1) for a, b in ((.28, .55), (.55, .8))]; L.cyl(tuple(dau), .24, .16, 'X', 26, .02, 1); L.cyl(tuple(dau), .05, .62, 'X', 12, .005, 1); L.cyl(tuple(g), .11, 2.7, 'X', 16, .01, 1); can = D.them('gian_moc_mui', L, B['va'], B['thep'], goc=40)
    L = Luoi(); m0 = dau + Vector((0, -.22, 0)); L.tube([m0, m0 - Z * 1.25], .022, 6, 0); L.box(tuple(m0 - Z * 1.4), (.18, .26, .36), .05, 3, None, 1); L.tube(smooth([m0 + Vector((0, q, z)) for q, z in ((0, -1.55), (0, -1.85), (-.17, -2.08), (-.36, -1.96), (-.38, -1.78))], 4), .055, 9, 0); moc = D.them('moc_keo', L, B['thep'], B['va'], goc=44)
    fc = lambda t: 13 * math.sin(math.tau * t); e1 = D.xoay('gian_moc', tuple(g), 'X', [can], fc); D.xoay('moc_keo', tuple(m0), 'X', [moc], lambda t: -fc(t) + 5 * math.sin(math.tau * 2 * t), e1)
    L = Luoi(); [L.prism([(p.x, p.y) for p in bo_goc([(-11.05, 5.16), (-10.25, 5.16), (-10.45, 5.98), (-10.85, 5.98)], .05, 3)], .08, (s * .72, 0, 0), MX, .008, 1, 0) for s in (-1, 1)]; [L.prism([(p.x, p.y) for p in bo_goc([(-12.1, 5.16), (-11.3, 5.16), (-11.5, 5.55), (-11.9, 5.55)], .05, 3)], .12, (s * 1.32, 0, 0), MX, .008, 1, 0) for s in (-1, 1)]; D.them('be_toi', L, B['gam'], goc=40)
    L = Luoi(); tt = Vector((0, -10.65, 5.68)); L.cyl(tuple(tt), .07, 1.5, 'X', 14, .005, 0); [L.lathe([(.07, -.03), (.36, -.03), (.36, .03), (.07, .03)], (s * .58, tt.y, tt.z), 'X', 28, 0) for s in (-1, 1)]; [L.ring((-.52 + .055 * i, tt.y, tt.z), .235, .030, 'X', 22, 5, 1) for i in range(20)]; [L.box((s * .625, tt.y + .2 * math.cos(a), tt.z + .2 * math.sin(a)), (.03, .06, .06), 0, 1, None, 1) for s in (-1, 1) for a in [math.tau * i / 5 for i in range(5)]]; tg = D.them('tang_toi', L, B['gam'], B['thep'], goc=42); D.xoay('tang_toi', tuple(tt), 'X', [tg], lambda t: 2 * fc(t) * 4)
    pv = Vector((0, 14.15, .78)); L = Luoi(); L.lathe([(0, -.24), (.10, -.18), (.15, 0), (.14, .16), (0, .18)], tuple(pv), '-Y', 22, 0)
    for k in range(4):
        a = math.tau * k / 4; ca, sa = math.cos(a), math.sin(a)
        def canh(u, v): r = .12 + .52 * v; w = .34 * math.sin(math.pi * (.18 + .74 * v)) ** .7; th = R(58 - 34 * v); q = (u - .5) * w; x, y = q * math.cos(th) + .06 * v, q * math.sin(th); return Vector((pv.x + x * ca - r * sa, pv.y + y, pv.z + x * sa + r * ca))
        L.grid(6, 7, canh, 0); L.grid(6, 7, lambda u, v: canh(1 - u, v) + Y * .02, 0)
    cv = D.them('chan_vit', L, D.vl('033', .5, .5, .1) if False else B['thep'], goc=44); D.xoay('chan_vit', tuple(pv), 'Y', [cv], lambda t: 1440 * t); L = Luoi(); L.tube([(0, 11.6, .78), (0, 14.05, .78)], .075, 10, 0); [L.tube([(s * .5, 13.7, 1.6), (0, 13.75, .82)], .045, 7, 0) for s in (-1, 1)]; D.them('truc_chan_vit', L, B['gam'], goc=40)
    L = Luoi(); L.prism([(p.x, p.y) for p in bo_goc([(14.62, .12), (15.22, .18), (15.26, 2.0), (14.72, 2.2)], .06, 3)], .10, (0, 0, 0), MX, .03, 2, 0); L.cyl((0, 14.78, 2.3), .07, 1.0, 'Z', 14, .005, 1); bl = D.them('banh_lai_nuoc', L, VT, B['thep'], goc=40); D.xoay('banh_lai_nuoc', (0, 14.78, 1.2), 'Z', [bl], lambda t: 28 * math.sin(math.tau * t))
    D.chung_goc(*[m for m in {id(m): m for m in [*CM, VT, VT2, DL, SA, B['gam'], B['gi']]}.values() if 'THONG_SO' in m.node_tree.nodes])
    return dict(goc=((-34, 12), (38, 9), (152, 13), (90, 4)), can=((0, -13.4, 4.4), .21, -40, 7), lens=48, khung=48, note='30 container trên boong, sườn tàu là 24 vách container hàn chắp. Khớp: ra đa, hai đèn pha, giàn móc, móc kéo, tang tời, chân vịt, bánh lái.')
