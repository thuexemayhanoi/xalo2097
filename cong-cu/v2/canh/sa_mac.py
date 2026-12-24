"""Bộ dựng chung cho bối cảnh mùa cát đỏ: cát gợn gió, núi bàn phân tầng, bụi khô, màn bụi."""
from bang import *
from bang import _N
RX = lambda g: Matrix.Rotation(R(g), 4, "X"); RY = lambda g: Matrix.Rotation(R(g), 4, "Y")

def vl_cat(D, ten='cat', mau=((.31, .175, .095), (.56, .36, .205)), gon=1.0, tl=1.0, soi=.35):
    """Cát khô: gợn sóng theo gió, mảng đậm nhạt, sỏi nhỏ; tl = cỡ gợn."""
    n = Nut(D, ten); lon = n.nhieu(None, .045, 5, .55); vua = n.nhieu(None, .55, 6, .62); min_ = n.nhieu(None, 34, 3, .7); w = n.mul(n.sub(n.nhieu(None, .16, 3, .5), .5), 5.); g = n.N.new('ShaderNodeNewGeometry'); q = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], q.inputs[0]); phang = n.buoc(q.outputs[2], .80, .97)
    s = n.m_('SINE', n.mul(n.add(n.add(n.mul(n.x, .55), n.mul(n.y, 1.0)), w), 9. / tl)); s = n.mul(n.add(n.mul(s, .5), .5), n.mul(n.buoc(lon, .44, .66), n.buoc(vua, .30, .62))); f = n.buoc(n.add(n.add(n.mul(lon, .55), n.mul(vua, .35)), n.mul(s, .045)), .36, .66); m = n.tron(f, *mau); da = n.gt(n.nhieu(None, 6.5, 2, .5), .76 - .06 * soi); m = n.tron(n.mul(da, soi), m, tuple(c * .42 for c in mau[0])); m = n.tron(n.mul(n.sub(1., phang), .35), m, mau[0])
    r = n.xong(D, m, n.add(.80, n.mul(min_, .15)), noi=n.add(n.add(n.mul(n.mul(s, phang), .55 * gon), n.mul(vua, .9)), n.add(n.mul(min_, .05), n.mul(da, .12))), cao=.055); n.p.inputs['Specular IOR Level'].default_value = .2; return r

def vl_da_do(D, ten='da_do', mau=((.115, .040, .024), (.33, .135, .068), (.50, .27, .15)), day=5.0):
    """Đá trầm tích đỏ: vỉa ngang đậm nhạt uốn nhẹ, vệt nước chảy dọc, cát đọng trên mặt nằm."""
    n = Nut(D, ten); lon = n.nhieu(None, .03, 5, .6); vua = n.nhieu(None, .32, 7, .64); z = n.add(n.z, n.mul(n.sub(lon, .5), 9.)); v1 = n.nhieu(n.ghep(n.mul(n.x, .012), n.mul(n.y, .012), n.mul(z, 1 / day)), 1., 6, .66); doc = n.nhieu(n.ghep(n.mul(n.x, .45), n.mul(n.y, .45), n.mul(n.z, .04)), 1., 5, .6); f = n.add(n.mul(v1, .70), n.mul(vua, .30)); m = n.dai(f, [(.30, mau[0]), (.46, mau[1]), (.56, mau[0]), (.64, mau[2]), (.78, mau[1])]); m = n.tron(n.mul(n.buoc(doc, .55, .75), .45), m, tuple(c * .55 for c in mau[0])); g = n.N.new('ShaderNodeNewGeometry'); q = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], q.inputs[0]); m = n.tron(n.buoc(n.add(q.outputs[2], n.mul(n.sub(vua, .5), .5)), .62, .86), m, (.46, .25, .125))
    return n.xong(D, m, .88, noi=n.add(n.mul(v1, 2.2), n.add(n.mul(vua, 1.3), n.mul(doc, .7))), cao=.55)

def nui_ban(L, c, r, h, seed, k=0, nu=72, nv=22, keo=(1., 1.), talus=.42):
    """Núi mặt bàn: sườn đá vụn thoải, vách đứng có rãnh, mặt trên phẳng lượn. r bán kính mặt trên."""
    o = Vector((seed * 3.1, seed * 7.7, 0)); c = Vector(c)
    P = [(1.95, -.04), (1.62, .10), (1.36, .24), (1.17, talus - .02), (1.10, talus), (1.075, .58), (1.055, .60), (1.04, .80), (1.0, .955), (.96, 1.0), (.60, 1.02), (0.001, 1.03)]
    def f(u, v):
        a = math.tau * u; t = v * (len(P) - 1); i = min(int(t), len(P) - 2); q = t - i; rr = P[i][0] * (1 - q) + P[i + 1][0] * q; z = P[i][1] * (1 - q) + P[i + 1][1] * q; d = Vector((math.cos(a), math.sin(a), 0)); vach = max(0, min(1, (z - talus * .6) / .15)) * (rr > .5); g = 1 + .34 * _N.noise(d * 1.1 + o) + .16 * _N.noise(d * 2.7 + o) + vach * (.085 * _N.noise(d * 8 + o + Vector((0, 0, z * 1.5))) - .05 * abs(_N.noise(d * 19 + o)) + .022 * math.sin(z * 34)) + (1 - vach) * .10 * _N.noise(d * 5 + o + Vector((0, 0, z * 4))); return c + Vector((d.x * r * rr * g * keo[0], d.y * r * rr * g * keo[1], h * (z + (.03 * _N.noise(Vector((d.x * rr * 3, d.y * rr * 3, seed))) if z > .9 else 0))))
    L.grid(nu, nv, f, k, closeu=True); return L

def bui_kho(L, c, r, seed, k=0):
    """Bụi cây khô: cành mảnh toả từ gốc, chia hai lần."""
    q = random.Random(seed); c = Vector(c)
    for _ in range(q.randint(9, 15)):
        a, e = q.uniform(0, math.tau), q.uniform(.35, 1.25); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = c + d * r * q.uniform(.45, .65); L.tube([c, p], .012 * r + .003, 4, k)
        for _ in range(3): d2 = (d + Vector((q.gauss(0, .45), q.gauss(0, .45), q.gauss(.1, .35)))).normalized(); L.tube([p, p + d2 * r * q.uniform(.25, .5)], .006 * r + .002, 3, k)
    return L

def khi_cat(D, nang=((-.46, .50, -.70), (-.82, .42, -.17), (.45, .35, -.7)), manh=(1, 1, 1), troi=(1, 1, 1), sao=1.0): khi(D, 'cat', nang, manh, troi, sao)

def man_bui(D, ds, rong=900, ten='man_bui', mau=((.80, .58, .39), (.80, .37, .17), (.080, .056, .068))):
    """Màn bụi xa: ds = [(y, cao, đậm)]."""
    [D.man_suong(f'{ten}_{i}', (0, y, -1), rong, h, mau, (k,) * 3) for i, (y, h, k) in enumerate(ds)]

def nhan_cat(D, ten, nen, tam, ban, n, mat, seed=1, co=((1.2, 4.6), (.5, 1.6), (.08, .34)), goc_=24, tranh=lambda x, y: False):
    """Đụn cát nhỏ gió dồn rải ngẫu nhiên."""
    q = random.Random(seed); L = Luoi(); i = 0
    while i < n:
        x, y = tam[0] + q.uniform(-1, 1) * ban[0], tam[1] + q.uniform(-1, 1) * ban[1]
        i += 1
        if not tranh(x, y): dun_tuyet(L, (x, y, nen(x, y) - .03), (q.uniform(*co[0]), q.uniform(*co[1]), q.uniform(*co[2])), i + seed * 50, goc_ + q.uniform(-12, 12), 0, 14)
    return D.them(ten, L, mat, goc=180)

def o_nut(L, x0, x1, y0, y1, co, seed, z, tranh=lambda x, y: False, ke=.05, day=.17, k=0, ck=1):
    """Mặt bùn khô nứt thành phiến thật: ô Voronoi trên lưới xê dịch, mỗi phiến cong mép lên. ke = nửa khe nứt."""
    r = random.Random(seed); nx, ny = math.ceil((x1 - x0) / co), math.ceil((y1 - y0) / co); P = {(i, j): Vector((x0 + (i + .5 + r.uniform(-.42, .42)) * (x1 - x0) / nx, y0 + (j + .5 + r.uniform(-.42, .42)) * (y1 - y0) / ny)) for i in range(-2, nx + 2) for j in range(-2, ny + 2)}
    for i in range(nx):
        for j in range(ny):
            c = P[i, j]
            if tranh(c.x, c.y): continue
            Q = [Vector(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if not (a or b): continue
                    d = P[i + a, j + b] - c if (i + a, j + b) in P else None
                    if d is None: continue
                    m, h = c + d / 2 - d.normalized() * ke * (1 + .7 * _N.noise(Vector((c.x + d.x / 2, c.y + d.y / 2, seed)))), d; W = []
                    for e in range(len(Q)):
                        p, q = Q[e], Q[(e + 1) % len(Q)]; sp, sq = (p - m).dot(h), (q - m).dot(h)
                        if sp <= 0: W.append(p)
                        if (sp < 0) != (sq < 0) and sp != sq: W.append(p.lerp(q, sp / (sp - sq)))
                    Q = W
                    if len(Q) < 3: break
                if len(Q) < 3: break
            if len(Q) < 3: continue
            B = []
            for e in range(len(Q)):
                p, q = Q[e], Q[(e + 1) % len(Q)]; n = max(1, round((q - p).length / (co * .20))); B += [p.lerp(q, t / n) for t in range(n)]
            g = sum(B, Vector((0, 0))) / len(B); B = [p.lerp(g, .05) + Vector((_N.noise(Vector((p.x * 5, p.y * 5, 1))), _N.noise(Vector((p.x * 5, p.y * 5, 7))))) * co * .055 for p in B]; n = len(B); cong_ = r.uniform(.012, .055) * co; ng = Vector((r.uniform(-.03, .03), r.uniform(-.03, .03))); zz = z + r.uniform(-.012, .018); H = lambda p, t: Vector((p.x, p.y, zz + cong_ * t ** 3 + (p - g).dot(ng) + .012 * _N.noise(Vector((p.x * 2.2, p.y * 2.2, 3)))))
            V = [Vector((p.x, p.y, z - day)) for p in [q.lerp(g, .07) for q in B]] + [H(p, 1.) - Z * .012 for p in B] + [H(p.lerp(g, .05), .97) for p in B] + [H(p.lerp(g, .38), .6) for p in B] + [H(g, 0)]; F = [(o * n + e, o * n + (e + 1) % n, (o + 1) * n + (e + 1) % n, (o + 1) * n + e) for o in range(3) for e in range(n)] + [(3 * n + e, 3 * n + (e + 1) % n, 4 * n) for e in range(n)]; f0 = len(L.f); L.raw(V, F, k)
            for q in range(f0, f0 + n): L.k[q] = ck
    return L

def cay_xanh(L, goc, cao, seed, kt=0, kl=1, tan=1.0, sau=5):
    """Cây tán rộng: thân xoắn, cành chia bốn lần, lá bản dẹt mọc quanh cành nhỏ."""
    q = random.Random(seed); la = []
    def canh(p, d, l, r, s):
        Q = [p]; e = d.copy()
        for _ in range(5): e = (e + Vector((q.gauss(0, .16), q.gauss(0, .16), q.gauss(.02, .10)))).normalized(); Q.append(Q[-1] + e * l / 5)
        L.tube(Q, r, max(5, int(5 + r * 24)), kt, rf=lambda t: 1 - .38 * t)
        if s <= 1: la.extend((Q[j], l) for j in (2, 3, 4, 5))
        if s: [canh(Q[-1 - (i > 1)], (e * .55 + Vector((q.gauss(0, .75), q.gauss(0, .75), q.gauss(.18, .30))) * tan).normalized(), l * q.uniform(.62, .86), r * q.uniform(.50, .64), s - 1) for i in range(3)]
    canh(Vector(goc), Vector((q.uniform(-.12, .12), q.uniform(-.12, .12), 1)).normalized(), cao * .36, cao * .050, sau - 1)
    for p, l in la:
        for _ in range(9): c = p + Vector((q.gauss(0, .30), q.gauss(0, .30), q.gauss(.02, .20))); t = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(-.2, .5))).normalized() * q.uniform(.13, .24); n = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).cross(t).normalized() * t.length * .34; L.raw([c, c + t * .5 + n, c + t, c + t * .5 - n], [(0, 1, 2, 3)], kl)
    return L

def don_cat(x, y, cao=9., l1=62., seed=0., goc=28.):
    """Đồi cát có sống nhọn: sườn đón gió thoải, sườn khuất gió dốc, chồng gợn đồi nhỏ."""
    c, s = math.cos(R(goc)), math.sin(R(goc)); u, v = x * c + y * s, -x * s + y * c; P = lambda q, a: (min(1, q / a)) ** 1.35 if q < a else 1 - ((q - a) / (1 - a)) ** .92
    w = 24 * _N.noise(Vector((u * .011 + seed, v * .013, 1))) + 9 * _N.noise(Vector((u * .035, v * .035 + seed, 2))); a = P(((u + w) / l1) % 1, .70); A = .30 + .95 * max(0, .5 + .9 * _N.noise(Vector((x * .010 + seed, y * .010, 5)))); w2 = 7 * _N.noise(Vector((x * .035, y * .035, seed + 8))); b = P(((u * .93 + v * .36 + w2) / 19.) % 1, .68); return cao * A * a + cao * .075 * b * (.3 + .7 * a) + .05 * _N.noise(Vector((x * .22, y * .22, 3)))

def vl_muoi(D, ten='muoi', trong=0.):
    """Vỏ muối kết tinh: trắng ngà, hạt lấp lánh, loang hồng đất ở chỗ trũng."""
    n = Nut(D, ten); a = n.nhieu(None, .22, 5, .6); b = n.nhieu(None, 3.5, 6, .7); c = n.nhieu(None, 60, 3, .7); m = n.tron(n.buoc(n.add(n.mul(a, .6), n.mul(b, .4)), .38, .60), (.50, .40, .33), (.82, .80, .76)); m = n.tron(n.mul(n.gt(c, .62), .6), m, (.94, .94, .93)); r = n.xong(D, m, n.sub(.72, n.mul(n.gt(c, .64), .40)), noi=n.add(n.mul(b, .7), n.mul(c, .22)), cao=.03); n.p.inputs['Subsurface Weight'].default_value = .12; return r

def vl_nhua_cat(D, ten='nhua_cat', phu=.0, mau=((.052, .046, .042), (.105, .090, .078))):
    """Mặt nhựa cũ nứt, cát tràn theo mảng; phu tăng thì cát nhiều."""
    n = Nut(D, ten); a = n.nhieu(None, .5, 6, .62); h = n.nhieu(None, 40, 2, .7); c = n.nhieu(None, .16, 5, .6); v = n.N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .42; n.K.new(n.pos, v.inputs['Vector']); nu = n.buoc(v.outputs['Distance'], .0, .018, 1, 0); m = n.tron(n.buoc(a, .35, .7), *mau); m = n.tron(nu, m, (.020, .018, .016)); k = n.buoc(n.add(n.mul(a, .5), n.mul(c, .5)), .52 - phu, .64 - phu); m = n.tron(n.mul(k, .85), m, (.42, .255, .140)); return n.xong(D, m, .86, noi=n.add(n.mul(h, .35), n.mul(nu, -.8)), cao=.02)

def cot_dien(L, h=30., k=0, ks=1):
    """Tháp điện cao thế dạng giàn, ba tầng xà."""
    w = lambda z: 3.0 * (1 - z / h) ** .75 + .45; T_ = [h * q for q in (0, .16, .30, .43, .55, .66, .76, .85, .93, 1)]; g = lambda i, z: Vector(((-1, 1, 1, -1)[i] * w(z), (-1, -1, 1, 1)[i] * w(z), z))
    for z0, z1 in zip(T_, T_[1:]):
        for i in range(4): j = (i + 1) % 4; L.tube([g(i, z0), g(i, z1)], .11, 6, k); L.tube([g(i, z0), g(j, z1)], .05, 5, k); L.tube([g(j, z0), g(i, z1)], .05, 5, k); L.tube([g(i, z1), g(j, z1)], .05, 5, k)
    for z, r in ((h * .60, 6.4), (h * .76, 5.2), (h * .91, 3.8)):
        for s in (-1, 1): [L.tube([Vector((s * w(z), e * w(z), z)), Vector((s * r, 0, z + .5))], .07, 5, k) for e in (-1, 1)]; [L.tube([Vector((s * w(z + 1.6), e * w(z + 1.6), z + 1.6)), Vector((s * r, 0, z + .5))], .06, 5, k) for e in (-1, 1)]; [L.lathe([(0, -.05), (.16, -.02), (.05, .03)], (s * r, 0, z + .28 - .2 * q), 'Z', 10, ks) for q in range(5)]
    return L
