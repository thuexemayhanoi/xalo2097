"""Bộ phế liệu dùng chung: mảnh máy cũ, đống sắt, kiện xe ép."""
from sa_mac import *
from bang import _N
from nhom_048 import rang_cua

LOAI = ('rang', 'ong', 'tam', 'vanh', 'lo_xo', 'dam', 'quat', 'piston', 'cua', 'truc', 'phuy', 'to')
def mon_sat(kieu, seed=1):
    """Một mảnh phế liệu, tâm ở gốc, cỡ thật. k: 0 gỉ, 1 thép xám, 2 sơn đỏ, 3 sơn xanh, 4 đồng, 5 cao su."""
    q = random.Random(seed); L = Luoi()
    if kieu == 'rang': n = q.choice((14, 18, 24)); r = n * .0125; L.prism(rang_cua(r, n, .035), .07, (0, 0, -.035), MX @ RX(90) if 0 else None, .004, 0, 1); L.ring((0, 0, .036), r * .82, .014, 'Z', 28, 6, 1); L.lathe([(.03, -.07), (.06, -.07), (.06, .07), (.03, .07)], (0, 0, 0), 'Z', 18, 1); [L.cyl((r * .55 * math.cos(a), r * .55 * math.sin(a), 0), r * .16, .076, 'Z', 14, .002, 5) for a in [math.tau * i / 5 for i in range(5)]]
    elif kieu == 'ong': L.tube([(-.55, 0, 0), (.1, 0, 0), (.28, .06, 0), (.36, .24, 0), (.36, .55, 0)], .06, 12, q.choice((0, 0, 4))); L.ring((-.55, 0, 0), .075, .022, 'X', 18, 6, 1); L.lathe([(.05, 0), (.12, 0), (.12, .03), (.05, .03)], (.36, .55, 0), 'Y', 18, 1)
    elif kieu == 'tam': w, h = q.uniform(.5, 1.1), q.uniform(.4, .8); L.grid(10, 7, lambda u, v: Vector(((u - .5) * w, (v - .5) * h, .10 * _N.noise(Vector((u * 2.4, v * 2.4, seed))) + .06 * math.sin(u * 5 + seed) * v)), q.choice((0, 0, 2, 3)))
    elif kieu == 'vanh': L.lathe([(.05, -.03), (.07, .02), (.17, .05), (.19, .10), (.205, .11), (.22, .10), (.19, .07), (.18, -.07), (.22, -.10), (.205, -.11), (.17, -.08), (.16, .02), (.05, -.03)], (0, 0, 0), 'Z', 30, q.choice((0, 1))); [L.cyl((.115 * math.cos(a), .115 * math.sin(a), .035), .012, .03, 'Z', 6, 0, 5) for a in [math.tau * i / 5 for i in range(5)]]
    elif kieu == 'lo_xo': L.spring((0, 0, -.24), (0, 0, .24), .085, .014, 6, q.choice((0, 2, 3)), 6, 10)
    elif kieu == 'dam': l = q.uniform(.7, 1.6); [L.box((0, 0, s * .085), (l, .13, .014), .002, 1, None, 0) for s in (-1, 1)]; L.box((0, 0, 0), (l, .012, .16), 0, 1, None, 0)
    elif kieu == 'quat':
        L.cyl((0, 0, 0), .06, .08, 'Z', 16, .004, 1)
        for a in [math.tau * i / 6 for i in range(6)]: d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); L.grid(4, 3, lambda u, v: d * (.05 + .27 * u) + t * (v - .5) * (.07 + .09 * u) + Z * (v - .5) * .07 * (1 - .4 * u), q.choice((1, 4)))
    elif kieu == 'piston': L.lathe([(0, .07), (.055, .07), (.058, .06), (.058, .05), (.053, .048), (.058, .044), (.058, .034), (.053, .032), (.058, .028), (.058, -.05), (.048, -.05), (.048, .03), (0, .03)], (0, 0, .15), 'Z', 24, 1); L.box((0, 0, 0), (.032, .02, .26), .004, 1, None, 0); L.ring((0, 0, -.16), .042, .014, 'Y', 18, 6, 1)
    elif kieu == 'cua': L.grid(10, 8, lambda u, v: Vector(((u - .5) * 1.0, .04 * math.sin(v * 3) + .05 * _N.noise(Vector((u * 3, v * 3, seed))), (v - .5) * .62)), q.choice((2, 3))); [L.tube([(-.5, .02, .30), (-.38, .02, .66), (.34, .02, .68), (.5, .02, .30)], .018, 6, 0)]; L.box((.36, .05, .16), (.13, .02, .03), .006, 1, None, 1)
    elif kieu == 'truc': L.cyl((0, 0, 0), .028, 1.0, 'X', 12, .003, 1); [L.lathe([(.028, 0), (r, 0), (r, .03), (.028, .03)], (x, 0, 0), 'X', 22, k) for x, r, k in ((-.42, .14, 0), (-.1, .07, 1), (.32, .16, 0))]
    elif kieu == 'phuy': L.grid(20, 10, lambda u, v: Vector(((.28 + .012 * (abs(v * 3 % 1 - .5) < .1)) * math.cos(math.tau * u) * (1 - .35 * math.exp(-((v - .5) / .2) ** 2) * (math.cos(math.tau * u - seed) > .2)), .28 * math.sin(math.tau * u), (v - .5) * .84)), q.choice((0, 2, 3)), closeu=True); L.cyl((0, 0, .41), .275, .012, 'Z', 20, 0, 0)
    elif kieu == 'to': L.lathe([(.0, -.08), (.07, -.08), (.16, -.04), (.18, 0), (.16, .045), (.07, .07), (.05, .10), (0, .10)], (0, 0, 0), 'Z', 26, 1); L.tube([(.15, 0, -.02), (.19, .16, -.02), (.10, .28, -.02)], .06, 12, 0); L.lathe([(.05, 0), (.09, 0), (.09, .02), (.05, .02)], (.10, .28, -.02), 'Y', 16, 1)
    return L

def vl_phe(D):
    """Sáu vật liệu của phế liệu, dùng lại nếu đã có."""
    g = lambda n, f: bpy.data.materials.get(f'{D.ma}_{n}') or f()
    return [D.vl('003', .8, .5, .5, 1.0, 26), D.vl('002', .6, .4, .35, 1.2, 27), g('phe_do', lambda: D.paint((.30, .055, .03), (.42, .12, .06), ban=.5, xuoc=.2, gi=.55, coat=0, rough=.6, ten='phe_do', chip=-.02)), g('phe_xanh', lambda: D.paint((.05, .15, .19), (.12, .25, .28), ban=.5, xuoc=.2, gi=.5, coat=0, rough=.6, ten='phe_xanh', chip=-.02)), g('phe_dong', lambda: D.tron('phe_dong', (.30, .145, .055), .42, .9)), g('phe_cao_su', lambda: D.tron('phe_cao_su', (.022, .021, .020), .85))]

class KhoSat:
    """Gom vị trí từng loại mảnh rồi nhân bản một lần."""
    def __init__(s, D, ten): s.D, s.ten, s.c = D, ten, {}
    def them(s, kieu, p, rot, k=1.0): s.c.setdefault(kieu, []).append((tuple(p), tuple(rot), k))
    def dong(s, c, r, h, n, seed, to=1.0, nen=None):
        """Đống hình nón: mảnh nằm trên mặt nón, nghiêng theo sườn."""
        q = random.Random(seed); c = Vector(c)
        for _ in range(n): a = q.uniform(0, math.tau); t = math.sqrt(q.random()); x, y = r * t * math.cos(a), r * t * math.sin(a); z = h * (1 - t) ** .85; s.them(q.choice(LOAI), c + Vector((x, y, z + q.uniform(-.05, .14))), (q.uniform(-50, 50) + 22 * math.sin(a), q.uniform(-50, 50) - 22 * math.cos(a), q.uniform(0, 360)), to * q.uniform(.8, 1.35))
    def xong(s, mats):
        for i, (k, cho) in enumerate(sorted(s.c.items())):
            for v in range(2):
                if cho[v::2]: s.D.nhan(f'{s.ten}_{k}_{v}', mon_sat(k, 11 + i * 7 + v), mats, cho[v::2], 34)

def loi_dong(L, c, r, h, seed, k=0):
    """Lõi của đống sắt: gò gồ ghề để không hở nền."""
    c = Vector(c); L.grid(44, 12, lambda u, v: c + Vector((r * v * math.cos(math.tau * u), r * v * math.sin(math.tau * u), h * (1 - v) ** .85 * (1 + .25 * _N.noise(Vector((math.cos(math.tau * u) * 3 * v, math.sin(math.tau * u) * 3 * v, seed)))) - .12 + .16 * abs(_N.noise(Vector((math.cos(math.tau * u) * v * r * 2, math.sin(math.tau * u) * v * r * 2, seed + 5)))))), k, closeu=True); return L

def kien_ep(L, c, d, seed, rz=0, ks=(0, 2, 3), nu=34, nv=20):
    """Kiện xe ép: khối vuông nhàu nát, mảng sơn lẫn mảng gỉ."""
    c = Vector(c); o = Vector((seed * 5.3, seed * 2.1, 0)); Q = RZ(rz).to_3x3(); n0 = len(L.f); a, b, e = d[0] / 2, d[1] / 2, d[2] / 2
    def f(u, v):
        t, p = math.tau * u, math.pi * (v - .5) * .999; q = Vector((math.cos(p) * math.cos(t), math.cos(p) * math.sin(t), math.sin(p))); m = max(abs(q.x), abs(q.y), abs(q.z) * 1.0); q = Vector((q.x / m * a, q.y / m * b, q.z / m * e)); w = abs(_N.noise(q * 2.3 + o)) * .16 + abs(_N.noise(q * 5.5 + o)) * .09; s = 1 - w / max(.35, min(a, b, e)); return c + Q @ Vector((q.x * s, q.y * s, q.z * (1 - w * .6 / max(.35, e))))
    L.grid(nu, nv, f, ks[0], closeu=True)
    for i in range(n0, len(L.f)):
        p = sum((L.v[j] for j in L.f[i]), Vector()) / len(L.f[i]); r = _N.noise(p * .95 + o); L.k[i] = ks[0] if r < .02 else ks[1] if r < .24 else ks[2]
    r = random.Random(seed)
    for _ in range(5): p = c + Q @ Vector((r.uniform(-a, a) * .9, r.choice((-1, 1)) * b * .97, r.uniform(-e, e) * .8)); L.tube([p, p + Q @ Vector((r.uniform(-.3, .3), r.uniform(-.12, .12), r.uniform(-.25, .25)))], r.uniform(.012, .035), 6, 1)
    return L
