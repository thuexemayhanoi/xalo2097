"""CANH-008: cầu cạn dài 300 m đang sập trong trận động đất. Mỗi nhịp chia sẵn bốn mảnh, giữ nguyên object V1 để mô phỏng tiếp."""
from khu_032 import *
from khu_007 import gan_luoi
from bien_ca import vl_san_be_tong
from phe_lieu import vl_phe
from bang import _N

def mat_cat():
    """Mặt cắt dầm hộp: vòng ngoài và vòng rỗng bên trong, cùng số điểm (y, z)."""
    A = [(-8.7, .675), (8.7, .675), (8.7, .42), (5.3, .14), (4.4, -.675), (-4.4, -.675), (-5.3, .14), (-8.7, .42)]; B = [(-4.9, .40), (4.9, .40), (4.85, .33), (4.72, .10), (4.05, -.45), (-4.05, -.45), (-4.72, .10), (-4.85, .33)]; S = (22, 1, 5, 3, 12, 3, 5, 1); f = lambda P: [(P[i][0] + (P[(i + 1) % 8][0] - P[i][0]) * j / S[i], P[i][1] + (P[(i + 1) % 8][1] - P[i][1]) * j / S[i]) for i in range(8) for j in range(S[i])]; return f(A), f(B)
def manh_cau(seed, vo=False, dai=7.30):
    """Một mảnh nhịp cầu: dầm hộp rỗng, mặt nhựa, vạch sơn; vo = True thì hai đầu gãy nham nhở, thòi cốt thép, mặt nứt.
    k: 0 bê tông, 1 nhựa đường, 2 sơn trắng, 3 cốt thép, 4 khe nứt, 5 sơn vàng."""
    r = random.Random(seed); L = Luoi(); A, B = mat_cat(); n = len(A); h = dai / 2; lech = lambda e, y, z, s: e * (h + (.05 if not vo else -.28 + .62 * _N.noise(Vector((y * .55, z * 1.1, seed + 3 * e))) + .30 * _N.noise(Vector((y * 2.1, z * 2.6, seed + 7 * e))))) + s
    V = [Vector((lech(e, y, z, 0), y, z)) for e in (-1, 1) for P in (A, B) for y, z in P]; i_ = lambda e, p, j: (0 if e < 0 else 2 * n) + p * n + j % n; F = [(i_(-1, 0, j), i_(-1, 0, j + 1), i_(1, 0, j + 1), i_(1, 0, j)) for j in range(n)] + [(i_(-1, 1, j + 1), i_(-1, 1, j), i_(1, 1, j), i_(1, 1, j + 1)) for j in range(n)] + [(i_(-1, 0, j + 1), i_(-1, 0, j), i_(-1, 1, j), i_(-1, 1, j + 1)) for j in range(n)] + [(i_(1, 0, j), i_(1, 0, j + 1), i_(1, 1, j + 1), i_(1, 1, j)) for j in range(n)]; L.raw(V, F, 0)
    m = lambda x: h - (.02 if not vo else .62) if x > 0 else -h + (.02 if not vo else .62); L.grid(12, 24, lambda u, v: Vector((m(-1) + (m(1) - m(-1)) * u, -8.18 + 16.36 * v, .682 + (0 if not vo else .012 * _N.noise(Vector((u * 7, v * 15, seed)))))), 1); z = .697
    for y, k in ((-7.75, 2), (7.75, 2), (-.16, 5), (.16, 5)): L.raw([(m(-1), y - .075, z), (m(1), y - .075, z), (m(1), y + .075, z), (m(-1), y + .075, z)], [(0, 1, 2, 3)], k)
    for y in (-3.95, 3.95): L.raw([(-1.7, y - .075, z), (1.7, y - .075, z), (1.7, y + .075, z), (-1.7, y + .075, z)], [(0, 1, 2, 3)], 2)
    [L.box((0, e * 5.0, -.30), (dai * .97, .10, .10), 0, 1, None, 0) for e in (-1, 1)]
    if vo:
        for e in (-1, 1):
            for j in range(34):
                y = -8.4 + 16.8 * (j + .5) / 34 + r.uniform(-.1, .1); zz = r.choice((.60, .47)) if abs(y) > 4.4 or r.random() < .6 else -.60; x0 = lech(e, y, zz, 0) - e * .25; d = r.uniform(.35, 1.25); g = r.uniform(-.5, .3); L.tube([(x0, y, zz), (x0 + e * d * .5, y + r.uniform(-.05, .05), zz + g * d * .12), (x0 + e * d, y + r.uniform(-.25, .25), zz + g * d * .75)], .020, 5, 3)
        for q in range(5):
            p = Vector((r.uniform(-h, h) * .8, r.uniform(-7, 7), z + .004)); a = r.uniform(0, math.tau); w = r.uniform(.03, .07); P = [p]
            for _ in range(9): a += r.uniform(-.7, .7); P.append(P[-1] + Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.3, .6))
            P = [Vector((max(m(-1), min(m(1), t.x)), max(-8.1, min(8.1, t.y)), t.z)) for t in P]
            for i, (a_, b_) in enumerate(zip(P, P[1:])): d = b_ - a_; s_ = Vector((-d.y, d.x, 0)).normalized() if d.length > 1e-4 else Vector((0, 1, 0)); w0, w1 = w * math.sin(math.pi * i / 9), w * math.sin(math.pi * (i + 1) / 9); L.raw([a_ - s_ * w0, b_ - s_ * w1, b_ + s_ * w1, a_ + s_ * w0], [(0, 1, 2, 3)], 4)
    else: [L.box((e * (h + .005), 0, .690), (.10, 17.3, .02), 0, 1, None, 3) for e in (-1, 1)]
    return L
def lan_can(seed, cong=False):
    """Lan can bê tông chân loe, ray thép trên; toạ độ quanh tâm hộp V1."""
    r = random.Random(seed); L = Luoi().prism([(-.24, -.5), (.24, -.5), (.24, -.42), (.13, -.18), (.09, .22), (-.09, .22), (-.13, -.18), (-.24, -.42)], 7.26, (0, 0, 0), Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))), .012, 0, 1); g = lambda x: (.22 * math.exp(-((x - 1.1) / .9) ** 2) if cong else 0)
    [L.box((x, g(x), .36), (.09, .10, .32), .006, 1, None, 1) for x in (-3.2, -1.6, 0, 1.6, 3.2)]; L.tube([(x, g(x), .53 - .4 * g(x)) for x in [-3.63 + .33 * i for i in range(23)]], .055, 8, 1); [L.box((x, e * .235, -.40), (.10, .02, .10), 0, 1, None, 2) for x in (-2.4, 0, 2.4) for e in (-1, 1)]; return L
def tang_be_tong(seed, d):
    """Tảng bê tông vỡ có góc cạnh, cốt thép thò."""
    r = random.Random(seed); L = Luoi(); a, b, c = (v / 2 for v in d); L.grid(18, 10, lambda u, v: (lambda t, p: (lambda q: Vector((q.x * a, q.y * b, q.z * c)) * (1 + .22 * _N.noise(Vector((q.x * 1.6, q.y * 1.6, q.z * 1.6 + seed))) - .10 * abs(_N.noise(Vector((q.x * 5, q.y * 5, q.z * 5 + seed))))))((lambda w: w / max(abs(w.x), abs(w.y), abs(w.z)) * .78 + w * .22)(Vector((math.cos(p) * math.cos(t), math.cos(p) * math.sin(t), math.sin(p))))))(math.tau * u, math.pi * (v - .5) * .998), 0, closeu=True)
    for _ in range(9): p = Vector((r.choice((-1, 1)) * a * .8, r.uniform(-b, b) * .7, r.uniform(-c, c) * .6)); s = 1 if p.x > 0 else -1; q = p + Vector((s * r.uniform(.3, .6), r.uniform(-.1, .1), r.uniform(-.1, .2))); L.tube([p, q, q + Vector((s * r.uniform(.1, .4), r.uniform(-.3, .3), r.uniform(-.5, .2)))], .020, 5, 1)
    return L
def nguoi_xa(seed, dang):
    """Người nhìn từ xa, cao khoảng 1,7 m, mặt về -Y. k: 0 áo, 1 quần, 2 da, 3 tóc, 4 giày. dang: chay, vay, cui, dung, cong (cõng trẻ nhỏ)."""
    r = random.Random(seed); L = Luoi(); ng = {'chay': .22, 'cui': .50, 'cong': .20}.get(dang, .04); H = Vector((0, 0, .90)); S = H + Vector((0, -math.sin(ng) * .50, math.cos(ng) * .50)); f = r.choice((-1, 1)); bk = r.uniform(.8, 1.2)
    L.tube([H + Vector((0, 0, -.06)), H.lerp(S, .35), H.lerp(S, .8), S + Vector((0, 0, .05))], .150, 10, 0, rf=lambda t: .92 + .22 * math.sin(math.pi * min(1, t * .9)) - .25 * max(0, t - .85) * 4); L.ell(tuple(S + Vector((0, 0, -.02))), (.40, .22, .16), None, 0, 12, 7); hd = S + Vector((0, -math.sin(ng) * .16 - .02, .21)); L.tube([S, hd], .05, 7, 2); L.ell(tuple(hd + Vector((0, 0, .05))), (.155, .19, .225), None, 2, 12, 9); L.ell(tuple(hd + Vector((0, .016, .092))), (.182, .212, .205), None, 3, 14, 9); [L.ell(tuple(hd + Vector((e * .036, -.088, .055))), (.030, .016, .016), None, 4, 6, 5) for e in (-1, 1)]; L.ell(tuple(hd + Vector((0, -.096, .030))), (.024, .030, .040), None, 2, 7, 5); L.box(tuple(hd + Vector((0, -.088, -.012))), (.050, .010, .008), 0, 1, None, 4); [L.ell(tuple(hd + Vector((e * .080, .004, .045))), (.022, .045, .060), None, 2, 7, 5) for e in (-1, 1)]
    for s in (-1, 1):
        if dang in ('chay', 'cong'): kn, an_g = (Vector((s * .09, -.30 * bk, .56)), Vector((s * .09, -.22, .17))) if s == f else (Vector((s * .09, .06, .50)), Vector((s * .09, .44 * bk, .34)))
        elif dang == 'cui': kn, an_g = Vector((s * .12, -.24, .48)), Vector((s * .12, -.02 + .1 * s, .08))
        else: kn, an_g = Vector((s * .10, -.03, .49)), Vector((s * .12, .03 * s, .08))
        L.tube([Vector((s * .085, 0, .92)), kn, an_g], .078, 8, 1, rf=lambda t: 1.08 - .42 * t); d = (an_g - kn).normalized(); L.ell(tuple(an_g + d * .05 + Vector((0, -.06, -.01 if dang not in ('chay', 'cong') else 0))), (.10, .26, .10), None, 4, 9, 6); sh = S + Vector((s * .185, 0, 0))
        if dang == 'chay': el, ha = (sh + Vector((s * .06, .16, -.22)), sh + Vector((s * .03, -.05, -.36))) if s == f else (sh + Vector((s * .06, -.18, -.18)), sh + Vector((-s * .02, -.36, -.02)))
        elif dang == 'vay': el, ha = sh + Vector((s * .16, -.04, .20)), sh + Vector((s * (.10 if s == f else .26), -.08, .47))
        elif dang == 'cui': el, ha = sh + Vector((s * .10, -.14, .10)), sh + Vector((-s * .06, -.20, .24))
        elif dang == 'cong': el, ha = sh + Vector((s * .07, .04, -.26)), sh + Vector((s * .02, .24, -.32))
        else: el, ha = sh + Vector((s * .05, .02, -.27)), sh + Vector((s * .04, -.08, -.52))
        L.tube([sh, el, ha], .047, 7, 0, rf=lambda t: 1.1 - .35 * t); L.ell(tuple(ha), (.075, .08, .10), None, 2, 8, 6)
    if dang == 'cong': b = S + Vector((0, .20, -.08)); L.ell(tuple(b), (.26, .22, .40), None, 5, 10, 8); L.ell(tuple(b + Vector((.04, .0, .30))), (.15, .17, .19), None, 3, 10, 8); [L.tube([b + Vector((s * .10, 0, -.12)), b + Vector((s * .20, -.18, -.24)), b + Vector((s * .20, -.20, -.44))], .045, 6, 5) for s in (-1, 1)]
    return L

def c008(D):  # cầu cạn đang sập (phim 8): ba nhịp giữa gãy võng, Trâu Sắt dạng robot ghé vai đỡ nhịp giữa, hơn trăm người chạy trên hai đầu cầu, xe buýt chúi mũi ra mép gãy, bụi bê tông cuộn lên từ khe nứt
    rnd = random.Random(8); F0 = .30; Zc = 18.0; khi(D, 'pho', ((.46, -.62, -.62), (.86, -.34, -.24), (-.5, -.35, -.72)), (1, 1, 1.4), (1, 1, 1.5), .5); [setattr(o, 'hide_render', True) for o in bpy.data.objects if 'san_xam_trung_bay' in o.name]; bt = vl_san_be_tong(D, 'be_tong_cau', mau=((.150, .146, .136), (.33, .32, .295)), dau=.35, ri=.45, nut=.8); bt2 = vl_san_be_tong(D, 'be_tong_gay', mau=((.24, .232, .215), (.46, .44, .40)), dau=.1, ri=.2, nut=.4); nhua = vl_duong(D, 'nhua_cau', 'X', 3.95, 0, va=.6); trang = D.paint((.55, .54, .50), (.66, .65, .60), ban=.5, xuoc=.5, gi=0, coat=0, rough=.7, ten='son_vach', chip=-.02); vang = D.paint((.55, .33, .04), (.66, .44, .10), ban=.5, xuoc=.5, gi=0, coat=0, rough=.7, ten='son_vach_vang', chip=-.02); gi = D.vl('003', .8, .4, .5, 1.0, 9); th = D.vl('002', .6, .4, .4, 1.2, 7); den = D.tron('toi', (.012, .013, .014), .85); kem = D.vl('013', .6, .4, .4, 1.2, 7); PQ = D.sang('phan_quang', (1, .45, .10), (.8, 1.6, 2.6), (.6, .3, .1)); AM = D.sang('den_vang', (1, .66, .30), (2, 9, 14), (.5, .4, .28)); DEO = D.sang('den_do', (1, .06, .03), (4, 9, 12), (.25, .02, .01))
    # ===== mặt đất, phố hai bên, khe nứt do động đất
    KE = [Vector((-70, -46, 0)), Vector((-52, -36, 0)), Vector((-38, -30, 0)), Vector((-24, -17, 0)), Vector((-13, -10, 0)), Vector((-3, 3, 0)), Vector((4, 12, 0)), Vector((17, 20, 0)), Vector((26, 34, 0)), Vector((44, 44, 0)), Vector((58, 62, 0))]; KM = smooth(KE, 5); rong = lambda i: 2.7 * math.sin(math.pi * i / (len(KM) - 1)) ** .7 * (1 + .5 * _N.noise(Vector((i * .7, 3, 1)))) + .05
    def nen(x, y):
        i, d = min(((i, math.hypot(p.x - x, p.y - y)) for i, p in enumerate(KM)), key=lambda t: t[1]) if abs(x) < 85 and abs(y) < 80 else (0, 99); q = KM[min(i + 1, len(KM) - 1)] - KM[max(0, i - 1)]; ben = 1 if q.x * (y - KM[i].y) - q.y * (x - KM[i].x) > 0 else -1; return F0 + .03 * fbm(x, y, .2, 4, 2) + (.42 * math.exp(-d / 5.) * math.sin(math.pi * i / (len(KM) - 1)) * (1 if ben > 0 else -.35) if d < 40 else 0)
    dia_hinh(D, 'nen', nen, (1000, 1000), (240, 240), [vl_san_be_tong(D, 'san_bai', mau=((.085, .080, .072), (.190, .180, .162)), dau=.8, ri=.2, nut=1.2)], (0, 0), 2.8, thay='mat_dat'); L = Luoi(); LK = Luoi()
    for i, (a, b) in enumerate(zip(KM, KM[1:])):
        d = (b - a).normalized(); s_ = Vector((-d.y, d.x, 0)); w0, w1 = rong(i), rong(i + 1); z = max(nen(a.x, a.y), nen(b.x, b.y)) + .12; LK.raw([a - s_ * w0 * .5 + Z * z, b - s_ * w1 * .5 + Z * z, b + s_ * w1 * .5 + Z * z, a + s_ * w0 * .5 + Z * z], [(0, 1, 2, 3)])
        for e in (-1, 1):
            if rnd.random() < .52: c = (a + b) / 2 + s_ * e * (w0 * .5 + rnd.uniform(.0, 1.1)); w = rnd.uniform(.5, 1.7); L.nhap(Luoi().prism([(-w, -.6), (w * .8, -.7), (w, .3), (.2, .8), (-w * .7, .6)], .24, (0, 0, 0), None, .03, 0, 1), None, Matrix.Rotation(math.atan2(d.y, d.x) + rnd.uniform(-.6, .6), 3, 'Z') @ Matrix.Rotation(R(e * rnd.uniform(4, 34)), 3, 'X') @ Matrix.Rotation(R(rnd.uniform(-12, 12)), 3, 'Y'), Vector((c.x, c.y, nen(c.x, c.y) + .16)))
    D.them('khe_nut_dat', LK, den, goc=180); D.them('tam_san_vo', L, vl_san_be_tong(D, 'san_vo', mau=((.10, .095, .085), (.22, .21, .19)), dau=.4, ri=.2, nut=.6), goc=30); L = Luoi().grid(8, 60, lambda u, v: (lambda x, y: Vector((x, y, max(F0 + .05, nen(x, y) + .05))))(38.5 + 13 * u, -300 + 600 * v)); D.thay('duong_duoi_cau', L, vl_duong(D, 'nhua_duoi', 'Y', 3.25, 45, va=.7)); L = Luoi(); [L.raw([(45 + a, y, nen(45, y) + .075), (45 + a + .16, y, nen(45, y) + .075), (45 + a + .16, y + 3, nen(45, y + 3) + .075), (45 + a, y + 3, nen(45, y + 3) + .075)], [(0, 1, 2, 3)]) for y in range(-240, 240, 8) for a in (-3.33, -.08, 3.17)]; [L.raw([(39.4 + .95 * i, y, nen(45, y) + .08), (39.9 + .95 * i, y, nen(45, y) + .08), (39.9 + .95 * i, y + 3.2, nen(45, y) + .08), (39.4 + .95 * i, y + 3.2, nen(45, y) + .08)], [(0, 1, 2, 3)]) for i in range(12) for y in (-21.5, 15)]; D.them('vach_duong_duoi', L, trang, goc=180); MP = vl_pho(D, (.0, .24, .42)); trong = lambda x, y: abs(y) < 40 or abs(x - 45) < 22 or (y < 0 and (abs(x) < 175 and y > -175)); khu_pho(D, MP, 'pho_can', -420, 420, -400, 400, 58, 15, (9, 24), 8, trong, F0, .10); chan_troi(D, MP, 430, 800, 80, (22, 105), (10, 170), 8); chan_troi(D, MP, 440, 760, 40, (18, 70), (190, 350), 18, ten='chan_troi_nam')
    # ===== mố, trụ, xà mũ
    for o in (D.o('nen_dap_trai'), D.o('nen_dap_phai')):
        c, lo, hi = D.bb(o); s = 1 if c.x < 0 else -1; L = Luoi().prism([(-7.5, 0), (7.5, 0), (7.5, 15.4), (5.4, 15.4), (5.4, 16.6), (-7.5, 16.6)], 21, (c.x, c.y, F0), Matrix(((s, 0, 0), (0, 0, -1), (0, 1, 0))), .06, 0, 1); [L.prism([(-7.5, 0), (7.5, 0), (7.5, 16.9), (-7.5, 16.9)], .9, (c.x, c.y + e * 11.2, F0), Matrix(((s, 0, 0), (0, 0, -1), (0, 1, 0))), .05, 0, 1) for e in (-1, 1)]; [L.box((c.x + s * 7.52, y, F0 + 7.6), (.05, .05, 15.2), 0, 1, None, 1) for y in (-7, -3.5, 0, 3.5, 7)]; D.thay(o.name, L, bt, den, goc=40)
    for o in D.nhom('cot_tru'):
        c, lo, hi = D.bb(o); h = hi.z - F0; gay = h < 12; r = random.Random(int(c.x) + 300 + (c.y > 0)); L = Luoi(); sd = c.x * .3 + c.y
        def than(u, v): a = u * math.tau; z = h * v; ro = 1.15 + (.0 if abs((z + .2) % 2.45 - .2) > .04 else -.02) - (.20 * math.exp(-((z - h * .62) / .8) ** 2) * max(0, _N.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z * .8 + sd))) + .3) if gay or abs(c.x + 30) < 1 or abs(c.x - 60) < 1 else 0); z -= (.9 * abs(_N.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, sd)))) + .35 * abs(_N.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, sd))))) * (1 if gay else 0) * max(0, v - .9) * 10; return Vector((c.x + ro * math.cos(a), c.y + ro * math.sin(a), F0 + z))
        L.grid(36, 40, than, closeu=True, k=0); L.raw([than(i / 36, 1) - Z * (.12 if gay else 0) for i in range(36)], [tuple(range(36))], 2 if gay else 0); L.box((c.x, c.y, F0 + .40), (3.5, 3.5, .8), .06, 1, None, 0); [L.box((c.x, c.y + e * 1.16, F0 + 2.2), (1.0, .03, 1.2), 0, 1, None, 3) for e in (-1, 1)]
        if gay or abs(c.x) < 1 or abs(c.x - 30) < 1:
            for j in range(26): a = math.tau * j / 26; b = Vector((c.x + 1.0 * math.cos(a), c.y + 1.0 * math.sin(a), F0 + h - .9)); n_ = Vector((math.cos(a), math.sin(a), 0)); l = r.uniform(1.2, 2.6) if gay else .9; L.tube([b, b + Z * (.7 + l * .4) + n_ * .05, b + Z * (.7 + l * .75) + n_ * l * r.uniform(.05, .35), b + Z * (.7 + l * .8) + n_ * l * r.uniform(.3, .7)], .024, 5, 1)
        D.thay(o.name, L, bt, gi, bt2, D.tron('ma_tru', (.55, .33, .04), .8) if 'ma_tru' not in str(bpy.data.materials.keys()) else bpy.data.materials[f'{D.ma}_ma_tru'], goc=40)
    L0 = Luoi().prism([(-8.5, .85), (8.5, .85), (8.5, .10), (6.3, -.85), (-6.3, -.85), (-8.5, .10)], 2.5, (0, 0, 0), Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))), .05, 0, 1); [L0.box((e * .7, y, .98), (.62, .85, .26), .02, 1, None, 1) for e in (-1, 1) for y in (-4.2, 4.2)]; O = sorted(D.nhom('xa_mu'), key=lambda o: o.location.x); gan_luoi(D, O, [L0], (bt, den), 40)
    L = Luoi(); LB = Luoi()   # số trụ sơn trên thân
    for i in range(11):
        x = -150 + 30 * i; LB.text(f'TRỤ {i + 1}', .55, (x, -5.2 - 1.182, F0 + 1.98), (90, 0, 0), 0, .004, min_=4)
    D.them('so_tru', LB, den, goc=180)
    # ===== nhịp cầu: bốn mảnh mỗi nhịp, mảnh gãy ở ba nhịp giữa và mép nhịp kế bên
    O = sorted([o for o in D.v1 if o.type == 'MESH' and f'{D.ma}_nhip_' in o.name], key=lambda o: o.location.x); LA = [manh_cau(80 + j) for j in range(2)] + [manh_cau(90 + j, True) for j in range(4)]; gan_luoi(D, O, LA, (bt, nhua, trang, gi, den, vang), 40, lambda i: (i % 2) if not (15 <= i <= 28) else 2 + i % 4); O = sorted(D.nhom('lan_can'), key=lambda o: (o.location.x, o.location.y)); gan_luoi(D, O, [lan_can(1), lan_can(2), lan_can(3, True)], (bt, kem, PQ), 40, lambda i: 2 if (-46 < O[i].location.x < -30 or 60 < O[i].location.x < 72) and i % 3 == 0 else i % 2); KQ = {(o.location.x, o.location.y, o.location.z): o.rotation_euler.copy() for o in O[:0]}
    MC = sorted([o for o in D.v1 if o.type == 'MESH' and f'{D.ma}_nhip_' in o.name], key=lambda o: o.location.x)
    def tren_cau(x, y):   # điểm trên mặt cầu và góc nghiêng của mảnh tại đó
        o = min(MC, key=lambda o: abs(o.location.x - x)); M = o.matrix_world; q = M.inverted() @ Vector((x, y, M.translation.z)); p = M @ Vector((q.x, y - M.translation.y, .70)); return p, M.to_3x3()
    def dat_cau(ma, x, y, rz, dz=0., nem=(0, 0)): p, M = tren_cau(x, y); e = (M @ Matrix.Rotation(R(rz), 3, 'Z') @ Matrix.Rotation(R(nem[0]), 3, 'X') @ Matrix.Rotation(R(nem[1]), 3, 'Y')).to_euler(); return D.dat(ma, p + Vector((0, 0, dz)), rot=[math.degrees(v) for v in e])
    # ===== xe trên cầu: xe con tự lái, xe tải không cabin, xe buýt chúi mũi ra mép gãy
    X = sorted(D.nhom('xe_tren_cau'), key=lambda o: o.location.x); XE = []; an_(D, 'xe_tren_cau')
    for i, o in enumerate(X):
        x, y = o.location.x, o.location.y; hg = (90 if y < 0 else -90) + rnd.uniform(-16, 16); ma = 'MAY-022' if i % 8 == 3 and all(abs(x - a) > 11 for a, _ in XE) else 'MAY-021'
        if any(abs(x - a) < 5.6 and abs(y - b) < 2.6 for a, b in XE) or 58 < x < 74 and y < 0: continue
        XE.append((x, y)); dat_cau(ma, x, y, hg)
    [(any(abs(x - a) < 3.5 and abs(y - b) < 2.2 for a, b in XE), XE.append((x, y)))[0] or dat_cau('MAY-021', x, y, hg, 0, nem) for x, y, hg, nem in ((-37.5, -3.4, 118, (0, 0)), (-19, 3.0, 71, (0, 0)), (52, 4.4, -64, (0, 0)), (40.5, -4.6, 25, (0, 0)), (68, 5.6, -101, (0, 0)))]; D.dat('MAY-023', (63.9, -3.2, Zc + .34), rot=(-9, 0, -90)); XE += [(60 + 2 * i, -3.2) for i in range(6)]
    # ===== hơn trăm người chạy về hai đầu cầu
    DA = [nguoi_xa(300 + j, d) for j, d in enumerate(('chay', 'chay', 'chay', 'cong', 'vay', 'cui', 'dung', 'chay'))]; AO = [(.36, .10, .05), (.10, .16, .24), (.42, .40, .34), (.14, .17, .11), (.46, .28, .08), (.20, .20, .21), (.30, .16, .20), (.08, .22, .22)]; quan, da_, toc, giay = D.tron('quan', (.055, .062, .080), .9), D.tron('da_nguoi', (.38, .22, .14), .6), D.tron('toc', (.012, .010, .009), .6), D.tron('giay', (.03, .028, .026), .7); CHO = {j: [] for j in range(8)}; dem = 0; r = random.Random(88)
    for vung, n, hg in (((-134, -34), 58, 1), ((64, 134), 50, -1), ((34, 57), 12, -1), ((-27, -6), 8, 1)):
        k = 0
        while k < n:
            x, y = r.uniform(*vung), r.uniform(-7.4, 7.4)
            if (-74 < x < -57) or any(abs(x - a) < 3.1 and abs(y - b) < 1.6 for a, b in XE) or any((x - q[0][0]) ** 2 + (y - q[0][1]) ** 2 < .5 for v in CHO.values() for q in v): continue
            j = r.choice((0, 1, 2, 7, 3, 0, 1, 2, 7) if r.random() < .82 else (4, 5, 6)); p, M = tren_cau(x, y); CHO[j].append((tuple(p), (-90 if hg > 0 else 90) + r.uniform(-28, 28) + (180 if j in (4, 6) and r.random() < .5 else 0), r.uniform(.90, 1.06))); k += 1; dem += 1
    CHO = {j: [q for q in C if all((q[0][0] - a) ** 2 + (q[0][1] - b) ** 2 > .09 for a, b in ((37.2, 5.2), (-14.7, -4.8), (44.5, -2.3)))] for j, C in CHO.items()}   # bỏ ba người đứng đúng chỗ mặt cầu gãy
    for j, C in CHO.items(): C and D.nhan(f'nguoi_chay_{j + 1}', DA[j], (D.tron(f'ao_{j + 1}', AO[j], .9), quan, da_, toc, giay, D.tron(f'ao_nho_{j + 1}', AO[(j + 3) % 8], .9)), C, 60)
    # ===== Trâu Sắt ghé vai đỡ nhịp giữa; người dưới đất dắt nhau ra
    D.dat('MAY-003', (22.6, -3.4, nen(22.6, -3.4)), 16); C = [((x, y, nen(x, y)), rz, 1) for x, y, rz in ((8, -22, 200), (9.2, -23.4, 188), (30, -26, 160), (-22, -31, 214), (36.5, -19, 150))]; D.nhan('nguoi_duoi_dat', DA[0], (D.tron('ao_9', (.50, .14, .04), .9), quan, da_, toc, giay, D.tron('ao_10', (.4, .3, .1), .9)), C[:3], 60); D.nhan('nguoi_duoi_dat_2', DA[3], (D.tron('ao_11', (.12, .18, .22), .9), quan, da_, toc, giay, D.tron('ao_12', (.5, .2, .1), .9)), C[3:], 60)
    # ===== tảng vỡ, đống vụn, cột đèn, giá biển báo
    O = sorted(D.nhom('tang_vo'), key=lambda o: o.name)
    for i, o in enumerate(O): c, lo, hi = D.bb(o); d = (min(5, hi.x - lo.x), min(3.8, hi.y - lo.y), hi.z - lo.z); L = Luoi().nhap(tang_be_tong(40 + i, (d[0], d[1], max(.8, d[2] * 1.25))), None, Matrix.Rotation(R(rnd.uniform(0, 360)), 3, 'Z') @ Matrix.Rotation(R(rnd.uniform(-16, 16)), 3, 'X'), Vector((c.x, c.y, nen(c.x, c.y) + d[2] * .42))); D.thay(o.name, L, bt2, gi, goc=32)
    VUN = [tang_be_tong(140 + j, (.9, .7, .5)) for j in range(4)]; r = random.Random(89); [D.nhan(f'vun_be_tong_{j + 1}', VUN[j], (bt2, gi), [((x, y, nen(x, y) + .08), (r.uniform(0, 360), r.uniform(0, 360), r.uniform(0, 360)), r.uniform(.25, 1.3)) for x, y in [(r.gauss(13, 17), r.gauss(0, 7.5)) for _ in range(95)] if not (abs(x - 22.6) < 2.6 and abs(y + 3.4) < 2.6)], 32) for j in range(4)]
    L = Luoi(); LD = Luoi()
    for x in range(-135, 151, 30):
        for e in (-1, 1):
            if e < 0 and x % 60: continue
            if -30 < x < 62: continue
            den_cao(L, LD, (x + 7, e * 8.45, Zc + .2), 7.5, (0, -e), 0, 0)
    D.them('cot_den_cau', L, th, den, goc=40); D.them('bong_den_cau', LD, AM, goc=80); x = -47.0; L = Luoi(); LC = Luoi(); [L.box((x, e * 9.15, Zc + 3.2), (.32, .32, 7.4), .02, 1, None, 0) for e in (-1, 1)]; [L.tube([(x + a, -9.15, Zc + z), (x + a, 9.15, Zc + z)], .06, 7, 0) for a in (-.28, .28) for z in (6.0, 6.9)]; [L.tube([(x + a, -9.15 + 1.22 * i, Zc + (6.0 if i % 2 else 6.9)), (x + a, -9.15 + 1.22 * (i + 1), Zc + (6.9 if i % 2 else 6.0))], .035, 6, 0) for i in range(15) for a in (-.28, .28)]
    for y, w, T_ in ((-4.4, 6.4, (('TRUNG TÂM SỐ 9', .62, .45), ('1 200 m', .46, -.42))), (4.2, 5.2, (('LỐI XUỐNG 3', .62, .45), ('BÃI ĐỖ · CHỢ', .46, -.42)))):
        g = 7.0 if y > 0 else 0; q = Luoi().box((0, 0, 0), (w, .10, 2.3), .03, 1, None, 1); [q.text(t, s, (0, -.056, z - .16), (90, 0, 0), 2, .004, min_=6) for t, s, z in T_]; cong(L, q, T((x - .42, y, Zc + 6.4)) @ RX(0) @ Matrix.Rotation(R(g), 4, 'X') @ RZ(-90))
    D.them('gia_bien_bao', L, th, D.paint((.035, .085, .075), (.06, .13, .115), lot=(.30, .30, .28), ban=.4, xuoc=.4, gi=.15, coat=0, rough=.6, ten='son_bien'), D.tron('chu_bien', (.82, .80, .72), .7), goc=40)
    # ===== đời sống dưới gầm cầu bị bỏ lại: quán nước, xe đạp, thùng hàng, trạm xe buýt
    [D.dat(ma, (x, y, nen(x, y) + dz), rz) for ma, x, y, dz, rz in (('DAOCU-119', 1.5, -27.5, 0, 14), ('DAOCU-059', 1.3, -27.6, .76, 40), ('DAOCU-121', 1.9, -27.2, .76, 0), ('DAOCU-099', 3.6, -26.6, 0, 60), ('DAOCU-099', -1.6, -27.2, 0, 160), ('DAOCU-117', .2, -26.0, 0, 10), ('DAOCU-092', 6.2, -29.5, 0, 34), ('DAOCU-086', -2.4, -26.6, 0, 0), ('DAOCU-087', -12.5, -29.4, 0, 8), ('DAOCU-085', -17.5, -24, 0, 0), ('DAOCU-094', 34.0, -33.5, 0, 24), ('DAOCU-093', 57.5, -24.0, 0, 96), ('DAOCU-089', 36.6, -20.5, 0, 90), ('DAOCU-076', 53.6, -17.0, 0, 180), ('DAOCU-079', 41.0, -24.0, 0, 6), ('DAOCU-079', 45.2, -24.6, 0, -8), ('DAOCU-079', 49.3, -23.8, 0, 14), ('DAOCU-088', 43, -26.5, 0, 0), ('DAOCU-088', 47.4, -26.9, 0, 30), ('DAOCU-075', 4.6, -30.6, 0, 60), ('DAOCU-095', -14.0, -26.0, 0, 200), ('DAOCU-094', -19, -45, 0, 118), ('DAOCU-093', -44, -41, 0, 60), ('DAOCU-088', -26, -40, 0, 0), ('DAOCU-079', -22.5, -37.5, 0, 32))]; [dat_cau(ma, x, y, rz) for ma, x, y, rz in (('DAOCU-075', -50.4, -6.1, 30), ('DAOCU-088', -40.2, -.9, 0), ('DAOCU-088', -38.7, 1.6, 0), ('DAOCU-088', -40.6, 4.2, 0), ('DAOCU-095', -57.0, -7.0, 70), ('DAOCU-092', -54.6, 6.6, 20))]
    # ===== bụi bê tông, đèn, sương
    khoi_cuon(D, 'bui_sap', [((-2, 2, .2), 3.4, 9.5, 17, (3, 3)), ((13, 5.5, .2), 3.0, 9, 14, (3, 2)), ((5, 11, .2), 4.5, 15, 24, (6, 4)), ((26, 9, .2), 3.6, 12, 20, (6, 4)), ((36, 4, .2), 2.6, 8, 15, (5, 2)), ((-14, 8, .2), 2.4, 8, 12, (-3, 3)), ((60, 7, .2), 1.8, 6, 11, (4, 2))], ((.56, .54, .50), (.52, .36, .26), (.075, .080, .095)), (.62, .60, .55), 2.4, 8.)
    khoi_cuon(D, 'khoi_pho', [((-250, 210, 10), 7, 34, 120, (40, 10)), ((210, 260, 10), 8, 40, 150, (50, 12)), ((95, 330, 10), 6, 30, 110, (36, 10))], ((.24, .235, .23), (.25, .17, .13), (.040, .042, .052)), (.55, .5, .5), seed=5.); zg = nen(22.6, -3.4)
    D.den('ho_trau_sat', 'SPOT', (13.5, -17, 1.2), (500, 5200, 8000), (1, .62, .32), 1.2, (22, -3, 6.5), spot_size=.9, spot_blend=.8); D.den('ven_trau_sat', 'SPOT', (40, 12, 3), (900, 8000, 12000), (.56, .74, 1), 1.0, (22, -3, 7), spot_size=1.0, spot_blend=.8); D.den('den_xe_cau_trai', 'SPOT', (-76, -5.6, Zc + 2.4), (300, 5200, 9000), (1, .82, .58), .3, (-30, -1, Zc + .6), spot_size=1.1, spot_blend=.6); D.den('den_xe_cau_phai', 'SPOT', (104, 5.0, Zc + 3.4), (300, 5200, 9000), (1, .82, .58), .3, (60, 0, Zc + .6), spot_size=1.1, spot_blend=.6); D.den('quan_nuoc', 'POINT', (1.6, -27.0, 2.5), (20, 160, 240), (1, .68, .36), .15); D.den('duong_xa', 'AREA', (45, 34, 7), (60, 1600, 2600), (1, .62, .30), 7, (45, 20, 0)); suong_vong(D, 'pho', ((190, 14, .16), (300, 34, .30), (460, 70, .46), (820, 130, .62)))
    print('SO_NGUOI', dem, flush=True)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_camera = False
    D.duong([(-34, -120, 11), (-20, -88, 8), (-8, -62, 5.2), (0, -44, 3.6), (7, -32, 2.6), (11, -24, 2.2)], [(14, 0, 11), (14, 0, 11), (16, 0, 10.5), (18, -1, 9.5), (21, -2, 8), (22, -3, 7)], 24)
    return dict(goc=[((-36, -66, 5.0), (15, 2, 11.4), 23, 1), ((5.0, -30.5, 1.9), (20.5, -1.5, 7.2), 20, 2), ((-71.5, -1.2, Zc + 2.35), (-10, .6, Zc + .4), 21, 1), ((84, -34, 27), (38, 2, 13.5), 24, 2), ((-4.6, -34.5, 1.65), (11.0, -14, 4.6), 21, 3)], phoi3=(-.05, .30, 1.0), note=f'Nền V1 dựng bù theo Excel: cầu 300 m, mười nhịp, mỗi nhịp bốn mảnh rời để mô phỏng sập tiếp. Trên cầu có {dem} người. MAY-003, 021, 022, 023 lấy từ kho')
