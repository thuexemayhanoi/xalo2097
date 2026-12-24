"""MAY-074: Cỗ Máy Gốc (phim 49, 54): năm phiến liền khối khắc rãnh mê cung vây quanh một trục xoắn; không bu lông, đúng 2% đèn còn sáng."""
from nhom_081 import *
from nhom_057 import _dem_mat
from nhom_081 import _N, T

def m074(D):
    _dem_mat(D); rnd = random.Random(74); son = lambda c0, c1, s, t, **k: D.paint(c0, c1, **{**dict(lot=(.170, .178, .150), rough=.40, ban=.62, xuoc=.55, gi=0, tl=.55, seed=74 + s, ten=t, coat=0, chip=-.02), **k}); A0, A1, A2 = son((.066, .073, .074), (.122, .130, .126), .1, 'gom_dong_den'), son((.135, .134, .118), (.205, .202, .176), .2, 'gom_dong_nhat'), son((.024, .027, .030), (.045, .048, .050), .3, 'long_ranh', rough=.55); D.chung_goc(A0, A1, A2)
    for i, m in enumerate((A0, A1, A2)): phu_bui(D, m, (.165, .160, .150), .42, .80, .09, .8, 3.1 * i)
    DT, DS, KG, HA = D.tron('den_tat', (.016, .020, .022), .16), D.tron('den_sang', (.34, .72, 1.0), .3, 0, 4.0), D.tron('mat_guong', (.012, .015, .018), .06, .1), D.tron('quang_mo', (.50, .78, 1.0), .4, 0, 2.2); MM = [A0, A1, A2, DT, DS, KG, HA]; thay = lambda t, L, goc=30: D.thay(t, L, *MM, goc=goc); them = lambda t, L, goc=30: D.them(t, L, *MM, goc=goc); O_DEN = []   # (lưới, chỉ số mặt) của mọi ô đèn
    def me_cung(nr, na, seed, b=4):   # độ sâu từng ô: rãnh vòng đứt quãng, rãnh xuyên tâm nối vòng, khối nổi
        r = random.Random(seed); H = [[0.] * na for _ in range(nr)]
        for i in range(nr):
            if i % b == b - 1 and i < nr - 1:
                g = [(r.randrange(na), r.choice((3, 5, 8))) for _ in range(r.choice((2, 3, 4)))]
                for j in range(na):
                    if not any((j - a) % na < w for a, w in g): H[i][j] = .034
        for q in range(0, nr, b):
            for _ in range(r.choice((4, 6, 9))):
                j = r.randrange(na); [H[i].__setitem__(j, .034) for i in range(max(0, q - 1), min(nr - 1, q + b))]
            for _ in range(r.choice((3, 5, 7))):
                j, w, i0, i1 = r.randrange(na), r.choice((2, 4, 7, 11)), q, q + b - 1 - r.choice((0, 0, 1)); d = r.choice((-.022, -.014, .012))
                for i in range(i0, min(nr - 1, i1)):
                    for e in range(w): H[i][(j + e) % na] = d if H[i][(j + e) % na] < .03 else H[i][(j + e) % na]
        return H
    def mat_khac(L, f, nr, na, H, k0, k1, lat):   # f(i, j, sâu) → điểm; dựng mặt ô và vách giữa các ô lệch độ sâu
        def q(P, k):
            b = len(L.v); L.v += [Vector(p) for p in P]; L.f.append([b, b + 1, b + 2, b + 3][::(-1 if lat else 1)]); L.k.append(k)
        for i in range(nr):
            for j in range(na):
                h = H[i][j]; den = h > .03 and (i + 2 * j) % 3 == 0; q((f(i, j, h), f(i + 1, j, h), f(i + 1, j + 1, h), f(i, j + 1, h)), 3 if den else 2 if h > .03 else k1 if h < 0 else k0)
                if den: O_DEN.append((L, len(L.k) - 1))
                h2 = H[i][(j + 1) % na]
                if abs(h2 - h) > 1e-5: q((f(i, j + 1, h), f(i + 1, j + 1, h), f(i + 1, j + 1, h2), f(i, j + 1, h2)), 2 if max(h, h2) > .03 else k0)
                if i + 1 < nr and abs(H[i + 1][j] - h) > 1e-5: h2 = H[i + 1][j]; q((f(i + 1, j + 1, h), f(i + 1, j, h), f(i + 1, j, h2), f(i + 1, j + 1, h2)), 2 if max(h, h2) > .03 else k0)
    def phien(o, seed, me=0., nr=22, na=84, lo_=.60, mot_mat=False):
        """Phiến dày hai mặt khắc quanh một lỗ tròn; toạ độ riêng của object V1: x là bề dày."""
        b = [v.co for v in o.data.vertices]; X0, A, B_ = (max(abs(v[i]) for v in b) for i in range(3)); W = o.matrix_world.copy(); L = Luoi(); ph = seed * 1.7
        if mot_mat: X0, A, B_ = B_, A, max(abs(v[0]) for v in b); W = W @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
        def bien(a):
            c, s = math.cos(a), math.sin(a); p = 3.6; r = (abs(c) ** p + abs(s) ** p) ** (-1 / p); r *= 1 - .10 * max(0, math.cos(2 * a + ph)) ** 3 - .07 * max(0, math.sin(3 * a + ph))
            if me: q = (a - me + math.pi) % math.tau - math.pi; r *= 1 - .30 * max(0, 1 - abs(q) / .34) ** .7 + .03 * _N.noise(Vector((a * 9, seed, 1))) * (abs(q) < .5)
            return Vector((0, A * r * c, B_ * r * s)) * .981
        goc = [math.tau * j / na for j in range(na + 1)]; day_ = lambda s: X0 * (1.0 - .30 * s ** 2.2); BI = [bien(a) for a in goc]; LO = [Vector((0, lo_ * math.cos(a), lo_ * math.sin(a))) for a in goc]
        for sg in ((1,) if mot_mat else (1, -1)):
            f = lambda i, j, h, sg=sg: W @ (LO[j].lerp(BI[j], .03 + .95 * i / nr) + Vector((sg * (day_(i / nr) - h), 0, 0))); mat_khac(L, f, nr, na, me_cung(nr, na, seed + (sg > 0) * 50), 0, 1, sg < 0)
        V = []; VM = [(-.0, .97, 1.), (.012, 1., .80), (.02, 1., .42), (-.05, 1., .30), (-.05, 1., -.30), (.02, 1., -.42), (.012, 1., -.80), (-.0, .97, -1.)]; x1 = day_(1)
        for q, (o_, s_, x_) in enumerate(VM): V += [W @ (LO[j].lerp(BI[j], .98) * (1 + (o_ if q not in (0, 7) else 0)) + (BI[j].normalized() * .03 * (0 if q in (0, 7) else 1)) + Vector((x1 * x_, 0, 0))) for j in range(na)]
        for q in range(7): L.raw(V, [(q * na + j, q * na + na + j, q * na + na + (j + 1) % na, q * na + (j + 1) % na) for j in range(na)], 2 if q == 3 else 0)
        V = [W @ (LO[j].lerp(BI[j], .03) + Vector((s * day_(0), 0, 0))) for s in (1, -1) for j in range(na)]; L.raw(V, [(j, (j + 1) % na, na + (j + 1) % na, na + j) for j in range(na)], 2)
        if mot_mat: V = [W @ (LO[j].lerp(BI[j], .97) + Vector((-x1, 0, 0))) for j in range(na)]; L.raw(V, [tuple(range(na))], 0)
        return L, W, X0
    def dia(W, X0, seed, r=.575, nr=9, na=56, mat=(1, -1)):   # đĩa xoay hai mặt trong lòng phiến
        L = Luoi(); f_ = lambda i, j, h, sg: W @ Vector((sg * (X0 * (1.02 + .10 * (1 - i / nr) ** 1.5) - h), r * (.06 + .94 * i / nr) * math.cos(math.tau * j / na), r * (.06 + .94 * i / nr) * math.sin(math.tau * j / na)))
        for sg in mat: mat_khac(L, lambda i, j, h, sg=sg: f_(i, j, h, sg), nr, na, me_cung(nr, na, seed + sg, 3), 1, 0, sg < 0); L.ell(W @ Vector((sg * X0 * 1.08, 0, 0)), (.12, .12, .12), None, 5, 16, 10)
        V = [W @ Vector((s * X0 * 1.02, r * math.cos(math.tau * j / na), r * math.sin(math.tau * j / na))) for s in (1, -1) for j in range(na)]; L.raw(V, [(j, na + j, na + (j + 1) % na, (j + 1) % na) for j in range(na)], 2); return L
    LUOI = []; khop = []
    for i, q in enumerate(D.nhom('lop_vo_lan')): L, W, X0 = phien(q, 11 + i, me=(0, 0, 2.2, 0, 0)[i]); LUOI.append((q.name, L, None)); LUOI.append((f'dia_xoay_{i + 1}', dia(W, X0, 61 + i), (i, W)))
    q = D.o('be_muoi_khoi'); L, WB, XB = phien(q, 31, nr=18, na=84, lo_=.92, mot_mat=True); LUOI.append((q.name, L, None))
    # trục xoắn: năm gờ xoắn quanh thân thắt eo, rãnh sáng ngang; quả cầu gương lơ lửng trong ba vành trên đỉnh
    q = D.o('long_khoi_chon'); W = q.matrix_world.copy(); L = Luoi(); nu, nv = 60, 66
    def f(i, j, h): v = i / nv; a = math.tau * j / nu; z = -1.99 + 3.98 * v; r = .40 + .20 * abs(math.cos(math.pi * v * 1.5)) ** 1.4; g = math.sin(5 * a + 7.0 * v); r *= 1 + .16 * max(-.55, min(.55, g * 1.6)); return W @ Vector(((r - h) * math.cos(a), (r - h) * math.sin(a), z))
    HT = [[.030 if (i % 6 == 5 and math.sin(5 * math.tau * (j + .5) / nu + 7.0 * i / nv) > .25) else 0. for j in range(nu)] for i in range(nv)]; mat_khac(L, f, nv, nu, HT, 0, 1, True); L.raw([f(nv, j, 0) for j in range(nu)], [tuple(range(nu))], 1); L.raw([f(0, j, 0) for j in range(nu)], [tuple(range(nu))[::-1]], 1); LUOI.append((q.name, L, 'truc'))
    cq = W @ Vector((0, 0, 2.62)); L = Luoi(); L.ell(cq, (.62, .62, .62), None, 5, 36, 20); LUOI.append(('cau_guong', L, 'cau')); VG = []
    for i, (r, w, d) in enumerate(((.44, .055, .030), (.56, .070, .035), (.70, .085, .040))): L = Luoi(); L.lathe([(r - d, -w), (r + d * .4, -w * 1.1), (r + d, 0), (r + d * .4, w * 1.1), (r - d, w), (r - d * .5, 0), (r - d, -w)], cq, ((0, 0, 1), (.9, .1, .45), (-.3, .85, .5))[i], 64, (1, 0, 1)[i]); LUOI.append((f'vanh_{i + 1}', L, 'vanh')); VG.append(f'vanh_{i + 1}')
    # nối tầng liền khối: thân dẹt phình hai đầu, chảy từ chân phiến vào bệ và trục; vài sợi nhỏ bện quanh
    def cuong(L, P, R0, R1, k, dep=.62, n=26, m=14):
        Q = smooth([Vector(p) for p in P], 8); Q = [Q[round(i * (len(Q) - 1) / n)] for i in range(n + 1)]; V = []; ref = Vector((0, 0, 1)); x = X
        for i, p in enumerate(Q): t = (Q[min(n, i + 1)] - Q[max(0, i - 1)]).normalized(); x = t.cross(ref).normalized() if abs(t.dot(ref)) < .98 else x; y = x.cross(t); s = i / n; r = R1 + (R0 - R1) * abs(2 * s - 1) ** 2.2; V += [p + (x * math.cos(a) * r + y * math.sin(a) * r * dep) * (1 - .14 * (abs(math.sin(a)) > .97)) for a in [math.tau * j / m for j in range(m)]]
        L.raw(V, [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n) for j in range(m)] + [tuple(range(m))[::-1], tuple(n * m + j for j in range(m))], k)
    chan = []
    for i, q in enumerate(D.nhom('noi_tang_lien_khoi')):
        W_ = q.matrix_world; P = [W_ @ p.co.to_3d() for sp in q.data.splines for p in (sp.bezier_points or sp.points)]; t = D.nhom('lop_vo_lan')[i]; M_ = t.matrix_world; hb = max(v.co.z for v in t.data.vertices); chan_ = M_ @ Vector((0, 0, -hb * .82)); d = Vector((chan_.x, chan_.y, 0)).normalized(); mo = [chan_, chan_.lerp(d * .95 + Z * .52, .55) + d * .22, d * .95 + Z * .40]; L = Luoi(); cuong(L, mo, .34, .17, 0); cuong(L, [P[-1], P[1], P[1].lerp(chan_, .5) - Z * .1, chan_], .20, .085, 1)
        for e in range(3): a = e * 2.1 + i; w_ = Vector((math.cos(a), math.sin(a), .3)) * .16; cuong(L, [mo[0] + w_ * .3, mo[1] + w_ * 1.5, mo[2] + w_ * .4], .055, .030, (1, 2, 1)[e], .9, 18, 7)
        LUOI.append((q.name, L, None)); chan.append(chan_)
    # dấu khắc cũ: ô đèn chìm trên mặt phiến gần nhất, không treo lơ lửng
    from mathutils.bvhtree import BVHTree
    CAY = BVHTree.FromPolygons(*(lambda Vs, Fs: (Vs, Fs))(*(lambda ds: ([v for L in ds for v in L.v], [[x + sum(len(e.v) for e in ds[:n]) for x in f] for n, L in enumerate(ds) for f in L.f]))([L for n, L, _ in LUOI if 'lop_vo' in n])))
    for q in D.nhom('dau_cu_khac'): c = D.bb(q)[0]; p, n_, _, _ = CAY.find_nearest(c); L = Luoi(); M3 = n_.to_track_quat('Z', 'Y').to_matrix(); L.box(p + n_ * .004, (.13, .05, .030), .008, 1, M3, 2); L.box(p + n_ * .020, (.10, .026, .006), 0, 1, M3, 3); O_DEN.append((L, len(L.k) - 1)); LUOI.append((q.name, L, None))
    # đúng 2% ô đèn còn sáng, tụ gần trục
    N = len(O_DEN); tam = [(sum((Vector(L.v[x]) for x in L.f[i]), Vector()) / len(L.f[i])) for L, i in O_DEN]; ds = sorted(range(N), key=lambda i: math.hypot(tam[i].x, tam[i].y) * .5 + abs(tam[i].z - 3.4) * .35 + rnd.uniform(0, 2.2) + (.8 if tam[i].y > .3 else 0)); huong = Vector((-.36, -.92, .12)); trc = [i for i in ds if (lambda P: (P[1] - P[0]).cross(P[2] - P[1]).normalized().dot(huong) > .55)([Vector(O_DEN[i][0].v[x]) for x in O_DEN[i][0].f[O_DEN[i][1]]]) and tam[i].z > 1.6]; n2 = round(.02 * N); SG = trc[:n2 // 2]; SG += [i for i in ds if i not in SG][:n2 - len(SG)]
    for i in SG: O_DEN[i][0].k[O_DEN[i][1]] = 4
    print('V2_DEN', len(SG), N, round(len(SG) / N * 100, 2), flush=True); vat = {}
    for n, L, kh in LUOI: o = thay(n, L) if n in bpy.data.objects else (thay(n, L) if D.o(n) else them(n, L)); vat[n] = o
    L = Luoi(); r_ = random.Random(7)
    for i in range(9): a = r_.uniform(1.9, 3.3); d = r_.uniform(2.3, 3.5); s = r_.uniform(.07, .26); tang_ = Vector((d * math.cos(a), d * math.sin(a), s * .40)); L.box(tang_, (s * 1.5, s, s * .62), s * .08, 1, (r_.uniform(-14, 14), r_.uniform(-14, 14), r_.uniform(0, 180)), r_.choice((0, 0, 1)))
    them('manh_vo_co', L)
    mm = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0, min(1, x))); no = lambda t: mm((t - .06) / .34) * (1 - mm((t - .70) / .28))
    for i, q in enumerate(D.nhom('lop_vo_lan')):   # phiến hé ra quanh chân, đĩa trong lòng xoay bậc như ổ khoá
        W = q.matrix_world.copy(); p = chan[i]; d = Vector((p.x, p.y, 0)).normalized(); tr = Z.cross(d).normalized(); e = khop_trong(D, f'phien_{i + 1}', p); e.empty_display_size = .4; f1 = lambda t, p=p, tr=tr, i=i: T(p) @ Matrix.Rotation(R(11 * no(t - .02 * i)), 4, tr) @ T(-p); D.tu_do(e, f1); D.gan(q, e); [D.gan(o, e) for o in D.nhom('dau_cu_khac') if min(range(5), key=lambda a: (D.nhom('lop_vo_lan')[a].matrix_world.inverted() @ D.bb(o)[0]).length) == i]
        g = khop_trong(D, f'dia_{i + 1}', W.translation); g.empty_display_size = .3; tx = (W.to_3x3() @ X).normalized(); buoc = lambda t, i=i: sum(mm((t - .10 - .17 * k - .02 * i) / .10) for k in range(5)) * 72 * (1 if i % 2 else -1); f2 = lambda t, W=W, tx=tx, b=buoc, f1=f1: f1(t) @ T(W.translation) @ Matrix.Rotation(R(b(t)), 4, tx) @ T(-W.translation); D.tu_do(g, (lambda t, f1=f1, f2=f2: f1(t).inverted() @ f2(t)), e); D.gan(vat[f'dia_xoay_{i + 1}'], g)
    q = D.o('long_khoi_chon'); W = q.matrix_world.copy(); tx = (W.to_3x3() @ Z).normalized(); e = khop_trong(D, 'truc', W.translation); e.empty_display_size = .4; ft = lambda t: T(W.translation + tx * .34 * no(t)) @ Matrix.Rotation(R(144 * mm(t)), 4, tx) @ T(-W.translation); D.tu_do(e, ft); D.gan(q, e); ec = khop_trong(D, 'cau', cq); ec.empty_display_size = .3; fc_ = lambda t: T(tx * (.34 + .55) * no(t)); D.tu_do(ec, fc_); D.gan(vat['cau_guong'], ec)
    for i, n in enumerate(VG): D.xoay(n, tuple(cq), ('X', 'Y', 'X')[i], [vat[n]], lambda t, i=i: (360, -360, 180)[i] * mm(t), ec)
    v = next(n for n in DS.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    for f_, x in ((1, 3.6), (24, 6.5), (42, 6.5), (60, 3.6)): v.default_value = x; v.keyframe_insert('default_value', frame=f_)
    v.default_value = 3.6
    return dict(goc=((-24, 9), (40, 14), (150, 14), (88, 6)), can=((-.2, -1.6, 3.7), .30, -20, 4), lens=52, khung=60, moc=(('mo_phien', .06), ('khep', .70)), note=f'Không bu lông, không mối hàn: phiến, cuống nối và bệ chảy liền nhau. Đèn: {len(SG)} trên {N} ô còn sáng ({len(SG) / N * 100:.1f}%). Năm phiến hé ra, năm đĩa xoay theo bậc, trục xoắn quay và nâng, quả cầu gương cùng ba vành nổi lên. Một phiến sứt góc, mảnh vỡ nằm dưới đất.')
