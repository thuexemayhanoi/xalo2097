"""DAOCU-071..080: la bàn, bản đồ, sổ, dây thừng, ba lô (cặp mới/cũ); đèn, biển, rào, dải phân cách đường phố 2097."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix, noise
from lo_001 import arc, smooth
from lo_011 import ngoac
from lo_051 import cap, mop, hop_tron, tr, nhua_trong
from lo_061 import nhuom, nhom, hai_chu

def d071(D):  # la bàn: vỏ đồng sơn, vành khía xoay, mặt số chia độ, kim đỏ trắng nổi, kính vòm, nắp lật có khe ngắm, khoen
    vo = [D.paint((.10, .13, .075), (.19, .22, .14), lot=(.42, .30, .13), ban=.08, xuoc=.15, gi=.02, ten='son_reu_moi'), D.paint((.10, .115, .07), (.20, .205, .14), lot=(.42, .30, .13), ban=.6, xuoc=.75, gi=.25, rough=.6, coat=0, ten='son_reu_cu')]; dong = [D.vl('009', .1, .15, .02), D.vl('009', .5, .4, .4)]; mat = [D.paint((.66, .63, .54), ban=.04, xuoc=.02, gi=0, rough=.6, ten='mat_so_moi'), D.paint((.55, .47, .32), ban=.5, xuoc=.2, gi=.1, rough=.8, coat=0, ten='mat_so_cu')]; muc = D.tron('muc', (.02, .022, .025), .6); do = D.tron('kim_do', (.55, .025, .015), .35); tr_ = D.tron('kim_trang', (.75, .74, .70), .35); kinh = [nhua_trong(D, 'kinh_moi', (.98, .99, .99), .01, 1), nhua_trong(D, 'kinh_cu', (.90, .88, .80), .10, 1)]; da = D.tron('da_quang', (.45, .80, .30), .5, 0, .5)
    def f(x0, cu, n):
        c = (x0, 0, 0); L = Luoi().lathe([(0, .002), (.066, .002), (.074, 0), (.079, .004), (.0805, .012), (.0805, .040), (.0785, .046), (.0785, .056), (.0700, .058), (.0680, .054), (.0680, .044), (0, .044)], c, 'Z', 56); [L.box((x0 + .0805 * math.cos(R(a)), .0805 * math.sin(R(a)), .026), (.003, .005, .022), .001, 1, (0, 0, a)) for a in range(0, 360, 12) if not 70 < a < 110]; D.thay(ngoac(D, 'vo_la_ban', n), L, vo[n])
        L = Luoi().lathe([(.0600, .0560), (.0690, .0565), (.0725, .059), (.0725, .066), (.0690, .069), (.0620, .069), (.0605, .066), (.0600, .056)], c, 'Z', 56, 0); [L.box((x0 + .0725 * math.cos(R(a)), .0725 * math.sin(R(a)), .0625), (.0026, .0030, .0070), 0, 1, (0, 0, a), 0) for a in range(0, 360, 9)]; L.lathe([(0, .0480), (.0605, .0480)], c, 'Z', 48, 1); D.thay(ngoac(D, 'mat_la_ban', n), L, dong[n], mat[n])
        G = nhom(D, 'vach_la_ban', n)
        for j, nm in enumerate(G):
            a = 360 * j / len(G); L = Luoi()
            for q in range(5): b = R(a + q * 360 / len(G) / 5); ln = .0085 if q == 0 else .0045; L.box((x0 + (.0590 - ln / 2) * math.cos(b), (.0590 - ln / 2) * math.sin(b), .04825), (ln, .0010 if q == 0 else .0005, .0002), 0, 1, (0, 0, math.degrees(b)))
            D.thay(nm, L, muc)
        L = Luoi(); [L.text(t, .0135, (x0 + .0400 * math.sin(R(a)), .0400 * math.cos(R(a)), .0483), (0, 0, -a), 0 if t != 'B' else 1, .0001, min_=1) for t, a in (('B', 0), ('Đ', 90), ('N', 180), ('T', 270))]; [L.text(str(a // 10), .0062, (x0 + .0480 * math.sin(R(a)), .0480 * math.cos(R(a)), .0483), (0, 0, -a), 0, .0001, min_=1) for a in range(30, 360, 30) if a % 90]; [L.prism([(0, .030), (.0030, .006), (0, 0), (-.0030, .006)] if a % 90 == 0 else [(0, .020), (.0022, .005), (0, 0), (-.0022, .005)], .0002, (x0, 0, .0483), (0, 0, a), 0, 0) for a in range(0, 360, 45)]; D.them(f'chu_so_{n}', L, muc, do)
        a = 24 if n == 0 else -38; L = Luoi(); [L.prism([(-.0058, 0), (0, .046 * s), (.0058, 0)][:: s], .0012, (x0, 0, .0545), (0, 0, a), .0002, k) for s, k in ((1, 0), (-1, 1))]; L.lathe([(.0050, .0535), (.0050, .0560), (.0028, .0590), (0, .0595)], c, 'Z', 18, 2); L.v = [Vector(v) for v in L.v]; D.thay(ngoac(D, 'kim_minh_hoa', n), L, do, tr_, dong[n]); L = Luoi().lathe([(.0610, .0640), (.045, .0680), (.025, .0700), (0, .0705)], c, 'Z', 44); D.them(f'kinh_vom_{n}', L, kinh[n], goc=60)
        T = Matrix.Rotation(R(-68 if n == 0 else -76), 3, 'X'); q = Luoi().vanh((0, .072, 0), lambda a: .0220, lambda a: .0740, .0050, .0012, 52); q.box((0, .072, 0), (.0010, .046, .0014), 0, 1, None, 1); [q.box((e * .030, .0, 0), (.016, .010, .0075), .002, 1, None, 0) for e in (-1, 1)]; [q.box((0, .072 + e * .058, .003), (.007, .014, .0010), .0003, 1, None, 2) for e in (-1, 1)]; L = Luoi().nhap(q, None, T.inverted(), (x0, .078, .062)); D.them(f'nap_lat_{n}', L, vo[n], muc, da); L = Luoi(); [L.box((x0 + e * .030, .079, .050), (.010, .010, .020), .002, 1) for e in (-1, 1)]; L.cyl((x0, .080, .0610), .0035, .078, 'X', 12, .0006); D.thay(ngoac(D, 'quai_nguon_noi_bo', n), L, dong[n])
        L = Luoi().lathe([(.006, 0), (.008, .003), (.008, .010), (.004, .013)], (x0, -.079, .026), (0, -1, 0), 16); L.ring((x0, -.104, .016), .0165, .0020, (0, .45, 1), 26, 7); D.them(f'khoen_{n}', L, dong[n]); D.done |= set()
    cap(D, .099, f); return dict(goc=(-22, 34), can=((-.099, -.005, .055), .30, -16, 44), note='Thêm nắp lật có khe ngắm nên cao hơn V1')

def d072(D):  # bản đồ giấy gấp: nếp gấp gợn, khối phố, sông, tuyến đường, vòng khoanh, la bàn nhỏ; bản cũ ngả vàng, rách mép, dán băng
    giay = [D.paint((.66, .62, .50), (.70, .66, .55), ban=.10, xuoc=.02, gi=0, rough=.85, coat=0, ten='giay_moi'), D.paint((.54, .43, .25), (.62, .52, .34), ban=.55, xuoc=.15, gi=.10, rough=.92, coat=0, ten='giay_cu')]; xanh = [D.tron('song', (.18, .38, .46), .8), D.tron('song_cu', (.20, .33, .33), .9)]; den = [D.tron('pho', (.30, .30, .27), .85), D.tron('pho_cu', (.27, .22, .15), .9)]; do = [D.tron('khoanh', (.60, .06, .03), .7), D.tron('khoanh_cu', (.48, .08, .04), .8)]; vang = D.vl('005', .2, .2, 0); bang = nhua_trong(D, 'bang_keo', (.86, .74, .46), .35, .55); la = [D.tron('cay', (.36, .46, .28), .85), D.tron('cay_cu', (.36, .37, .20), .9)]
    def f(x0, cu, n):
        rnd = random.Random(72 + n); amp = .010 if n == 0 else .021; W, H = .150, .144
        def z(x, y): t = (y + H) / (2 * H) * 4; k = abs((t % 2) - 1); s = (x + W) / (2 * W) * 3; q = abs((s % 2) - 1); return .0035 + amp * k + amp * .35 * q + .0020 * noise.noise(Vector((x * 14, y * 14, n * 5))) + (.026 * max(0, (x - .09) / .06) ** 2 * max(0, (y - .05) / .09) if cu else 0)
        P = lambda x, y, o: Vector((x0 + x, y, z(x, y) + o)); G = nhom(D, 'to_gap', n)
        for j, nm in enumerate(G):
            y0 = -H + 2 * H * j / 4; y1 = y0 + H / 2
            def th(u, v):
                x = -W + 2 * W * u; y = y0 + (y1 - y0) * v
                if cu: e = .006 * abs(noise.noise(Vector((y * 60, 3, n)))) + (.014 * math.exp(-((y - .012) / .006) ** 2)); x = max(-W + e, min(W - e * .8, x)); y = max(-H + .005 * abs(noise.noise(Vector((x * 50, 7, n)))), y)
                return P(x, y, 0)
            D.thay(nm, Luoi().grid(36, 9, th), giay[n], goc=60)
        def net(Q, w, o): L_ = Luoi(); Q = [Vector((*q, 0)) for q in Q]; R_ = []; [R_.extend([a.lerp(b, i / max(1, int((b - a).length / .012))) for i in range(max(1, int((b - a).length / .012)))]) for a, b in zip(Q, Q[1:])]; R_.append(Q[-1]); V = []; [V.extend([P(p.x - d.y * w, p.y + d.x * w, o), P(p.x + d.y * w, p.y - d.x * w, o)]) for i, p in enumerate(R_) for d in ((R_[min(i + 1, len(R_) - 1)] - R_[max(i - 1, 0)]).normalized(),)]; return L_.raw(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(R_) - 1)])
        for nm, (y, a, w, m) in zip(nhom(D, 'duong_hu_cau', n), ((-.075, .020, .0050, 0), (-.035, -.012, .0012, 1), (.010, .008, .0012, 1), (.052, .014, .0012, 1))): D.thay(nm, net([(-W + .012 + (2 * W - .024) * i / 14, y + a * math.sin(i * .55 + y * 30)) for i in range(15)], w, .0004), (xanh if m == 0 else den)[n], goc=60)
        L = Luoi()
        for i in range(-4, 5):
            for j in range(-3, 5):
                x, y = i * .030 + .003 * (j % 2), j * .0265 - .006
                if abs(y - (-.075 + .020 * math.sin((x + W) / (2 * W) * 14 * .55 - 2.2))) < .016 or rnd.random() < .16: continue
                w, h = rnd.uniform(.006, .011), rnd.uniform(.005, .0090); k = 1 if rnd.random() < .14 else 0; q = [(x - w, y - h), (x + w, y - h), (x + w, y + h * (.4 if rnd.random() < .3 else 1)), (x - w, y + h)]; L.raw([P(a, b, .00035) for a, b in q], [(0, 1, 2, 3)], k)
        D.them(f'khoi_pho_{n}', L, den[n], la[n], goc=60); L = net([(-.12, -.105), (-.055, -.100), (-.05, -.02), (.02, -.012), (.03, .035), (.095, .045)], .0011, .0008); Q = Vector((.095, .045)); q = net([(Q.x + .013 * math.cos(a / 14 * math.tau * 1.04), Q.y + .011 * math.sin(a / 14 * math.tau * 1.04)) for a in range(15)], .0010, .0009); L.nhap(q); [L.nhap(net([(Q.x - .006 * s, Q.y - .006), (Q.x + .006 * s, Q.y + .006)], .0010, .0010)) for s in (-1, 1)]; D.them(f'tuyen_{n}', L, do[n], goc=60)
        for j, nm in enumerate(nhom(D, 'moc_quan_sat', n)): lo, hi = D.dims([bpy.data.objects[nm]]); x, y = (lo.x + hi.x) / 2 - x0, (lo.y + hi.y) / 2; L = Luoi().lathe([(0, .0042), (.0040, .0040), (.0050, .0026), (.0050, 0)], P(x, y, .0004), 'Z', 14); D.thay(nm, L, vang)
        q = Luoi().text('KHU SỐ 9', .0210, (0, .122, 0), (0, 0, 0), 0, .0001).text('TỶ LỆ 1 : 9000', .0062, (.105, -.132, 0), (0, 0, 0), 0, .0001, min_=1); L = Luoi().raw([P(v.x, v.y, .0007) for v in q.v], q.f); [L.nhap(net([(a, b), (c, d)], .0006, .0006)) for (a, b), (c, d) in (((-.143, -.139), (.143, -.139)), ((.143, -.139), (.143, .139)), ((.143, .139), (-.143, .139)), ((-.143, .139), (-.143, -.139)))]; D.thay(ngoac(D, 'chu_ban_do', n), L, D.tron('muc', (.03, .03, .035), .8), goc=60)
        if cu: L = Luoi().grid(8, 3, lambda u, v: P(.075 + .045 * u, .004 + .014 * v + .006 * u, .0011)); D.them('bang_keo', L, bang, goc=60)
    cap(D, .291, f); return dict(goc=(-16, 42), can=((-.27, .02, .01), .32, -14, 52))

def d073(D):  # sổ kho: bìa vải bọc góc da, gáy tròn có gân, ruột giấy nhiều tập, dây đánh dấu, tem; bản cũ quăn góc, ố, kẹp bút chì
    bia = [nhuom(D, '049', (.10, .20, .18), 'bia_xanh_moi', 3.0, .08, .08, tl=.6), nhuom(D, '049', (.30, .085, .065), 'bia_do_cu', 2.8, .6, .7, tl=.6, seed=4)]; da = [D.vl('051', .15, .15, 0), D.vl('051', .6, .7, 0, 1, 3)]; giay = [D.paint((.64, .59, .46), (.68, .63, .51), ban=.10, xuoc=0, gi=0, rough=.9, coat=0, ten='ruot_moi'), D.paint((.50, .41, .26), (.58, .49, .34), ban=.55, xuoc=0, gi=.05, rough=.95, coat=0, ten='ruot_cu')]; tem = [D.tron('tem', (.62, .57, .44), .8), D.paint((.50, .42, .28), ban=.6, xuoc=.4, gi=0, rough=.9, coat=0, ten='tem_cu')]; muc = D.tron('muc', (.03, .032, .035), .75); ruy = D.tron('day_danh_dau', (.45, .05, .03), .8); chi = D.paint((.50, .30, .05), ban=.3, xuoc=.3, gi=0, rough=.5, ten='vo_but_chi'); go = D.tron('go_but', (.50, .35, .20), .8); vang = D.vl('009', .3, .3, .1); ke = [D.tron('ke', (.45, .40, .30), .95), D.tron('ke_cu', (.36, .27, .16), .95)]
    def f(x0, cu, n):
        rnd = random.Random(73 + n); cong = lambda x, y, z: Vector((x, y, z + (.013 * max(0, (x - x0 - .060) / .042) ** 2 * max(0, (-y - .070) / .061) ** 1.5 if cu else 0)))
        for nm, z in zip(nhom(D, 'bia', n), (.0022, .0705)): L = Luoi(); L.grid(14, 16, lambda u, v: cong(x0 - .090 + .192 * u, -.131 + .262 * v, z + .0022)); L.grid(14, 16, lambda u, v: cong(x0 - .090 + .192 * u, -.131 + .262 * v, z - .0022)); L.tube([cong(x0 - .090 + .192 * i / 8, -.131, z) for i in range(9)] + [cong(x0 + .102, -.131 + .262 * i / 10, z) for i in range(1, 11)] + [cong(x0 + .102 - .192 * i / 8, .131, z) for i in range(1, 9)], .0023, 7); [L.raw([cong(x0 + a, b, z + s * .0029) for a, b in q], [(0, 1, 2)], 1) for s in (-1, 1) for q in (((.066, -.1335), (.1045, -.1335), (.1045, -.095)), ((.066, .1335), (.1045, .1335), (.1045, .095)))]; D.thay(nm, L, bia[n], da[n], goc=60)
        L = Luoi().prism([(x, z) for x, z in arc(0, .0363, .0385, 90, 270, 14)] + [(z_[0], z_[1]) for z_ in arc(0, .0363, .0345, 270, 90, 14)], .262, (x0 - .088, 0, 0), (90, 0, 0), .001); L.v = [Vector((x0 - .088 + (v.x - x0 + .088) * .42, v.y, v.z)) for v in L.v]; [L.tube([Vector((x0 - .088 + .0385 * .42 * math.cos(R(a)), y, .0363 + .0385 * math.sin(R(a)))) for a in range(100, 261, 16)], .0022, 7) for y in (-.095, -.040, .040, .095)]; D.thay(ngoac(D, 'gay_so', n), L, da[n])
        def ruot(u, v, a): pass
        L = Luoi(); X0, X1, Y0, Y1 = x0 - .088, x0 + .0935, -.1225, .1225
        def mep(i): return .0010 * math.sin(i * 2.1) + rnd.uniform(-1, 1) * (.0016 if cu else .0004)
        Z = [.0046 + .0637 * i / 26 for i in range(27)]; V = []; [V.extend([(X0, Y0 + m, z), (X1 + m2, Y0 + m, z), (X1 + m2, Y1 - m, z), (X0, Y1 - m, z)]) for z in Z for m, m2 in ((mep(z * 900), mep(z * 700)),)]; L.raw([cong(*v) for v in V], [(4 * i + a, 4 * i + (a + 1) % 4, 4 * i + 4 + (a + 1) % 4, 4 * i + 4 + a) for i in range(26) for a in range(4)] + [(0, 1, 2, 3), tuple(4 * 26 + a for a in range(4))]); D.thay(ngoac(D, 'ruot_so', n), L, giay[n], goc=20)
        for nm in nhom(D, 'nep_giay', n): lo, hi = D.dims([bpy.data.objects[nm]]); z = (lo.z + hi.z) / 2; w = rnd.uniform(-.0016, .0010) if cu else rnd.uniform(-.0006, .0004); L = Luoi().box((x0 + .003, -.1226 + w, z), (.180, .0012, .0007), 0); L.box((X1 + .0004 + w, 0, z), (.0012, .243, .0007), 0); D.thay(nm, L, ke[n])
        L = Luoi().grid(6, 3, lambda u, v: cong(x0 - .069 + .138 * u, .029 + .064 * v, .0733)); D.thay(ngoac(D, 'the_tieu_de', n), L, tem[n]); L = Luoi().text('SỔ KHO', .0285, (x0, .0690, .0738), (0, 0, 0), 0, .0001).text('SỐ 9 · QUYỂN 14' if n == 0 else 'SỐ 9 · QUYỂN 2', .0088, (x0, .0430, .0738), (0, 0, 0), 0, .0001, min_=1); [L.box((x0, y, .0736), (.128, .0008, .0002), 0) for y in (.0330, .0890)]; D.thay(ngoac(D, 'bia_chu', n), L, muc)
        L = Luoi().tube(smooth([(x0 + .02, .118, .069), (x0 + .022, -.10, .070), (x0 + .024, -.128, .066), (x0 + .030, -.142, .030), (x0 + .034, -.160, .0030), (x0 + .050, -.190, .0025)], 3), .0014, 5); D.them(f'day_danh_dau_{n}', L, ruy)
        if cu:
            a, b = Vector((x0 + .062, -.108, .0790)), Vector((x0 + .080, .012, .0790)); d = (b - a).normalized(); ax = tuple(d); L = Luoi().lathe([(.0038, .020), (.0038, .104)], a, ax, 6, 0); L.lathe([(.0004, .0045), (.0036, .0195), (.0038, .021)], a, ax, 12, 1); L.lathe([(0, 0), (.0008, .0045)], a, ax, 8, 2); L.lathe([(.0041, .102), (.0041, .113)], a, ax, 14, 3); L.lathe([(.0038, .112), (.0038, .119), (.0030, .1215), (0, .1215)], a, ax, 14, 4); D.thay('dau_muc', L, chi, go, muc, vang, ruy); L = Luoi()
            for i in range(3): r_ = .017 + .0045 * i; L.vanh((x0 - .045, -.075, .07335 + .0001 * i), lambda a: r_ - .0012, lambda a: r_ + .0006 * math.sin(a * 5 + i), .0002, 0, 30) if i == 1 else None
            D.them('vet_coc', L, D.tron('vet_ca_phe', (.10, .045, .02), .7))
    cap(D, .166, f); return dict(goc=(-26, 32), can=((.166, -.03, .06), .36, -22, 34))

def bao_day(P, r, n):
    """Vòng đai căng quanh một bó dây: bao lồi các tâm sợi, nới ra r, chia đều n điểm."""
    P = sorted(set((round(x, 5), round(z, 5)) for x, z in P)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); H = []
    for Q in (P, P[::-1]):
        h = []
        for p in Q:
            while len(h) > 1 and cr(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        H += h[:-1]
    def sp(a): d = (math.cos(a), math.sin(a)); q = max(H, key=lambda p: p[0] * d[0] + p[1] * d[1]); return (q[0] + d[0] * r, q[1] + d[1] * r)
    V = [sp(math.tau * i / 720) for i in range(720)]; D_ = [0]
    for a, b in zip(V, V[1:] + V[:1]): D_.append(D_[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    K, j = [], 0
    for i in range(n):
        t = D_[-1] * i / n
        while D_[j + 1] < t: j += 1
        a, b = V[j], V[(j + 1) % 720]; w = (t - D_[j]) / max(1e-9, D_[j + 1] - D_[j]); K.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
    return K
def d074(D):  # dây thừng cuộn: ba tao xoắn thật, bốn vòng chồng, đai vải buộc, đầu quấn chỉ; bản cũ xơ tua, bẩn
    soi = [D.paint((.46, .34, .19), (.56, .44, .27), ban=.12, xuoc=.05, gi=0, rough=.95, coat=0, ten='soi_moi'), D.paint((.32, .22, .12), (.42, .31, .19), ban=.6, xuoc=.1, gi=.1, rough=.97, coat=0, ten='soi_cu')]; dai = [nhuom(D, '049', (.10, .22, .20), 'dai_moi', 3.0, .1, .1), nhuom(D, '049', (.20, .20, .13), 'dai_cu', 2.8, .6, .6)]; chi = D.tron('chi_quan', (.62, .55, .40), .9); den = D.vl('019', .3, .3, 0)
    def f(x0, cu, n):
        rnd = random.Random(74 + n); r0 = .0125; T = 5 if False else 4; N = 30; ph = [rnd.uniform(0, 6) for _ in range(6)]
        def duong(t):
            a = t * math.tau; k = t; kd = .85 - .85 * math.cos(k * 1.9); rx = .285 - .030 * kd - .012 * k + .006 * math.sin(a * 1.3 + ph[0]); ry = .215 - .022 * kd - .010 * k + .006 * math.sin(a * 1.7 + ph[1]); z = .0155 + .0068 * k + .0040 * math.sin(a * .73 + ph[2])
            return Vector((x0 + rx * math.cos(a), ry * math.sin(a) + .01, max(.0145, z)))
        P = [duong(T * i / (T * N)) for i in range(T * N + 1)]; e = P[-1]; d = (P[-1] - P[-2]).normalized(); P += [e + d * .05 * i + Vector((-.02 * i * i * .3, 0, -.004 * i)) for i in range(1, 4)]; P = [Vector((p.x, p.y, max(.0145, p.z))) for p in P]; m = len(P); S = [[], [], []]; tw = 0
        for i, p in enumerate(P):
            t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 0, 1))).normalized(); w = u.cross(t); tw = i * 1.02
            for s in range(3): an = tw + s * math.tau / 3; S[s].append(p + (u * math.cos(an) + w * math.sin(an)) * r0 * .52)
        G = nhom(D, 'tao_thung_soi', n)
        for nm, q in zip(G, S): L = Luoi().tube(q, r0 * .60, 7); L.v = [Vector(v) for v in L.v]; D.thay(nm, L, soi[n], goc=80)
        for nm in nhom(D, 'dai_vai', n): lo, hi = D.dims([bpy.data.objects[nm]]); c = (lo + hi) / 2; e = -1 if c.x < x0 else 1; A_ = [q for s_ in S for q in s_ if (q.x - x0) * e > 0 and abs(q.y - .01) < .030]; vo = bao_day([(q.x, q.z) for q in A_], .0105, 32); L = Luoi().grid(32, 3, lambda u, v: (lambda w: Vector((w[0], .01 + (v - .5) * .042 + .003 * math.sin(u * math.tau * 2), max(.0008, w[1]))))(vo[int(round(u * 32)) % 32]), closeu=True); ti = max(range(32), key=lambda i: vo[i][1]); X, zt = vo[ti]; L.box((X, .01, zt + .0030), (.030, .050, .0060), .002, 1, None, 1); L.box((X + e * .020, .012, zt + .0015), (.045, .036, .0020), .0008, 1, (0, e * 10, 0), 0); D.thay(nm, L, dai[n], den)
        L = Luoi(); p = P[-1]; d = (P[-1] - P[-2]).normalized(); q = P[-3]; L.lathe([(.0125, 0), (.0150, .002), (.0150, .030), (.0125, .032)], q, tuple((P[-1] - q).normalized()), 16, 1); [L.ring(tuple(q + (P[-1] - q).normalized() * (.004 + .0040 * i)), .0152, .0014, tuple((P[-1] - q).normalized()), 16, 5, 1) for i in range(7)]
        for i in range(46 if cu else 20): a = rnd.uniform(0, math.tau); r_ = rnd.uniform(0, .010); u = d.cross(Vector((0, 0, 1))); b = p + u * math.cos(a) * r_ + Vector((0, 0, math.sin(a) * r_)); ln = rnd.uniform(.02, .055) if cu else rnd.uniform(.006, .014); g = b + d * ln + u * math.cos(a) * ln * .55 + Vector((0, 0, math.sin(a) * ln * .4 - ln * .25)); g.z = max(.0015, g.z); L.tube([b, b.lerp(g, .5) + Vector((0, 0, .003)), g], .0008, 3, 0)
        D.thay(ngoac(D, 'dau_nut', n), L, soi[n], chi, goc=80)
        if cu:
            L = Luoi(); 
            for i in range(120): j = rnd.randrange(6, m - 6); p = S[rnd.randrange(3)][j]; d_ = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.1, 1))).normalized(); L.tube([p + d_ * .006, p + d_ * .013, p + d_ * .019 + Vector((rnd.uniform(-.006, .006), rnd.uniform(-.006, .006), -.003))], .0006, 3)
            L.v = [Vector((v.x, v.y, max(.0006, v.z))) for v in L.v]; D.them('xo_tua', L, soi[1], goc=80)
    cap(D, .546, f); return dict(goc=(-20, 32), can=((-.546, -.18, .03), .30, -16, 26))

def d075(D):  # ba lô vải: thân phồng có nếp, nắp đậy, túi trước có khóa kéo, túi hông, dây đai và khóa nhựa, quai đệm, đệm lót treo dưới
    vai = [nhuom(D, '049', (.085, .165, .145), 'vai_moi', 3.0, .08, .10), nhuom(D, '049', (.23, .195, .125), 'vai_cu', 2.8, .62, .65, seed=4)]; phu = [nhuom(D, '049', (.055, .105, .095), 'vai_dam_moi', 3.0, .08, .1), nhuom(D, '049', (.145, .125, .085), 'vai_dam_cu', 2.8, .62, .65, seed=7)]; den = [D.vl('019', .1, .1, 0), D.vl('019', .6, .6, 0)]; day = [D.vl('049', .2, .2, 0, .5), D.vl('049', .6, .5, 0, .5)]; kl = [D.vl('008', .1, .15, .02), D.vl('002', .5, .5, .4)]; da = D.vl('051', .4, .5, 0); va = nhuom(D, '050', (.36, .12, .05), 'mieng_va', 2.6, .5, .5); cam = nhuom(D, '052', (.52, .20, .06), 'cuon_dem', 2.8, .3, .3)
    def f(x0, cu, n):
        s_ = 1.25 if cu else 1.0
        def khoi(w, d, z0, z1, cx, cy, p=2.8, no=0, tz=.10, ng=0.0):
            """Khối vải phồng: siêu elip, thuôn hai đầu, có nếp."""
            def th(u, v):
                a = u * math.tau; c, s = math.cos(a), math.sin(a); k = (abs(c) ** p + abs(s) ** p) ** (-1 / p); e = min(1, v / tz, (1 - v) / tz); e = math.sin(e * math.pi / 2) ** .55; bu = .0045 * s_ * noise.noise(Vector((c * 2.4 + no, s * 2.4, v * 5))) + .0026 * s_ * noise.noise(Vector((c * 6 + no, s * 6, v * 13))) + .0020 * s_ * math.sin(v * 26 + c * 2.5 + no) * (1 - v); pf = 1 + .05 * math.sin(v * math.pi)
                return Vector((cx + c * k * (w * pf + bu) * (.35 + .65 * e), cy + s * k * (d * pf + bu) * (.35 + .65 * e) + ng * v, z0 + (z1 - z0) * v))
            return th
        T = khoi(.172, .098, .010, .560, x0, 0, 3.2, n * 5); L = Luoi().grid(34, 26, T, closeu=True); [L.raw([T(i / 34, v) for i in range(34)], [tuple(range(34))]) for v in (0, 1)]; D.thay(ngoac(D, 'than_balo', n), L, vai[n], goc=80)
        N = khoi(.180, .112, .500, .606, x0, -.004, 3.0, 9 + n, .42); L = Luoi().grid(32, 9, N, closeu=True); L.raw([N(i / 32, 1) for i in range(32)], [tuple(range(32))]); L.tube([N(i / 32, .02) + Vector((0, 0, .001)) for i in range(32)], .0045, 5, 1, closed=True); D.them(f'nap_{n}', L, phu[n], day[n], goc=80)
        T2 = khoi(.142, .036, .082, .330, x0, -.112, 3.0, 3 + n, .16); L = Luoi().grid(28, 14, T2, closeu=True); [L.raw([T2(i / 28, v) for i in range(28)], [tuple(range(28))]) for v in (0, 1)]; D.thay(ngoac(D, 'tui_phu', n), L, phu[n], goc=80)
        for nm, e in zip(nhom(D, 'tui_hong', n), (-1, 1)): T3 = khoi(.029, .072, .072, .300, x0 + e * .182, -.008, 2.8, 5 + e + n, .16); L = Luoi().grid(18, 11, T3, closeu=True); L.raw([T3(i / 18, 0) for i in range(18)], [tuple(range(18))]); L.tube([T3(i / 18, .93) for i in range(18)], .0042, 4, 1, closed=True); D.thay(nm, L, phu[n], day[n], goc=80)
        if True:  # bình nước cắm túi hông
            c = (x0 + .1795, -.008, 0); L = Luoi().lathe([(0, .10), (.026, .10), (.026, .330), (.020, .345), (.012, .350)], c, 'Z', 22, 0); L.lathe([(.0145, .346), (.0145, .368), (0, .370)], c, 'Z', 18, 1); D.them(f'binh_{n}', L, kl[n], den[n])
        for nm, e in zip(nhom(D, 'quai_deo', n), (-1, 1)):  # dải quai có đệm sau lưng
            Q = smooth([(x0 + e * .060, .092, .545), (x0 + e * .080, .150, .560), (x0 + e * .112, .205, .470), (x0 + e * .124, .215, .330), (x0 + e * .128, .165, .185), (x0 + e * .138, .112, .095), (x0 + e * .140, .074, .068)], 3); m = len(Q); L = Luoi()
            def dai_(u, v): i = v * (m - 1); j = min(int(i), m - 2); p = Q[j].lerp(Q[j + 1], i - j); t = (Q[j + 1] - Q[j]).normalized(); w = Vector((1, 0, 0)); o = t.cross(w).normalized(); a = u * math.tau; W_ = .026 if v < .62 else .012; H_ = .0085 if v < .62 else .0020; return p + w * (W_ * math.copysign(abs(math.cos(a)) ** .5, math.cos(a))) + o * (H_ * math.copysign(abs(math.sin(a)) ** .7, math.sin(a)))
            L.grid(10, 18, dai_, closeu=True, k=0); p = Q[int(m * .62)]; L.box(tuple(p), (.040, .010, .030), .003, 1, (20, 0, 0), 1); D.thay(nm, L, phu[n], den[n], goc=60)
        for nm, e in zip(nhom(D, 'khoa_nhanh', n), (-1, 1)): L = Luoi().box((x0 + e * .098, -.1585, .282), (.036, .010, .020), .003, 2, None, 0); L.box((x0 + e * .098, -.1590, .262), (.030, .008, .018), .003, 1, None, 0); L.box((x0 + e * .098, -.1650, .282), (.012, .003, .012), .001, 1, None, 0); D.thay(nm, L, den[n])
        L = Luoi(); [L.tube([(x0 + e * .098, -.1540, .150), (x0 + e * .098, -.1555, .262)], .0010, 4) for e in ()]
        for e in (-1, 1):
            Q = [(x0 + e * .098, -.108, .500), (x0 + e * .098, -.116, .440), (x0 + e * .098, -.128, .360), (x0 + e * .098, -.1535, .296), (x0 + e * .098, -.1560, .200), (x0 + e * .098, -.1545, .120)]; q = smooth(Q, 2); m_ = len(q); nn = [(lambda t: Vector((0, t.z, -t.y)).normalized())((q[min(i + 1, m_ - 1)] - q[max(i - 1, 0)])) for i in range(m_)]; L.raw([p + Vector((a, 0, 0)) + n__ * b for p, n__ in zip(q, nn) for a, b in ((-.011, -.0015), (.011, -.0015), (.011, .0015), (-.011, .0015))], [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(m_ - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(range(m_ * 4 - 4, m_ * 4))])
        D.them(f'dai_nap_{n}', L, day[n])
        K = nhom(D, 'duong_khoa', n)
        for nm, z in zip(sorted(K, key=lambda k: D.dims([bpy.data.objects[k]])[0].z), (.232, .452)):
            Tn = T2 if z < .3 else T; v = (z - .082) / .248 if z < .3 else (z - .010) / .55; P_ = [Tn(.75 + (i / 24 - .5) * .30, v) + Vector((0, -.0015, 0)) for i in range(25)]; L = Luoi().tube(P_, .0050, 5, 0); [L.box(tuple(P_[j].lerp(P_[j + 1], t) + Vector((0, -.0046, 0))), (.0032, .0022, .0052), 0, 1, None, 1) for j in range(24) for t in (0, .5)]; p = P_[4 if z < .3 else 19] + Vector((0, -.008, 0)); L.box(tuple(p), (.013, .006, .010), .002, 1, None, 1); L.box((p.x, p.y - .002, p.z - .017), (.006, .0022, .026), .0008, 1, None, 1); D.thay(nm, L, den[n], kl[n], goc=60)
        L = Luoi().tube(smooth([(x0 - .085, .04, .588), (x0 - .082, .04, .628), (x0 - .050, .04, .645), (x0 + .050, .04, .645), (x0 + .082, .04, .628), (x0 + .085, .04, .588)], 3), .0070, 8, 0); L.lathe([(.0085, -.045), (.0120, -.040), (.0120, .040), (.0085, .045)], (x0, .04, .644), 'X', 16, 1); D.thay(ngoac(D, 'quai_cam', n), L, day[n], phu[n]); L = Luoi().cyl((x0, -.045, .053), .047, .30, 'X', 26, .008, 0); [L.ring((x0 + e * .1505, -.045, .053), r_, .0020, 'X', 24, 5, 0) for e in (-1, 1) for r_ in (.012, .022, .032, .041)]; [L.ring((x0 + e * .085, -.045, .053), .049, .0045, 'X', 24, 5, 1) for e in (-1, 1)]; L.v = [Vector((v.x, v.y - .055, max(.001, v.z))) for v in L.v]; D.them(f'cuon_dem_{n}', L, cam, day[n], goc=50)
        if cu: L = Luoi().grid(6, 6, lambda u, v: T(.75 + .035 + .055 * u, .66 + .10 * v) + Vector((0, -.0025, 0))); D.them('mieng_va', L, va, goc=70)
    cap(D, .286, f); return dict(goc=(-24, 14), can=((.286, -.10, .33), .34, -20, 10))

def tru(D, L, x, y, z0, z1, r, n=24, k=0): return L.lathe([(0, z0), (r, z0), (r, z1), (r * .9, z1 + r * .3), (0, z1 + r * .35)], (x, y, 0), 'Z', n, k)
def chan_de(L, r, h, k=0, kb=1, n=36):
    """Đế gang tròn có bulông neo."""
    L.lathe([(0, 0), (r, 0), (r, .018), (r * .96, .024), (r * .55, .034), (r * .46, h * .8), (r * .42, h), (0, h)], (0, 0, 0), 'Z', n, k); [L.hexb((r * .78 * math.cos(R(a)), r * .78 * math.sin(R(a)), .024), .0115, .012, 'Z', kb) for a in (45, 135, 225, 315)]; [L.box((r * .60 * math.cos(R(a)), r * .60 * math.sin(R(a)), .045), (r * .42, .010, .050), .002, 1, (0, 0, a), k) for a in (0, 90, 180, 270)]

def d076(D):  # đèn giao thông 2097: cột tôn có cửa bảo trì, hộp đèn vành cao su, thấu kính vân, mái che, tay đỡ, nút người đi bộ, vết keo dán
    thep = D.vl('002', .5, .45, .30, 1, 2); gang = D.vl('019', .5, .5, 0); vo = D.paint((.045, .055, .058), (.10, .11, .11), ban=.55, xuoc=.55, gi=.35, ten='son_hop'); K = [D.tron(f'thau_kinh_{t}', c, .18, 0, e) for t, c, e in (('do', (.75, .02, .012), 7.0), ('vang', (.42, .20, .02), .05), ('xanh', (.02, .24, .13), .05))]; cao = D.vl('017', .4, .4, 0); chu = D.tron('chu', (.62, .59, .50), .6); vang = D.vl('005', .5, .5, .35); dan = D.paint((.58, .53, .42), ban=.6, xuoc=.5, gi=0, rough=.9, coat=0, ten='giay_dan'); sang = D.tron('nut_sang', (1, .55, .12), .4, 0, 3)
    L = Luoi().lathe([(0, .0), (.0670, .0), (.0670, .62), (.0600, .66), (.0520, .68), (.0500, 2.94), (.0420, 2.958), (0, 2.960)], (0, 0, 0), 'Z', 32, 0); L.box((0, -.0650, .42), (.070, .008, .24), .004, 2, None, 1); [L.screw((e * .026, -.0692, .42 + g * .105), .0055, .003, (0, -1, 0), 0) for e in (-1, 1) for g in (-1, 1)]; [L.vanh((0, 0, z), lambda a: .050, lambda a: .0560, .030, .002, 32, 'Z', 0) for z in (1.05, 1.32, 2.36)]; D.thay('tru_tin_hieu', L, thep, vo); L = Luoi(); chan_de(L, .168, .112, 0, 1); D.thay('de_bat', L, gang, thep)
    L = Luoi().nhap(hop_tron(.228, .200, .676, .026, 2.406, 8, .012), 0, None, (0, -.016, 0)); [L.box((e * .1155, -.016, z), (.005, .14, .008), .001, 1, None, 0) for e in (-1, 1) for z in (2.63, 2.855)]; [L.cyl((e * .118, .02, z), .010, .012, 'X', 12, .002, 1) for e in (-1, 1) for z in (2.47, 3.02)]; [L.box((0, .066, z), (.050, .050, .036), .004, 1, None, 1) for z in (2.50, 2.90)]; D.thay('cum_den', L, vo, thep)
    for i, z in enumerate((2.969, 2.744, 2.516)):
        L = Luoi().vanh((0, -.121, z), lambda a: .0800, lambda a: .0930, .016, .003, 40, 'Y', 1); L.lathe([(0, .030), (.030, .028), (.055, .021), (.074, .010), (.0815, 0)], (0, -.116, z), (0, -1, 0), 36, 0); [L.ring((0, -.1185 - .030 * (1 - (r_ / .0815) ** 2), z), r_, .0011, 'Y', 32, 4, 0) for r_ in (.020, .040, .060)]; D.thay(ngoac(D, 'kinh_tin_hieu', i), L, K[i], cao)
        def mai(u, v): a = R(-14 + 208 * u); r_ = .0955 + .004 * v; return Vector((r_ * math.cos(a), -.122 - .115 * v * (.55 + .45 * max(0, math.sin(a))), z + r_ * math.sin(a)))
        L = Luoi().grid(30, 4, mai); L.grid(30, 4, lambda u, v: mai(u, v) + Vector((math.cos(R(-14 + 208 * u)), 0, math.sin(R(-14 + 208 * u)))) * .0026); L.tube([mai(j / 30, 1) + Vector((math.cos(R(-14 + 208 * j / 30)), 0, math.sin(R(-14 + 208 * j / 30)))) * .0013 for j in range(31)], .0020, 5); D.thay(ngoac(D, 'mai_che_den', i), L, vo, goc=50)
    D.thay('mo_dun', Luoi().text('09', .030, (0, -.1172, 2.4180), (90, 0, 0), 0, .0004), chu); L = Luoi().box((0, -.070, 1.185), (.095, .050, .170), .008, 3, None, 0); L.lathe([(.024, 0), (.024, .006), (.019, .010), (0, .011)], (0, -.095, 1.160), (0, -1, 0), 28, 1); L.ring((0, -.0955, 1.160), .029, .0030, 'Y', 28, 6, 2); L.text('CHỜ', .022, (0, -.0958, 1.232), (90, 0, 0), 3, .0004, min_=1); D.them('nut_di_bo', L, vang, sang, thep, D.tron('muc', (.03, .03, .03), .7)); L = Luoi(); F = lambda u, v, z, w, h, t: Vector(((.0508) * math.sin((u - .5) * w / .05 + t), -(.0508) * math.cos((u - .5) * w / .05 + t), z + h * v)); L.grid(8, 5, lambda u, v: F(u, v, 1.62, .085, .11, .25)); L.grid(8, 5, lambda u, v: F(u, v * (1 - .3 * u), 1.76, .070, .06, -.35)); D.them('giay_dan', L, dan); L = Luoi().tube(smooth([(.045, .02, 2.36), (.075, .05, 2.33), (.085, .055, 2.42), (.055, .07, 2.50)], 3), .0075, 8); D.them('cap', L, cao)
    return dict(goc=(-28, 6), can=((0, -.09, 2.74), .30, -30, -6), phong=1.06, note='Thêm nút người đi bộ, giấy dán cũ; đèn đỏ đang sáng')

def soi(L, x, y, z, r, huong, k, rnd):
    """Vết sỏi bắn: mảng sơn bong méo lộ kim loại, nằm sát mặt biển."""
    n = 11; V = [(x, y, z)] + [(x + r * q * math.cos(t), y, z + r * q * .85 * math.sin(t)) for t, q in ((i / n * math.tau, rnd.uniform(.55, 1.25)) for i in range(n))]; L.raw(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], k)
def d077(D):  # biển chỉ đường hư cấu: hai tấm nhôm mũi tên có viền phản quang, đai kẹp, cột rỉ, tấm số trạm, lỗ đạn sỏi, vết sơn quệt
    thep = D.vl('002', .5, .45, .35, 1, 3); gang = D.vl('019', .5, .5, 0); xanh = D.paint((.018, .115, .17), (.055, .20, .26), ban=.45, xuoc=.45, gi=.22, rough=.5, coat=0, ten='xanh_bien'); trang = D.paint((.62, .62, .56), ban=.45, xuoc=.4, gi=.12, rough=.5, coat=0, ten='trang_phan_quang'); lung = D.vl('007', .5, .5, .3); do = D.paint((.36, .05, .02), ban=.4, xuoc=.5, gi=0, rough=.7, coat=0, ten='son_quet')
    L = Luoi().lathe([(0, 0), (.046, 0), (.046, 2.165), (.040, 2.178), (0, 2.180)], (0, .021, 0), 'Z', 30, 0); D.thay('tru_chi_duong', L, thep); L = Luoi(); chan_de(L, .164, .126, 0, 1); D.thay('de_chon', L, gang, thep)
    for i, (z, s) in enumerate(((1.9295, 1), (1.5675, -1))):
        w, h = .700, .155; P = [(-w, -h), (w - .13, -h), (w, 0), (w - .13, h), (-w, h)]; P = P if s > 0 else [(-x, y) for x, y in P][::-1]; q = Luoi().prism(P, .0040, (0, -.036, z), (90, 0, 0), .001, 1); g = Luoi(); X = [(x * .975, y * .90) for x, y in P]; Y = [(x * .955, y * .82) for x, y in P]; m = len(P); g.raw([(x, -.0390, z + y) for x, y in X] + [(x, -.0390, z + y) for x, y in Y], [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)], 2); g.raw([(x, -.0386, z + y) for x, y in P], [tuple(range(m))], 0)
        L = Luoi().nhap(q, 1); L.nhap(g); zb = lambda e: z + (.114 if e > 0 else -.098); [L.box((0, -.0225, zb(e)), (1.05, .018, .036), .004, 1, None, 1) for e in (-1, 1)]; [L.vanh((0, .021, zb(e)), lambda a: .046, lambda a: .0520, .030, .002, 28, 'Z', 3) for e in (-1, 1)]; [L.hexb((e * .062, -.0395, zb(g_)), .0085, .006, (0, -1, 0), 3) for e in (-1, 1) for g_ in (-1, 1)]; rnd = random.Random(77 + i)
        for _ in range(3 if i else 2): a, b = rnd.uniform(-.55, .45), rnd.uniform(-.10, .10); soi(L, a, -.0388, z + b, rnd.uniform(.006, .011), 1, 3, rnd)
        D.thay(ngoac(D, 'bien_hu_cau', i), L, xanh, lung, trang, thep); q = Luoi().text(('KHO SỐ 9', 'CỬA TÂY')[i], .124, (-.075 * s, -.0400, z - .014), (90, 0, 0), 0, .0003, min_=6); L = Luoi().nhap(q); ax = .485 * s; L.raw([(ax + a * s, -.0400, z + b) for a, b in ((-.105, -.015), (.02, -.015), (.02, -.052), (.085, 0), (.02, .052), (.02, .015), (-.105, .015))], [tuple(range(7))]); D.thay(ngoac(D, 'chu_dan', i), L, trang)
    L = Luoi().box((0, -.0285, 1.294), (.300, .003, .136), .004, 1); [L.vanh((0, .021, 1.294 + e * .03), lambda a: .046, lambda a: .0510, .016, .001, 28, 'Z') for e in (-1, 1)]; D.them('tam_so_tram', L, lung); D.thay('so_tram', Luoi().text('2097', .104, (0, -.0312, 1.294), (90, 0, 0), 0, .0003, min_=6), gang); L = Luoi(); rnd = random.Random(771)
    for x0, dai, rong, z0 in ((-.33, .17, .011, 1.505), (-.30, .23, .016, 1.488), (-.34, .20, .013, 1.470), (-.27, .11, .008, 1.455)):   # vệt tay quệt sơn: bốn ngón, đầu đậm, đuôi xước nhạt
        n = 18; T_ = [(x0 + dai * k / n, z0 + .030 * (k / n) ** 1.6 + .0015 * math.sin(k * 1.9 + x0 * 90), rong * (.55 + .45 * math.sin(min(1, k / 4) * math.pi / 2)) * (1 - (k / n) ** 2.2) * rnd.uniform(.72, 1.12) + .0006) for k in range(n + 1)]; L.raw([(x, -.0393, z + e * w / 2) for x, z, w in T_ for e in (-1, 1)], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)])
    D.them('vet_son_quet', L, do)
    return dict(goc=(-22, 7), can=((-.1, -.05, 1.76), .36, -14, 4), note='Địa danh trên biển là hư cấu theo thế giới phim')

def d078(D):  # biển tốc độ: mặt nhôm dập viền, số in, nan đỡ, đai kẹp, cột, vết sỏi bắn, tem bảo trì
    thep = D.vl('002', .5, .45, .35, 1, 5); gang = D.vl('019', .5, .5, 0); do = D.paint((.42, .025, .015), (.50, .12, .08), ban=.4, xuoc=.45, gi=.25, rough=.5, coat=0, ten='do_vien'); trang = D.paint((.64, .63, .57), (.60, .56, .46), ban=.45, xuoc=.4, gi=.20, rough=.5, coat=0, ten='trang_mat'); lung = D.vl('007', .5, .5, .3); den = D.paint((.025, .026, .028), (.07, .07, .07), ban=.3, xuoc=.4, gi=.1, rough=.6, coat=0, ten='den_so'); vang = D.vl('005', .15, .25, 0)
    L = Luoi().lathe([(0, 0), (.0455, 0), (.0455, 2.225), (.040, 2.238), (0, 2.240)], (0, 0, 0), 'Z', 30); D.thay('tru_bien', L, thep); L = Luoi(); chan_de(L, .142, .108, 0, 1); D.thay('de_bien', L, gang, thep); z = 2.070; O = (0, -.060, z); ax = (0, -1, 0); cg = lambda v: Vector((v.x, v.y + .022 * max(0, (v.x * .7 - (v.z - z) * .7 - .16) / .14) ** 2, v.z))
    L = Luoi().lathe([(.250, .0060), (.3080, .0060), (.3140, .0040), (.3155, -.002), (.3155, -.012), (.3120, -.014), (.3080, -.006), (.250, -.006)], O, ax, 64, 0); L.lathe([(0, -.0062), (.310, -.0062)], O, ax, 48, 1); [L.box((0, -.046, z + e * .13), (.50, .016, .032), .003, 1, None, 1) for e in (-1, 1)]; [L.vanh((0, 0, z + e * .13), lambda a: .0455, lambda a: .0510, .030, .002, 28, 'Z', 2) for e in (-1, 1)]; [L.hexb((e * .058, -.036, z + g * .13), .0085, .008, (0, 1, 0), 2) for e in (-1, 1) for g in (-1, 1)]; L.v = [cg(v) for v in L.v]; D.thay('vien_han_che', L, do, lung, thep)
    L = Luoi().lathe([(0, .0064), (.200, .0064), (.2520, .0064), (.2540, .0056)], O, ax, 64, 0); rnd = random.Random(78); [soi(L, O[0] + r_ * math.cos(a), O[1] - .0067, O[2] + r_ * math.sin(a), rnd.uniform(.006, .011), 1, 1, rnd) for r_, a in ((.19, .7), (.21, 2.4), (.16, 3.9), (.23, 5.4))]; L.v = [cg(v) for v in L.v]; D.thay('mat_trang', L, trang, thep); D.thay('so_toc_do', Luoi().text('40', .270, (0, -.0668, z + .034), (90, 0, 0), 0, .0003, min_=14), den); D.thay('don_vi', Luoi().text('km/h', .068, (0, -.0668, z - .128), (90, 0, 0), 0, .0003, min_=1), den)
    L = Luoi().box((0, -.0465, 1.36), (.096, .003, .060), .003, 1, None, 0); D.them('tem_bao_tri', L, vang); D.them('chu_tem', Luoi().text('SỐ 9 · 2097', .0145, (0, -.0484, 1.36), (90, 0, 0), 0, .0002, min_=1), den); return dict(goc=(-24, 6), can=((0, -.06, 2.05), .27, -20, 2))

def d079(D):  # rào chắn: chân đế cao su có tay xách, cột thép lỗ chốt, thanh ngang sọc phản quang, bảng số, đèn cảnh báo chớp
    cao = D.vl('018', .6, .5, 0); thep = D.vl('002', .45, .45, .35, 1, 6); vang = D.vl('005', .5, .55, .40); den = D.paint((.025, .026, .028), (.07, .07, .07), ban=.45, xuoc=.55, gi=.30, rough=.55, coat=0, ten='soc_den'); chu = D.paint((.60, .57, .47), ban=.4, xuoc=.5, gi=.1, rough=.6, coat=0, ten='chu'); sang = D.tron('den_sang', (1, .42, .05), .3, 0, 14); kinh = nhua_trong(D, 'chup_den', (1, .66, .25), .15, .9); nhua = D.vl('019', .5, .5, 0)
    for n, e in enumerate((-1, 1)):
        x = e * .61; L = Luoi().prism([(-.115, -.26), (.115, -.26), (.125, -.24), (.125, .24), (.115, .26), (-.115, .26), (-.125, .24), (-.125, -.24)], .045, (x, 0, .0225), None, .010, 0, 2); L.box((x, 0, .070), (.150, .240, .060), .018, 3); [L.box((x + .018 * i, g * .20, .0465), (.008, .080, .006), .002, 1) for i in range(-4, 5) for g in (-1, 1)]; L.box((x, 0, .100), (.110, .110, .030), .006, 2); D.thay(ngoac(D, 'chan_de', n), L, cao)
        L = Luoi().lathe([(0, .055), (.036, .055), (.036, .930), (.0405, .934), (.0405, .952), (.030, .963), (0, .965)], (x, 0, 0), 'Z', 28, 0); [L.cyl((x, -.0365, .16 + .07 * i), .0075, .0025, 'Y', 14, .0004, 1) for i in range(11) if not any(abs(.16 + .07 * i - q) < .13 for q in (.41, .78))]; D.thay(ngoac(D, 'tru_rao', n), L, thep, nhua)
    for n, z in enumerate((.410, .7795)):
        L = Luoi().box((0, -.050, z), (1.44, .046, .206), .014, 3, None, 0); [L.box((0, -.0735, z + e * .090), (1.40, .004, .012), .002, 1, None, 0) for e in (-1, 1)]; [L.vanh((e * .61, 0, z), lambda a: .0365, lambda a: .0450, .060, .003, 26, 'Z', 1) for e in (-1, 1)]; [L.hexb((e * .61 + g * .030, -.0745, z), .0095, .008, (0, -1, 0), 1) for e in (-1, 1) for g in (-1, 1)]; mop(L, [((.30 if n else -.25, -.07, z + .09), .06, .016, (0, .8, -.5))]); D.thay(ngoac(D, 'tam_rao', n), L, vang, thep)
    for j, o in enumerate(sorted((o for o in D.v1 if 'vet_phan_quang' in o.name), key=lambda o: o.name)): lo, hi = D.dims([o]); c = (lo + hi) / 2; y = -.0742; h = .083; L = Luoi().raw([(c.x - .068, y, c.z - h), (c.x - .002, y, c.z - h), (c.x + .068, y, c.z + h), (c.x + .002, y, c.z + h)], [(0, 1, 2, 3)]); D.thay(o.name, L, den)
    L = Luoi().box((0, -.0865, .594), (.330, .010, .172), .006, 2, None, 0); [L.hexb((e * .148, -.0920, .594 + g * .068), .0065, .005, (0, -1, 0), 1) for e in (-1, 1) for g in (-1, 1)]; [L.box((e * .10, -.078, .594), (.030, .010, .22), .002, 1, None, 1) for e in (-1, 1)]; D.thay('tam_so_rao', L, den, thep); L = Luoi().text('SỐ 9', .088, (0, -.0922, .612), (90, 0, 0), 0, .0004).text('CẤM VÀO', .026, (0, -.0922, .547), (90, 0, 0), 0, .0004, min_=1); D.thay('nhan_rao', L, chu)
    for n, e in enumerate((-1, 1)): c = (e * .61, 0, 0); L = Luoi().cyl((c[0], 0, .985), .042, .044, 'Z', 26, .006, 0); L.box((c[0], 0, .966), (.05, .05, .01), .002, 1, None, 0); D.them(f'de_den_{n}', L, nhua); L = Luoi().lathe([(.040, 1.006), (.040, 1.030), (.034, 1.056), (.018, 1.070), (0, 1.073)], c, 'Z', 28); [L.box((c[0] + .0395 * math.cos(R(a)), .0395 * math.sin(R(a)), 1.020), (.002, .003, .026), 0, 1, (0, 0, a)) for a in range(0, 360, 24)]; D.them(f'chup_den_{n}', L, kinh); D.them(f'bong_den_{n}', Luoi().lathe([(0, 1.008), (.015, 1.008), (.017, 1.030), (.010, 1.046), (0, 1.049)], c, 'Z', 18), sang if n == 0 else nhua)
    return dict(goc=(-26, 16), can=((-.30, -.08, .62), .36, -22, 12), note='Thêm hai đèn cảnh báo trên đầu cột')

def d080(D):  # dải phân cách bê tông: hình thang chân loe, rãnh nâng, móc thép nối, mép sứt lộ cốt thép, vệt lốp, rêu ẩm chân, tấm phản quang
    bt = D.vl('028', .55, .4, .2, 1, 2); am = D.vl('029', .7, .4, .3); sat = D.vl('003', .5, .4, .8); vang = D.vl('005', .5, .5, .3); pq = D.tron('phan_quang', (.95, .42, .05), .22, 0, .06); lop = D.tron('vet_lop', (.125, .118, .110), .95); son = D.paint((.50, .42, .10), ban=.5, xuoc=.6, gi=0, rough=.85, coat=0, ten='son_so'); W = .930
    H = [(0, .298), (.075, .298), (.255, .178), (.620, .118), (.665, .110), (.680, .095)]
    def be(z): i = next(i for i in range(len(H) - 1) if H[i][0] <= z <= H[i + 1][0]); t = (z - H[i][0]) / (H[i + 1][0] - H[i][0]); return H[i][1] + (H[i + 1][1] - H[i][1]) * t
    SU = [(Vector((-.93, -.11, .66)), .095), (Vector((.62, -.11, .675)), .070), (Vector((.93, -.27, .10)), .085), (Vector((-.35, -.298, .02)), .060), (Vector((.10, .11, .675)), .05)]
    def sut(p):
        for c, r_ in SU:
            d = (p - c); l = d.length; rr = r_ * (1 + .45 * noise.noise(p * 26 + c * 7) + .2 * noise.noise(p * 70))
            if l < rr: p = p + Vector((-c.x * .3 if abs(c.x) > .8 else 0, -c.y * 1.6, -(c.z - .3) * .9)).normalized() * ((rr - l) * .74 + .016 * abs(noise.noise(p * 48)) + .010 * noise.noise(p * 95))
        return p
    L = Luoi(); nz = 26; nx = 62; Z = [.680 * (j / nz) for j in range(nz + 1)]
    for s in (-1, 1): L.grid(nx, nz, lambda u, v: sut(Vector((-W + 2 * W * u, s * (be(min(.6799, .680 * v)) + .0012 * noise.noise(Vector((u * 40, v * 14, s)))), .680 * v))), k=0)
    L.grid(nx, 5, lambda u, v: sut(Vector((-W + 2 * W * u, .095 * (2 * v - 1), .680 + .0008 * noise.noise(Vector((u * 40, v * 5, 4)))))), k=0); [L.grid(10, nz, lambda u, v: sut(Vector((e * W, be(min(.6799, .680 * v)) * (2 * u - 1), .680 * v))), k=0) for e in (-1, 1)]; L.k = [1 if any((sum((L.v[i] for i in f), Vector()) / len(f) - c).length < r_ * .92 for c, r_ in SU) else 0 for f in L.f]; D.thay('giai', L, bt, D.vl('028', .95, .1, .35, 2, 7), goc=32); L = Luoi().box((.02, 0, .6935), (.200, .110, .028), .006, 2, None, 0); L.box((-.02, 0, .7085), (.110, .092, .004), .001, 1, None, 1); [L.box((-.02 + g * .018, 0, .7108), (.0012, .090, .0008), 0, 1, None, 0) for g in (-2, -1, 0, 1, 2)]; L.cyl((.085, 0, .716), .020, .018, 'Z', 24, .004, 2); D.them('den_canh_bao', L, D.vl('019', .5, .5, 0), D.tron('pin_troi', (.010, .018, .045), .18), D.tron('den_ho_phach', (1, .36, .04), .3, 0, 5))
    L = Luoi()
    for c, r_, q in ((SU[0][0], .09, 1), (SU[1][0], .06, 0)): [L.tube(smooth([(c.x - (.0 if q else .10), -.082 + .018 * j, .632 - .02 * j), (c.x + .03 + .02 * j, -.092 - .004 * j, .640 - .02 * j), (c.x + .12, -.080 + .02 * j, .628 - .02 * j)], 2), .0060, 8) for j in range(2)]
    for e in (-1, 1): L.tube(smooth([(e * .925, -.030, .50), (e * .965, -.030, .50), (e * .975, 0, .50), (e * .965, .030, .50), (e * .925, .030, .50)], 3), .0095, 9)
    D.them('cot_thep_va_moc', L, sat); L = Luoi(); [L.tube(smooth([(x - .045, 0, .672), (x - .045, 0, .705), (x - .02, 0, .722), (x + .02, 0, .722), (x + .045, 0, .705), (x + .045, 0, .672)], 3), .0085, 9) for x in (-.45, .45)]; D.them('quai_cau', L, sat)
    for n, x in enumerate((-.60, 0, .60)):
        y = -be(.52); t = math.degrees(math.atan2(.06, .365)); q = Luoi().box((0, 0, 0), (.165, .012, .098), .004, 2, None, 0); q.box((0, -.0062, 0), (.145, .004, .078), .001, 1, None, 1); [q.tube([(-.064 + .016 * i, -.0088, -.036), (-.064 + .016 * i, -.0088, .036)], .0017, 5, 1) for i in range(9)]; q.box((0, -.0094, 0), (.148, .0030, .0050), .0008, 1, None, 0); D.thay(ngoac(D, 'phan_quang', n), Luoi().nhap(q, None, Matrix.Rotation(R(-t), 3, 'X'), (x, y - .006, .5195)), vang, pq)
    L = Luoi(); rnd = random.Random(80)
    for a, b, z0, h, dz in ((-.78, -.18, .10, .060, .10), (-.05, .42, .16, .045, .06), (.30, .85, .075, .062, .03)):   # vệt cao su: nhiều sọc mảnh đứt quãng, thưa dần về hai đầu
        for q in range(6):
            x = a + rnd.uniform(0, .16); zq = (q / 5 - .5) * h
            while x < b - .02:
                w = rnd.uniform(.07, .26); m_ = math.sin(math.pi * (x - a) / (b - a)); x1 = min(b, x + w)
                if rnd.random() < .45 + .50 * m_: L.grid(7, 1, lambda u, v: (lambda X, z: Vector((X, -be(z) - .0015, z)))(x + (x1 - x) * u, z0 + dz * ((x + (x1 - x) * u) - a) / (b - a) + zq * (.35 + .65 * m_) + (v - .5) * .0062 * (.10 + .90 * math.sin(math.pi * u) ** .7) + .0012 * noise.noise(Vector((x * 9 + u, q, a)))))
                x = x1 + rnd.uniform(.003, .020)
    D.them('vet_lop', L, lop, goc=60); q = Luoi().text('SỐ 9 · 14', .105, (0, 0, 0), (0, 0, 0), 0, .0001); L = Luoi().raw([(v.x + .30, -be(.385 + v.y) - .0014, .385 + v.y) for v in q.v], q.f); D.them('chu_phun', L, son)
    return dict(goc=(-28, 16), can=((-.62, -.18, .48), .34, -26, 14))
