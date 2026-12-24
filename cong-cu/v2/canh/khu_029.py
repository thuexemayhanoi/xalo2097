"""CANH-029 rừng thép mọc lại, CANH-044 rừng cây ngoài hành tinh: chung một bộ cây lạ, ghép mép với nhau."""
from khu_022 import *
from bien_ca import *
from bang import _N

n3 = lambda x, y=0., z=0.: _N.noise(Vector((x, y, z)))
def vl_vo_la(D, ten='vo_cay_la', mau=((.17, .175, .17), (.56, .57, .54)), reu=1.0):
    """Vỏ cây lạ: trắng xám, thớ dọc xoắn, khe sẫm, chân cây ngả rêu, lỗ thở phát sáng yếu."""
    n = Nut(D, ten); v = n.ghep(n.mul(n.x, 1.), n.mul(n.y, 1.), n.mul(n.z, .11)); a = n.nhieu(v, 7., 5, .62); b = n.nhieu(None, .8, 5, .6); c = n.nhieu(None, 14., 4, .65); f = n.add(n.mul(a, .62), n.add(n.mul(b, .26), n.mul(c, .12))); m = n.tron(n.buoc(f, .36, .60), *mau); khe = n.buoc(a, .34, .43, 1, 0); m = n.tron(n.mul(khe, .8), m, (.035, .040, .042)); r = n.mul(n.buoc(n.add(n.z, n.mul(n.sub(b, .5), 7.)), .2, 4.6, 1, 0), n.buoc(c, .38, .60)); m = n.tron(n.mul(r, .85 * reu), m, (.030, .062, .036))
    w = n.N.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value = 3.4; n.K.new(v, w.inputs['Vector']); lo = n.mul(n.buoc(w.outputs['Distance'], .05, .13, 1, 0), n.buoc(b, .52, .62)); return n.xong(D, m, n.add(.70, n.mul(b, .2)), lo, (.06, .45, 1.), (.15, 1.3, 2.4), n.add(n.mul(a, 1.), n.mul(c, .25)), .05)
def vl_mang_la(D, ten='mang_tan', gia=(.06, .42, .62)):
    """Màng tán: mặt trên xanh rêu sẫm, mặt dưới hắt sáng xanh theo đốm."""
    n = Nut(D, ten); g = n.N.new('ShaderNodeNewGeometry'); duoi = g.outputs['Backfacing']; a = n.nhieu(None, .55, 5, .62); b = n.nhieu(None, 5., 4, .6); m = n.tron(n.buoc(n.add(n.mul(a, .6), n.mul(b, .4)), .38, .62), (.010, .030, .026), (.058, .118, .070)); oi = n.N.new('ShaderNodeObjectInfo'); m = n.tron(n.mul(oi.outputs['Random'], .45), m, (.030, .085, .092)); m = n.tron(n.mul(n.buoc(b, .60, .72), .5), m, (.22, .27, .17)); m = n.tron(n.mul(duoi, .6), m, (.06, .17, .24)); return n.xong(D, m, .62, n.mul(duoi, n.add(.35, n.mul(n.buoc(b, .40, .66), 1.))), (.030, .33, .95), gia, n.add(b, n.mul(a, 1.5)), .06)
def bo_cay(D): return [vl_vo_la(D), vl_mang_la(D), D.sang('gan_la', (.045, .42, 1.), (.5, 2.4, 3.4), (.10, .28, .36)), D.tron('tua_la', (.20, .34, .34), .6)]
def tan_la(L, c, r, seed, k=(1, 2, 3), du=11, lat=(0, 0), tua=1.0, day=1.0, phan_=''):
    """Một tán: màng mỏng gợn mép, gân sáng mặt dưới, tua rủ có hạt sáng ở đầu."""
    q = random.Random(seed); c = Vector(c); o = q.uniform(0, 60)
    def f(a, v, d=0.): vv = math.cos(du * a); R_ = r * (1 + .06 * vv * v + .20 * n3(math.cos(a) * 1.5, math.sin(a) * 1.5, o) + .09 * n3(math.cos(a) * 5, math.sin(a) * 5, o)); x, y = R_ * v * math.cos(a), R_ * v * math.sin(a); return c + Vector((x, y, r * (.26 * (1 - v ** 2.4) - .34 * max(0, v - .74) ** 1.2 + .10 * v * n3(math.cos(a) * 2.6, math.sin(a) * 2.6, o + 9) + .022 * vv * v ** 1.5) + lat[0] * x + lat[1] * y + d))
    if phan_ != 'gan': L.grid(du * 4, 7, lambda u, v: f(math.tau * u, .03 + .97 * v), k[0], closeu=True)
    if phan_ == 'mang': return L
    for i in range(du):
        a = math.tau * (i + q.uniform(-.06, .06)) / du; L.tube([f(a + .03 * math.sin(v * 5 + i), v, -.035) for v in (.05, .28, .52, .76, .95)], .030 * r / 2.4 * day, 4, k[1], rf=lambda t: 1.15 - .8 * t); p, e = .55, a + q.choice((-1, 1)) * .22; L.tube([f(a + .03 * math.sin(p * 5 + i), p, -.03), f((a + e) / 2, .72, -.03), f(e, .92, -.03)], .017 * r / 2.4 * day, 4, k[1])
    for _ in range(int(du * 1.3 * tua)): a, v = q.uniform(0, math.tau), q.uniform(.35, .97); l = q.uniform(.5, 2.4) * r / 2.6; p = f(a, v, -.03); s = Vector((q.uniform(-.2, .2), q.uniform(-.2, .2), 0)); L.tube([p, p + s * .6 - Z * l * .5, p + s - Z * l], .011, 4, k[2]); L.ell(p + s - Z * l, (.055, .055, .10), None, k[1], 6, 4)
    return L
def soi_(L, P, rr, k=0, m=9):
    """Một sợi thân có bán kính đổi theo từng điểm."""
    P = [Vector(p) for p in P]; P2 = smooth(P, 2); n = len(rr) - 1; g = lambda t: (lambda i, u: rr[i] * (1 - u) + rr[min(n, i + 1)] * u)(int(t * n), t * n % 1); L.tube(P2, 1., m, k, rf=g)
def cay_la(L, cao, seed, n=6, to=1.0, xoe=1.0, re=1.0, k=(0, 1, 2, 3), nam=8):
    """Cây lạ: n sợi, mỗi sợi là rễ, bện thành thân rồi tách làm cành mang một tán."""
    q = random.Random(seed); w = q.choice((-1, 1)) * q.uniform(1.5, 2.6); g1, g2 = q.uniform(-.045, .045), q.uniform(-.045, .045); hc = cao * .60; tr = lambda z: Vector((g1 * z + .5 * math.sin(z * .15 + seed) * min(1, z / 6), g2 * z + .5 * math.sin(z * .12 + seed * 2) * min(1, z / 6), z))
    for i in range(n):
        a0 = math.tau * (i + q.uniform(-.18, .18)) / n; P, rr = [], []; dr = q.uniform(4.2, 7.6) * re * to
        for t in (0, .22, .45, .68, .86): s = dr * (1 - t) ** 1.25 + 1.15 * to; a = a0 + .5 * math.sin(t * 5 + i) * (1 - t); P.append(Vector((s * math.cos(a), s * math.sin(a), -.40 + .55 * to * min(1, t * 2) + 2.6 * to * t ** 4))); rr.append((.10 + .42 * t ** .8) * to)
        for j in range(9): t = j / 8; z = 3.4 * to + (hc - 3.4 * to) * t; R0 = to * (.62 * (1 - t) ** 1.6 + .42); a = a0 + w * t; P.append(tr(z) + Vector((R0 * math.cos(a), R0 * math.sin(a), 0))); rr.append((.50 - .20 * t) * to)
        a = a0 + w + q.uniform(-.3, .3); d = q.uniform(3.0, 6.6) * xoe; zt = cao * q.uniform(.78, .985); p0 = P[-1].copy()
        for t in (.28, .55, .8, 1.): P.append(p0 + Vector((math.cos(a) * d * t, math.sin(a) * d * t, (zt - hc) * t ** .72))); rr.append((.30 - .20 * t) * to)
        soi_(L, P, rr, k[0], 9); r = q.uniform(2.5, 4.1) * xoe; tan_la(L, P[-1] - Z * r * .20, r, seed * 13 + i, k[1:], 11, (-math.cos(a) * .07, -math.sin(a) * .07))
        if i % 2 == 0: p1 = P[-3]; e = a + q.choice((-1, 1)) * q.uniform(.8, 1.4); l = q.uniform(2.0, 3.6) * xoe; p2 = p1 + Vector((math.cos(e) * l, math.sin(e) * l, l * .5)); soi_(L, [p1, p1.lerp(p2, .5) + Z * .3, p2], [.16 * to, .11 * to, .06 * to], k[0], 6); tan_la(L, p2 - Z * .25, q.uniform(1.5, 2.3) * xoe, seed * 17 + i, k[1:], 8)
    for j in range(nam): z = q.uniform(2.5, hc * .8); a = q.uniform(0, math.tau); t = max(0, (z - 3.4) / (hc - 3.4)); R0 = to * (.62 * (1 - t) ** 1.6 + .82); p = tr(z) + Vector((R0 * math.cos(a), R0 * math.sin(a), 0)); s = q.uniform(.35, .75); [L.ell(p + Vector((0, 0, dz)), (s * 1.5, s * 1.5, h), None, kk, 12, 6) for dz, h, kk in ((0, .16, k[1]), (-.06, .07, k[2]))]
    return L
def hat_sang(D, ten, hop, n, mat, co=(.018, .05), seed=1, tranh=(), dat=None):
    """Bào tử: hạt tám mặt phát sáng, có vài sợi lông tơ."""
    r = random.Random(seed); lo, hi = hop; L = Luoi()
    for _ in range(n):
        c = Vector([r.uniform(a, b) for a, b in zip(lo, hi)]); c.z = lo[2] + (hi[2] - lo[2]) * r.random() ** 1.5
        if any((c - Vector(q)).length < 2.4 for q in tranh): continue
        s = r.uniform(*co); L.raw([c + Vector(v) * s for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], 0)
    o = D.them(ten, L, mat, goc=180); o.visible_shadow = False; return o
def cum_nam(L, seed, k=(0, 1), n=9):
    """Cụm nấm thấp phát sáng ở mặt đất."""
    q = random.Random(seed)
    for _ in range(n): a, d, h, r = q.uniform(0, 6.28), abs(q.gauss(0, .28)), q.uniform(.08, .42), q.uniform(.05, .16); x, y = d * math.cos(a), d * math.sin(a); L.tube([(x, y, -.05), (x * 1.08, y * 1.08, h * .6), (x * 1.12, y * 1.12, h)], .016 + r * .08, 5, k[0]); L.lathe([(0, h + r * .55), (r * .5, h + r * .46), (r * .9, h + r * .16), (r, h - .01), (r * .8, h + .01), (.01, h + r * .1)], (x * 1.12, y * 1.12, 0), 'Z', 10, k[1])
    return L
def duong_xi(L, seed, k=0, n=9, dai=.9):
    """Bụi lá dải của rừng lạ: lá cong, mép răng thô."""
    q = random.Random(seed)
    for i in range(n):
        a = math.tau * i / n + q.uniform(-.3, .3); l = dai * q.uniform(.6, 1.15); w = l * .11; u = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-u.y, u.x, 0)); f = lambda t: u * l * t * (1 - .15 * t) + Z * l * (1.15 * t - 1.05 * t * t)
        L.grid(2, 8, lambda x, t: f(t) + s * (x - .5) * 2 * w * math.sin(math.pi * min(1, t * .92 + .08)) ** .8 * (1 - .35 * (round(t * 8) % 2)) + Z * abs(x - .5) * w * .6, k)
    return L
def vl_nen_rung(D, ten='nen_rung', lo_=None, be_tong=.5):
    """Nền rừng: rêu lạ xanh lục sẫm, đất ẩm, mảng bê tông cũ lộ ra, vũng nước."""
    n = Nut(D, ten); a = n.nhieu(None, .16, 6, .62); b = n.nhieu(None, 1.1, 6, .66); c = n.nhieu(None, 16., 5, .7); f = n.add(n.mul(b, .55), n.mul(c, .45)); dat = n.tron(n.buoc(f, .36, .64), (.026, .024, .020), (.105, .092, .072)); reu = n.tron(n.buoc(f, .36, .62), (.012, .034, .022), (.060, .115, .058)); bt = n.tron(n.buoc(f, .34, .66), (.085, .085, .078), (.225, .220, .200)); w = n.N.new('ShaderNodeTexVoronoi'); w.feature = 'DISTANCE_TO_EDGE'; w.inputs['Scale'].default_value = .21; n.K.new(n.ghep(n.add(n.x, n.mul(b, 3.4)), n.add(n.y, n.mul(a, 9.)), 0.), w.inputs['Vector']); nut_ = n.buoc(w.outputs['Distance'], .002, .014, 1, 0); bt = n.tron(n.mul(nut_, .85), bt, (.014, .022, .014)); m = n.tron(n.buoc(n.add(a, n.mul(n.sub(b, .5), .35)), .50 - be_tong * .12, .56 - be_tong * .12), reu, bt); m = n.tron(n.buoc(n.add(n.mul(a, .6), n.mul(b, .4)), .58, .64), m, dat); uot = n.buoc(n.nhieu(n.ghep(n.x, n.y, 7.), .22, 5, .6), .60, .66)
    m = n.tron(n.mul(uot, .55), m, (.012, .016, .015)); return n.xong(D, m, n.sub(.88, n.mul(uot, .74)), noi=n.mul(n.add(n.mul(c, .5), n.sub(b, n.mul(nut_, .6))), n.sub(1., n.mul(uot, .85))), cao=.09)
def cot_h(L, c, w, d, h, seed, k=(0, 1, 2)):
    """Cột thép chữ H của nhà cao tầng xây dở: bản mã, bu lông, gân, đầu xé, chân còn bê tông bọc."""
    q = random.Random(seed); x, y = c; t = .055; L.box((x, y, h / 2), (w - .1, .045, h), .004, 1, None, k[0])
    for e in (-1, 1):
        X = x + e * (w / 2 - t / 2); L.box((X, y, h / 2 - .2), (t, d, h - .4), .006, 1, None, k[0]); L.raw([(X + s * t / 2, y - d / 2 + d * i / 6, z) for s in (-1, 1) for i in range(7) for z in (h - .42, h - .4 + (.75 * abs(n3(i * 1.7, seed, e)) + .1) * (i % 2 + .4))], [f for i in range(6) for f in ((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), (14 + 2 * i, 14 + 2 * i + 1, 14 + 2 * i + 3, 14 + 2 * i + 2), (2 * i + 1, 2 * i + 3, 17 + 2 * i, 15 + 2 * i))], k[0])
    for z in [1.9 + 2.35 * i for i in range(int((h - 2.4) / 2.35) + 1)]: [L.box((x, y + s * d * .26, z), (w - .12, d * .46, .03), .003, 1, None, k[0]) for s in (-1, 1)]
    for z in [q.uniform(3.2, 4.6)] + ([h * .72] if h > 9 else []):
        for s in (-1, 1): L.box((x, y + s * .055, z), (w * .62, .05, .85), .006, 1, None, k[1]); [L.hexb((x + a * w * .115, y + s * .085, z + b * .2), .022, .02, (0, s, 0), k[1]) for a in (-2, -1, 0, 1, 2) for b in (-1.5, -.5, .5, 1.5)]
    L.box((x, y, .30), (w + .5, d + .6, .07), .01, 1, None, k[1]); [L.hexb((x + a * (w / 2 + .16), y + b * (d / 2 + .20), .335), .04, .05, (0, 0, 1), k[1]) for a in (-1, 0, 1) for b in (-1, 1)]; L.box((x, y, .10), (w + .9, d + 1.0, .34), .04, 1, None, k[2])
    if q.random() < .5: hb = q.uniform(1.2, 2.8); L.grid(28, 7, lambda u, v: (lambda a: Vector((x + (w / 2 + .13) * math.copysign(min(1, abs(math.cos(a)) * 1.25), math.cos(a)), y + (d / 2 + .14) * math.copysign(min(1, abs(math.sin(a)) * 1.25), math.sin(a)), .3 + (hb + .8 * n3(math.cos(a) * 2, math.sin(a) * 2, seed)) * v)))(math.tau * u), k[2], closeu=True)
def dam_i(L, a, b, cao=.55, rong=.26, k=0):
    """Dầm chữ I giữa hai điểm."""
    a, b = Vector(a), Vector(b); t = (b - a).normalized(); s = t.cross(Z).normalized(); u = s.cross(t); M = Matrix((t, s, u)).transposed(); c = (a + b) / 2; l = (b - a).length; [L.box(tuple(c + u * e * cao / 2), (l, rong, .035), .003, 1, M, k) for e in (-1, 1)]; L.box(tuple(c), (l, .025, cao), 0, 1, M, k)
def day_quan(L, c, w, d, h, dich, seed, k=0, re=1.0):
    """Các sợi thân lạ quấn quanh một cột, mỗi sợi vươn tới một tán trong dich."""
    q = random.Random(seed); x, y = c; sg = q.choice((-1, 1))
    for i, p in enumerate(dich):
        a0 = math.tau * i / len(dich) + q.uniform(-.4, .4); vg = sg * q.uniform(.7, 1.3) * math.pi; dr = q.uniform(1.6, 3.4) * re; P, rr = [], []; el = lambda a, o=0.: Vector((x + (w / 2 + .24 + o) * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), y + (d / 2 + .24 + o) * math.copysign(abs(math.sin(a)) ** .7, math.sin(a)), 0)); hz = min(h - .3, p.z - 1.2)
        for t in (0, .35, .7): P.append(el(a0 + .3 * (1 - t), dr * (1 - t) ** 1.3) + Z * (-.15 + .35 * t)); rr.append(.08 + .20 * t)
        for j in range(8): t = j / 7; P.append(el(a0 + vg * t, .10 * n3(t * 4, i, seed)) + Z * (.9 + (hz - .9) * t)); rr.append(.30 - .13 * t)
        P += [P[-1].lerp(p, .5) + Z * .35, Vector(p) - Z * .1]; rr += [.13, .08]; soi_(L, P, rr, k, 8)
def cong_re(L, w, h, seed, k=(0, 2), n=11):
    """Bức rào rễ chắn lối: các sợi cong đan nhau, có gai tù và đốt sáng."""
    q = random.Random(seed)
    for i in range(n):
        x0 = -w / 2 + w * (i + .5) / n + q.uniform(-.2, .2); x1 = x0 + q.choice((-1, 1)) * q.uniform(.8, 2.6); hh = h * q.uniform(.62, 1.05) * (1 - .35 * abs(2 * i / n - 1) ** 2); y0, y1 = q.uniform(-.5, .5), q.uniform(-.5, .5); P = [(x0, y0, -.9), (x0 + .1, y0, hh * .35), (x0 * .6 + x1 * .4, (y0 + y1) / 2 + q.uniform(-.4, .4), hh * .8), (x0 * .3 + x1 * .7, y1, hh), (x1, y1, hh * .72), (x1 + q.uniform(-.3, .3), y1 * 1.2, -.7)]; r = q.uniform(.12, .24); soi_(L, P, [r * 1.3, r * 1.15, r, r * .85, r * .7, r * .5], k[0], 8); PP = smooth([Vector(p) for p in P], 2)
        for j in range(3, len(PP) - 3, 4): p = PP[j]; e = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.3, .6))).normalized(); L.lathe([(r * .55, 0), (r * .30, r * .9), (.004, r * 1.9)], tuple(p + e * r * .5), tuple(e), 7, k[0]); j % 8 == 3 and L.ell(p + e * r * .85, (.10, .10, .10), None, k[1], 7, 5)
    return L
def den_coc(L, k=(0, 1, 2)): L.box((0, 0, .22), (.09, .16, .5), .015, 1, None, k[0]); L.box((0, 0, .50), (.15, .30, .07), .02, 1, None, k[0]); L.box((0, 0, .425), (.12, .25, .07), .01, 1, None, k[1]); L.lathe([(.10, 0), (.13, .02), (.13, .06), (.05, .07)], (0, 0, -.02), 'Z', 12, k[2]); return L

def c029(D):  # rừng thép mọc lại (phim 38): khung nhà cao tầng xây dở bị cây lạ quấn sau một đêm; rễ tự đóng mở hai lối đi, ngoài kia không khí đã độc
    rnd = random.Random(29); B4 = bo_cay(D); th = D.vl('003', .7, .4, .42, 1.6, 29); th2 = D.vl('002', .6, .4, .35, 1.0, 29); bt = vl_be_tong_reu(D, z0=.1, cao=2.6); nen_ = vl_nen_rung(D, be_tong=.55); ph = D.tron('den_nham', (.02, .02, .02), .8); COT = [(D.bb(o)[0], D.bb(o)[2].z) for o in D.nhom('dau_khung_thep')]
    LA = [Vector((-4.54, -27, 0)), Vector((0, -22.7, 0)), Vector((4.5, -18.4, 0)), Vector((8.05, -14.1, 0)), Vector((9.75, -9.76, 0)), Vector((9.24, -5.45, 0)), Vector((6.64, -1.14, 0)), Vector((2.54, 3.17, 0)), Vector((-2.1, 7.5, 0)), Vector((-6.3, 11.8, 0)), Vector((-9.1, 16.1, 0)), Vector((-9.8, 20.4, 0))]; LB = [Vector(p) for p in ((-4.54, -27, 0), (-9.0, -23.2, 0), (-12.6, -18.4, 0), (-13.8, -13.2, 0), (-13.6, -7.8, 0), (-13.9, -2.2, 0), (-14.2, 3.4, 0), (-13.8, 9.2, 0), (-12.4, 15.0, 0), (-9.8, 20.4, 0))]; SA, SB = smooth(LA, 2), smooth(LB, 2)
    def gan(x, y, S): return min((Vector((x, y, 0)) - p).length for p in S)
    def cd(x, y):
        z = .22 + .22 * n3(x * .11, y * .11, 3) + .06 * n3(x * .5, y * .5, 1); z += sum(.42 * math.exp(-((x - c.x) ** 2 + (y - c.y) ** 2) / 3.2) for c, _ in COT if abs(x - c.x) < 6 and abs(y - c.y) < 6); r = math.hypot(x / 1.25, y); z += max(0, r - 46) * .035 * (1 + n3(x * .03, y * .03, 8)); d = min(gan(x, y, SA), gan(x, y, SB)) if abs(x) < 24 and abs(y) < 34 else 9; w = max(0, min(1, (3.0 - d) / 1.4)); return z * (1 - w) + .20 * w
    dia_hinh(D, 'nen_rung', cd, (260, 260), (150, 140), [nen_], (0, 0), 2.0, thay=None)
    # ---- lối đi: dải vụn vỏ cây do robot Kiểm Lâm rải, đèn cọc màu cam
    loi = Nut(D, 'loi_vo_cay'); a_, b_ = loi.nhieu(None, 9., 5, .7), loi.nhieu(None, 34., 4, .7); loi_ = loi.xong(D, loi.tron(loi.buoc(loi.add(loi.mul(a_, .5), loi.mul(b_, .5)), .38, .60), (.060, .046, .032), (.28, .235, .175)), .92, noi=loi.add(a_, b_), cao=.06)
    def dai_loi(L, S, i0, i1, wd=1.55): A = S[i0:i1 + 1]; n = len(A) - 1; L.grid(n, 8, lambda u, v: (lambda i: (lambda t, p, s: p + Vector((-t.y, t.x, 0)) * s + Z * (.235 - .06 * (v in (0, 1)) + .025 * n3(p.x * 3, p.y * 3, v * 9)))((A[min(n, i + 1)] - A[max(0, i - 1)]).normalized(), A[i], (v - .5) * 2 * wd * (1 + .22 * n3(p_(A[i]) * .9, v > .5, 2)))) (round(u * n)), 0)
    p_ = lambda p: p.x + p.y; m = len(SA); P12 = D.nhom('loi_rung')
    for i, o in enumerate(P12): L = Luoi(); dai_loi(L, SA, max(0, round((m - 1) * i / 12)), round((m - 1) * (i + 1) / 12)); D.thay(o.name, L, loi_, goc=180)
    L = Luoi(); dai_loi(L, SB, 0, len(SB) - 1); D.them('loi_rung_tay', L, loi_, goc=180); sa_, sb_ = D.sang('den_loi_dong', (1, .50, .13), (3, 9, 14), quan=1), D.sang('den_loi_tay', (1, .50, .13), (3, 9, 14), quan=-1); vo_ = D.paint((.16, .19, .12), (.24, .27, .18), ban=.45, xuoc=.14, gi=.3, coat=0, ten='vo_den_reu', chip=-.05)
    for o in D.nhom('moc_duong_sang'): c = D.bb(o)[0]; i = min(range(len(SA)), key=lambda j: (SA[j] - Vector((c.x, c.y, 0))).length); t = (SA[min(i + 1, len(SA) - 1)] - SA[max(0, i - 1)]).normalized(); q = Vector((c.x, c.y, 0)) + Vector((-t.y, t.x, 0)) * 1.75; D.thay(o.name, cong(Luoi(), den_coc(Luoi()), T((q.x, q.y, cd(q.x, q.y)))), vo_, sa_, th2)
    def hai_ben(S, buoc=4): return [((q.x, q.y, cd(q.x, q.y)), math.degrees(math.atan2(t.y, t.x)), 1) for i in range(1, len(S) - 1, buoc) for t in [(S[i + 1] - S[i - 1]).normalized()] for e in ((-1, 1) if S is SB else (-1,)) for q in [S[i] + Vector((-t.y, t.x, 0)) * 1.75 * e]]
    D.nhan('den_loi_dong', den_coc(Luoi()), [vo_, sa_, th2], hai_ben(SA)); D.nhan('den_loi_tay', den_coc(Luoi()), [vo_, sb_, th2], hai_ben(SB))
    # ---- hai cổng rễ thay nhau đóng mở theo Scene["quan_1"]
    for ten, p, rz, s, dong in (('cong_re_dong', (3.0, -19.7), -45, 1, 0), ('cong_re_dong_2', (4.8, 1.0), 45, 2, 0), ('cong_re_tay', (-11.6, -19.8), 38, 3, 1), ('cong_re_tay_2', (-14.1, 1.0), 4, 4, 1)):
        o = D.them(ten, cong_re(Luoi(), 6.4, 3.9, 290 + s), *B4[:3]); o.rotation_euler = (0, 0, R(rz)); o.location = (*p, 0); o.delta_location = (0, 0, -4.9 if dong else .15); D.muc(o, 'location', (5.05,) * 3 if dong else (-5.05,) * 3, 2, quan=1)
    # ---- cột thép, giằng chéo, dầm và sàn dở dang
    for i, (o, (c, h)) in enumerate(zip(D.nhom('dau_khung_thep'), COT)): L = Luoi(); cot_h(L, (c.x, c.y), 1.7, .67, h, i + 5); D.thay(o.name, L, th, th2, bt)
    for o in D.nhom('khung'):
        c, lo, hi = D.bb(o); V = [o.matrix_world @ v.co for v in o.data.vertices]; a, b = (sum((p for p in V if (p.z < c.z) == s), Vector()) / max(1, sum((p.z < c.z) == s for p in V)) for s in (True, False)); L = Luoi(); d = (b - a).normalized(); s = Vector((0, 1, 0)); u = d.cross(s).normalized(); [L.box(tuple((a + b) / 2 + s * e * .16), ((b - a).length, .035, .30), .004, 1, Matrix((d, s, u)).transposed(), 0) for e in (-1, 1)]; n = int((b - a).length / .8); [L.box(tuple(a.lerp(b, (j + .5) / n)), (.05, .30, .26), .004, 1, Matrix((d, s, u)).transposed(), 1) for j in range(n)]; [L.box(tuple(p + s * e * .20), (.75, .03, .75), .01, 1, Matrix((d, s, u)).transposed(), 1) for p in (a, b) for e in (-1, 1)]; D.thay(o.name, L, th, th2)
    G = [COT[i * 9:i * 9 + 9] for i in range(5)]; L, S5 = Luoi(), Luoi(); sg = lambda x, y: min(gan(x, y, SA), gan(x, y, SB))
    for j in range(5):
        for i in range(9):
            (c, h) = G[j][i]
            for (e, f) in ((1, 0), (0, 1)):
                if i + e > 8 or j + f > 4: continue
                c2, h2 = G[j + f][i + e]
                for z in (5.4, 9.8, 14.2):
                    if min(h, h2) > z + .5 and rnd.random() < .86: dam_i(L, (c.x + e * .85, c.y + f * .33, z), (c2.x - e * .85, c2.y - f * .33, z), .55, .26, 0)
                    elif max(h, h2) > z + .5 and rnd.random() < .5: a, b = (c, c2) if h > h2 else (c2, c); d = Vector((b.x - a.x, b.y - a.y, 0)); g = rnd.uniform(.25, .5); dam_i(L, (a.x + d.x * .08, a.y + d.y * .04, z), (a.x + d.x * g, a.y + d.y * g, z - rnd.uniform(.4, 2.2)), .55, .26, 0)
            if i < 8 and j < 4:
                q4 = [G[j][i], G[j][i + 1], G[j + 1][i], G[j + 1][i + 1]]; hm = sorted(k[1] for k in q4)
                for z in (5.4, 9.8):
                    if hm[1] > z + .5 and rnd.random() < .34:
                        x0, x1 = q4[0][0].x + .5, q4[1][0].x - .5; y0, y1 = q4[0][0].y + .3, q4[2][0].y - .3; k0 = rnd.randrange(90); S5.grid(44, 12, lambda u, v: Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v * (.72 + .5 * n3(u * 3, k0, 1)), z + .33 + .035 * (round(u * 44) % 2) - 1.3 * max(0, v - .75) * abs(n3(u * 4, k0, 5)) * 3)), 0); S5.grid(20, 8, lambda u, v: Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v * (.66 + .5 * n3(u * 3, k0, 1)), z + .48 + .03 * n3(u * 9, v * 9, 1))), 1); [L.tube([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * .6, z + .42), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * .8, z + .40), (x0 + (x1 - x0) * t + rnd.uniform(-.2, .2), y0 + (y1 - y0) * .86, z - rnd.uniform(.1, 1.1))], .014, 5, 0) for t in [rnd.random() for _ in range(16)]]
    D.them('dam_san_do_dang', L, th); D.them('san_ton_do_dang', S5, th, bt, goc=50)
    # ---- cây lạ quấn cột: mỗi cột ba tán ở đúng chỗ tán V1
    TR = [(o, D.bb(o)[0]) for o in D.nhom('tan_reu')]; DICH = [[] for _ in COT]
    for j, (o, c) in enumerate(TR): i = min(range(45), key=lambda i: math.hypot(c.x - COT[i][0].x, c.y - COT[i][0].y)); r = rnd.uniform(1.7, 2.9); DICH[i].append(c - Z * .2); L = tan_la(Luoi(), c - Z * r * .25, r, 900 + j, (0, 1, 2), 9, tua=.9); D.thay(o.name, L, *B4[1:], goc=180)
    for i, o in enumerate(D.nhom('than_cay_moc')): L = Luoi(); c, h = COT[i]; day_quan(L, (c.x, c.y), 1.7, .67, h, DICH[i] or [c + Z * h], 60 + i); D.thay(o.name, L, B4[0], goc=60)
    # ---- cây lớn 40 m vây ngoài, lớp nền thấp
    BC = [cay_la(Luoi(), h, 290 + i, n, t, x) for i, (h, n, t, x) in enumerate(((39, 7, 1.15, 1.15), (34, 6, 1.0, 1.0), (41, 6, 1.2, 1.25), (30, 5, .9, .95)))]; CH = [[] for _ in BC]
    for i in range(96):
        a = R(i * 137.5); r = 46 + 1.25 * i; x, y = r * 1.12 * math.cos(a), r * math.sin(a)
        if y < -30 and abs(x + 5) < 11 + .25 * abs(y) and i < 70: continue
        CH[i % 4].append(((x, y, cd(x, y) - .2), rnd.uniform(0, 360), rnd.uniform(.82, 1.12)))
    for x, y, k in ((-22.8, 5.2, 1), (19.6, -19.0, 3), (28.4, 5.0, 1), (0.4, 16.8, 3), (-32.0, -19.4, 3)): CH[k].append(((x, y, cd(x, y) - .2), rnd.uniform(0, 360), .8))
    [D.nhan(f'cay_la_lon_{i}', L, B4, q, 180) for i, (L, q) in enumerate(zip(BC, CH))]; CN, DX = [[] for _ in range(4)], [[] for _ in range(4)]; lx = D.tron('la_dai', (.030, .085, .062), .55); NAM = [D.tron('chan_nam', (.42, .44, .40), .6), D.sang('mu_nam', (.05, .44, 1.), (.25, 1.0, 1.5), (.14, .30, .36))]
    for i in range(1500):
        x, y = rnd.gauss(0, 24), rnd.gauss(-2, 18); d = sg(x, y)
        if d < 2.1: continue
        (CN if i % 3 == 0 else DX)[i % 4].append(((x, y, cd(x, y) - .03), rnd.uniform(0, 360), rnd.uniform(.6, 1.5)))
    [D.nhan(f'cum_nam_{i}', cum_nam(Luoi(), 40 + i), NAM, q, 60) for i, q in enumerate(CN)]; [D.nhan(f'la_dai_{i}', duong_xi(Luoi(), 50 + i, 0, (9, 11, 7, 10)[i], (.8, 1.1, .6, 1.4)[i]), [lx], q, 180) for i, q in enumerate(DX)]
    # ---- xe, đồ công trường bị rễ nhấc, đèn
    [an_(D, q) for q in ('xe_nho', 'kinh_moc_xe', 'san_xam_trung_bay', 'nen')]; D.dat('MAY-001', (-4.55, -28.3, .24), 180); [D.den(f'pha_xe_{e}', 'SPOT', (-4.55 + e * .82, -24.9, 1.25), (0, 1700, 3400), (1, .78, .46), .08, (-4.55 + e * 2.2, -12, .8), spot_size=1.05, spot_blend=.5) for e in (-1, 1)]
    [D.dat(m, (x, y, cd(x, y) + z), a, 1, r_) for m, x, y, z, a, r_ in (('DAOCU-094', 15.4, -20.6, .5, 0, (14, -10, 30)), ('DAOCU-093', -22.6, -18.4, .9, 0, (-12, 16, -60)), ('DAOCU-096', 19.6, -5.6, .15, 0, (4, 3, 74)), ('DAOCU-091', -7.4, -16.6, .02, 0, None), ('DAOCU-088', -1.6, -25.0, .02, 0, None), ('DAOCU-088', -7.7, -25.6, .02, 40, (84, 0, 30)), ('DAOCU-077', -.2, -26.4, .0, 32, None), ('DAOCU-098', 13.6, -11.4, .05, 0, (6, 4, 20)), ('DAOCU-099', 14.0, -10.0, .15, 0, (10, 0, 50)))]; L = Luoi()
    for i in range(46): x, y = rnd.uniform(-34, 34), rnd.uniform(-27, 24); sg(x, y) > 2.4 and hon_da(L, (x, y, cd(x, y)), (s := rnd.uniform(.2, .8), s * .8, s * .45), i, 0, 9, 7, .8)
    D.them('be_tong_vo', L, bt, goc=34); bao = D.sang('bao_tu', (.20, .66, 1.), (2, 6, 8), (.3, .5, .5)); hat_sang(D, 'bao_tu_bay', ((-34, -30, .6), (32, 24, 17)), 1500, bao, (.012, .034), 29, ((-12.4, -14.9, 1.5), (1.4, -22.4, 1.5)))
    D.den('phu_xe', 'AREA', (-11.5, -19.0, 5.2), (1500, 700, 620), (1, .86, .66), (5, 5), (-4.6, -27.0, 1.6)); D.den('phu_tan', 'AREA', (-7.5, -15.5, 7.5), (900, 420, 260), (.80, .92, .74), (7, 7), (-6.5, -23.5, 0))
    [D.den(f'hat_tan_{i}', 'AREA', (x, y, z), (0, 90, 130), (.14, .50, 1), (9, 9), (x, y, 0)) for i, (x, y, z) in enumerate(((-13, -13, 11), (6, -11, 10), (-13, 4, 11), (4, 5, 11), (-6, -21, 11)))]; [D.den(f'coc_{i}', 'POINT', (p.x, p.y, .75), (0, 14, 26), (1, .52, .16), .06, quan=k) for i, (p, k) in enumerate([(SA[j], 1) for j in range(6, len(SA) - 2, 7)] + [(SB[j], -1) for j in range(6, len(SB) - 2, 7)])]
    MM = vl_pho(D, (.0, .5, .9), (.05, .10, .14)); chan_troi(D, MM, 260, 620, 46, (60, 190), (0, 360), 29, 'thap_xa', (22, 44)); khi(D, 'doc', ((-.42, .50, -.66), (.22, .90, -.24), (.4, .3, -.75)), (1, 1.1, 2.0), (1, 1, 1.5), .6); suong_vong(D, 'doc', ((52, 14, .10), (84, 26, .24), (130, 44, .40), (230, 90, .60)), (0, 0, 0)); D.duong([(-4.6, -34, 2.6), (-7.4, -25.6, 2.3), (-12.4, -18.6, 2.1), (-13.8, -9.0, 2.2)], [(-9, -20, 2.8), (-13, -13, 3), (-14, -4, 3.4), (-14, 6, 4)], 24)
    return dict(goc=[((-12.4, -14.9, 1.5), (-6.0, -25.4, 2.9), 22, 2, (1,)), ((1.4, -22.4, 1.5), (9.4, -8.6, 3.4), 22, 3), ((16, -58, 45), (-3, -8, 0), 30, 1), ((-4.4, -25.4, 1.7), (4.6, -18.2, 1.9), 24, 3), ((-4.4, -25.4, 1.7), (4.6, -18.2, 1.9), 24, 3, (1,))], phoi3=(.35, .95, .85), note='Lối đi thay đổi: Scene["quan_1"] = 1 thì lối đông mở, lối tây bị rễ chặn; = 0 thì ngược lại; đặt khóa chuyển động cho thuộc tính này để rễ trồi, lặn. Robot Kiểm Lâm (MAY-067) đặt thêm khi dựng phim')

def c044(D):  # rừng cây ngoài hành tinh (phim 38): cây 40 m mọc qua đêm trên quốc lộ, sáu xe của đoàn đỗ ở bìa rừng, rìa tây bắc nối vào rừng thép CANH-029
    rnd = random.Random(44); B4 = bo_cay(D); th = D.vl('003', .7, .4, .42, 1.6, 44); th2 = D.vl('002', .6, .4, .35, 1.0, 44); bt = vl_be_tong_reu(D, z0=.1, cao=2.6); nen_ = vl_nen_rung(D, be_tong=.10); lx = D.tron('la_dai', (.030, .085, .062), .55); NAM = [D.tron('chan_nam', (.42, .44, .40), .6), D.sang('mu_nam', (.05, .44, 1.), (.25, 1.0, 1.5), (.14, .30, .36))]; Yd = -23.0
    BB = lambda o: (lambda P: (Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])))([o.matrix_world @ Vector(c) for c in o.bound_box]); TH, CA, TA, LU = (D.nhom(k) for k in ('than_cay_phat_sang', 'canh_cay_ngoai', 'tan_phat_sang', 'lung_tan_am_sang')); N = len(TA) // 5; CAY = []
    for t in range(N): B = [BB(o) for o in TH[t * 6:t * 6 + 6]]; c = sum(((a + b) / 2 for a, b in B), Vector()) / 6; CAY.append((Vector((c.x, c.y, 0)), max(b.z for _, b in B), [(lambda q: (q[0] + q[1]) / 2)(BB(o)) for o in TA[t * 5:t * 5 + 5]]))
    def cd(x, y):
        z = .24 + .55 * n3(x * .05, y * .05, 3) + .16 * n3(x * .21, y * .21, 1) + .05 * n3(x * .8, y * .8, 5); z += sum(.85 * math.exp(-((x - c.x) ** 2 + (y - c.y) ** 2) / 9.) for c, _, _ in CAY if abs(x - c.x) < 9 and abs(y - c.y) < 9); r = math.hypot(x / 1.25, y); z += max(0, r - 62) * .030 * (1 + n3(x * .02, y * .02, 8)); d = abs(y - Yd + .8 * math.sin(x * .05)); w = max(0, min(1, (6.6 - d) / 2.2)); return z * (1 - w) + .22 * w
    dia_hinh(D, 'nen_rung', cd, (300, 300), (170, 170), [nen_], (0, 0), 1.9)
    # ---- quốc lộ bị rễ bẻ thành tấm
    L = Luoi(); X = -150.
    while X < 150:
        l = rnd.uniform(3.2, 6.5)
        for e in (-1, 1): gx, gy, dz = (rnd.gauss(0, 1.5), rnd.gauss(0, 1.7), rnd.uniform(0, .05)) if rnd.random() < .7 else (rnd.gauss(0, 7), rnd.gauss(0, 6), rnd.uniform(.05, .30)); L.box((X + l / 2, Yd - .8 * math.sin((X + l / 2) * .05) + e * 2.15, .17 + dz), (l - .06, 4.24, .20), .03, 1, (gx * .5, gy * .5, -math.degrees(math.atan(.04 * math.cos(X * .05)))), 0); e > 0 and L.box((X + l / 2, Yd - .8 * math.sin((X + l / 2) * .05), .275 + dz), (l * .5, .14, .012), 0, 1, (0, 0, -math.degrees(math.atan(.04 * math.cos(X * .05)))), 1)
        X += l
    D.them('quoc_lo_vo', L, vl_nhua_cat(D, 'nhua_quoc_lo', -.02, ((.040, .041, .041), (.090, .088, .082))), D.tron('vach_cu', (.46, .43, .36), .85), goc=40)
    # ---- 28 cây đúng vị trí V1: sáu sợi thân bện, năm cành mang tán, một ngọn vươn 40 m
    top = [tan_la(Luoi(), (0, 0, 0), r, 700 + i, (0, 1, 2), 11) for i, r in enumerate((3.4, 2.8, 3.9))]; TOP = [[], [], []]
    for t, (c, H, K) in enumerate(CAY):
        q = random.Random(440 + t); w = q.choice((-1, 1)) * q.uniform(1.2, 2.2); to = q.uniform(.95, 1.25); hc = min(k.z for k in K) * .72; z0 = cd(c.x, c.y) - .85; tr = lambda z: c + Vector((.45 * math.sin(z * .15 + t) * min(1, z / 8), .45 * math.sin(z * .12 + t * 2) * min(1, z / 8), z)); DI = [Vector(k) for k in K] + [c + Vector((q.uniform(-.8, .8), q.uniform(-.8, .8), min(H, 40.) - 1.2))]
        for i, o in enumerate(TH[t * 6:t * 6 + 6]):
            e = DI[i]; ae = math.atan2(e.y - c.y, e.x - c.x) if i < 5 else q.uniform(0, 6.28); a0 = ae - w; P, rr = [], []; dr = q.uniform(4.0, 7.6) * to
            for u in (0, .22, .45, .68, .86): s = dr * (1 - u) ** 1.25 + 1.15 * to; a = a0 + .5 * math.sin(u * 5 + i) * (1 - u); x, y = c.x + s * math.cos(a), c.y + s * math.sin(a); P.append(Vector((x, y, cd(x, y) - .34 + .42 * to * min(1, u * 2) + 2.4 * to * u ** 4))); rr.append((.10 + .42 * u ** .8) * to)
            for j in range(9): u = j / 8; z = 3.6 * to + (hc - 3.6 * to) * u; R0 = to * (.62 * (1 - u) ** 1.6 + .42); a = a0 + w * u; P.append(tr(z) + Vector((R0 * math.cos(a), R0 * math.sin(a), 0))); rr.append((.50 - .18 * u) * to)
            p0 = P[-1].copy(); ez = e - Z * .5; [(P.append(p0 + Vector(((ez.x - p0.x) * u, (ez.y - p0.y) * u, (ez.z - p0.z) * u ** .74))), rr.append((.32 - .23 * u) * to)) for u in (.25, .5, .75, 1.)]; L = Luoi(); soi_(L, P, rr, 0, 9); D.thay(o.name, L, B4[0], goc=60)
            if i < 5:
                r = q.uniform(2.9, 3.9); lat = (-math.cos(ae) * .07, -math.sin(ae) * .07); sd = 4400 + t * 7 + i; D.thay(TA[t * 5 + i].name, tan_la(Luoi(), e - Z * r * .22, r, sd, (0, 1, 2), 12, lat, phan_='mang'), B4[1], goc=180); D.thay(LU[t * 5 + i].name, tan_la(Luoi(), e - Z * r * .22, r, sd, (0, 1, 2), 12, lat, phan_='gan'), *B4[1:], goc=180)
                p1 = P[-3]; a = ae + q.choice((-1, 1)) * q.uniform(.8, 1.3); l = q.uniform(2.4, 4.0); p2 = p1 + Vector((math.cos(a) * l, math.sin(a) * l, l * .45)); L = Luoi(); soi_(L, [p1, p1.lerp(p2, .5) + Z * .35, p2], [.17 * to, .11 * to, .06 * to], 0, 6); tan_la(L, p2 - Z * .25, q.uniform(1.4, 2.2), sd + 900, (1, 2, 3), 8); D.thay(CA[t * 5 + i].name, L, *B4, goc=80)
        TOP[t % 3].append((tuple(DI[5] - Z * .4), q.uniform(0, 360), q.uniform(.8, 1.1)))
    [D.nhan(f'tan_ngon_{i}', L, B4[1:], g, 180) for i, (L, g) in enumerate(zip(top, TOP))]; L = Luoi()
    for t, (c, H, K) in enumerate(CAY):   # nấm thân bậc thang và dây leo nối cây với cây
        for j in range(7): z = rnd.uniform(2.6, 15); a = rnd.uniform(0, 6.28); R0 = 1.05 + .5 * max(0, 1 - z / 9); s = rnd.uniform(.4, .95); [L.ell((c.x + R0 * math.cos(a), c.y + R0 * math.sin(a), z + dz), (s * 1.6, s * 1.6, h), None, kk, 12, 6) for dz, h, kk in ((0, .17, 1), (-.06, .07, 2))]
        for (c2, H2, K2) in CAY[t + 1:]: (c2 - c).length < 17 and rnd.random() < .45 and day_vong(L, c + Z * rnd.uniform(12, 18), c2 + Z * rnd.uniform(12, 18), rnd.uniform(1.6, 4.5), rnd.uniform(.04, .09), 0, 22)
    D.them('nam_than_day_leo', L, *B4[:3], goc=70)
    # ---- rìa tây bắc: cột thép và cây quấn cột nối sang CANH-029
    KH, ME = D.nhom('khung'), D.nhom('mep_rung_thep_noi_029'); CO = []
    for i, o in enumerate(ME): lo, hi = BB(o); c = (lo + hi) / 2; h = max(6.5, hi.z + 1.5); L = Luoi(); cot_h(L, (c.x, c.y), 1.7, .67, h, i + 50); D.thay(o.name, L, th, th2, bt); CO.append((c, h))
    for i, o in enumerate(KH): lo, hi = BB(o); L = Luoi(); (c, h) = CO[i]; (c2, h2) = CO[min(4, i + 1)]; i < 4 and [dam_i(L, (c.x + .3, c.y - .4, z), (c2.x - .3, c2.y + .4, z), .55, .26, 0) for z in (4.6, 8.2) if min(h, h2) > z]; dam_i(L, (c.x - .9, c.y, 4.6), (c.x - 9.4, c.y + 1.2, 4.6 - (i % 2) * 1.8), .55, .26, 0); D.thay(o.name, L, th)
    L = Luoi(); LT = Luoi(); 
    for i, (c, h) in enumerate(CO): KK = [Vector((c.x + rnd.uniform(-2, 2), c.y + rnd.uniform(-1.6, 1.6), h + rnd.uniform(.3, 2.6))) for _ in range(3)]; day_quan(L, (c.x, c.y), 1.7, .67, h, KK, 160 + i); [tan_la(LT, k - Z * .5, rnd.uniform(1.8, 2.8), 980 + i * 3 + j, (0, 1, 2), 9) for j, k in enumerate(KK)]
    D.them('than_quan_cot_noi', L, B4[0], goc=60); D.them('tan_quan_cot_noi', LT, *B4[1:], goc=180); CN = Luoi()
    for i in range(14): x, y, h = -66 - 9.2 * (i % 5) + rnd.uniform(-1, 1), 16 + 11.8 * (i // 5) + rnd.uniform(-1, 1), rnd.uniform(6, 17); cot_h(CN, (x, y), 1.7, .67, h, i + 80); i % 5 and dam_i(CN, (x + .9, y, 5.4), (x + 8.3, y, 5.4), .55, .26, 0)
    D.them('khung_thep_xa', CN, th, th2, bt)
    # ---- rừng xa, lớp nền thấp
    BC = [cay_la(Luoi(), h, 440 + i, n, tt, x) for i, (h, n, tt, x) in enumerate(((40, 7, 1.2, 1.2), (36, 6, 1.05, 1.05), (42, 6, 1.25, 1.3)))]; CH = [[] for _ in BC]
    for i in range(150):
        a = R(i * 137.5); r = 60 + 1.15 * i; x, y = r * 1.05 * math.cos(a), r * .95 * math.sin(a)
        if y < -34 and i < 110 and abs(x - 6) < 30 + .2 * abs(y): continue
        if abs(y - Yd) < 7: continue
        CH[i % 3].append(((x, y, cd(x, y) - .2), rnd.uniform(0, 360), rnd.uniform(.80, 1.12)))
    [D.nhan(f'cay_la_lon_{i}', L, B4, q, 180) for i, (L, q) in enumerate(zip(BC, CH))]; CN, DX = [[] for _ in range(4)], [[] for _ in range(4)]
    for i in range(2300):
        x, y = rnd.gauss(0, 30), rnd.gauss(-6, 24)
        if abs(y - Yd) < (4.9 if i % 9 else 3.6): continue
        (CN if i % 3 == 0 else DX)[i % 4].append(((x, y, cd(x, y) - .03), rnd.uniform(0, 360), rnd.uniform(.6, 1.7)))
    [D.nhan(f'cum_nam_{i}', cum_nam(Luoi(), 40 + i), NAM, q, 60) for i, q in enumerate(CN)]; [D.nhan(f'la_dai_{i}', duong_xi(Luoi(), 50 + i, 0, (9, 11, 7, 10)[i], (.8, 1.1, .6, 1.4)[i]), [lx], q, 180) for i, q in enumerate(DX)]
    # ---- đoàn xe đỗ hàng ngang trên quốc lộ, đèn pha rọi vào rừng, lửa trại của người đi cùng
    [an_(D, q) for q in ('xe_nho', 'kinh_moc_xe', 'san_xam_trung_bay', 'nen')]; XE = [('MAY-010', -20.4, 176), ('DAOCU-093', -14.4, 192), ('MAY-001', -6.6, 180), ('MAY-012', .4, 184), ('DAOCU-094', 6.6, 170), ('MAY-016', 13.4, 182)]
    for m, x, a in XE:
        y = Yd - (.6 if m[0] == 'M' else -1.2) - (1.0 if m == 'MAY-016' else 0); D.dat(m, (x, y, .30), a); [D.den(f'pha_{m}_{e}', 'SPOT', (x + e * .8, y + 3.6, 1.2), (0, 5200, 17000) if m[0] == 'M' else (0, 1500, 4500), (1, .50, .17), .08, (x + e * 1.6, y + 22, 4.0), spot_size=.95, spot_blend=.5) for e in (-1, 1)]
    [D.dat(m, (x, y, .30 + z), a, 1, r_) for m, x, y, z, a, r_ in (('DAOCU-077', 20.6, -18.4, -.05, 200, None), ('DAOCU-088', -10.6, -18.6, 0, 0, None), ('DAOCU-088', 3.6, -18.4, 0, 30, None), ('DAOCU-099', -2.6, -18.0, 0, 24, None), ('DAOCU-098', -3.0, -29.2, 0, 10, None), ('DAOCU-060', -3.0, -18.1, .62, 60, None))]; D.den('den_bao_trai', 'POINT', (-3.0, -18.1, 1.3), (0, 40, 70), (1, .60, .26), .08); bao = D.sang('bao_tu', (.20, .66, 1.), (2, 6, 8), (.3, .5, .5)); GO = [((-10.6, -35.2, 3.1), (-4.4, -9, 10.2), 19, 3), ((-35.0, 11.0, 1.5), (-52, 30, 9.4), 20, 2), ((62, -27, 31), (-12, -21.6, 3), 25, 1)]
    hat_sang(D, 'bao_tu_bay', ((-46, -34, .8), (44, 34, 30)), 2600, bao, (.016, .045), 44, [g[0] for g in GO]); [D.thay(o.name, hat_sang_(BB(o), i), bao, goc=180) for i, o in enumerate(D.nhom('bao_tu')) if o.name.split('.')[0] == f'{D.ma}_bao_tu']
    [D.den(f'hat_tan_{i}', 'AREA', (x, y, 15), (0, 420, 620), (.14, .50, 1), (18, 14), (x, y, 0)) for i, (x, y) in enumerate(((-28, -30), (-2, -30), (26, -28), (-24, -4), (4, -4), (30, -2), (-20, 24), (12, 24)))]; MM = vl_pho(D, (.0, .5, .9), (.05, .10, .14)); chan_troi(D, MM, 330, 760, 50, (70, 210), (0, 360), 44, 'thap_xa', (24, 48)); khi(D, 'doc', ((-.46, .52, -.62), (.62, -.70, -.26), (.4, .3, -.75)), (1.1, 1.2, 2.0), (1, 1, 1.5), .6); suong_vong(D, 'doc', ((66, 18, .08), (100, 32, .20), (150, 50, .36), (250, 90, .58)), (0, 0, 0))
    D.duong([(22, -31.4, 2.2), (9, -30.4, 2.6), (-4, -28.8, 3.4), (-10, -17.0, 4.6)], [(-2, -12, 6), (-6, -8, 9), (-8, -2, 13), (-12, 4, 18)], 22)
    return dict(goc=GO, phoi3=(-.25, .75, .70), note='Thế đất, cột và cây ở rìa tây bắc (x -57…-47, y 20…40) dùng chung bộ dựng với CANH-029 nên ghép liền được')
def hat_sang_(b, i):
    """Bào tử lớn ở đúng chỗ V1: nhân sáng, vỏ tơ xòe."""
    c = (b[0] + b[1]) / 2; q = random.Random(i); L = Luoi().ell(c, (.13, .13, .13), None, 0, 8, 6)
    for _ in range(14): d = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.4, .8))).normalized(); L.tube([c + d * .05, c + d * .22 + Z * .02], .005, 4, 0); L.ell(c + d * .23, (.022, .022, .022), None, 0, 5, 4)
    return L
