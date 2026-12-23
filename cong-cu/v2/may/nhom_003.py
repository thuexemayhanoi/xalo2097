"""MAY-004…006: các dạng Trâu Sắt mùa đông, giáp đợt 3, pháo đài sa mạc, dựng trên thân gốc MAY-001 V2 đã duyệt."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix, noise
from lo_001 import arc, smooth
from nhom_002 import goc_trau_sat, mat_xe, tam_on, moi_han
from bo_phan import *

def theo_banh(D, obs):
    """Gắn vật theo bánh gần nhất để quay cùng bánh."""
    K = [(e, Vector(e['goc_khop'])) for e, _, _ in D.khop if '_banh_' in e.name]
    for o in obs: c = D.bb(o)[0]; e = min(K, key=lambda q: abs(q[1].y - c.y) * 3 + (0 if (('T' in q[0].name[-3:]) == (c.x < 0)) else 1))[0]; D.gan(o, e)
def truc_o(o):
    """Hai đầu trục dài của một ống V1 và bán kính."""
    P = [o.matrix_world @ v.co for v in o.data.vertices]; a, b = min(p.y for p in P), max(p.y for p in P); A = [p for p in P if p.y < a + .02]; B = [p for p in P if p.y > b - .02]; f = lambda Q: sum(Q, Vector()) / len(Q); A, B = f(A), f(B); return A, B, max((p - A).length for p in P if p.y < a + .02)
def vl_bang(D, ten='bang', mau=(.78, .90, .97)):
    """Băng đục: tán sáng trong lòng, bọt trắng ở lõi, mặt ướt gợn."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 21; n.inputs['Detail'].default_value = 6; K.new(t.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .38; r.color_ramp.elements[0].color = (.46, .66, .80, 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (*mau, 1); K.new(n.outputs[0], r.inputs[0]); K.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .16; b.inputs['Transmission Weight'].default_value = .42; b.inputs['IOR'].default_value = 1.31; b.inputs['Subsurface Weight'].default_value = .35; b.inputs['Subsurface Radius'].default_value = (.05, .10, .14); b.inputs['Subsurface Scale'].default_value = .25; u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .006; K.new(n.outputs[0], u.inputs['Height']); K.new(u.outputs[0], b.inputs['Normal']); return m
def tuyet(L, f, nx, ny, day, k=0, seed=0.0):
    """Lớp tuyết: f(u, v) → điểm trên mặt đỡ; mép bo tròn, mặt phồng gợn."""
    g = lambda u, v: (max(0, 1 - abs(2 * u - 1) ** 3.2) * max(0, 1 - abs(2 * v - 1) ** 3.2)) ** .42
    def mep(u, v): p = f(u, v); q = noise.noise(p * 5 + Vector((seed, 3, 1))) * .5 + noise.noise(p * 14 + Vector((seed, 1, 8))) * .22; return p, q
    V = []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx, j / ny; uu = .5 + (u - .5) * (1 + .10 * noise.noise(Vector((v * 6, seed, 2)))); vv = .5 + (v - .5) * (1 + .10 * noise.noise(Vector((u * 6, seed, 7)))); p, q = mep(uu, vv); V.append(p + Vector((0, 0, -.004 + day * g(u, v) * (1 + .55 * q))))
    n = nx + 1; L.raw(V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(ny) for i in range(nx)], k)
def cuc_bang(L, c, d, k=0, seed=0, nhu=(), u=10, v=7):
    """Cục băng bám: khối gồ ghề và các nhũ rủ xuống."""
    P = Luoi().ell(c, d, u=u, v=v)
    for q in P.v: w = noise.noise(q * 11 + Vector((seed, 0, 0))) * .34 + noise.noise(q * 27 + Vector((0, seed, 0))) * .16; q += (q - Vector(c)) * w
    L.nhap(P, k)
    for p, l, r in nhu: a = noise.noise(p * 9) * .012; L.tube([p, p + Vector((a * .4, a * .3, -l * .35)), p + Vector((a, -a * .5, -l * .72)), p + Vector((a * 1.1, -a * .6, -l))], r, 6, k, rf=lambda t: (1 - t) ** .75 * (1 + .18 * math.sin(t * 19)) + .05)

def m004(D):  # Trâu Sắt mùa đông: xích quấn bốn bánh, lò sưởi hai bên có than hồng, ống nhiệt bọc vải quanh thùng, băng và tuyết bám
    goc_trau_sat(D, dz=.03); ap = mat_xe(D); rnd = random.Random(4); thep = D.vl('001', .5, .6, .30, .8, 2); xich = D.vl('003', .45, .7, .30, 1.0, 3); bang = vl_bang(D); ty = D.tron('tuyet', (.80, .85, .90), .85); ty.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .4; ty.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (.06, .08, .10); ty.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value = .2
    X = D.nhom('vong_xich'); BC = D.nhom('mat_xich_bac'); KH = [(e, Vector(e['goc_khop'])) for e, _, _ in D.khop]; LO = {}
    def mat_(L, c, t, up, l=.052, w=.034, r=.0062, k=0):   # một mắt xích hình ô van: t dọc dây, up mặt phẳng mắt
        t, up = t.normalized(), up.normalized(); a, b = l / 2 - w / 2 + .004, w / 2 - r; L.tube([c + t * x + up * y for x, y in ((a + b * .8, 0), (a + b * .5, b * .85), (-a - b * .5, b * .85), (-a - b * .8, 0), (-a - b * .5, -b * .85), (a + b * .5, -b * .85))], r, 5, k, closed=True)
    for o in X:   # dây xích vòng bên sườn lốp
        c, lo, hi = D.bb(o); cy, cz = c.y, .51; R0 = .452; L = Luoi(); n = 58
        for i in range(n): a = math.tau * i / n; q = Vector((c.x + .006 * math.sin(i * 1.7), cy + R0 * math.cos(a), cz + R0 * math.sin(a))); t = Vector((0, -math.sin(a), math.cos(a))); mat_(L, q, t, Vector((1, 0, 0)) if i % 2 else Vector((0, math.cos(a), math.sin(a))))
        D.thay(o.name, L, xich); LO.setdefault((round(cy, 1), c.x > 0), []).append(c.x)
    for i, o in enumerate(BC):   # đoạn xích ngang ôm gai lốp, mỗi nấc vắt từ sườn này sang sườn kia
        c, lo, hi = D.bb(o); cy = -1.9 if c.y < 0 else 1.75; cz = .51; a = math.atan2(c.z - .585, c.y - cy + .02); xs = sorted((.79 if c.x > 0 else -1.215, 1.215 if c.x > 0 else -.79)); rr = lambda s: .452 + .046 * min(1, 1.55 * math.sin(math.pi * min(1, max(0, s))) ** .55); L = Luoi(); n = 11; w0 = rnd.uniform(-.05, .05); P = []
        for j in range(n): s = (j + .5) / n; aa = a + w0 * math.sin(s * math.pi) + .02 * math.sin(j * 2 + i); P.append(Vector((xs[0] + (xs[1] - xs[0]) * s, cy + rr(s) * math.cos(aa), cz + rr(s) * math.sin(aa))))
        for j, p in enumerate(P): t = P[min(n - 1, j + 1)] - P[max(0, j - 1)]; r_ = Vector((0, math.cos(a), math.sin(a))); mat_(L, p, t, t.cross(r_) if j % 2 else r_ + t * .01, .058, .036, .0068)
        D.thay(o.name, L, xich)
    theo_banh(D, X + BC); CA = D.paint((.30, .095, .030), (.44, .20, .09), ban=.62, xuoc=.6, gi=.34, tl=.6, seed=6, ten='son_lo'); toi = D.tron('ruot_lo', (.010, .009, .008), .95); hong = D.tron('than_hong', (1, .30, .055), .8, 0, 7.5); den = D.paint((.022, .023, .025), (.06, .058, .055), ban=.6, xuoc=.5, gi=.30, rough=.6, tl=.6, ten='gang_den'); vai_ = D.paint((.34, .315, .27), (.44, .41, .35), ban=.65, xuoc=.1, gi=.0, rough=.95, coat=0, ten='vai_boc'); dong = D.vl('009', .5, .4, .2); BA, TU = Luoi(), Luoi()
    KE = D.nhom('khe_hop_suoi')
    for o in D.nhom('hop_suoi'):
        c, lo, hi = D.bb(o); s = 1 if c.x > 0 else -1; xf = s * 1.245; w, h = hi.y - lo.y, hi.z - lo.z; L = Luoi(); tr = lambda y, z, of=0: Vector((xf + s * of, c.y + y, c.z + z)); L.box((s * (.80 + .20), c.y, c.z), (.40, w - .02, h - .02), .030, 3, None, 0); L.box((s * 1.205, c.y, c.z + .02), (.075, w - .09, h - .13), .022, 3, None, 0)   # thân lò hai lớp vỏ
        L.box((s * 1.236, c.y - .035, c.z + .075), (.030, .40, .36), .006, 1, None, 2); L.box((s * 1.250, c.y - .035, c.z + .055), (.006, .36, .22), .002, 1, None, 3)   # hốc than sau nan
        for y_, z_, a_, b_ in ((-.035, .272, .46, .030), (-.035, -.118, .46, .030), (-.250, .077, .030, .42), (.180, .077, .030, .42)): L.box((s * 1.252, c.y + y_, c.z + z_), (.034, a_, b_), .006, 2, None, 1)
        L.box((s * 1.250, c.y - .035, c.z - .205), (.030, .34, .10), .008, 2, None, 0); L.tube([tr(-.105, -.205, .02), tr(-.105, -.205, .055), tr(.035, -.205, .055), tr(.035, -.205, .02)], .008, 8, 4); L.box((s * 1.254, c.y + .245, c.z + .10), (.022, .075, .16), .006, 2, None, 1); L.vanh((s * 1.268, c.y + .245, c.z + .135), lambda a: .020, lambda a: .029, .010, .002, 24, 'X', 4); L.cyl((s * 1.267, c.y + .245, c.z + .135), .021, .003, 'X', 20, .0005, 5); L.box((s * 1.270, c.y + .245, c.z + .140), (.002, .003, .020), 0, 1, (35, 0, 0), 2); L.cyl((s * 1.272, c.y + .245, c.z + .060), .016, .022, 'X', 16, .003, 1)
        [L.hexb((s * (1.244), c.y + a, c.z + b), .011, .008, (s, 0, 0), 4) for a in (-.285, .285) for b in (-.235, .275)]; [L.box((s * .985, c.y + e * (w / 2 - .01), c.z - .02), (.36, .012, .05), .003, 1, None, 4) for e in (-1, 1)]; L.cyl((s * .97, c.y + .16, c.z + h / 2 + .11), .052, .26, 'Z', 22, .003, 1); [L.vanh((s * .97, c.y + .16, c.z + h / 2 + z_), lambda a: .050, lambda a: .060, .018, .003, 22, 'Z', 4) for z_ in (.01, .19)]; L.lathe([(0, .075), (.05, .060), (.092, .018), (.094, .010), (.048, .036), (0, .036)], (s * .97, c.y + .16, c.z + h / 2 + .275), 'Z', 24, 1); [L.box((s * .97 + .046 * math.cos(a), c.y + .16 + .046 * math.sin(a), c.z + h / 2 + .262), (.006, .006, .06), .001, 1, None, 1) for a in (.6, 2.7, 4.8)]
        L.tube(smooth([(s * 1.13, c.y + w / 2 - .05, c.z + h / 2 - .02), (s * 1.13, c.y + w / 2 - .05, c.z + h / 2 + .05), (s * 1.13, c.y + w / 2 - .22, c.z + h / 2 + .05), (s * 1.13, c.y + w / 2 - .22, c.z + h / 2 - .02)], 2), .010, 8, 4)
        for z_ in (.36, .30): moi_han(L, [(s * 1.18, c.y - w / 2 + .05 + t * .1, c.z + h / 2 - .012) for t in range(6)], .006, 4, False, rnd=rnd) if z_ > .33 else None
        D.thay(o.name, L, CA, den, toi, hong, thep, D.tron('mat_dong_ho', (.80, .77, .68), .5), goc=36); cuc_bang(BA, (s * 1.10, c.y - w / 2 + .03, c.z - h / 2 + .01), (.075, .035, .030), 0, 3, [(Vector((s * (1.03 + .05 * j), c.y - w / 2 + .02, c.z - h / 2)), rnd.uniform(.05, .13), .009) for j in range(4)])
    for i, o in enumerate(KE): c, lo, hi = D.bb(o); s = 1 if c.x > 0 else -1; L = Luoi().prism([(-.018, -.135), (.018, -.135), (.018, .135), (-.018, .135)], .007, (s * 1.262, c.y - .016 * 0, c.z + .02), (90, 0, 90 + s * 24), .002, 0); D.thay(o.name, L, den, goc=30)
    ON = D.nhom('ong_nhiet')
    for i, o in enumerate(ON):   # ống nhiệt bọc vải, đai thép, khuỷu nối vào lò, van
        A, B, r = truc_o(o); s = 1 if A.x > 0 else -1; j = i % 3; r = .034; d = (B - A).normalized(); L = Luoi(); lg = (B - A).length; n = 90; seams = [.22 + .5 * k_ for k_ in range(7)]; L.tube([A.lerp(B, t / n) for t in range(n + 1)], r, 12, 0, rf=lambda t: 1 + .035 * math.sin(t * lg * 62) + .03 * noise.noise(Vector((t * lg * 9, i, 0))) - .10 * max(0, 1 - min(abs(t * lg - q) for q in seams) / .03))
        for q in seams: L.lathe([(r * .95, -.014), (r * 1.06, -.013), (r * 1.06, .013), (r * .95, .014)], A + d * q, tuple(d), 16, 1); L.box(A + d * q + Vector((0, 0, r * 1.15)), (.016, .020, .012), .002, 1, None, 1)
        L.lathe([(0, -.012), (r * 1.55, -.012), (r * 1.55, .012), (0, .012)], B - d * .02, tuple(d), 18, 1); L.tube(smooth([B, B + d * .035, B + d * .05 + Vector((-s * .05, 0, 0)), B + d * .05 + Vector((-s * .16, 0, 0))], 2), r * .80, 10, 1)
        if j == 1: v = A + d * 1.72; L.box(v, (.075, .075, .075), .012, 2, None, 2); L.cyl(v + Vector((s * .055, 0, 0)), .010, .06, 'X', 10, .001, 1); L.ring(v + Vector((s * .088, 0, 0)), .042, .0065, 'X', 24, 8, 3); [L.cyl(v + Vector((s * .088, 0, 0)), .0042, .080, a_, 8, 0, 3) for a_ in 'YZ']
        D.thay(o.name, L, vai_, thep, dong, D.paint((.36, .030, .018), ban=.5, xuoc=.5, gi=.2, ten='tay_van'), goc=40)
        if i in (0, 1, 2, 3, 4, 5):
            for t in range(3): p = A + d * rnd.uniform(.3, 3.2); L2 = [(p + Vector((rnd.uniform(-.01, .01), k_ * .05, -r * .8)), rnd.uniform(.03, .10), rnd.uniform(.005, .010)) for k_ in range(rnd.choice((2, 3)))]; cuc_bang(BA, p + Vector((s * .004, .04, -r * .75)), (.022, .075, .014), 0, i * 3 + t, L2, 8, 6) if j == 0 else None
    KP = Luoi()
    for s in (-1, 1):   # móc treo ống vào sườn thùng
        P_ = [truc_o(o)[:2] for o in ON if (o.matrix_world @ o.data.vertices[0].co).x * s > 0]
        for y in (.75, 1.6, 2.45): Q = [a.lerp(b, (y - a.y) / (b.y - a.y)) for a, b in P_]; z0, z1 = min(q.z for q in Q) - .06, max(q.z for q in Q) + .06; KP.box((s * 1.185, y, (z0 + z1) / 2), (.012, .045, z1 - z0), .003, 1, None, 0); [KP.box((s * 1.215, y, q.z - .040), (.075, .040, .010), .003, 1, None, 0) for q in Q]; [KP.hexb((s * 1.192, y, z), .010, .008, (s, 0, 0), 0) for z in (z0 + .02, z1 - .02)]
    D.them('moc_ong', KP, thep)
    for i, o in enumerate(D.nhom('bang_mep')):
        c, lo, hi = D.bb(o); d = (hi - lo) / 2; L = Luoi(); n = rnd.choice((3, 4, 5)); s = 1 if c.x > 0 else -1; cuc_bang(L, c, (d.x * .86, d.y * .95, d.z * .80), 0, i, [(Vector((c.x + s * d.x * rnd.uniform(.1, .7), lo.y + (hi.y - lo.y) * (k_ + .5) / n, c.z - d.z * .45)), rnd.uniform(.06, .19), rnd.uniform(.008, .014)) for k_ in range(n)], 12, 9); D.thay(o.name, L, bang, goc=70)
    noc = lambda x, y: ap((x, y, 5), (0, 0, -1))[0] or Vector((x, y, 2.63))
    for i, o in enumerate(D.nhom('mep_tuyet')): c, lo, hi = D.bb(o); L = Luoi(); tuyet(L, lambda u, v: noc(lo.x + (hi.x - lo.x) * u, lo.y + (hi.y - lo.y) * v), 14, 14, .050 + .012 * (i % 3), 0, i * 1.7); D.thay(o.name, L, ty, goc=180)
    for x0, x1, y0, y1, dy in ((-.95, -.30, -1.55, -1.10, .075), (.10, .92, -1.50, -1.08, .070), (-.90, -.35, -2.30, -1.75, .045), (.20, .90, -2.45, -2.18, .040)): tuyet(TU, lambda u, v: noc(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v), 18, 14, dy, 0, x0 * 7)
    for o in [q for q in D.v1 if q.name[8:].startswith('box')]:   # tuyết đọng góc sàn thùng
        pass
    tuyet(TU, lambda u, v: Vector((-1.0 + .50 * u, .45 + 1.9 * v, 1.165 + .045 * v)), 14, 30, .12, 0, 5); tuyet(TU, lambda u, v: Vector((.35 + .66 * u, .42 + .9 * v, 1.165 + .02 * v)), 14, 18, .14, 0, 9); D.them('tuyet_dong', TU, ty, goc=180)
    for x in [-1.05 + .15 * i for i in range(15)]: cuc_bang(BA, (x, -2.99, .845 + .006 * math.sin(x * 9)), (.085, .030, .018), 0, x * 5, [(Vector((x + rnd.uniform(-.04, .04), -3.0, .84)), rnd.uniform(.04, .17), rnd.uniform(.007, .012)) for _ in range(2)], 8, 6)   # nhũ băng ở cản trước
    D.them('nhu_bang', BA, bang, goc=70); return dict(goc=((-35, 12), (38, 12), (150, 16), (-90, 6)), can=((-1.25, .05, 1.62), .60, -62, 8), nguon='Thân gốc MAY-001 V2 của dự án; xích, lò sưởi, ống nhiệt, băng tuyết dựng mới bằng mã', trai=1.0)
