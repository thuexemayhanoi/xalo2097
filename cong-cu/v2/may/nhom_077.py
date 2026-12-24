"""MAY-025..027 drone; MAY-077..080 máy của phe Bạch Giáp: đĩa bay săn, lính robot, robot trẻ em, cọc địa chấn."""
from khoi_ong import *
from bo_phan import nhe

def _tron_xoay(L, S, loc=(0, 0, 0), n=96, k=0): L.lathe(S, loc, 'Z', n, k); return L

def m077(D):  # đĩa bay: vành dưới xoay, thân thấu kính ba bậc, một mắt đèn, khe sáng dưới bụng, tấm ốp có khe
    B = bang_trang(D, .20, .12, 77); V = [f'vo_dia_anh{x}' for x in ('', '.001', '.002', '.003', '.004')]
    # vành xoay: vòng ngoài có 24 rãnh hút gió và dải sáng
    L = Luoi(); L.lathe([(4.92, .84), (5.22, .828), (5.27, .90), (5.22, .972), (4.92, .96)], (0, 0, 0), 'Z', 144, 1); S_ = [(5.22, .84), (5.62, .815), (5.90, .845), (5.94, .90), (5.90, .955), (5.62, .985), (5.22, .96)]
    for q in range(3):   # ba lưỡi vành tách nhau bằng khe hở, vuốt nhọn dần về phía sau chiều quay
        na = 44; V_ = []; a0 = q * 120 + 10
        for j in range(na + 1): u = j / na; k = min(1, .30 + 1.5 * u) * (1 if u < .96 else .965); V_ += [Matrix.Rotation(R(a0 + 101 * u), 3, 'Z') @ Vector((5.22 + (r - 5.22) * k, 0, .90 + (z - .90) * (.75 + .25 * k))) for r, z in S_]
        m = len(S_); L.raw(V_, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(na) for i in range(m)] + [tuple(range(m)), tuple(na * m + i for i in range(m))], 0)
    for i in range(36):
        if not 40 < (i * 10 - 10) % 120 < 98: continue
        a = R(i * 10); M = Matrix.Rotation(a, 3, 'Z'); L.box(M @ Vector((5.40, 0, .978)), (.56, .20, .026), .010, 2, M, 1); L.box(M @ Vector((5.40, 0, .822)), (.56, .20, .026), .010, 2, M, 1)
        if i % 3 == 0: L.box(M @ Vector((5.935, 0, .90)), (.022, .50, .030), .008, 2, M, 2)
        if i % 3 == 1: L.box(M @ Vector((5.40, .42, .986)), (.70, .022, .012), .004, 1, M, 1)
    D.thay(V[0], L, B['trang'], B['den'], B['xanh'], goc=38); L = Luoi(); _tron_xoay(L, [(4.0, 1.02), (4.86, .90), (5.10, .905), (5.14, .96), (5.08, 1.03), (4.72, 1.15), (4.20, 1.245), (4.0, 1.25)], n=144)
    for i in range(12): a = R(i * 30 + 15); M = Matrix.Rotation(a, 3, 'Z'); L.tube([M @ Vector((r, 0, z)) for r, z in ((5.09, 1.028), (4.74, 1.147), (4.26, 1.235))], .006, 5, 1)
    L.ring((0, 0, .985), 5.13, .012, 'Z', 144, 5, 2); D.thay(V[1], L, B['trang'], B['den'], B['xanh'], goc=38)
    L = Luoi(); L.ring((0, 0, .90), 5.262, .026, 'Z', 144, 8, 0); D.thay('vien_sang_ngoai', L, B['xanh'], goc=60)
    def z_(r): return noi_(r, [(0, 2.66), (1.0, 2.60), (1.69, 2.44), (2.3, 2.21), (2.75, 2.02), (3.4, 1.80), (4.0, 1.56), (4.25, 1.40)])
    # thân trên: ba khối vành, ranh giới có khe tối sâu
    for t, r0, r1, dem in ((V[2], 2.83, 4.24, 14), (V[3], 1.74, 2.75, 10)):
        L = Luoi(); S = [(r1 - .10, z_(r1) - .24), (r1, z_(r1) - .16), (r1, z_(r1) - .02)] + [(r1 - (r1 - r0) * i / 12, z_(r1 - (r1 - r0) * i / 12) + .02) for i in range(1, 13)] + [(r0 - .02, z_(r0) - .10)]; _tron_xoay(L, S, n=144)
        for i in range(dem): a = R(360 / dem * i + 9); M = Matrix.Rotation(a, 3, 'Z'); L.tube([M @ Vector((r1 - (r1 - r0) * j / 10, 0, z_(r1 - (r1 - r0) * j / 10) + .021)) for j in range(11)], .007, 5, 1)
        for i in range(dem):
            a = R(360 / dem * (i + .5) + 9); M = Matrix.Rotation(a, 3, 'Z'); r = r0 + (r1 - r0) * .30; w = math.tan(R(180 / dem)) * r * .9
            if i % 2 == (0 if t == V[2] else 1): sl = math.atan2(z_(r + .1) - z_(r - .1), .2); M2 = M @ Matrix.Rotation(-sl, 3, 'Y'); [L.box(M @ Vector((r + .055 * q, 0, z_(r + .055 * q) + .024)), (.026, w, .020), .006, 1, M2, 1) for q in range(-2, 3)]
        D.thay(t, L, B['trang'], B['den'], goc=38)
    L = Luoi(); _tron_xoay(L, [(1.60, 2.30), (1.66, 2.40), (1.62, 2.47), (1.2, 2.585), (.6, 2.675), (0, 2.705)], n=96); [L.box(Matrix.Rotation(R(i * 45), 3, 'Z') @ Vector((1.18, 0, 2.60)), (.30, .10, .022), .008, 2, Matrix.Rotation(R(i * 45), 3, 'Z') @ Matrix.Rotation(R(15), 3, 'Y'), 2 if i % 2 else 1) for i in range(8)]; L.ring((0, 0, 2.665), .70, .008, 'Z', 72, 5, 1); D.thay(V[4], L, B['trang'], B['den'], B['mo'], goc=38)
    for q in D.nhom('o_trang_tri'):   # ô sáng dẹt quanh vai thân
        c = D.bb(q)[0]; M = Matrix.Rotation(math.atan2(c.y, c.x), 3, 'Z'); L = Luoi(); r = 3.98; sl = math.atan2(z_(r + .1) - z_(r - .1), .2); M2 = M @ Matrix.Rotation(-sl, 3, 'Y'); p = M @ Vector((r, 0, z_(r) + .026)); L.box(p, (.15, .82, .030), .014, 2, M2, 0); L.box(p + M2 @ Vector((.030, 0, .008)), (.022, .66, .026), .006, 2, M2, 1); D.thay(q.name, L, B['den'], B['xanh'], goc=38)
    # bụng: chảo lõm, cánh khe sáng toả tròn, cụm quét giữa
    L = Luoi(); _tron_xoay(L, [(4.02, 1.06), (3.9, .92), (3.2, .80), (3.05, .84), (2.2, .80), (2.05, .70), (1.1, .60), (.95, .68), (0, .70)], n=120)
    for i in range(20):
        M = Matrix.Rotation(R(i * 18), 3, 'Z'); L.box(M @ Vector((3.55, 0, .845)), (.56, .15, .05), .015, 2, M @ Matrix.Rotation(R(-10), 3, 'Y'), 2 if i % 2 == 0 else 1); L.box(M @ Vector((2.62, 0, .806)), (.66, .035, .04), .008, 1, M, 1)
    for i in range(8): M = Matrix.Rotation(R(i * 45 + 22), 3, 'Z'); L.box(M @ Vector((1.58, 0, .648)), (.62, .34, .05), .02, 2, M @ Matrix.Rotation(R(-6), 3, 'Y'), 3); L.box(M @ Vector((1.58, 0, .628)), (.40, .06, .03), .008, 1, M @ Matrix.Rotation(R(-6), 3, 'Y'), 2)
    L.ring((0, 0, .690), .80, .05, 'Z', 72, 8, 3); L.lathe([(.62, 0), (.60, -.10), (.30, -.17), (0, -.18)], (0, 0, .72), 'Z', 48, 4); L.ring((0, 0, .660), .60, .018, 'Z', 60, 6, 2); D.them('bung_duoi', L, B['trang'], B['den'], B['xanh'], B['lot'], B['kinh'], goc=38)
    # mắt đèn: hốc đen, vành trắng, thấu kính lõm nhiều vòng
    c = Vector((0, -4.62, 1.28)); L = Luoi(); Ong([(0, .50, .48), (.18, .56, .54), (.34, .52, .50), (.40, .47, .45)], truc(c + Vector((0, .30, 0)), c + Vector((0, -.30, 0))), c + Vector((0, .02, 0)), 2.2).luoi(L, 10, 56, 0, kin=(True, False)); L.ring(c + Vector((0, -.40, 0)), .455, .030, 'Y', 56, 10, 1); [L.box(c + Vector((math.sin(R(a)) * .545, -.18, math.cos(R(a)) * .53)), (.09, .16, .02), .006, 1, Matrix.Rotation(R(a), 3, 'Y'), 1) for a in range(0, 360, 45)]; D.thay('vo_mat_den', L, B['trang'], B['den'], goc=38)
    L = Luoi(); L.lathe([(.44, .02), (.40, .05), (.38, .02), (.30, -.03), (.29, .01), (.20, -.03), (.19, .01)], c + Vector((0, -.34, 0)), '-Y', 56, 0); L.lathe([(.19, .0), (.15, .035), (.08, .055), (0, .06)], c + Vector((0, -.34, 0)), '-Y', 48, 1); [L.ring(c + Vector((0, -.352, 0)), r, .010, 'Y', 48, 6, 2) for r in (.345, .245)]; D.thay('mat_den_toa', L, B['den'], vl_sang(D, 'mat_xanh', (.55, .85, 1.0), 26.0), B['xanh'], goc=40)
    # chi tiết trên thân: chốt nắp, vạch số máy
    L = Luoi(); [L.cyl(Matrix.Rotation(R(a), 3, 'Z') @ Vector((3.02, 0, z_(3.02) + .024)), .034, .014, 'Z', 18, .004, 0) for a in range(0, 360, 15)]
    for s_, a in ((-1, 128), (1, 52)): M = Matrix.Rotation(R(a), 3, 'Z'); [L.box(M @ Vector((3.42, -.24 + .10 * i, z_(3.42) + .024)), (.34, .030 if i % 3 else .055, .014), .003, 1, M @ Matrix.Rotation(R(20), 3, 'Y'), 0) for i in range(6)]
    D.them('chot_nap', L, B['den'], goc=38)
    # sống lưng chạy từ mắt đèn qua đỉnh ra đuôi: cho đĩa có đầu và đuôi, đuôi có cụm khe thoát nhiệt
    L = Luoi(); ys = [-4.35 + 8.55 * i / 60 for i in range(61)]; rong_ = lambda y: noi_(y, [(-4.35, .50), (-2.6, .30), (0, .25), (2.4, .34), (4.2, .74)]); cao_ = lambda y: z_(abs(y)) + noi_(y, [(-4.35, .05), (-3.2, .15), (0, .13), (2.6, .20), (4.2, .10)]); V_ = []
    for y in ys: w, z = rong_(y), cao_(y); V_ += [(-w * 1.25, y, z - .26), (-w, y, z - .03), (-w * .80, y, z), (0, y, z + .02), (w * .80, y, z), (w, y, z - .03), (w * 1.25, y, z - .26)]
    L.raw([Vector(v) for v in V_], [(7 * j + i, 7 * j + i + 1, 7 * j + i + 8, 7 * j + i + 7) for j in range(60) for i in range(6)] + [tuple(range(7)), tuple(420 + i for i in range(7))], 0)
    [L.box((0, y, cao_(y) + .018), (rong_(y) * 1.5, .012, .014), .002, 1, None, 1) for y in (-3.3, -2.1, -.9, .9, 2.1)]; [L.box((0, 2.75 + .20 * i, cao_(2.75 + .20 * i) + .020), (rong_(2.75 + .20 * i) * 1.35, .085, .030), .010, 2, Matrix.Rotation(R(-22), 3, 'X'), 1) for i in range(6)]; L.tube([(0, y, cao_(y) + .022) for y in [-3.1 + .17 * i for i in range(11)]], .020, 8, 2)
    [L.box((s_ * .36, 4.24, 1.36), (.52, .10, .17), .03, 3, None, 1) for s_ in (-1, 1)]; [L.box((s_ * .36, 4.275, 1.36), (.42, .06, .055), .015, 2, None, 2) for s_ in (-1, 1)]; D.them('song_lung', L, B['trang'], B['den'], B['xanh'], goc=38)
    # nghiêng khi vào cua; vành xoay
    than = [o for o in D.v1 + D.new if o.type == 'MESH']; g = D.xoay('nghieng', (0, 0, 1.3), 'Y', [o for o in than if o.name[8:] != V[0] and o.parent is not D.o('vien_sang_ngoai')] + [D.o('vien_sang_ngoai')], lambda t: 24 * math.sin(math.tau * t) ); g2 = D.xoay('vanh_xoay', (0, 0, .9), 'Z', [D.o(V[0])], lambda t: -120 * t, cha=g); D.ha = 3.2; return dict(goc=((-32, 14), (40, 12), (150, 20), (-20, -14)), can=((0, -4.3, 1.45), .36, -30, 10), phong=.95, khung=36, cao_clip=6, note='Clip thử: đĩa nghiêng như lúc vào cua, vành ngoài xoay. Bay cao thấp do cảnh phim đặt; gốc toạ độ giữ ở mặt đất như V1.')

def m078(D):  # lính robot 2,2 m: thân vỏ sứ ghép tấm, khe sáng thay mặt, khớp đen, bàn tay 4 ngón, chu kỳ bước
    B = bang_trang(D, .24, .20, 78); rig = ve_goc(D); m4 = (B['trang'], B['den'], B['xanh'], B['lot'], B['thep']); X = lambda n: rig.data.bones[n]
    L = Luoi(); H = Ong([(.90, .150, .100), (.95, .205, .125), (1.03, .235, .135), (1.10, .205, .122), (1.14, .165, .105)], mu=3.0); H.luoi(L, 14, 44, 1); H.manh(L, .16, .92, -46, 46, .010, 0, 8, 12, .012, .005, thu=lambda v: .55 + .45 * v); H.manh(L, .22, .92, 128, 232, .010, 0, 8, 12, .012, .005); [H.manh(L, .20, .94, s_ * 90 - 34, s_ * 90 + 34, .012, 0, 8, 8, .012, .005) for s_ in (-1, 1)]; [H.khe(L, [(.35, a), (.75, a)], .003) for a in (-14, 14)]; D.thay('hong', L, *m4, goc=36)
    L = Luoi(); [L.ring((0, .008, 1.145 + .030 * i), .128 + .012 * math.sin(i * .7), .0165, 'Z', 40, 8, 1) for i in range(6)]; U = Ong([(1.10, .110, .080, 0, .008), (1.34, .118, .086, 0, .008)]); U.luoi(L, 6, 28, 3); U.manh(L, .22, .86, -40, 40, .034, 0, 6, 8, .012, .005, thu=lambda v: 1 - .25 * v); [L.tube([(s_ * .085, .085, 1.12), (s_ * .110, .098, 1.22), (s_ * .10, .09, 1.33)], .010, 8, 4) for s_ in (-1, 1)]; D.thay('bung', L, *m4, goc=36)
    N = Ong([(1.27, .150, .110, 0, .004), (1.35, .215, .142, 0, .002), (1.47, .275, .165), (1.60, .315, .172), (1.70, .300, .150, 0, .006), (1.755, .215, .108, 0, .012)], mu=2.7); L = Luoi(); N.luoi(L, 26, 60, 1); N.manh(L, .10, .62, 118, 242, .012, 0, 16, 18, .014, .006); N.manh(L, .66, .95, 112, 248, .012, 0, 8, 18, .014, .006); [N.manh(L, .10, .55, s_ * 80 - 26, s_ * 80 + 26, .012, 0, 14, 8, .014, .006) for s_ in (-1, 1)]; [N.dai(L, [(.72, 180 + a), (.88, 180 + a)], .012, .015, 2, 6) for a in (-26, 26)]
    [L.box((s_ * .06, .175, 1.50), (.075, .05, .22), .016, 3, None, 3) for s_ in (-1, 1)]; [[L.box((s_ * .06, .202, 1.43 + .035 * i), (.055, .008, .012), .002, 1, None, 1) for i in range(5)] for s_ in (-1, 1)]; D.thay('nguc', L, *m4, goc=36)
    L = Luoi(); [N.manh(L, .30, .93, *((-60, -6) if s_ < 0 else (6, 60)), .020, 0, 16, 14, .016, .007, .14) for s_ in (-1, 1)]; N.manh(L, .06, .28, -44, 44, .016, 0, 6, 14, .014, .006); [N.khe(L, [(.40, s_ * 34), (.62, s_ * 20), (.86, s_ * 22)], .0028) for s_ in (-1, 1)]; D.thay('tam_nguc', L, *m4, goc=36)
    L = Luoi(); N.dai(L, [(.40, 0), (.80, 0)], .026, .010, 1, 16); N.dai(L, [(.46, 0), (.74, 0)], .012, .014, 2, 16); D.thay('ke_doc_cua_vo', L, *m4, goc=36)
    for q, s_ in zip(D.nhom('ray_khe_nguc'), (-1, 1)): L = Luoi(); [N.dai(L, [(.50 + .055 * i, s_ * 44), (.50 + .055 * i, s_ * 54)], .012, .022, 1, 6) for i in range(5)]; D.thay(q.name, L, *m4, goc=36)
    # đầu: khối trứng liền, một khe sáng ngang, không có nét mặt
    K = Ong([(1.835, .085, .095, 0, -.005), (1.88, .125, .135, 0, -.008), (1.96, .160, .158, 0, -.002), (2.06, .172, .165), (2.13, .150, .148, 0, .004), (2.18, .092, .095, 0, .008), (2.20, .02, .02, 0, .008)], mu=2.25); L = Luoi(); K.luoi(L, 34, 56, 0); K.khe(L, [(.78, -180), (.80, -90), (.74, 0), (.80, 90), (.78, 180)], .0028, 1, 60); [K.khe(L, [(.10, s_ * 60), (.36, s_ * 74), (.72, s_ * 78)], .0028) for s_ in (-1, 1)]; [L.cyl((s_ * .166, .004, 2.01), .038, .022, 'X', 28, .006, 3) for s_ in (-1, 1)]; [L.cyl((s_ * .176, .004, 2.01), .018, .012, 'X', 20, .003, 1) for s_ in (-1, 1)]; D.thay('mu_tron', L, *m4, goc=50)
    L = Luoi(); tk = K.t_z(2.030); K.dai(L, [(tk, -80), (tk, 80)], .062, .0030, 1, 48); K.dai(L, [(tk, -70), (tk, 70)], .020, .0065, 2, 48); D.thay('khe_xanh_khong_mat', L, *m4, goc=50)
    for q, s_ in zip(D.nhom('nep_hop_so'), (-1, 1)): L = Luoi(); K.manh(L, .24, .60, s_ * 112 - 22, s_ * 112 + 22, .008, 0, 8, 8, .008, .003, .2); D.thay(q.name, L, *m4, goc=40)
    L = Luoi(); [L.ring((0, .010, 1.745 + .021 * i), .072 - .003 * abs(i - 2), .0125, 'Z', 36, 8, 1) for i in range(5)]; L.cyl((0, .010, 1.79), .060, .14, 'Z', 28, .004, 3); [L.tube([(s_ * .055, .060, 1.73), (s_ * .062, .075, 1.79), (s_ * .05, .065, 1.86)], .008, 8, 4) for s_ in (-1, 1)]; D.thay('khop_spine', L, *m4, goc=36)
    for s_, sd in ((-1, 'R'), (1, 'L')):
        S, E, W, T_ = (Vector(X(n).head_local) for n in (f'upper_arm.{sd}', f'forearm.{sd}', f'hand.{sd}', f'hand.{sd}')); T_ = Vector(X(f'hand.{sd}').tail_local); L = Luoi(); khop_cau(L, S, .078, 1, 4, (1, 0, 0)); D.thay(f'khop_upper_arm.{sd}', L, *m4, goc=40)
        th = lambda n: D.nhom(n)[0 if s_ < 0 else 1].name; M = truc(S + Vector((-s_ * .01, 0, .06)), E); A = Ong([(-.075, .055, .060), (-.045, .100, .108), (.02, .122, .126), (.09, .112, .114), (.13, .092, .096)], M, S + Vector((s_ * .010, 0, .0)), 2.4); L = Luoi(); [A.luoi(L, 16, 44, 0, kin=(True, False)), A.luoi(L, 10, 44, 1, .1, 1, -.012)]; A.khe(L, [(.62, 0), (.62, 360)], .003, 1, 44, True); A.dai(L, [(.78, s_ * 60), (.78, s_ * 120)], .012, .004, 2, 10); D.thay(th('giap_vai'), L, *m4, goc=40)
        M = truc(S, E); d = (E - S).length; A = Ong([(.06, .052, .054), (d * .45, .060, .062), (d * .80, .050, .054), (d * .92, .042, .046)], M, S, 2.4); L = Luoi(); A.luoi(L, 14, 32, 1); A.manh(L, .22, .95, s_ * 90 - 100, s_ * 90 + 100, .012, 0, 12, 18, .010, .004); A.khe(L, [(.35, s_ * 60), (.85, s_ * 60)], .0028); L.tube([A.p(.25, -s_ * 90, .010), A.p(.6, -s_ * 90, .014), A.p(.95, -s_ * 90, .008)], .010, 8, 4); D.thay(th('bap_tay'), L, *m4, goc=38)
        L = Luoi(); khop_cau(L, E, .052, 1, 4, (1, 0, 0), 1.05); D.thay(f'khop_forearm.{sd}', L, *m4, goc=40)
        M = truc(E, W); d = (W - E).length; A = Ong([(.03, .045, .048), (d * .30, .066, .072), (d * .62, .060, .066), (d * .92, .042, .044), (d * 1.0, .034, .034)], M, E, 2.6); L = Luoi(); A.luoi(L, 16, 32, 1); A.manh(L, .10, .90, s_ * 90 - 78, s_ * 90 + 78, .010, 0, 14, 16, .010, .004); A.manh(L, .16, .84, -s_ * 90 - 60, -s_ * 90 + 60, .010, 0, 12, 12, .010, .004); A.dai(L, [(.30, s_ * 90), (.72, s_ * 90)], .010, .0125, 2, 12); D.thay(th('canh_tay'), L, *m4, goc=38)
        L = Luoi(); L.ell(W, (.062, .062, .062), None, 1, 20, 12); ban_tay(L, W + (T_ - W).normalized() * .012, truc(W, T_) @ Matrix.Rotation(R(-s_ * 72), 3, 'Z'), .92, 0, 1, s_, 16); D.thay(th('ban_tay_gon'), L, *m4, goc=40)
        P, G_, C = (Vector(X(n).head_local) for n in (f'thigh.{sd}', f'shin.{sd}', f'foot.{sd}')); M = truc(P, G_); d = (G_ - P).length; A = Ong([(-.02, .058, .070), (d * .10, .088, .100), (d * .38, .100, .110), (d * .72, .078, .088), (d * .90, .058, .066)], M, P, 2.5); L = Luoi(); khop_cau(L, P, .072, 1, 4, (1, 0, 0), 1.05); A.luoi(L, 18, 36, 1); A.manh(L, .14, .92, -72, 72, .012, 0, 16, 16, .012, .005, thu=lambda v: 1 - .18 * v); A.manh(L, .20, .86, 110, 250, .012, 0, 14, 16, .012, .005); A.khe(L, [(.30, s_ * 40), (.60, s_ * 30), (.86, s_ * 44)], .0028); A.dai(L, [(.34, s_ * 91), (.70, s_ * 91)], .014, .002, 1, 12); D.thay(th('dui'), L, *m4, goc=38)
        L = Luoi(); khop_cau(L, G_, .066, 1, 4, (1, 0, 0), 1.05); A = Ong([(.52, .048, .030, G_.x, G_.y - .055), (.60, .062, .036, G_.x, G_.y - .062), (.66, .050, .026, G_.x, G_.y - .052)], mu=2.6); A.luoi(L, 10, 28, 0); D.thay(f'khop_shin.{sd}', L, *m4, goc=40)
        M = truc(G_, C); d = (C - G_).length; A = Ong([(.045, .050, .056), (d * .26, .078, .090, 0, .012), (d * .55, .066, .074, 0, .008), (d * .88, .046, .050), (d * .97, .040, .042)], M, G_, 2.5); L = Luoi(); A.luoi(L, 20, 34, 1); A.manh(L, .08, .95, -80, 80, .012, 0, 18, 16, .012, .005, thu=lambda v: .82 + .18 * math.sin(v * 3.1)); A.manh(L, .10, .60, 112, 248, .012, 0, 12, 14, .012, .005); A.khe(L, [(.18, 0), (.90, 0)], .0028); [L.tube([A.p(.62, 180 + a, .004), A.p(.85, 180 + a, .014), C + Vector((a * .0008, .050, .03))], .009, 8, 4) for a in (-22, 22)]; A.dai(L, [(.66, s_ * 60), (.66, s_ * 100)], .012, .014, 2, 8); D.thay(th('ong_chan'), L, *m4, goc=38)
        L = Luoi(); khop_cau(L, C, .046, 1, 4, (1, 0, 0), 1.1); x = C.x; F_ = lambda q: [(q[0], q[1] * .5, q[2] * .5, x, q[3])]; mu_ = Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0)))   # mũi giày: khối dẹt chạy theo -Y
        A = Ong([(.028, .110, .185, x, -.055), (.050, .112, .188, x, -.055), (.080, .100, .165, x, -.040), (.118, .072, .105, x, -.005), (.150, .056, .066, x, .012)], mu=3.0); A.luoi(L, 14, 48, 0); L.box((x, -.055, .015), (.215, .362, .030), .012, 3, None, 1); L.box((x, -.165, .034), (.200, .10, .034), .012, 3, None, 3); A.khe(L, [(.45, -70), (.55, 0), (.45, 70)], .003); [L.box((x, -.21 + .045 * i, .0035), (.19, .022, .007), .002, 1, None, 3) for i in range(8)]; A.dai(L, [(.62, 160), (.62, 200)], .014, .003, 2, 8); D.thay(th('ban_chan'), L, *m4, goc=40)
    buoc_di(D, rig, 24, 46, 20, .020, 14, lambda t: 62 * math.sin(math.pi * min(1, max(0, (t - .30) / .55))) ** 2); ban_nhe(D, rig, 2400); return dict(goc=((-30, 6), (38, 6), (150, 10), (90, 3)), can=((0, -.1, 1.72), .62, -26, 5), phong=.98, khung=48, cao_clip=6, note='Clip thử: chu kỳ bước, quay đầu, giơ tay. Có sẵn bản lưới nhẹ ẩn để nhân bản hàng trăm con.')

def m079(D):  # robot trẻ em cao 1,1 m: áo mưa vàng có nếp, ủng, tay áo; mũ lật ra sau để lộ đầu vỏ trắng với khe sáng dịu
    B = bang_trang(D, .20, .12, 79); diu = vl_sang(D, 'khe_diu', (.42, .80, 1.0), 5.0); ao = D.paint((.80, .50, .045), (.88, .62, .10), rough=.34, ban=.34, xuoc=.12, gi=0, seed=3, ten='ao_mua', coat=.35); trong = D.paint((.50, .33, .05), (.56, .40, .08), rough=.62, ban=.35, xuoc=0, gi=0, seed=4, ten='lot_ao'); ung = D.paint((.075, .19, .145), (.10, .24, .18), rough=.36, ban=.5, xuoc=.2, gi=0, seed=5, ten='ung', coat=.3)
    A_ = [(.345, .200, .172, 0, .004), (.40, .196, .168, 0, .004), (.52, .176, .150, 0, .004), (.64, .160, .134, 0, .004), (.72, .148, .120, 0, .004), (.765, .112, .098, 0, .004), (.800, .076, .080, 0, .006), (.812, .070, .074, 0, .006)]; A = Ong(A_, mu=2.35)
    def nep(t, a): u = max(0, 1 - t * 1.5); return .0085 * u * (math.sin(R(a) * 9 + 1.3 * math.sin(t * 9)) + .5 * math.sin(R(a) * 5 + 2 + t * 7)) + .0030 * math.sin(t * 34 + 2.2 * math.sin(R(a) * 3)) * min(1, t * 3) * max(0, 1 - abs(t - .5) * 1.6)
    def vai(k_, o, nt=46, na=120): V_ = [A.p(j / nt, 360 * i / na, o + nep(j / nt, 360 * i / na)) for j in range(nt + 1) for i in range(na)]; return V_, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nt) for i in range(na)]
    L = Luoi(); V_, F_ = vai(0, 0); L.raw(V_, F_, 0); V2, F2 = vai(1, -.0045); L.raw(V2, [f[::-1] for f in F2], 1); n = 120; L.raw(V_[:n] + V2[:n], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 0)
    L.tube([A.p(.006, 360 * i / 90, .002 + nep(.006, 360 * i / 90)) for i in range(90)], .0036, 6, 0, closed=True)   # gấu áo cuốn
    for s_ in (-1, 1): A.manh(L, .20, .42, s_ * 42 - 19, s_ * 42 + 19, .011, 0, 10, 12, .014, .004, .06); A.manh(L, .37, .45, s_ * 42 - 21, s_ * 42 + 21, .017, 0, 5, 12, .010, .004, .06)
    D.thay('than_ao_mua', L, ao, trong, goc=46); L = Luoi(); V_ = []
    for j in range(41): t = .012 + .90 * j / 40; V_ += [A.p(t, a, o + max(0, nep(t, a))) for a, o in ((-6.5, .001), (-6, .0065), (6, .0065), (6.5, .001))]
    L.raw(V_, [(4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4) for j in range(40) for i in range(3)], 0); D.thay('day_ao_mua', L, ao, goc=40); L = Luoi()
    for t in (.16, .36, .56, .76): p, q = A.p(t, 0, .010 + max(0, nep(t, 0))), A.phap(t, 0); L.lathe([(0, .0022), (.0052, .0022), (.0066, .0040), (.0082, .0030), (.0086, 0)], p, '-Y', 20, 0)
    D.them('nut_bam', L, D.vl('007', .3, .3, 0, 1.0, 9), goc=36)
    for q, s_ in zip(D.nhom('tay_ao_mua'), (-1, 1)):
        P = [Vector((s_ * .080, .004, .712)), Vector((s_ * .168, .002, .684)), Vector((s_ * .222, -.012, .600)), Vector((s_ * .240, -.045, .505)), Vector((s_ * .236, -.085, .432))]; L = Luoi(); nn = 40; m = 32
        X = [Vector(lap([tuple(p) for p in P], i / nn)) for i in range(nn + 1)]; V_, W_ = [], []
        for i in range(nn + 1):
            z = (X[min(nn, i + 1)] - X[max(0, i - 1)]).normalized(); x = z.cross(Vector((0, 1, 0))).normalized(); y = z.cross(x); t = i / nn; r = noi_(t, [(0, .050), (.2, .064), (.55, .054), (1, .058)]) + .0035 * math.sin(t * 40) * math.sin(math.pi * t)
            for k in range(m): a = math.tau * k / m; rr = r + .0025 * math.sin(3 * a + t * 16); V_.append(X[i] + (x * math.cos(a) + y * math.sin(a)) * rr); W_.append(X[i] + (x * math.cos(a) + y * math.sin(a)) * (rr - .0045))
        F_ = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(nn) for k in range(m)]; L.raw(V_, F_, 0); L.raw(W_, F_, 1); L.raw(V_[-m:] + W_[-m:], [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)], 0); L.ring(X[-1], .0575, .0035, 'Z', 40, 6, 0, None); D.thay(q.name, L, ao, trong, goc=50)
        g = X[-1] + Vector((0, .002, .004)); h = g + Vector((0, -.030, -.062)); L = Luoi(); L.cap_(X[-8], g, .024, .022, 1, 18); L.ell(g, (.046, .046, .046), None, 1, 20, 12); ban_tay(L, g + (h - g).normalized() * .010, truc(g, h) @ Matrix.Rotation(R(-s_ * 60), 3, 'Z'), .52, 0, 1, s_, 14); D.them(f'ban_tay_{"R" if s_ < 0 else "L"}', L, B['trang'], B['den'], goc=40)
    for q, s_ in zip(D.nhom('ung_ap_mua'), (-1, 1)):
        x = s_ * .138; U = Ong([(.006, .066, .112, x, -.032), (.030, .070, .116, x, -.034), (.060, .066, .106, x, -.030), (.090, .060, .078, x, -.006), (.115, .056, .062, x, .012), (.170, .058, .062, x, .016), (.232, .066, .070, x, .016)], mu=2.4); L = Luoi(); U.luoi(L, 40, 44, 0, kin=(True, False)); U.luoi(L, 6, 44, 1, .60, 1., -.004, kin=(True, False)); L.tube([U.p(.995, 360 * i / 44, -.001) for i in range(44)], .0052, 8, 0, closed=True); L.tube([U.p(.10, 360 * i / 60, .002) for i in range(60)], .0050, 8, 2, closed=True); [L.box((x, -.125 + .024 * i, .004), (.112, .012, .008), .002, 1, None, 2) for i in range(9)]; U.manh(L, .62, .78, -40, 40, .003, 0, 4, 10, .005, .002); D.thay(q.name, L, ung, B['toi'] if 'toi' in B else B['den'], B['cao'], goc=44)
    for q, s_ in zip(D.nhom('ong_chan_nho'), (-1, 1)): x = s_ * .128; C = Ong([(.16, .040, .042, x, .014), (.24, .046, .050, x, .012), (.30, .040, .044, x, .010), (.33, .036, .040, x, .008), (.38, .050, .054, x, .006), (.46, .056, .060, x, .004)]); L = Luoi(); C.luoi(L, 20, 30, 1); C.manh(L, .10, .50, -90, 90, .008, 0, 8, 12, .008, .003); C.manh(L, .64, .98, -90, 90, .008, 0, 8, 12, .008, .003); L.cyl((x, .008, .328), .030, .102, 'X', 26, .004, 1); D.thay(q.name, L, B['trang'], B['den'], goc=40)
    # đầu: vỏ sứ tròn, một khe sáng dịu; cổ khớp đen
    K = Ong([(.800, .058, .066, 0, -.008), (.835, .098, .108, 0, -.012), (.895, .126, .134, 0, -.010), (.965, .132, .140, 0, -.006), (1.025, .108, .118, 0, .000), (1.058, .062, .070, 0, .004), (1.070, .014, .016, 0, .005)], mu=2.15); L = Luoi(); K.luoi(L, 34, 56, 0); [K.khe(L, [(.10, s_ * 58), (.40, s_ * 76), (.74, s_ * 80)], .0020) for s_ in (-1, 1)]; K.khe(L, [(.80, -180), (.80, 0), (.80, 180)], .0020, 1, 48); [L.cyl((s_ * .131, -.004, .945), .024, .014, 'X', 26, .004, 1) for s_ in (-1, 1)]; [L.ring((0, .000, .776 + .014 * i), .050, .0085, 'Z', 32, 8, 1) for i in range(3)]; L.cyl((0, 0, .785), .044, .07, 'Z', 24, .003, 1); D.thay('dau_vo_trang', L, B['trang'], B['den'], goc=50)
    L = Luoi(); t = K.t_z(.945); K.dai(L, [(t, -66), (t, 66)], .042, .0022, 0, 40); K.dai(L, [(t, -56), (t, 56)], .013, .0046, 1, 40); D.thay('mat_xanh', L, B['den'], diu, goc=50)
    # mũ áo mưa: vỏ ôm sau đầu, viền cuốn, mở ra phía trước; lật về sau quanh gáy
    H = Ong([(.752, .098, .104, 0, .010), (.80, .142, .150, 0, .006), (.88, .168, .176, 0, .002), (.965, .176, .186, 0, .000), (1.045, .152, .164, 0, .006), (1.095, .090, .104, 0, .016), (1.112, .0004, .0004, 0, .020)], mu=2.15); L = Luoi(); nt, na = 64, 60; mep = lambda t: 0 if t >= .835 else (3 + 37 * nhe(t, .34, .50)) * max(0, 1 - max(0, (t - .30) / .535) ** 2.6) ** .5
    def vanh_(p, j, i):   # vành mũ chìa ra trước và rủ xuống, che nửa trên khuôn mặt
        t = j / nt; g = min(i, na - i) / na * (360 - 2 * mep(t)); w = nhe(1 - g / 62, 0, 1); return Vector(p) + Vector((0, -.080, -.060 * nhe(t, .50, .82))) * w * nhe(t, .30, .56) * (1 - .75 * nhe(t, .86, 1.0))
    def hv(o): return [vanh_(H.p(j / nt, mep(j / nt) + (360 - 2 * mep(j / nt)) * i / na, o + .0028 * math.sin(R(mep(j / nt) + (360 - 2 * mep(j / nt)) * i / na) * 6 + 5 * j / nt) * math.sin(math.pi * j / nt)), j, i) for j in range(nt + 1) for i in range(na + 1)]
    F_ = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nt) for i in range(na)]; V_ = hv(0); L.raw(V_, F_, 0); L.raw(hv(-.005), F_, 1); H.khe(L, [(.12, 180), (.55, 180), (.96, 180)], .0022, 1); mu1 = D.thay('than_mu_sau_roi', L, ao, trong, goc=55); jm = [j for j in range(nt + 1) if mep(j / nt) > 0]; vien = [V_[j * (na + 1)] for j in jm] + [V_[(jm[-1] + 1) * (na + 1)]] + [V_[j * (na + 1) + na] for j in jm[::-1]]; L = Luoi(); L.tube([Vector(v) for v in vien], .0062, 8, 0); mu2 = D.thay('vien_mu_roi', L, ao, goc=60); L = Luoi(); [(L.tube([A.p(.93, s_ * 24, .004), A.p(.84, s_ * 21, .010), A.p(.70, s_ * 17, .012 + max(0, nep(.70, s_ * 17))), A.p(.58, s_ * 15, .010 + max(0, nep(.58, s_ * 15)))], .0026, 6, 0), L.ell(A.p(.57, s_ * 15, .011 + max(0, nep(.57, s_ * 15))), (.0055, .0055, .009), None, 0, 10, 8)) for s_ in (-1, 1)]; D.them('day_rut_mu', L, D.paint((.62, .58, .48), rough=.8, ban=.3, xuoc=0, gi=0, seed=8, ten='day_rut'), goc=60)
    mu_ = [mu1, mu2]; lat = lambda t: nhe(t, .19, .42) * (1 - nhe(t, .84, .96)); D.xoay('mu_lat', (0, .150, .795), 'X', [D.o('mu_ao_an_mo')], lambda t: -146 * lat(t)); D.giu = .80
    dau = [D.o('dau_vo_trang'), D.o('mat_xanh')]; D.xoay('dau_quay', (0, 0, .80), 'Z', dau, lambda t: 26 * math.sin(math.pi * 2 * max(0, min(1, (t - .42) / .38)))); 
    def truoc(n, q):   # gắn dạng mũ mở, mũ xẹp và khe sáng tắt mở một lần; ảnh góc 2 và cận chụp lúc đã bỏ mũ
        if 'mu_mo' not in bpy.data.shape_keys:
            NN = 41 if __import__('os').environ.get('XEM_T') else 40
            def mo_(p): r = min(.172, math.hypot(p.x, p.y)); a = math.atan2(p.x, -p.y); b = abs(a) / R(84); b = 1 - (1 - b) * .14 if b < 1 else b; a = math.copysign(b * R(84), a if abs(a) > 1e-4 else 1e-4); u = nhe(p.z, 1.06, 1.10); return Vector((math.sin(a) * r * (1 - u) + p.x * u, -math.cos(a) * r * (1 - u) + p.y * u, p.z))
            def xep_(p): u = max(0, (.165 - p.y) / .30); return Vector((p.x * 1.05, .172 - (.165 - p.y) * .27 + .010 * math.sin(p.x * 40 + p.z * 30), .775 + (p.z - .775) * (.92 - .22 * min(1, u))))
            for o in mu_:
                o.shape_key_add(name='goc', from_mix=False); k1 = o.shape_key_add(name='mo', from_mix=False); k2 = o.shape_key_add(name='xep', from_mix=False); MW = o.matrix_world.copy(); IW = MW.inverted()
                for v1, v2 in zip(k1.data, k2.data): p = MW @ v1.co; q1 = mo_(p); v1.co = IW @ q1; v2.co = IW @ (p + xep_(q1) - q1)
                o.data.shape_keys.name = 'mu_mo' if o is mu_[0] else 'mu_mo_vien'
                for f in range(1, NN + 1): t = (f - 1) / (NN - 1); k1.value = nhe(t, .03, .16) * (1 - nhe(t, .94, 1.0)); k1.keyframe_insert('value', frame=f); k2.value = nhe(t, .11, .27) * (1 - nhe(t, .88, .97)); k2.keyframe_insert('value', frame=f)
            for e in [e for nd in diu.node_tree.nodes for e in nd.inputs if (nd.type == 'EMISSION' and e.name == 'Strength') or e.name == 'Emission Strength']:
                s0 = e.default_value; [(setattr(e, 'default_value', s0 * (.02 + .98 * nhe((f - 1) / (NN - 1), .30, .42) * (1 - nhe((f - 1) / (NN - 1), .82, .90)))), e.keyframe_insert('default_value', frame=f)) for f in range(1, NN + 1)]
        D.sc.frame_set(20 if n in ('goc-02.png', 'can-canh.png') else 1)
    return dict(truoc=truoc, goc=((-30, 6), (36, 8), (150, 12), (90, 3)), can=((0, -.08, .93), .34, -26, 5), phong=.98, khung=40, cao_clip=7, note='Clip thử: mũ lật ra sau để lộ vỏ trắng và khe sáng, đầu quay hai phía.')

def m080(D):  # cọc địa chấn 400 m: trụ bốn múi xoắn, vỏ tấm trắng, rãnh sáng chạy dọc, vành ôm; ba bản: cạn, băng, dưới nước
    rnd = random.Random(80); B = bang_trang(D, .40, .16, 80); B['trang'] = D.paint((.80, .82, .83), (.70, .73, .75), rough=.42, ban=.34, xuoc=.10, gi=0, tl=.02, seed=80, ten='vo_su', coat=.15)
    song = vl_sang(D, 'song_sang', XANH, 1.0); N, K = song.node_tree.nodes, song.node_tree.links; em = next(n for n in N if n.type == 'EMISSION')   # vệt sáng chạy dọc trụ: hàm theo cao độ và một giá trị pha có khoá hình
    tc, sp, ph = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValue'); ph.name = 'pha_song'; K.new(tc.outputs['Object'], sp.inputs[0])
    def mt(op, a, b): n = N.new('ShaderNodeMath'); n.operation = op; [K.new(x, n.inputs[i]) if hasattr(x, 'links') else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return n.outputs[0]
    f_ = mt('FRACT', mt('SUBTRACT', mt('DIVIDE', sp.outputs['Z'], 200.), ph.outputs[0]), 0.); K.new(mt('ADD', mt('MULTIPLY', mt('POWER', f_, 7.), 26.), 5.0), em.inputs['Strength'])
    for f, v in ((1, .30), (24, 1.30)): ph.outputs[0].default_value = v; ph.outputs[0].keyframe_insert('default_value', frame=f)
    r_ = lambda z: noi_(z, [(0, 26.2), (30, 24.4), (80, 22.6), (160, 19.6), (240, 17.4), (320, 12.6), (365, 8.6), (392, 4.2), (400, 1.2)]); xo = lambda z: 74 + .62 * z + .00095 * z * z
    def Pt(z, a, o=0.):
        w = a - xo(z); c = abs(math.cos(R(2 * w + 90))); k = 1 - .33 * (1 - c) ** 1.35 + .07 * c; g = min(abs(((w + 45) % 90) - 45), 90); k -= .055 * math.exp(-(g / 3.2) ** 2) * (1 if z > 6 else 0); rr = r_(z) * k + o; return Vector((rr * math.cos(R(a)), rr * math.sin(R(a)), z))
    def than(L):
        nz, na = 230, 96; zs = [400 * i / nz for i in range(nz + 1)]; V_ = [Pt(z, xo(z) + 360 * i / na) for z in zs for i in range(na)]; F_, K_ = [], []
        for j in range(nz):
            for i in range(na): F_.append((j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i)); K_.append(1 if (i % 24) in (0, 23) and zs[j] > 6 else 0)
        for k in (0, 1): q = [f for f, c in zip(F_, K_) if c == k]; u = sorted({i for f in q for i in f}); m = {v: i for i, v in enumerate(u)}; L.raw([V_[i] for i in u], [tuple(m[i] for i in f) for f in q], k)
        L.raw([V_[nz * na + i] for i in range(na)], [tuple(range(na))], 0)
        def tam(z0, z1, w0, w1, o, k, nx=5, nk=4, bt=.35):   # tấm ốp cong theo múi, mép vát
            G = lambda u, v, h, e=0: Pt(z0 + (z1 - z0) * v, xo(z0 + (z1 - z0) * v) + w0 + (w1 - w0) * u, h); du, dv = .035, .035
            V_ = [G(i / nx, j / nk, o) if 0 < i < nx and 0 < j < nk else G(min(1 - du, max(du, i / nx)), min(1 - dv, max(dv, j / nk)), o) for j in range(nk + 1) for i in range(nx + 1)]; F_ = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nk) for i in range(nx)]; L.raw(V_, F_, k)
            vg = [(i / nx, 0) for i in range(nx)] + [(1, j / nk) for j in range(nk)] + [(1 - i / nx, 1) for i in range(nx)] + [(0, 1 - j / nk) for j in range(nk)]; n = len(vg); cl = lambda u, d: min(1 - d, max(d, u)); L.raw([G(u, v, -.5) for u, v in vg] + [G(u, v, o - bt) for u, v in vg] + [G(cl(u, du), cl(v, dv), o) for u, v in vg], [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(2) for i in range(n)], k)
        z = 15.0; hang = 0
        while z < 372:
            h = max(6.5, r_(z) * (.62 if hang % 3 else .92))
            for m in range(4):
                for a, b in ((7, 32), (33.2, 56.8), (58, 83)) if r_(z) > 15 else ((7, 44.4), (45.6, 83)):
                    if rnd.random() < .07: continue
                    tam(z, z + h - .55, m * 90 + a, m * 90 + b, rnd.choice((.62, .62, .62, 1.15)), 3 if rnd.random() < .11 else 0)
                if hang % 3 == 1:   # hốc tối có nan ở sườn múi, cho mắt đo tỷ lệ
                    zz, w = z + h * .5, m * 90 + 45; [L.box(Pt(zz + q * 1.05, xo(zz) + w, 1.35), (.5, r_(zz) * .30, .42), .08, 1, Matrix.Rotation(R(xo(zz) + w), 3, 'Z'), 1) for q in (-2, -1, 0, 1, 2)]
            z += h; hang += 1
        return L
    vat = (B['trang'], B['den'], B['xanh'], B['lot']); L = than(Luoi()); hx = D.thay('hinh_xoan', L, *vat, goc=30)
    for q in range(4):   # dải sáng nằm trong rãnh giữa hai múi, đứt đoạn theo nhịp
        L = Luoi(); z = 12.
        while z < 384: h = max(5, r_(z) * .95); Z_ = [z + (h - 1.6) * i / 5 for i in range(6)]; ww = r_(z) * .030; V_ = [Pt(zz, xo(zz) + q * 90, .35) + Matrix.Rotation(R(xo(zz) + q * 90), 3, 'Z') @ Vector((0, e * ww, 0)) for zz in Z_ for e in (-1, 1)]; L.raw(V_, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], 0); z += h
        D.thay('net_men_xanh' + (f'.{q:03d}' if q else ''), L, song, goc=60)
    for q, z0 in enumerate((35, 93, 164, 238, 314, 365)):   # vành ôm: máng trắng, lõi sáng, tám ngàm bấu vào thân
        rr = r_(z0) * 1.075 + .8; w = max(.9, rr * .055); L = Luoi(); L.lathe([(rr - w, -w * 1.5), (rr + w * .5, -w * 1.5), (rr + w, -w), (rr + w, -w * .42), (rr + w * .45, -w * .34), (rr + w * .45, w * .34), (rr + w, w * .42), (rr + w, w), (rr + w * .5, w * 1.5), (rr - w, w * 1.5), (rr - w, -w * 1.5)], (0, 0, z0), 'Z', 72, 0); L.lathe([(rr + w * .46, -w * .33), (rr + w * .62, 0), (rr + w * .46, w * .33)], (0, 0, z0), 'Z', 72, 1)
        for a in range(8): M = Matrix.Rotation(R(a * 45 + xo(z0) + 22), 3, 'Z'); L.box(M @ Vector((rr + w * .35, 0, z0)), (w * 2.1, w * 1.7, w * 4.6), w * .28, 2, M, 2); L.box(M @ Vector((rr + w * 1.42, 0, z0)), (w * .12, w * .7, w * 2.4), w * .04, 1, M, 3)
        D.thay('dai_sang_tinh' + (f'.{q:03d}' if q else ''), L, B['trang'], song, B['lot'], B['den'], goc=34)
    def de(tren):   # chân đế: vành bậc và tám vuốt chống cắm xuống đất
        L = Luoi(); L.lathe([(31.6, 0), (32, 1.0), (31.6, 2.4), (30.2, 3.0), (30.0, 5.2), (28.6, 6.2), (28.2, 9.6), (27.0, 11.2), (24.6, 12.0)], (0, 0, 0), 'Z', 96, 0); L.ring((0, 0, 4.2), 30.2, .42, 'Z', 96, 6, 2)
        for i in range(8):
            M = Matrix.Rotation(R(i * 45 + 22.5), 3, 'Z'); P_ = [(23.5, 11.7), (27.5, 10.8), (30.6, 6.4), (31.9, 1.6), (31.95, -5.0 if not tren else .0)]
            for (x0, z0), (x1, z1), w0, w1 in zip(P_, P_[1:], (4.6, 5.4, 5.0, 4.0), (5.4, 5.0, 4.0, 3.0)):
                V_ = [M @ Vector((x + dx, e * w / 2, z + dz)) for x, z, w in ((x0, z0, w0), (x1, z1, w1)) for dx, dz, e in ((-1.4, -.6, -1), (.05, .28, -1), (.05, .28, 1), (-1.4, -.6, 1))]; L.raw(V_, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)], 3 if i % 2 else 0)
            L.box(M @ Vector((29.4, 0, 9.3)), (1.6, 1.5, .9), .2, 1, M @ Matrix.Rotation(R(48), 3, 'Y'), 2)
        [L.box(Matrix.Rotation(R(i * 7.5), 3, 'Z') @ Vector((28.42, 0, 7.9)), (.5, 2.2, 1.5), .15, 1, Matrix.Rotation(R(i * 7.5), 3, 'Z'), 1) for i in range(48) if i % 6 not in (2, 3, 4)]; return L
    D.thay('de_trung_bay_hu_cau', de(True), *vat, goc=32)
    dat = D.vl('021', .4, .1, 0, .03, 5) if False else D.paint((.115, .098, .080), (.16, .14, .115), rough=.92, ban=.6, xuoc=0, gi=0, tl=.05, seed=6, ten='dat_nut', coat=0); bang = D.paint((.55, .72, .82), (.72, .84, .90), rough=.16, ban=.10, xuoc=.25, gi=0, tl=.04, seed=7, ten='bang', coat=.4); bun = D.paint((.060, .090, .078), (.095, .12, .095), rough=.95, ban=.6, xuoc=0, gi=0, tl=.05, seed=8, ten='bun_bien', coat=0); reu = D.paint((.045, .105, .055), (.09, .15, .06), rough=.85, ban=.4, xuoc=0, gi=0, tl=.1, seed=9, ten='rong_reu', coat=0)
    def phien(L, r0, r1, so, cao, nghieng, k=0, seed=1):   # phiến vỡ bị cọc đẩy trồi quanh chân
        g = random.Random(seed)
        for i in range(so):
            a = 360 / so * (i + g.uniform(-.35, .35)); r = g.uniform(r0, r1) if i % 3 else r0 + g.uniform(0, 3); w, d, h = g.uniform(5, 12) * (1.25 - (r - r0) / (r1 - r0 + 1) * .7), g.uniform(4, 9), g.uniform(.5, 1) * cao; M = Matrix.Rotation(R(a), 3, 'Z') @ Matrix.Rotation(R(-g.uniform(*nghieng) * (1.2 - .8 * (r - r0) / (r1 - r0 + 1))), 3, 'Y') @ Matrix.Rotation(R(g.uniform(-14, 14)), 3, 'X'); n = g.choice((5, 6, 7)); P_ = [(math.cos(math.tau * q / n + g.uniform(-.25, .25)) * d * g.uniform(.45, .62), math.sin(math.tau * q / n + g.uniform(-.2, .2)) * w * g.uniform(.45, .62)) for q in range(n)]; c = Matrix.Rotation(R(a), 3, 'Z') @ Vector((r, 0, h * .12)); V_ = [c + M @ Vector((x * (1.06 if e < 0 else .93), y * (1.06 if e < 0 else .93), e * h / 2)) for e in (-1, 1) for x, y in P_]; L.raw(V_, [tuple(range(n))[::-1], tuple(n + q for q in range(n))] + [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)], k)
        return L
    L = phien(Luoi(), 34, 66, 46, 4.2, (10, 34), 0, 11); [L.ell((math.cos(R(a)) * r, math.sin(R(a)) * r, .2), (q, q * .8, q * .7), (0, 0, a), 0, 8, 6) for a, r, q in ((rnd.uniform(0, 360), rnd.uniform(34, 95), rnd.uniform(.8, 3.0)) for _ in range(70))]; D.them('dat_trao', L, dat, goc=24, cha='asset_root')
    # bản trong băng và dưới nước dùng chung lưới thân, chỉ khác chân cọc
    def L_0(): q = Luoi(); q.box((0, 0, 1), (1, 1, 1)); return q
    for pre in ('bang_', 'duoi_nuoc_'):
        for o in [o for o in D.v1 if o.name[8:].startswith(pre) and o.type != 'EMPTY']:
            goc_ = o.name[8 + len(pre):]
            if goc_.startswith('de_'): D.thay(o.name, de(False), *vat, goc=32); continue
            src = next((x for x in D.v1 + D.new if x.name == f'MAY-080_{goc_}_luoi_v2'), None) or D.o(goc_)
            if o.type == 'MESH': o.data = src.data; [o.modifiers.remove(q) for q in list(o.modifiers)]; D.done.add(o.name)
            else: x = D.thay(o.name, L_0(), B['trang']); x.data = src.data
    L = phien(Luoi(), 33, 58, 30, 7.0, (24, 62), 0, 21); g = random.Random(5)
    for i in range(54):   # gai băng mọc chếch quanh chân, cao dần sát thân
        a, r = g.uniform(0, 360), g.uniform(27, 47); h = (54 - r) * g.uniform(.45, 1.25) + 3; M = Matrix.Rotation(R(a), 3, 'Z') @ Matrix.Rotation(R(g.uniform(4, 34)), 3, 'Y'); w = h * g.uniform(.07, .12) + .5; L.raw([Matrix.Rotation(R(a), 3, 'Z') @ Vector((r, 0, -1)) + M @ Vector((x * w, y * w, z * h)) for z, k_ in ((0, 1.), (.72, .72)) for x, y in [(math.cos(math.tau * q / 6) * k_, math.sin(math.tau * q / 6) * k_) for q in range(6)]] + [Matrix.Rotation(R(a), 3, 'Z') @ Vector((r, 0, -1)) + M @ Vector((.1 * w, 0, h))], [(q, (q + 1) % 6, 6 + (q + 1) % 6, 6 + q) for q in range(6)] + [(6 + q, 6 + (q + 1) % 6, 12) for q in range(6)], 0)
    D.them('bang_gai', L, bang, goc=20, cha='moc_bang'); L = Luoi(); na = 96; Rr = [24, 30, 36, 48, 70, 104]; V_ = []
    for j, r in enumerate(Rr): V_ += [Vector((math.cos(math.tau * i / na) * r, math.sin(math.tau * i / na) * r, (7.5, 6.6, 4.4, 2.4, .9, -1.2)[j] * (1 + .22 * math.sin(i * .39 + j) + .12 * math.sin(i * 1.1 + 2 * j)))) for i in range(na)]
    L.raw(V_, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(5) for i in range(na)], 0); phien(L, 40, 72, 18, 2.6, (4, 20), 0, 31); g = random.Random(9)
    for i in range(130):   # rong biển thành cụm, lá dài lượn theo dòng nước
        a, r = g.uniform(0, 360), g.uniform(33, 78); h = g.uniform(5, 15); c = Matrix.Rotation(R(a), 3, 'Z') @ Vector((r, 0, .4)); ph_ = g.uniform(0, 6); w = g.uniform(.35, .7); b = R(g.uniform(0, 180)); u = Vector((math.cos(b), math.sin(b), 0)); Q = [c + Vector((h * .30 * t * t + .5 * math.sin(ph_ + t * 7) * t, .4 * math.cos(ph_ + t * 5) * t, h * t)) for t in [q / 8 for q in range(9)]]; L.raw([p + u * e * w * (1 - .9 * (i_ / 8) ** 2) for i_, p in enumerate(Q) for e in (-1, 1)], [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(8)], 1)
    D.them('duoi_nuoc_day', L, bun, reu, goc=40, cha='moc_duoi_nuoc')
    for q, o in enumerate(D.nhom('mau_nha_so_sanh')):   # nhà ba tầng làm thước đo
        c, lo, hi = D.bb(o); L = Luoi(); w, d, h = hi - lo; L.box((c.x, c.y, h * .48), (w, d, h * .96), .10, 1, None, 0); L.box((c.x, c.y, h * .98), (w + .5, d + .5, .32), .05, 1, None, 1); [[L.box((c.x + e * (w / 2 + .02), c.y - d * .36 + d * .24 * i, 1.6 + 2.5 * t), (.10, 1.3, 1.35), .02, 1, None, 2 if (i + t + q) % 3 else 3) for i in range(4)] for e in (-1, 1) for t in range(3)]; [[L.box((c.x - w * .30 + w * .30 * i, c.y + e * (d / 2 + .02), 1.6 + 2.5 * t), (1.3, .10, 1.35), .02, 1, None, 2 if (i + t) % 3 else 3) for i in range(3)] for e in (-1, 1) for t in range(3)]; D.thay(o.name, L, D.tron('tuong', (.34, .31, .27), .85), D.tron('mai', (.13, .12, .115), .8), D.tron('cua_toi', (.02, .025, .03), .2), vl_sang(D, 'cua_am', (1.0, .62, .26), 3.0), goc=30)
    nhom_ = lambda o: 'bang' if o.name[8:].startswith('bang_') else 'nuoc' if o.name[8:].startswith('duoi_nuoc_') else 'can'
    TR = dict(can=((.50, .34, .24), (.30, .36, .44), (1.0, .80, .60), 3.2), bang=((.58, .68, .78), (.24, .38, .56), (.92, .96, 1.0), 2.0), nuoc=((.020, .085, .105), (.050, .20, .23), (.35, .80, .85), 1.5))
    def mo_xa(m, col, xa):   # hoà vật ở xa vào màu chân trời, thay cho khối sương nặng
        n_, k_ = m.node_tree.nodes, m.node_tree.links; o = next(n for n in n_ if n.type == 'OUTPUT_MATERIAL'); sh = o.inputs[0].links[0].from_socket; e = n_.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = .8; c = n_.new('ShaderNodeCameraData'); q = n_.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs['From Min'].default_value = xa * .10; q.inputs['From Max'].default_value = xa; x = n_.new('ShaderNodeMixShader'); k_.new(c.outputs['View Distance'], q.inputs['Value']); k_.new(q.outputs[0], x.inputs[0]); k_.new(sh, x.inputs[1]); k_.new(e.outputs[0], x.inputs[2]); k_.new(x.outputs[0], o.inputs[0]); return m
    def nen(D_, S_, san):   # sân chụp: đồng bằng đất, băng, đáy nước; trời theo bản
        for k, m in (('can', D.paint((.12, .105, .088), (.17, .15, .125), rough=.95, ban=.6, xuoc=0, gi=0, tl=.01, seed=16, ten='nen_dat', coat=0)), ('bang', D.paint((.30, .40, .48), (.42, .52, .60), rough=.5, ban=.2, xuoc=0, gi=0, tl=.01, seed=17, ten='nen_bang', coat=.1)), ('nuoc', D.paint((.055, .085, .075), (.09, .115, .09), rough=.97, ban=.6, xuoc=0, gi=0, tl=.01, seed=18, ten='nen_bun', coat=0))): L = Luoi(); L.lathe([(0, -.4), (9000, -.4)], (0, 0, 0), 'Z', 64, 0); o = bpy.data.objects.new(f'MAY-080_nen_{k}', D._mesh(f'nen_{k}', L, [mo_xa(m, TR[k][0], dict(can=2600, bang=2200, nuoc=420)[k])])); S_.col.objects.link(o); o['nen_ban'] = k
        for o in S_.col.objects:
            if 'phong_nen' in o.name: o.hide_render = True
        L = Luoi(); g = random.Random(3)
        for i in range(-30, 31):
            for j in range(-30, 31):   # phố ô bàn cờ, thưa quanh cọc
                x, y = i * 46 + g.uniform(-5, 5), j * 46 + g.uniform(-5, 5); r = math.hypot(x, y)
                if r < 130 or r > 1400 or g.random() < .30 or i % 5 == 0 or j % 6 == 0: continue
                for q in range(g.choice((1, 2))): h = g.choice((7, 9, 11, 14, 19, 27, 44)) * (1.3 if r > 600 else .9); L.box((x + q * 17 - 6, y + g.uniform(-8, 8), h / 2), (g.uniform(12, 17), g.uniform(13, 26), h), .2, 1, None, 0 if g.random() < .75 else 1); L.box((x + q * 17 - 6 + g.uniform(-3, 3), y, h + 1), (5, 5, 2.4), .1, 1, None, 1)
        o = bpy.data.objects.new('MAY-080_nen_nha', D._mesh('nen_nha', L, [mo_xa(D.tron(t, c, .9), TR['can'][0], 2600) for t, c in (('nha_xa', (.105, .098, .092)), ('nha_xa_2', (.15, .115, .085)))])); S_.col.objects.link(o); o['nen_ban'] = 'can'
        W = bpy.data.worlds.new('MAY-080_troi'); W.use_nodes = True; D.sc.world = W; n_ = W.node_tree.nodes; k_ = W.node_tree.links; t_ = n_.new('ShaderNodeTexCoord'); x_ = n_.new('ShaderNodeSeparateXYZ'); r2 = n_.new('ShaderNodeValToRGB'); r2.name = 'dai_troi'; k_.new(t_.outputs['Generated'], x_.inputs[0]); k_.new(x_.outputs['Z'], r2.inputs[0]); k_.new(r2.outputs[0], n_['Background'].inputs[0]); n_['Background'].inputs[1].default_value = .8
        sun = bpy.data.objects.new('MAY-080_nen_nang', bpy.data.lights.new('nang', 'SUN')); S_.col.objects.link(sun); sun.rotation_euler = (R(58), 0, R(-52)); sun.data.angle = R(2); sun.parent = san
    def truoc(n, q):
        k = {'goc-03.png': 'bang', 'goc-04.png': 'nuoc'}.get(n, 'can')
        for o in D.v1 + D.new: o.hide_render = False
        for t, cl in tap.items(): cl.hide_render = t != k
        for o in D.v1 + D.new:
            if 'mau_nha' in o.name: o.hide_render = k != 'can'
        for o in bpy.data.objects:
            if 'nen_ban' in o: o.hide_render = o['nen_ban'] != k
        a, b, c, e = TR[k]; W = D.sc.world.node_tree.nodes['dai_troi'].color_ramp; W.elements[0].color = (*a, 1); W.elements[1].color = (*b, 1); W.elements[0].position, W.elements[1].position = .0, .50; s_ = bpy.data.objects['MAY-080_nen_nang'].data; s_.color, s_.energy = c, e
        if n == 'can-canh.png': q.data.lens = 24; q.location = Vector((58, -76, 2.6)); q.rotation_euler = (Vector((0, 0, 62)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.data.clip_start = .1; q.data.clip_end = 30000
        if n == 'goc-04.png': q.data.lens = 21; q.location = Vector((-92, -118, 9)); q.rotation_euler = (Vector((4, 0, 48)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.data.clip_end = 30000
        if n == 'goc-03.png': q.data.lens = 21; q.location = Vector((98, -118, 7)); q.rotation_euler = (Vector((0, 0, 50)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.data.clip_end = 30000
    tap = dict(can=D.col, bang=bpy.data.collections['MAY-080_bang'], nuoc=bpy.data.collections['MAY-080_duoi_nuoc'])
    for o in D.v1 + D.new:   # mỗi bản nằm trọn trong collection của nó, bật tắt bằng một nút
        k = nhom_(o)
        if o.type != 'EMPTY' and k != 'can': o.hide_render = True
        if k != 'can' and o.name not in tap[k].objects: [c.objects.unlink(o) for c in list(o.users_collection)]; tap[k].objects.link(o)
    D.xoay('vanh_tren', (0, 0, 314), 'Z', [D.o('dai_sang_tinh.004'), D.o('dai_sang_tinh.005')], lambda t: 90 * t); return dict(goc=((-30, 3), (40, 14), (-20, 3), (20, 3)), phong=1.04, khung=24, cao_clip=5, canh_nen=nen, truoc=truoc, note='Ba bản trong một file, chung lưới thân: trên cạn (mặc định), moc_bang (trong băng), moc_duoi_nuoc (dưới nước). goc-03 là bản băng, goc-04 là bản dưới nước. Trời, đất, nhà xa chỉ thuộc cảnh chụp thử.')
