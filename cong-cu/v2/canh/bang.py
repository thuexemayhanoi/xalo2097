"""Bộ công cụ mùa băng: tuyết, băng trong có vết nứt, núi, mũ tuyết, nhũ băng, dấu chân khổng lồ, hạt tuyết bay, xe bị vùi."""
from khung import *
from khung import _N
from mathutils import Euler

def vl_tuyet(D, ten='tuyet', mau=((.50, .60, .74), (.80, .85, .91)), da=None, doc=(.60, .80), gon=1.0, xa=1.0):
    """Tuyết khô: hõm xanh, đỉnh sáng, gợn gió chéo; da = màu đá lộ ra ở chỗ dốc."""
    n = Nut(D, ten); lon = n.nhieu(None, .09, 5, .55); vua = n.nhieu(None, .9, 5, .6); min_ = n.nhieu(None, 26, 3, .7); g = n.N.new('ShaderNodeNewGeometry'); q = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], q.inputs[0]); nz = q.outputs[2]
    gio = n.nhieu(n.ghep(n.add(n.mul(n.x, .35), n.mul(n.y, .20)), n.add(n.mul(n.x, -1.5), n.mul(n.y, 2.6)), n.mul(n.z, .8)), 1.0, 4, .55); f = n.buoc(n.add(n.add(n.mul(lon, .5), n.mul(vua, .25)), n.mul(gio, .35)), .40, .66); m = n.tron(f, *mau); cao = n.add(n.add(n.mul(gio, .55 * gon), n.mul(vua, .45)), n.mul(min_, .03)); nh = .82
    if da:
        vo = n.nhieu(None, .35 * xa, 7, .60); th = n.nhieu(n.ghep(n.mul(n.x, .25), n.mul(n.y, .25), n.mul(n.z, 1.6)), .5 * xa, 6, .6); lo = n.buoc(n.add(nz, n.mul(n.sub(vo, .5), .75)), *doc, 1, 0); dd = n.tron(n.buoc(th, .35, .65), tuple(c * .55 for c in da), da); m = n.tron(lo, m, dd); nh = n.sub(.86, n.mul(lo, .1)); cao = n.add(cao, n.mul(n.mul(vo, lo), 2.5 / xa))
    s = n.xong(D, m, nh, noi=cao, cao=.10); n.p.inputs['Specular IOR Level'].default_value = .25; return s
def vl_bang(D, ten='bang', sau=(.012, .060, .085), nong=(.16, .34, .42), phu=.42, nut_=(.16, .55), trong=None, nham=.07):
    """Băng hồ: trong và tối ở chỗ sạch, sương muối trắng loang, hai lớp vết nứt. trong = độ trong suốt chỗ sạch (None là đặc)."""
    n = Nut(D, ten); w = n.mul(n.sub(n.nhieu(None, .5, 4, .6), .5), 2.6); P = n.ghep(n.add(n.x, w), n.sub(n.y, w), 0)
    def ne(tl, day): v = n.N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = tl; n.K.new(P, v.inputs['Vector']); return n.buoc(v.outputs['Distance'], 0., day, 1, 0)
    c1 = ne(nut_[0], .012); c2 = n.mul(ne(nut_[1], .014), n.buoc(n.nhieu(None, .22, 3, .5), .46, .60)); mo = n.nhieu(None, .13, 7, .66); su = n.buoc(mo, 1 - phu - .12, 1 - phu + .10); bot = n.mul(n.gt(n.nhieu(None, 7, 2, .5), .69), .5); tr = n.m_('MINIMUM', n.add(n.add(n.mul(su, .85), n.mul(c1, .95)), n.add(n.mul(c2, .6), n.mul(bot, .35))), 1.0)
    nen = n.tron(n.buoc(n.nhieu(None, .07, 4, .55), .35, .65), sau, nong); m = n.tron(tr, nen, (.72, .80, .87)); hat = n.nhieu(None, 18, 3, .6); return n.xong(D, m, n.add(nham, n.mul(su, n.add(.38, n.mul(hat, .25)))), noi=n.add(n.mul(n.nhieu(None, .8, 3, .5), .35), n.add(n.mul(c1, -.35), n.mul(n.mul(su, hat), .25))), cao=.03, trong=n.add(trong, n.mul(tr, 1 - trong)) if trong is not None else None)
def vl_duong_bang(D, ten='duong_dong_bang', phu=.5):
    """Mặt đường nhựa dưới lớp băng mỏng: nhựa sẫm lộ từng mảng, băng xám xanh, tuyết khô bám thành vệt gió."""
    n = Nut(D, ten); gio = n.nhieu(n.ghep(n.add(n.mul(n.x, .5), n.mul(n.y, .10)), n.sub(n.mul(n.y, .45), n.mul(n.x, .9)), 0), .42, 6, .62); mo = n.nhieu(None, .11, 6, .62); t = n.buoc(n.add(n.mul(gio, .6), n.mul(mo, .4)), .60 - phu * .22, .66 - phu * .10); b = n.buoc(n.nhieu(None, .23, 5, .6), .38, .60); hat = n.nhieu(None, 45, 2, .7); banh = n.buoc(n.ab(n.sub(n.ab(n.sub(n.fr(n.mul(n.x, 1 / 6.6)), .5)), .13)), .02, .10, 1, 0); t = n.mul(t, n.sub(1., n.mul(banh, .55)))
    m = n.tron(b, n.tron(hat, (.022, .026, .031), (.052, .058, .065)), (.13, .20, .26)); m = n.tron(t, m, (.70, .77, .85)); return n.xong(D, m, n.add(n.sub(.42, n.mul(b, .32)), n.mul(t, .42)), noi=n.add(n.mul(t, 1.0), n.mul(hat, .08)), cao=.035)
def mu_tuyet(L, c, d, h, seed=0, rz=0, k=0, n=10, M=None):
    """Đệm tuyết trên mặt phẳng: giữa dày, mép tròn thõng nhẹ. c = tâm mặt trên của vật."""
    o = Vector((seed * 1.7, seed * .9, 3)); Q = (M or Matrix.Identity(4)) @ T(c) @ RZ(rz)
    def f(u, v): a, b = 2 * u - 1, 2 * v - 1; e = max(0, 1 - abs(a) ** 5) ** .5 * max(0, 1 - abs(b) ** 5) ** .5; g = 1 + .05 * _N.noise(Vector((a * 3, b * 3, 1)) + o); return Q @ Vector((a * d[0] / 2 * g, b * d[1] / 2 * g, h * e * (.85 + .35 * _N.noise(Vector((a * d[0] * .8, b * d[1] * .8, 0)) + o)) - .02))
    L.grid(n, max(6, min(40, round(n * d[1] / max(.1, d[0])))) if d[1] > d[0] else n, f, k); return L
def bo_le(L, f0, v0, E):
    """Bỏ các mặt nằm hẳn ngoài mép mảng tuyết (độ dày bằng 0) để không lộ khung vuông trên băng trong."""
    G = [i for i in range(f0, len(L.f)) if any(E[v - v0] > .004 for v in L.f[i])]; F, K = [L.f[i] for i in G], [L.k[i] for i in G]; L.f[f0:] = F; L.k[f0:] = K; return L
def dun_tuyet(L, c, d, seed=0, rz=0, k=0, n=18, nen=None):
    """Đụn tuyết gió thổi: một sườn thoải, một sườn dốc, chân tan vào nền."""
    o = Vector((seed * 2.3, seed * 1.1, 5)); M = T(c) @ RZ(rz); E, f0, v0 = [], len(L.f), len(L.v)
    def f(u, v): a, b = 2 * u - 1, 2 * v - 1; r = math.sqrt(a * a + b * b); w = .42 * _N.noise(Vector((a * 1.5, b * 1.5, 0)) + o) + .12 * _N.noise(Vector((a * 4, b * 4, 0)) + o); e = max(0, 1 - max(0, r + w) ** 1.6); s = 1 + .55 * max(-1, min(1, a * 1.4)); E.append(e); p = M @ Vector((a * d[0], b * d[1], d[2] * e ** 1.25 * s * (.9 + .25 * _N.noise(Vector((a * 3, b * 3, 2)) + o)) - .06 * (r > .9))); p.z += (nen(p.x, p.y) - c[2]) if nen else 0; return p
    L.grid(n, n, f, k); return bo_le(L, f0, v0, E)
def nhu_bang(L, A, B, n, dai=(.2, .9), seed=0, k=0, r=.035):
    """Hàng nhũ băng dưới mép A-B."""
    q = random.Random(seed); A, B = Vector(A), Vector(B)
    for _ in range(n): p = A.lerp(B, q.random()); l = q.uniform(*dai) * q.uniform(.4, 1); a = r * (.5 + l / max(dai[1], .01)) ; L.lathe([(a, .03), (a * .82, -l * .25), (a * .42, -l * .65), (.002, -l)], (p.x + q.uniform(-.03, .03), p.y + q.uniform(-.03, .03), p.z), 'Z', 6, k)
    return L
def nui(D, ten, r0, r1, cao, seed=1, n=(230, 40), tam=(0, 0), da=(.13, .125, .125), goc=(0, 360), z0=-2, muc=None, tuyet=None, doc=(.60, .80), nhon=1.0):
    """Dãy núi vòng quanh: sống núi nhọn, sườn có khe, đá lộ chỗ dốc. muc(a) nhân độ cao theo góc (độ)."""
    L = Luoi(); a0, a1 = R(goc[0]), R(goc[1]); kin = abs(goc[1] - goc[0]) >= 359
    def f(u, v):
        a = a0 + (a1 - a0) * u; r = r0 + (r1 - r0) * v; x, y = r * math.cos(a), r * math.sin(a); s = 2.6 / r1; e = math.sin(math.pi * min(1, v * 1.25)) ** .8 if v < .8 else 1 - (v - .8) * 1.5
        h = 0; am = 1; fr = s; w = 1
        for i in range(7): q = 1 - abs(_N.noise(Vector((x * fr + seed * 7.1, y * fr - seed * 3.3, i * 5.2)))) * 1.9 * nhon; q = max(0, q) ** 2 * w; w = min(1, q * 1.6); h += q * am; am *= .5; fr *= 2.07
        return Vector((tam[0] + x, tam[1] + y, z0 + cao * h * .62 * e * (muc(math.degrees(a) % 360) if muc else 1)))
    L.grid(n[0], n[1], f, 0, closeu=kin); return D.them(ten, L, tuyet or vl_tuyet(D, ten + '_vl', da=da, doc=doc, xa=.10), goc=180)
def hat_bay(D, ten, hop, n, co=(.006, .015), seed=1, mau=(.80, .85, .92), tranh=()):
    """Hạt tuyết đang bay: mảnh nhỏ xoay ngẫu nhiên trong hộp (lo, hi)."""
    r = random.Random(seed); V, F = [], []; lo, hi = hop
    for c in [Vector([r.uniform(a, b) for a, b in zip(lo, hi)]) for _ in range(n)]:
        if any((c - Vector(q)).length < 3.2 for q in tranh): continue
        s = r.uniform(*co); e = Euler((r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))).to_matrix(); b = len(V); V += [c + e @ Vector((s * math.cos(t), s * math.sin(t), 0)) for t in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]; F.append(tuple(range(b, b + 6)))
    L = Luoi(); L.v, L.f, L.k = V, F, [0] * len(F); o = D.them(ten, L, D.tron(ten, mau, .9), goc=180); o.visible_shadow = False; return o
def dau_chan(L, c, rz, dai=2.0, lop=.24, seed=0, k=0, sau=.92, nen=None):
    """Dấu chân ba ngón dài `dai` mét lún trong lớp tuyết dày `lop`; mép mảng tuyết tan về mặt nền. Lòng dấu chân dùng vật liệu k + 1; nen(x, y) cho mảng ôm theo mặt đất dốc."""
    lu, E = [], []; v0, f0 = len(L.v), len(L.f); M = T(c) @ RZ(rz); s = dai / 2.0; o = Vector((seed * 3.1, 0, 7)); el = lambda x, y, cx, cy, a, b, g: (math.sqrt((((x - cx) * math.cos(g) + (y - cy) * math.sin(g)) / a) ** 2 + ((-(x - cx) * math.sin(g) + (y - cy) * math.cos(g)) / b) ** 2) - 1) * min(a, b)
    def f(u, v):
        x, y = (u - .5) * 3.6, (v - .5) * 3.9; m = 9
        for q in ((0, -.42, .40, .52, 0), (0, .38, .21, .78, 0), (-.52, .16, .19, .66, .52), (.52, .16, .19, .66, -.52), (0, 1.04, .15, .30, 0), (-.88, .72, .14, .27, .52), (.88, .72, .14, .27, -.52)): m = min(m, el(x, y, *q))
        lun = 1 / (1 + math.exp(max(-40, min(40, m / .034)))); vien = .26 * math.exp(-((m - .16) / .10) ** 2); r = math.sqrt((x / 1.8) ** 2 + (y / 1.95) ** 2) + .10 * _N.noise(Vector((x * 1.3, y * 1.3, 0)) + o); e = max(0, min(1, (1 - r) * 3.2)); e = e * e * (3 - 2 * e); lu.append(lun); E.append(e); p = M @ Vector((x * s, y * s, 0)); p.z = (nen(p.x, p.y) if nen else c[2]) + (lop + (.06 if nen else 0)) * e * (1 - sau * lun + vien + .10 * _N.noise(Vector((x * 4, y * 4, 1)) + o)) + (.12 * e - .07 if nen else -.012); return p
    L.grid(54, 58, f, k)
    for i in range(f0, len(L.f)):
        if sum(lu[v - v0] for v in L.f[i]) / 4 > .62: L.k[i] = k + 1
    return bo_le(L, f0, v0, E)
def tuyet_xe(L, loc, rz, h=.16, co=(1.35, 1.75, 1.45), seed=0, nap=True, k=0):
    """Tuyết đọng trên nóc, nắp máy và cốp xe con đã bỏ hoang."""
    M = T(loc) @ RZ(rz); mu_tuyet(L, (0, .25, co[2]), co[:2], h, seed, 0, k, 10, M)
    if nap: mu_tuyet(L, (0, -1.55, co[2] * .63), (co[0] * 1.05, 1.05), h * .8, seed + 1, 0, k, 9, M); mu_tuyet(L, (0, 1.85, co[2] * .70), (co[0] * 1.02, .65), h * .7, seed + 2, 0, k, 8, M)
    return L
def khi_bang(D, nang=((-.42, .55, -.62), (-.80, .42, -.20), (.45, .35, -.7)), manh=(1, 1, 1), troi=(1, 1, 1), sao=0): khi(D, 'bang', nang, manh, troi, sao)
