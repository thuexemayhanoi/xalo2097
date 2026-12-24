"""CANH-020…023: bối cảnh mùa cát đỏ."""
from sa_mac import *
from bang import _N

def vl_nhieu_so(D, ten, gia, o=.5, mau=(.55, .92, 1), thua=.0):
    """Nhiễu số của Bóng Trắng: ô vuông sáng tối ngẫu nhiên, sọc ngang bị xé lệch."""
    n = Nut(D, ten); u = n.add(n.x, n.mul(n.y, .7)); hang = n.fl(n.mul(n.z, 1 / o)); u = n.add(u, n.mul(n.sub(n.ran(n.fl(n.mul(hang, .25)), 5.), .5), 6 * o)); r = n.ran(n.fl(n.mul(u, 1 / o)), hang); s = n.m_('POWER', r, 3.); s = n.mul(s, n.gt(n.ran(hang, 9.), .25)); s = n.mul(s, n.gt(r, thua)); return n.xong(D, (.01, .014, .016), .4, sang=n.add(s, .02), mau_sang=n.tron(r, mau, (1, 1, 1)), gia=gia)

def c020(D):  # trạm thu phí vòng khép kín (phim 24): 14 cổng y hệt nhau trên đường tròn không lối ra; thế giới giả lập hở mép ở phía bắc
    rnd = random.Random(20); F0 = .25; ZD = .40; ct = vl_cat(D); be = D.vl('029', .7, .5, .2, 1.0, 20); th = D.paint((.20, .20, .19), (.33, .32, .30), ban=.4, xuoc=.14, gi=.3, coat=0, ten='sat_cong', chip=-.06); kem = D.paint((.50, .43, .31), (.64, .57, .43), ban=.45, xuoc=.12, gi=.12, rough=.55, coat=0, ten='son_kem', chip=-.08); xanh = D.paint((.045, .15, .155), (.10, .25, .25), ban=.45, xuoc=.14, gi=.15, coat=0, ten='son_xanh', chip=-.07); do_ = D.paint((.36, .045, .022), (.50, .10, .05), ban=.4, xuoc=.14, gi=.1, coat=0, ten='son_do', chip=-.07); trang = D.paint((.60, .57, .50), (.70, .67, .60), ban=.4, xuoc=.1, gi=0, coat=0, ten='son_trang', chip=-.08); vang = D.paint((.55, .33, .035), (.66, .44, .08), ban=.4, xuoc=.14, gi=.1, coat=0, ten='son_vang', chip=-.07); den_ = D.tron('son_den', (.022, .022, .024), .6); sang = D.sang('den_tran_cong', (1, .74, .42), (1.5, 9, 13), (.7, .66, .55)); led = D.sang('chu_led', (1, .32, .05), (2.2, 3.0, 4.0), (.05, .02, .01)); man = vl_nhieu_so(D, 'man_hinh_nhieu', (1.0, 1.6, 2.2), .035); kinh = D.kinh_mong('kinh_buong', .5, .6)
    A_, B_ = 34., 23.; N14 = 14; tam = lambda t: Vector((A_ * math.cos(t), B_ * math.sin(t), 0)); phap = lambda t: Vector((B_ * math.cos(t), A_ * math.sin(t), 0)).normalized(); tiep = lambda t: Vector((-phap(t).y, phap(t).x, 0)); P = lambda t, of=0., z=0.: tam(t) + phap(t) * of + Z * z
    # ---- mặt đất
    def cd(x, y):
        k = math.hypot(x / (A_ + 9), y / (B_ + 9)); d = max(0, k - 1) * 28; t = min(1, d / 16); t = t * t * (3 - 2 * t); trong = max(0, .82 - k); return F0 + .05 * _N.noise(Vector((x * .3, y * .3, 0))) * min(1, abs(k - .92) * 5) - min(.35, trong * 1.1) + t * (.4 + .9 * fbm(x, y, .030, 4, 7) + min(1, d / 120) * (5.5 * fbm(x, y, .010, 4, 3) + 2.5))
    HO = lambda x, y: y > 52 + 7 * _N.noise(Vector((x * .06, 0, 4))) + abs(x + 14) * .42 and y < 400   # vùng giả lập bị hở
    dia_hinh(D, 'sa_mac', cd, (1200, 1200), (210, 210), [ct, D.tron('khong', (0, 0, 0), 1)], (0, 0), 2.9, thay='nen_dia_hinh', chon=lambda x, y, z: 1 if HO(x, y) else 0); o = D.o('nen_dia_hinh'); me = o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context='FACES'); bm.to_mesh(me); bm.free()
    # ---- mặt đường vòng, vạch, cát tràn
    nh = Nut(D, 'nhua_vong'); l1 = nh.nhieu(None, .5, 6, .62); l2 = nh.nhieu(None, 40, 2, .7); l3 = nh.nhieu(None, .16, 5, .6); v = nh.N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .42; nh.K.new(nh.pos, v.inputs['Vector']); nut_ = nh.buoc(v.outputs['Distance'], .0, .018, 1, 0); m = nh.tron(nh.buoc(l1, .35, .7), (.052, .046, .042), (.105, .090, .078)); m = nh.tron(nut_, m, (.020, .018, .016)); cat_ = nh.buoc(nh.add(nh.mul(l1, .5), nh.mul(l3, .5)), .52, .64); m = nh.tron(nh.mul(cat_, .85), m, (.40, .215, .105)); nhua = nh.xong(D, m, .86, noi=nh.add(nh.mul(l2, .35), nh.mul(nut_, -.8)), cao=.02)
    vong = lambda L, a, b, z, k=0, n=320, t0=0, t1=math.tau: L.grid(n, 4 if b - a > 2 else 1, lambda u, w: P(t0 + (t1 - t0) * u, a + (b - a) * w, z), k); L = Luoi(); vong(L, -3.95, 3.95, ZD); [vong(L, a, b, ZD - .002, 0) for a, b in ()]; L.grid(320, 1, lambda u, w: P(math.tau * u, 3.95 + .5 * w, ZD - .28 * w), 0); L.grid(320, 1, lambda u, w: P(math.tau * u, -4.45 + .5 * w, ZD - .28 * (1 - w)), 0); D.thay('vong_khep_kin', L, nhua, goc=180); L = Luoi(); vong(L, -3.62, -3.48, ZD + .008); vong(L, 3.48, 3.62, ZD + .008); [vong(L, -.07, .07, ZD + .008, 0, 5, math.tau * i / 84, math.tau * (i + .5) / 84) for i in range(84) if i % 6]; D.thay('via_vong', L, D.tron('vach_son', (.52, .47, .38), .8), goc=180)
    # ---- 14 cổng giống hệt nhau
    thu = lambda g: sorted(D.nhom(g), key=lambda o: math.atan2(D.bb(o)[0].y / B_, D.bb(o)[0].x / A_) % math.tau if math.atan2(D.bb(o)[0].y / B_, D.bb(o)[0].x / A_) % math.tau < math.tau - .12 else 0); CG, DC, HP, NP, MD = [thu(g) for g in ('cong_thu_phi', 'den_dau_cong', 'vach_hop_phi', 'nha_phu_tro', 'moc_duong')]; TC = D.nhom('tru_cong_lap'); KB, CL, SC, TX = Luoi(), Luoi(), Luoi(), Luoi()
    def tru(e):   # trụ cổng, đảo phân làn
        q = Luoi(); q.box((e * 3.62, 0, ZD + .11), (1.10, 5.6, .26), .06, 2, None, 1); [q.cyl((e * 3.62, s * 2.8, ZD + .11), .55, .26, 'Z', 24, .05, 1) for s in (-1, 1)]; q.box((e * 3.42, 0, 2.75), (.34, .46, 4.3), .03, 1, None, 0); q.box((e * 3.42, 0, .95), (.46, .60, .75), .03, 1, None, 1); [q.box((e * 3.42, s * 1.75, 2.75), (.16, .16, 4.3), .015, 1, None, 0) for s in (-1, 1)]; q.lathe([(.30, 0), (.30, .85), (.22, .95), (0, .97)], (e * 3.62, -2.95, ZD + .2), 'Z', 20, 2); [q.lathe([(.304, 0), (.304, .16)], (e * 3.62, -2.95, ZD + .30 + .32 * j), 'Z', 20, 3) for j in range(3)]; return q
    def mai():
        q = Luoi(); q.box((.2, 0, 5.10), (9.0, 5.0, .34), .05, 2, None, 0); q.box((.2, 0, 4.91), (8.6, 4.6, .06), .01, 1, None, 3); [q.box((.2, s * 2.52, 5.12), (9.1, .07, .62), .02, 1, None, 1) for s in (-1, 1)]; [q.box((.2 + s * 4.55, 0, 5.12), (.07, 5.1, .62), .02, 1, None, 1) for s in (-1, 1)]; [q.box((x, 0, 4.82), (.12, 4.5, .14), .01, 1, None, 2) for x in (-3.42, 3.42)]; [q.box((.2, y, 5.36), (8.7, .10, .20), .01, 1, None, 2) for y in (-1.6, 0, 1.6)]; q.box((0, -2.66, 5.02), (3.9, .22, 1.02), .03, 1, None, 4); q.tube([(3.9, 1.8, 5.2), (3.9, 1.8, 6.6)], .025, 6, 2); q.tube([(3.4, 1.8, 6.3), (4.4, 1.8, 6.3)], .014, 5, 2); return q
    def buong():
        q, g = Luoi(), Luoi(); x = 4.95; q.box((x, 0, F0 + .16), (2.0, 2.9, .30), .03, 1, None, 1); q.box((x, 0, F0 + .80), (1.62, 2.4, 1.0), .03, 1, None, 0); q.box((x, 0, 2.86), (1.95, 2.75, .16), .03, 1, None, 2); [q.box((x + a * .78, b * 1.17, 2.05), (.08, .08, 1.55), .01, 1, None, 0) for a in (-1, 1) for b in (-1, 1)]; q.box((x + .30, 1.17, 2.05), (.9, .05, 1.5), .01, 1, None, 0); g.box((x, 0, 2.05), (1.52, 2.28, 1.42), .01, 1); q.box((x - .30, -.3, 1.36), (.7, 1.3, .06), .01, 1, None, 3); q.box((x - .92, -.35, 1.42), (.34, .7, .05), .01, 1, None, 3); q.box((x + .05, -.2, 1.62), (.05, .55, .38), .01, 1, None, 4); q.box((x + .9, .8, 1.9), (.35, .7, .55), .03, 1, None, 3); return q, g
    GIO = ['%02d:00' % (14 - i) for i in range(14)]
    for i in range(N14):
        t = math.tau * i / N14; n_, y_ = phap(t), tiep(t); c = tam(t); M = Matrix(((n_.x, y_.x, 0, c.x), (n_.y, y_.y, 0, c.y), (0, 0, 1, 0), (0, 0, 0, 1))); O2 = sorted(TC, key=lambda o: (D.bb(o)[0].xy - c.xy).length)[:2]; O2.sort(key=lambda o: (D.bb(o)[0] - c).dot(n_)); [D.thay(o.name, cong(Luoi(), tru(e), M), th, be, vang, den_) for o, e in zip(O2, (-1, 1))]; D.thay(CG[i].name, cong(Luoi(), mai(), M), kem, xanh, th, trang, den_)
        q = Luoi(); [q.box((x, y, 4.80), (2.3, .22, .08), .02, 1, None, 0) for x in (-1.7, 1.7) for y in (-1.1, 1.1)]; [q.box((x, y, 4.752), (2.15, .15, .012), .003, 1, None, 1) for x in (-1.7, 1.7) for y in (-1.1, 1.1)]; D.thay(DC[i].name, cong(Luoi(), q, M), th, sang)
        q = Luoi(); q.box((3.18, -1.2, ZD + .92), (.46, .38, 1.42), .04, 2, None, 0); q.box((3.18, -1.2, ZD + 1.70), (.60, .56, .10), .02, 1, None, 1); q.box((3.18, -1.40, ZD + .72), (.30, .03, .16), .01, 1, None, 3); q.box((2.93, .75, ZD + .60), (.34, .36, .92), .03, 1, None, 2); q.cyl((2.93, .75, ZD + 1.02), .10, .44, 'Y', 16, .01, 3); q.box((.15, .52, ZD + 1.02), (5.7, .07, .13), .01, 1, None, 4); [q.box((2.4 - .95 * j, .52, ZD + 1.02), (.46, .075, .134), .004, 1, None, 2) for j in range(6)]; D.thay(HP[i].name, cong(Luoi(), q, M), xanh, th, do_, den_, trang); SC2 = Luoi(); SC2.box((3.18, -1.395, ZD + 1.22), (.34, .012, .30), .003, 1); SC2.box((4.98 - .003, -.2, 1.62), (.012, .48, .31), .003, 1); cong(SC, SC2, M)
        a, g = buong(); D.thay(NP[i].name, cong(Luoi(), a, M), kem, be, xanh, th, den_); cong(KB, g, M); q = Luoi(); q.prism([(p.x, p.y) for p in bo_goc([(-.24, 0), (.24, 0), (.24, .62), (.12, .82), (-.12, .82), (-.24, .62)], .05, 3)], .16, (4.6, 4.1, F0 + .05), MX, .02, 0, 1); D.thay(MD[i].name, cong(Luoi(), q, M), be); q = Luoi().text('KM', .17, (4.6, 4.01, F0 + .56), (90, 0, 0), 0, .004, min_=3); q.text('14', .25, (4.6, 4.01, F0 + .26), (90, 0, 0), 0, .004, min_=3); cong(CL, q, M); q = Luoi().text(GIO[i], .62, (0, -2.785, 4.80), (90, 0, 0), 0, .01, min_=2); cong(TX, q, M); q = Luoi().text('TRẠM THU PHÍ 14', .40, (-.2 + .4, -2.565, 5.62 - .60 + .56), (90, 0, 0), 0, .01, min_=1); q = Luoi(); q.box((0, -2.55, 5.86), (6.4, .10, .72), .02, 1, None, 1); q.text('TRẠM THU PHÍ 14', .44, (0, -2.615, 5.69), (90, 0, 0), 0, .012, min_=2); cong(CL, q, M)
        D.den(f'den_cong_{i}', 'AREA', tuple(M @ Vector((0, 0, 4.70))), (0, 420, 620), (1, .72, .40), (5.5, 2.6), tuple(M @ Vector((0, 0, 0)))); D.den(f'buong_{i}', 'POINT', tuple(M @ Vector((4.95, 0, 2.5))), (0, 14, 22), (.55, .9, 1), .2)
        # cùng một chiếc xe hỏng, cùng một thùng rác, cùng một nón đổ ở mọi cổng: dấu hiệu thế giới bị chép lại
        g_ = math.degrees(math.atan2(y_.y, y_.x)) - 90; [D.dat(m_, tuple(M @ Vector(p)), g_ + a) for m_, p, a in (('DAOCU-094', (6.6, 8.6, F0 - .02), 158), ('DAOCU-086', (6.3, -1.9, F0), -90), ('DAOCU-088', (2.6, -4.4, ZD), 0), ('DAOCU-028', (5.9, 5.6, F0), 30))]
    D.them('kinh_buong_thu', KB, kinh); D.them('chu_tram', CL, D.sang('chu_tram_sang', (1, .90, .70), (.05, .9, 1.5), (.70, .67, .60)), xanh); D.them('dong_ho_lui', TX, led); D.them('man_hinh_thu_phi', SC, man)
    # lan can tôn sóng mép ngoài và mép trong, chừa chỗ cổng
    L = Luoi()
    for i in range(N14):
        for of, s_ in ((4.75, 1), (-4.75, -1)):
            T0, T1 = math.tau * (i + (.36 if s_ > 0 else .20)) / N14, math.tau * (i + (.72 if s_ > 0 else .80)) / N14; m_ = 12; [L.box(P(T0 + (T1 - T0) * j / m_, of + s_ * .10, F0 + .38), (.10, .14, .86), .008, 1, (0, 0, math.degrees(math.atan2(phap(T0 + (T1 - T0) * j / m_).y, phap(T0 + (T1 - T0) * j / m_).x))), 0) for j in range(m_ + 1)]
            for h, o_ in ((.86, .0), (.80, .045), (.74, 0), (.70, -.03), (.66, 0), (.60, .045), (.54, 0)): pass
            pr = [(.0, .90), (-.05, .84), (-.05, .79), (.0, .74), (.0, .68), (-.05, .63), (-.05, .58), (.0, .52)]; L.grid(24, 7, lambda u, w: P(T0 + (T1 - T0) * u, of + s_ * pr[round(w * 7)][0], F0 + pr[round(w * 7)][1]), 1)
    D.them('lan_can_ton', L, th, D.vl('002', .5, .3, .4, 1.0, 20), goc=40)
    # ---- giữa vòng: đồng hồ trụ đứng im, cây chết, bụi khô
    L = Luoi(); L.lathe([(.55, 0), (.55, .22), (.34, .34), (.20, .60), (.13, .75), (.11, 4.3), (.17, 4.4), (.17, 4.55), (.08, 4.62)], (0, 0, -.12), 'Z', 28, 0); L.lathe([(.0, -.17), (.72, -.17), (.80, -.12), (.80, .12), (.72, .17), (0, .17)], (0, 0, 5.25), 'Y', 48, 0); D.them('tru_dong_ho', L, xanh); K, L = Luoi(), Luoi()
    for s in (-1, 1): K.lathe([(0, .175), (.69, .175)], (0, 0, 5.25), 'Y' if s > 0 else '-Y', 48, 0); [L.box((s * .60 * math.sin(a), s * .180, 5.25 + .60 * math.cos(a)), (.035, .008, .12), 0, 1, (0, math.degrees(a) * s, 0), 0) for a in [math.tau * j / 12 for j in range(12)]]; [L.box((-s * l * .42 * math.sin(a), s * .186, 5.25 + l * .42 * math.cos(a)), (w, .008, l), 0, 1, (0, -math.degrees(a) * s, 0), 0) for a, l, w in ((R(60), .40, .05), (0, .58, .035))]
    D.them('mat_dong_ho', K, D.sang('mat_dong_ho', (1, .84, .60), (.5, 1.6, 2.4), (.7, .65, .52))); D.them('kim_dong_ho', L, den_); L = Luoi()
    for i in range(46):
        a, q = rnd.uniform(0, math.tau), rnd.uniform(.12, .66) if i < 26 else rnd.uniform(1.0, 2.0); x, y = (A_ + 8) * q * math.cos(a), (B_ + 8) * q * math.sin(a)
        if not HO(x, y): bui_kho(L, (x, y, cd(x, y) - .03), rnd.uniform(.35, .95), i)
    D.them('bui_cay_kho', L, D.tron('canh_kho', (.17, .115, .065), .95), goc=60); L = Luoi(); go = D.tron('cay_chet', (.10, .075, .055), .95)
    def canh(p, d, l, r, sau):
        q = [p + d * l * j / 4 + Vector((rnd.gauss(0, .05), rnd.gauss(0, .05), rnd.gauss(0, .03))) * l * (j > 0) for j in range(5)]; L.tube(q, r, 8, 0, rf=lambda t: 1 - .42 * t)
        if sau: [canh(q[-1] if j else q[3], (d + Vector((rnd.gauss(0, .6), rnd.gauss(0, .6), rnd.uniform(-.1, .4)))).normalized(), l * rnd.uniform(.55, .8), r * .56, sau - 1) for j in range(3)]
    canh(Vector((-9.5, 3.5, -.15)), Vector((.12, -.05, 1)).normalized(), 1.7, .20, 4); D.them('cay_chet', L, go, goc=60); nhan_cat(D, 'dun_cat', cd, (0, 0), (52, 42), 120, ct, 20, tranh=lambda x, y: .72 < math.hypot(x / A_, y / B_) < 1.24 or HO(x, y))
    # ---- mép thế giới giả lập: nền vỡ thành khối, lưới sáng dưới hư không, mảng nhiễu treo trên trời
    L = Luoi(); lk = D.sang('canh_so', (.30, .85, 1), (2.0, 3.2, 4.5)); n_ = 0
    while n_ < 950:
        x, y = rnd.gauss(-14, 34), 46 + abs(rnd.gauss(0, 1)) * 30
        if not HO(x, y + 5): continue
        d = max(0, y - 50); s_ = rnd.choice((.45, .45, .9, .9, 1.8)) * (1 + d / 60); z = cd(x, min(y, 60)) - s_ * .45 + (rnd.random() ** 2.2) * d * .85; L.box((round(x / .9) * .9, round(y / .9) * .9, z), (s_,) * 3, 0, 1, None, 0 if rnd.random() < .93 else 1); n_ += 1
    D.them('khoi_vo', L, ct, lk); g = Nut(D, 'luoi_ao'); vach = lambda v_, o: g.lt(g.ab(g.sub(g.fr(g.mul(v_, 1 / o)), .5)), .012 * 4 / o); s = g.mx(g.mul(g.mx(vach(g.x, 4.), vach(g.y, 4.)), 1.), g.mul(g.mx(vach(g.x, 1.), vach(g.y, 1.)), .12)); lu = g.xong(D, (.004, .006, .008), .25, sang=s, mau_sang=(.18, .72, 1), gia=(3.0, 4.5, 5.0)); D.them('nen_ao', Luoi().grid(1, 1, lambda u, v: Vector((-420 + 840 * u, 40 + 420 * v, -1.6))), lu); L = Luoi()
    for i in range(16): x, y, z, w, h = rnd.uniform(-150, 120), rnd.uniform(120, 260), rnd.uniform(14, 95), rnd.uniform(9, 42), rnd.uniform(1.5, 14); L.raw([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)])
    o = D.them('mang_nhieu_troi', L, vl_nhieu_so(D, 'nhieu_troi', (1.6, 1.3, 1.0), 1.5)); o.visible_shadow = o.visible_diffuse = False
    da = vl_da_do(D); q = nui_ban(Luoi(), (0, 0, 0), 24, 44, 3, 0); D.nhan('nui_ban_chep', q, [da], [((250 * math.cos(a), 215 * math.sin(a), 0), 40, 1) for a in [math.tau * (j + .35) / 9 for j in range(9)] if not (.9 < a < 2.4)], 60)
    # ---- xe, trời, bụi, máy quay
    t = R(-108); p = P(t, .2, ZD); y_ = tiep(t); D.dat('MAY-006', tuple(p), math.degrees(math.atan2(y_.y, y_.x)) + 90); [D.den(f'pha_xe_{e}', 'SPOT', tuple(p + y_ * 3.4 + phap(t) * e * .8 + Z * .9), (0, 900, 1400), (1, .78, .46), .08, tuple(p + y_ * 13), spot_size=.8, spot_blend=.5) for e in (-1, 1)]; L = Luoi(); [an_(D, q) for q in ('moc_ty_le_xe', 'mui_moc_ty_le', 'banh_moc', 'san_xam_trung_bay', 'xe_nhan_biet', 'xe_kinh')]
    vet_banh(D, 'vet_lop_vong', [[tuple(P(R(a), .2 + .25 * math.sin(a * .05), ZD))[:2] for a in range(-250, -108, 4)]], .30, 1.7, ZD + .006, (.020, .017, .015), .5); khi_cat(D, ((-.40, .55, -.62), (-.74, .52, -.26), (.45, .35, -.7)), (1, 1.15, 1.2), (1, 1.5, 1)); man_bui(D, ((235, 26, .22), (330, 60, .34), (440, 110, .5))); hat_bay(D, 'cat_bay', ((-45, -60, .4), (45, 45, 9)), 1300, seed=20, mau=(.62, .40, .22), tranh=((9, -60, 25), tuple(P(R(-126), 1.4, 2.6)), (12, -9.5, 2.6)))
    D.duong([tuple(P(R(a), .6, z)) for a, z in ((-168, 3.6), (-154, 3.0), (-140, 2.7), (-128, 2.5))], [tuple(P(R(a), 0, 2.4)) for a in (-118, -106, -94, -84)], 25)
    return dict(goc=[((9, -60, 25), (-2, 3, .5), 27, 2), (tuple(P(R(-126), 1.4, 2.6)), tuple(P(R(-84), .2, 2.7)), 23, 3), ((12, -9.5, 2.6), (-12, 30, 6.2), 21, 1)], phoi3=(-.70, .30, 1.10), note='14 cổng dùng chung một mẫu, chỉ khác giờ trên bảng: mỗi cổng lùi một giờ. Đồ rơi quanh cổng lặp y hệt là chủ ý. Phía bắc là chỗ thế giới giả lập hở: khoi_vo, nen_ao, mang_nhieu_troi tắt được')

CAO_C = 2.54   # một tầng container, đúng khoảng cách tầng của nền V1
def cay_chau(L, c, r, seed, k_la, k_than):
    """Cây trồng trong thùng: thân mảnh, lá bản dẹt xoè."""
    q = random.Random(seed); c = Vector(c)
    for _ in range(q.randint(5, 9)):
        a, e = q.uniform(0, math.tau), q.uniform(.7, 1.4); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = c + d * r * q.uniform(.6, 1); L.tube([c, p], .008, 4, k_than)
        for _ in range(4): b = c.lerp(p, q.uniform(.45, 1)); t = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.1, .5))).normalized() * r * q.uniform(.22, .42); n = t.cross(Z).normalized() * t.length * .24; L.raw([b, b + t * .5 + n, b + t - Z * .02, b + t * .5 - n], [(0, 1, 2, 3)], k_la)
def vai_phoi(L, a, b, cao, seed, k):
    """Tấm vải vắt trên dây a-b, có nếp gió."""
    a, b = Vector(a), Vector(b); n = (b - a).cross(Z).normalized(); L.grid(10, 7, lambda u, v: a.lerp(b, u) - Z * cao * v + n * (.10 * v * math.sin(u * 9 + seed * 2.1) + .16 * v * v * math.sin(seed)), k); return L
def cau_thang_(L, a, b, rong, k=0):
    """Cầu thang thép từ a lên b, có tay vịn."""
    a, b = Vector(a), Vector(b); h = Vector((b.x - a.x, b.y - a.y, 0)).normalized(); n = Vector((-h.y, h.x, 0)); m = max(2, round((b.z - a.z) / .20)); g = math.degrees(math.atan2(h.y, h.x))
    for i in range(m): p = a.lerp(b, (i + .5) / m); L.box((p.x, p.y, p.z), (.27, rong, .035), .004, 1, (0, 0, g), k)
    for s in (-1, 1): o = n * s * rong / 2; L.tube([a + o - Z * .06, b + o - Z * .06], .05, 6, k); L.tube([a + o + Z * .95, b + o + Z * .95], .02, 8, k); [L.tube([a.lerp(b, t) + o, a.lerp(b, t) + o + Z * .95], .016, 6, k) for t in (0, .33, .66, 1)]
    return L

def c021(D):  # thành phố container (phim 25): mũi tên 89 ô nhìn từ trên; dân sống êm vì quái thú cát săn theo tiếng bước chân
    rnd = random.Random(21); F0 = .25; ct = vl_cat(D); O = sorted(D.nhom('container_tach'), key=lambda o: tuple(round(v, 1) for v in (D.bb(o)[0].z, D.bb(o)[0].y, D.bb(o)[0].x))); C = [D.bb(o)[0] for o in O]; key = lambda c: (round(c.x / 7.05), round((c.y + 25.75) / 5.15), round((c.z - 1.33) / CAO_C)); KEY = [key(c) for c in C]; CO = set(KEY); QX, QY = 3.27, 2.43
    MAU_C = [((.30, .085, .035), (.44, .16, .075), 'cam_gi'), ((.055, .17, .175), (.12, .27, .265), 'xanh_co_vit'), ((.42, .27, .085), (.55, .38, .16), 'vang_dat'), ((.085, .13, .20), (.16, .22, .30), 'xanh_lam'), ((.40, .37, .31), (.52, .49, .42), 'kem'), ((.13, .17, .095), (.22, .27, .16), 'xanh_reu'), ((.22, .055, .040), (.33, .10, .07), 'do_nau')]
    son = [D.paint(a, b, ban=.42, xuoc=.14, gi=.42, tl=.8, coat=0, rough=.62, ten='cont_' + n, seed=i, chip=-.045) for i, (a, b, n) in enumerate(MAU_C)]; kh = D.paint((.10, .085, .075), (.18, .15, .13), ban=.4, xuoc=.14, gi=.45, coat=0, ten='cont_khung', chip=-.05); go = D.vl('034', .6, .4, .2, 1.0, 21); den_ = D.tron('cont_gioang', (.02, .02, .02), .8); gang = D.vl('002', .5, .3, .4, 1.0, 21)
    # ---- vỏ container dùng chung lưới: 7 màu, 2 kiểu cửa; mỗi ô V1 là một cặp ghép cạnh nhau
    def vo(mo, seed, ho=None):
        P = khoi_cont(6.42, mo, seed, .8); L = Luoi()
        for k, q in P.items():
            if k == 'song_hong' and ho:
                giu = [i for i, f in enumerate(q.f) if not (sum(q.v[v].x for v in f) > 0 and ho[0] < sum(q.v[v].y for v in f) / len(f) < ho[1])]; q.f, q.k = [q.f[i] for i in giu], [q.k[i] for i in giu]
            cong(L, q)
        return L
    DS = {}
    for i, (ix, iy, l) in enumerate(KEY):
        ho_x = 1 if (ix + 1, iy, l) not in CO else -1 if (ix - 1, iy, l) not in CO else 0; truoc = (ix, iy - 1, l) not in CO
        for s in (-1, 1):   # s = -1 hàng trước, 1 hàng sau
            m = rnd.randrange(7) if rnd.random() > .3 else (iy + l) % 7; kieu = 1 if ho_x and rnd.random() < .42 else 0; hong = truoc and s < 0 and (l == 0 or rnd.random() < .35) and rnd.random() < .5; DS.setdefault((m, kieu, hong), []).append((i, (C[i].x, C[i].y + s * 1.21, .06 + CAO_C * l), 90 if ho_x >= 0 else -90, hong))
    NHA_MO = []
    for (m, kieu, hong), cho in DS.items():
        # hông mở luôn nằm ở mặt -Y của cảnh: quay 90 thì là +X của vỏ
        for rz in (90, -90):
            q = [(p, rz, (1, 1, .981)) for i, p, g, _ in cho if g == rz]
            if not q: continue
            L = vo((92, 100) if kieu else (0, 0), 30 + m, (-2.3, 2.3) if hong else None)
            if hong and rz < 0: L = cong(Luoi(), L, RZ(180))
            OO = D.nhan(f'vo_{MAU_C[m][2]}_{kieu}{int(hong)}_{"p" if rz > 0 else "t"}', L, [son[m], kh, go, den_, gang], q, 30)
            for o, (i, p, g, _) in zip(OO, [c for c in cho if c[2] == rz]): o.parent = O[i]; o.matrix_parent_inverse = O[i].matrix_world.inverted()
        NHA_MO += [(p, g) for i, p, g, h in cho if h]
    # ---- phần riêng từng ô: cửa sổ, cửa, mái hiên, đồ trên nóc, thang
    ks = [vl_trong(D, n, c, g) for n, c, g in (('nha_sang_a', (1, .62, .28), (.10, .95, 1.5)), ('nha_sang_b', (1, .80, .52), (.10, .75, 1.2)), ('nha_sang_c', (.55, .85, .80), (.10, .5, .8)))]; toi = D.tron('kinh_toi', (.018, .024, .028), .10); th = D.paint((.15, .14, .13), (.25, .24, .22), ban=.45, xuoc=.14, gi=.35, coat=0, ten='sat_nha', chip=-.05); bat = [D.paint(a, b, ban=.35, xuoc=.05, gi=0, rough=.9, coat=0, ten=n, chip=-.09) for a, b, n in (((.36, .10, .05), (.46, .17, .09), 'bat_do'), ((.10, .24, .23), (.18, .34, .32), 'bat_xanh'), ((.48, .40, .27), (.58, .50, .36), 'bat_kem'))]; la = D.tron('la_xanh', (.075, .19, .045), .7); pin = D.tron('tam_pin', (.012, .020, .045), .18); nuoc = D.paint((.05, .14, .26), (.10, .22, .36), ban=.35, xuoc=.1, gi=0, coat=0, ten='bon_nuoc', chip=-.08)
    M = [th, *ks, toi, go, *bat, la, pin, nuoc]; TH, KA, KT, GO, BA, LA, PI, NU = 0, 1, 4, 5, 6, 9, 10, 11; PHOI = []; DEN_ = []
    for i, (ix, iy, l) in enumerate(KEY):
        c = C[i]; z0 = .06 + CAO_C * l; z1 = z0 + CAO_C; L = Luoi(); yf = c.y - QY; truoc = (ix, iy - 1, l) not in CO; noc = (ix, iy, l + 1) not in CO; mo_ = any(abs(p[0] - c.x) < .1 and abs(p[1] - c.y + 1.21) < .1 and abs(p[2] - z0) < .1 for p, g in NHA_MO); [L.box((c.x + a * 3.05, c.y, z0 + b), (.10, .16, .10), .01, 1, None, TH) for a in (-1, 1) for b in (.10, 2.47)]
        if truoc and not mo_:
            for x in ((-1.75, .1, 1.9) if rnd.random() < .5 else (-1.2, 1.35)):
                if rnd.random() < .22: continue
                w, h = rnd.choice(((.95, .85), (1.25, .8), (.7, 1.0))); z = z0 + 1.45; k = rnd.choice((KA, KA + 1, KA + 1, KA + 2, KT, KT)); L.box((c.x + x, yf - .02, z), (w, .05, h), 0, 1, None, k); [L.box((c.x + x + a * w / 2, yf - .035, z), (.07, .10, h + .07), .01, 1, None, TH) for a in (-1, 1)]; [L.box((c.x + x, yf - .035, z + a * h / 2), (w + .07, .10, .07), .01, 1, None, TH) for a in (-1, 1)]; L.box((c.x + x, yf - .035, z), (.035, .08, h), 0, 1, None, TH)
                if rnd.random() < .5: b = rnd.randrange(3); L.grid(8, 3, lambda u, v: Vector((c.x + x + (u - .5) * (w + .35), yf - .04 - .75 * v, z + h / 2 + .24 - .30 * v - .05 * v * math.sin(u * 19) ** 2)), BA + b); [L.tube([(c.x + x + a * (w / 2 + .12), yf - .02, z + h / 2 - .25), (c.x + x + a * (w / 2 + .12), yf - .76, z + h / 2 - .07)], .012, 5, TH) for a in (-1, 1)]
                elif rnd.random() < .5: L.box((c.x + x, yf - .17, z - h / 2 - .09), (w, .24, .20), .02, 1, None, GO); [cay_chau(L, (c.x + x + a * w * .3, yf - .17, z - h / 2), .34, i * 9 + j, LA, GO) for j, a in enumerate((-1, 0, 1))]
        if mo_: g = Luoi(); L.box((c.x, yf + 2.25, z0 + 1.35), (4.4, .04, 2.1), 0, 1, None, KA + (i % 2)); [L.box((c.x + a * 2.33, yf - .0, z0 + 1.28), (.12, .12, 2.3), .01, 1, None, TH) for a in (-1, 1)]; L.box((c.x, yf - .10, z0 + .72), (3.0, .5, .08), .02, 1, None, GO); [L.box((c.x + a * 1.3, yf - .10, z0 + .42), (.08, .4, .56), .01, 1, None, GO) for a in (-1, 1)]; b = i % 3; L.grid(16, 4, lambda u, v: Vector((c.x + (u - .5) * 4.9, yf - .02 - 1.7 * v, z0 + 2.42 - .42 * v - .10 * math.sin(v * math.pi) - .05 * v * math.sin(u * 23) ** 2)), BA + b); [L.tube([(c.x + a * 2.4, yf - 1.70, F0 if l == 0 else z0 + 1.0), (c.x + a * 2.4, yf - 1.70, z0 + 2.0)], .025, 6, TH) for a in (-1, 1)]; [L.box((c.x + x, yf + 1.2, z0 + .55), (.7, .5, .75), .03, 1, None, GO) for x in (-1.6, 1.5)]; [L.lathe([(.0, 0), (.13, 0), (.15, .30), (.0, .30)], (c.x + x, yf - .1, z0 + .76), 'Z', 12, k) for x, k in ((-.9, BA), (-.4, LA), (.5, BA + 2), (1.0, NU))]; DEN_.append((c.x, yf + .5, z0 + 2.1))
        for s in (-1, 1):   # đầu hồi: cửa container mở thì bên trong sáng đèn
            if (ix + s, iy, l) not in CO: L.box((c.x + s * (QX - .75), c.y, z0 + 1.30), (.04, 4.5, 2.2), 0, 1, None, KA + rnd.randrange(3) if rnd.random() < .75 else KT)
        if noc:
            z = z1 + .02; bo = [((c.x - 3.2, yf + .06), (c.x + 3.2, yf + .06), (ix, iy - 1)), ((c.x - 3.2, c.y + QY - .06), (c.x + 3.2, c.y + QY - .06), (ix, iy + 1)), ((c.x - 3.22, yf + .06), (c.x - 3.22, c.y + QY - .06), (ix - 1, iy)), ((c.x + 3.22, yf + .06), (c.x + 3.22, c.y + QY - .06), (ix + 1, iy))]
            for a, b, q in bo:
                if (*q, l) not in CO: lan_can(L, [(*a, z), (*b, z)], .95, .018, TH, 1.6)
            if (ix, iy - 1, l) in CO: L.box((c.x + rnd.uniform(-2, 2), yf - .15, z + .02), (1.0, 1.0, .05), .01, 1, None, GO)
            if (ix - 1, iy, l) in CO: L.box((c.x - QX - .25, c.y + rnd.uniform(-1.4, 1.4), z + .02), (1.1, .9, .05), .01, 1, None, GO)
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):   # thang sắt áp vào ô cao hơn bên cạnh
                if (ix + d[0], iy + d[1], l + 1) in CO and rnd.random() < .55: px, py = (c.x + rnd.uniform(-2, 2), c.y + d[1] * (QY + .02)) if d[1] else (c.x + d[0] * (QX + .16), c.y + rnd.uniform(-1.2, 1.2)); t = Vector((1, 0, 0)) if d[1] else Vector((0, 1, 0)); n = Vector((d[0], d[1], 0)) * -.12; [L.tube([Vector((px, py, z)) + t * a * .22 + n, Vector((px, py, z + CAO_C + .8)) + t * a * .22 + n], .02, 6, TH) for a in (-1, 1)]; [L.tube([Vector((px, py, z + .25 + .30 * j)) - t * .22 + n, Vector((px, py, z + .25 + .30 * j)) + t * .22 + n], .013, 5, TH) for j in range(10)]; break
            k = rnd.choice(('vuon', 'vuon', 'bon', 'pin', 'leu', 'leu', 'phoi', 'phoi', 'anten')) if l else rnd.choice(('vuon', 'phoi', 'leu', 'pin', 'trong'))
            if k == 'vuon': [(L.box((c.x + x, c.y + y, z + .20), (1.7, .75, .38), .02, 1, None, GO), [cay_chau(L, (c.x + x + (j - 2) * .33, c.y + y, z + .36), .52, i * 31 + j + int(x * 7 + y * 11), LA, GO) for j in range(5)]) for x in (-1.5, 1.0) for y in (-1.0, .3, 1.5) if rnd.random() < .8]
            elif k == 'bon': [L.tube([(c.x + a * .6, c.y + b * .6, z), (c.x + a * .6, c.y + b * .6, z + 1.0)], .035, 6, TH) for a in (-1, 1) for b in (-1, 1)]; L.box((c.x, c.y, z + 1.0), (1.5, 1.5, .06), .01, 1, None, TH); L.lathe([(0, 0), (.72, 0), (.72, .1), (.70, .5), (.72, .9), (.70, 1.25), (.5, 1.42), (.2, 1.46), (.2, 1.55), (0, 1.55)], (c.x, c.y, z + 1.03), 'Z', 28, NU); L.tube([(c.x + .7, c.y, z + 1.15), (c.x + 1.0, c.y, z + 1.1), (c.x + 1.05, c.y, z + .1), (c.x + 3.1, c.y, z + .08)], .025, 6, TH)
            elif k == 'pin': [(L.box((c.x + x, c.y + y, z + .55), (1.5, .95, .035), .005, 1, (24, 0, 0), PI), L.box((c.x + x, c.y + y, z + .53), (1.56, 1.0, .025), .005, 1, (24, 0, 0), TH), [L.tube([(c.x + x + a * .6, c.y + y + b * .4, z), (c.x + x + a * .6, c.y + y + b * .4, z + .53 + b * .18)], .015, 5, TH) for a in (-1, 1) for b in (-1, 1)]) for x in (-1.9, -.2, 1.5) for y in (-1.1, .6)]
            elif k == 'leu': b = rnd.randrange(3); q = rnd.uniform(-1, 1); L.grid(12, 10, lambda u, v: Vector((c.x + q + (u - .5) * 3.6, c.y + (v - .5) * 3.2, z + 2.15 - .22 * math.sin(u * math.pi) * math.sin(v * math.pi) + .16 * (abs(u - .5) + abs(v - .5)))), BA + b); [L.tube([(c.x + q + a * 1.8, c.y + e * 1.6, z), (c.x + q + a * 1.8, c.y + e * 1.6, z + 2.32)], .025, 6, TH) for a in (-1, 1) for e in (-1, 1)]; L.box((c.x + q, c.y, z + .42), (1.5, .7, .06), .02, 1, None, GO); [L.box((c.x + q + a * .6, c.y, z + .2), (.06, .6, .4), .01, 1, None, GO) for a in (-1, 1)]; [L.box((c.x + q, c.y + a * .85, z + .24), (1.3, .3, .06), .02, 1, None, GO) for a in (-1, 1)]; DEN_.append((c.x + q, c.y, z + 1.9))
            elif k == 'phoi':
                for y in (-1.3, .9): [L.tube([(c.x + a * 2.7, c.y + y, z), (c.x + a * 2.7, c.y + y, z + 1.9)], .02, 6, TH) for a in (-1, 1)]; day_vong(L, (c.x - 2.7, c.y + y, z + 1.85), (c.x + 2.7, c.y + y, z + 1.85), .10, .006, TH); x = -2.4; j = 0
                for y in (-1.3, .9):
                    x = -2.4
                    while x < 1.9: w = rnd.uniform(.5, 1.1); vai_phoi(L, (c.x + x, c.y + y, z + 1.80), (c.x + x + w, c.y + y, z + 1.80), rnd.uniform(.6, 1.25), i + x, BA + rnd.randrange(3)); x += w + rnd.uniform(.1, .5)
            elif k == 'anten': L.tube([(c.x, c.y, z), (c.x, c.y, z + 3.6)], .03, 6, TH); [L.tube([(c.x - .7 + .05 * j, c.y, z + 3.5 - .3 * j), (c.x + .7 - .05 * j, c.y, z + 3.5 - .3 * j)], .010, 5, TH) for j in range(5)]; L.lathe([(0, .10), (.35, .04), (.60, .18), (.62, .20), (.35, .0), (0, .05)], (c.x + 1.4, c.y, z + 1.0), '-Y', 24, BA + 2); L.tube([(c.x + 1.4, c.y, z), (c.x + 1.4, c.y, z + 1.0)], .03, 6, TH)
        D.thay(O[i].name, L, *M, goc=30)
    return c021b(D, rnd, F0, ct, C, KEY, CO, (th, go, bat, ks), DEN_)

def vl_trong(D, ten, col, gia):
    from pho import vl_trong_nha
    return vl_trong_nha(D, ten, col, gia, 0, .9)

def c021b(D, rnd, F0, ct, C, KEY, CO, VL, DEN_):
    th, go, bat, ks = VL; an_(D, 'go_song_ben'); [an_(D, q) for q in ('moc_ty_le_xe', 'mui_moc_ty_le', 'banh_moc', 'san_xam_trung_bay', 'xe_nhan_biet', 'xe_kinh')]
    for i, o in enumerate(sorted(D.nhom('ma_so_goc'), key=lambda o: o.name)): c = D.bb(o)[0]; q = Luoi().box((c.x, c.y - .02, c.z + .42), (.80, .03, .27), .008, 1, None, 0); q.text('%s-%02d' % ('ABC'[min(2, int((c.z - .4) / CAO_C))], i + 1), .19, (c.x, c.y - .042, c.z + .355), (90, 0, 0), 0, .003, min_=1); D.thay(o.name, q, D.paint((.50, .46, .36), (.60, .56, .46), ban=.35, xuoc=.1, gi=0, coat=0, ten='bien_ma', chip=-.08) if i == 0 else bpy.data.materials[f'{D.ma}_bien_ma'] if f'{D.ma}_bien_ma' in bpy.data.materials else th, D.tron('chu_ma', (.03, .03, .03), .7) if i == 0 else bpy.data.materials[f'{D.ma}_chu_ma'])
    # ---- hành lang tầng hai chạy quanh thân mũi tên, cầu thang
    L = Luoi(); zz = .06 + CAO_C; san = []
    for x, a, b in ((-11.0, -28, 6.6), (11.0, -28, 6.6)): san.append(((x, (a + b) / 2), (1.1, b - a))); s = math.copysign(1, x); lan_can(L, [(x + s * .5, a, zz + .04), (x + s * .5, b, zz + .04)], 1.0, .02, 0, 1.7); [(L.tube([(x - s * .5, y, zz - .9), (x + s * .45, y, zz - .03)], .03, 6, 0), L.box((x, y, zz - .05), (1.05, .07, .08), .01, 1, None, 0)) for y in [a + .4 + 2.55 * j for j in range(14)]]
    for x0, x1 in ((-31.4, -11.6), (11.6, 31.4)): san.append((((x0 + x1) / 2, 7.25), (x1 - x0, 1.1))); lan_can(L, [(x0, 6.72, zz + .04), (x1, 6.72, zz + .04)], 1.0, .02, 0, 1.7); [(L.tube([(x, 7.8, zz - .9), (x, 6.8, zz - .03)], .03, 6, 0), L.box((x, 7.25, zz - .05), (.07, 1.05, .08), .01, 1, None, 0)) for x in [x0 + .4 + 2.4 * j for j in range(9)]]
    for p, d in san:
        n = int(max(d) / .14); lx = d[0] > d[1]
        for j in range(n): L.box((p[0] + ((j + .5) * .14 - d[0] / 2 if lx else 0), p[1] + (0 if lx else (j + .5) * .14 - d[1] / 2), zz + .015), (.105 if lx else 1.08, 1.08 if lx else .105, .035), 0, 1, None, 1)
    for a, b in (((12.2, -22.6, F0), (12.2, -18.9, zz)), ((-12.2, -5.0, F0), (-12.2, -8.7, zz)), ((17.0, 6.1, F0), (20.7, 6.1, zz)), ((-24, 6.1, F0), (-20.3, 6.1, zz))): cau_thang_(L, a, b, 1.0, 0)
    D.them('hanh_lang_treo', L, th, go, goc=30)
    # ---- cáp cẩu buộc sẵn ở các ô trên cùng: thành phố treo lên được
    L = Luoi(); [([L.tube([(c.x + a * 3.0, c.y + b * 2.2, .06 + CAO_C * (k[2] + 1)), (c.x + a * 3.0, c.y + b * 2.2, .22 + CAO_C * (k[2] + 1))], .05, 6, 0) for a in (-1, 1) for b in (-1, 1)]) for c, k in zip(C, KEY) if (k[0], k[1], k[2] + 1) not in CO]; D.them('tai_moc_cau', L, D.paint((.50, .30, .03), (.62, .42, .07), ban=.4, xuoc=.12, gi=.15, coat=0, ten='son_vang', chip=-.06))
    X, Y = -39., -17.; D.dat('MAY-059', (X, Y, F0 - .1), 0); q = khoi_cont(6.42, (0, 0), 77, .8); H = Luoi(); [cong(H, v, T((0, s * 1.21, 0)) @ RZ(90)) for s in (-1, 1) for v in q.values()]; HT = Vector((X, Y, 21.0)); D.nhan('o_dang_ha', H, [bpy.data.materials[f'{D.ma}_{n}'] for n in ('cont_vang_dat', 'cont_khung')] + [go, bpy.data.materials[f'{D.ma}_cont_gioang'], bpy.data.materials[f'{D.ma}_cont_khung']], [(tuple(HT), 8, 1)]); L = Luoi(); [L.tube([HT + RZ(8).to_3x3() @ Vector((a * 3.0, b * 2.2, 2.6)), HT + Z * 8.2], .035, 6, 0) for a in (-1, 1) for b in (-1, 1)]; [L.tube([HT + Vector((a * .3, 0, 8.4)), (X + a * .3, Y, 56)], .03, 6, 0) for a in (-1, 1)]; L.box(HT + Z * 8.4, (1.0, .5, .6), .05, 2, None, 0); D.them('cap_ha', L, D.tron('cap_thep', (.03, .03, .032), .5, .6))
    # ---- mặt đất, lối đi lốp cũ, luống cát quái thú
    DG = [(150, 60), (96, 18), (70, -14), (48, -40), (14, -54), (-24, -52), (-58, -46), (-84, -22), (-92, 12)]; P = [Vector((*p, 0)) for p in DG]; S_ = []
    for j in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, j - 1)], P[j], P[j + 1], P[min(len(P) - 1, j + 2)]
        for t in [e / 14 for e in range(14)]: S_.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    def cd(x, y): d = max(0, math.hypot(x, y + 0) - 46); t = min(1, d / 30); t = t * t * (3 - 2 * t); return F0 - .02 + .05 * _N.noise(Vector((x * .25, y * .25, 0))) + t * (.5 + .9 * fbm(x, y, .030, 4, 7) + min(1, d / 160) * (7 * fbm(x, y, .009, 4, 5) + 3))
    dia_hinh(D, 'sa_mac', cd, (1300, 1300), (200, 200), [ct], (0, 0), 2.6, thay='nen_dia_hinh')
    def luong(u, v):
        t = u * (len(S_) - 1); i = min(int(t), len(S_) - 2); p = S_[i].lerp(S_[i + 1], t - i); h = (S_[i + 1] - S_[i]).normalized(); n = Vector((-h.y, h.x, 0)); e = 2 * v - 1; w = 3.6 * (1 + .25 * _N.noise(Vector((u * 40, 0, 1)))); q = p + n * e * w; g = max(0, 1 - e * e); cao = 1.7 * g ** .8 * (1 - .55 * math.exp(-(e / .16) ** 2)) + .55 * _N.noise(q * .8) * g + .30 * abs(_N.noise(q * 2.1)) * g; return Vector((q.x, q.y, cd(q.x, q.y) - .10 + cao * min(1, u * 9) * min(1, (1 - u) * 14 + .25)))
    D.them('luong_cat_quai_thu', Luoi().grid(520, 22, luong, 0), vl_cat(D, 'cat_xoi', ((.20, .105, .055), (.46, .28, .15)), 1.6, .4, .9), goc=180); L = Luoi()
    for i in range(420): t = rnd.random(); j = min(int(t * (len(S_) - 1)), len(S_) - 2); p = S_[j]; h = (S_[j + 1] - p).normalized(); n = Vector((-h.y, h.x, 0)); e = rnd.gauss(0, 1) * 3.0; q = p + h * rnd.uniform(0, 3) + n * e; s = rnd.uniform(.12, .55) * (1.6 if rnd.random() < .1 else 1); hon_da(L, (q.x, q.y, cd(q.x, q.y) + max(0, 1.2 - abs(e) * .32) + s * .1), (s, s * .8, s * .6), i, 0, 8, 5, .7)
    D.them('cuc_cat', L, vl_cat(D, 'cat_cuc', ((.24, .125, .065), (.48, .30, .165)), .6, .4, .5), goc=60)
    lop = Luoi().lathe([(.27, .03), (.45, .0), (.52, .07), (.52, .17), (.45, .24), (.27, .21), (.25, .12), (.27, .03)], (0, 0, -.09), 'Z', 28, 0); [lop.box((.50 * math.cos(a), .50 * math.sin(a), .03), (.09, .05, .20), .01, 1, (0, 0, math.degrees(a) + 20), 0) for a in [math.tau * j / 22 for j in range(22)]]; W = []
    for a, b in (((19.5, -27.5), (13.2, -23.2)), ((13.2, -23.2), (13.4, 4.6)), ((13.4, 4.6), (30.5, 4.8)), ((-13.2, -27), (-13.4, 4.6)), ((-13.4, 4.6), (-30.5, 4.8)), ((13.2, -23.2), (8, -30)), ((8, -30), (-13.2, -27))): a, b = Vector((*a, 0)), Vector((*b, 0)); n = round((b - a).length / 1.08); h = (b - a).normalized(); W += [((p.x - h.y * e * .54 + rnd.uniform(-.06, .06), p.y + h.x * e * .54 + rnd.uniform(-.06, .06), cd(p.x, p.y) + .02), (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 90)), rnd.uniform(.94, 1.06)) for p in [a + h * 1.08 * (j + .5) for j in range(n)] for e in (-1, 1)]
    D.nhan('lop_lat_loi_di', lop, [D.vl('017', .8, .5, .1, 1.0, 21)], W, 30)
    # ---- biển nhắc, dây đèn, chuông gió bịt vải, đồ đạc
    q = Luoi(); q.box((0, 0, 0), (6.2, .06, 1.5), .02, 1, None, 0); q.text('ĐI NHẸ  NÓI KHẼ', .66, (0, -.034, .06), (90, 0, 0), 0, .006, min_=2, **({})); q.text('NÓ NGHE TIẾNG BƯỚC CHÂN', .30, (0, -.034, -.52), (90, 0, 0), 0, .006, min_=2); BN = [bat[0], th, D.sang('chu_canh_bao', (1, .86, .58), (.05, .7, 1.1), (.72, .66, .50))]; D.nhan('bien_di_nhe', q, BN, [((21.15, 7.72, 4.35), 0, 1), ((-21.15, 7.72, 4.35), 0, 1)]); B, K = Luoi(), Luoi()
    def day_den(a, b, v, n): a, b = Vector(a), Vector(b); day_vong(K, a, b, v, .009, 0, 20); [B.ell(a.lerp(b, t) - Z * (v * 4 * t * (1 - t) + .09), (.055, .055, .075), (0, 0, 0), 0, 8, 6) for t in [(j + .5) / n for j in range(n)]]
    for y in (-24, -15, -6, 3): day_den((11.6, y, 4.2), (17.5, y + 3, 4.6), .6, 9); K.tube([(17.5, y + 3, 0), (17.5, y + 3, 4.7)], .045, 6, 1)
    for y in (-22, -12, -2): day_den((-11.6, y, 4.2), (-17.5, y + 3, 4.6), .6, 9); K.tube([(-17.5, y + 3, 0), (-17.5, y + 3, 4.7)], .045, 6, 1)
    [day_den(a, b, .7, 14) for a, b in (((12, 6.7, 5.4), (24, 6.7, 5.2)), ((-12, 6.7, 5.4), (-24, 6.7, 5.2)), ((17.5, 6, 4.6), (28, 6.4, 5.0)))]; D.them('day_den', K, D.tron('day_dien', (.02, .02, .02), .6), th); D.them('bong_den', B, D.sang('bong_den', (1, .66, .30), (.3, 9, 15), (.6, .5, .4)), goc=180); [D.den(f'den_day_{i}', 'POINT', p, (0, 90, 150), (1, .62, .30), .25) for i, p in enumerate(((14.5, -13, 3.6), (14.5, 2.5, 3.6), (22, 5.2, 4.2), (-14.5, -8, 3.6), (-20, 5.2, 4.2), (14.5, -22, 3.6)))]; [D.den(f'den_nha_{i}', 'POINT', p, (0, 26, 40), (1, .66, .34), .2) for i, p in enumerate(DEN_[:26])]
    D.dat('MAY-006', (19.0, -21.0, F0 + .02), 172); [D.dat(m, (x, y, cd(x, y) - .02), a) for m, x, y, a in (('DAOCU-053', 15.2, -25.4, 20), ('DAOCU-053', 15.9, -25.0, 80), ('DAOCU-064', -18.8, -13.0, 80), ('DAOCU-028', 16.6, -9.6, 40), ('DAOCU-020', 16.2, -7.6, 0), ('DAOCU-059', 15.6, -3.0, 10), ('DAOCU-087', 16.4, -1.2, -100), ('DAOCU-010', 25.5, 5.2, 180), ('DAOCU-014', 28.4, 5.0, 170), ('DAOCU-058', 21.4, -13.0, 30), ('DAOCU-092', 13.0, 6.2, 5), ('MAY-050', 21.4, 2.4, 118))]
    da = vl_da_do(D); D.nhan('nui_ban', nui_ban(Luoi(), (0, 0, 0), 30, 52, 5, 0), [da], [((x, y, 0), a, k) for x, y, a, k in ((-190, 260, 20, 1.2), (-60, 330, 100, .8), (170, 290, 200, 1.4), (300, 140, 60, 1.0), (-330, 90, 150, 1.1), (290, -120, 10, .9), (-260, -190, 80, 1.2))], 60); nhan_cat(D, 'dun_cat', cd, (0, 0), (75, 70), 150, ct, 21, tranh=lambda x, y: abs(x) < 34 and -31 < y < 34 or math.hypot(x + 39, y + 17) < 19)
    khi_cat(D, ((-.45, .50, -.62), (-.78, .30, -.24), (.45, .35, -.7)), (1, 1.1, 1.2), (1, 1.5, 1)); man_bui(D, ((160, 16, .20), (260, 40, .34), (400, 90, .5))); hat_bay(D, 'cat_bay', ((-50, -60, .4), (50, 40, 14)), 1200, seed=21, mau=(.62, .42, .25), tranh=((34, -64, 62), (16.5, -27.0, 1.8), (6, -29.5, 9.6)))
    D.duong([(22.5, -33, 2.2), (19.5, -28, 2.1), (16.4, -21, 2.0), (15.2, -14, 2.0)], [(14, 8, 4.6), (14, 8, 4.6), (15, 8, 4.4), (17, 8, 4.2)], 23)
    return dict(goc=[((26, -66, 66), (-5, -3, 0), 31, 2), ((16.5, -27.0, 1.8), (13.6, 8, 4.7), 22, 3), ((6, -29.5, 9.6), (-15, -2, 9.5), 20, 1)], phoi3=(-.70, .35, 1.15), note='89 ô, mỗi ô là một cặp container 20 feet ghép cạnh nhau, vỏ gắn theo container_tach nên kéo ô nào thì cả cụm đi theo, xếp lại được. Luống cát quanh thành phố là vệt quái thú đi ngầm')
