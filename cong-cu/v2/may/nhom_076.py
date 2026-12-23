"""MAY-076: tàu mẹ Bạch Giáp dài 3 km. Vỏ nhiều lớp tấm trắng, bụng có rãnh giữa và khe sáng xanh lạnh; kèm mảng bụng gần 30 m."""
import math, random, sys, bpy, bmesh
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kx'))
from nen import Luoi, R, Vector, Matrix
from kx_020 import Vl

def noi_(t, P):
    """Nội suy mượt qua các mốc (x, y)."""
    if t <= P[0][0]: return P[0][1]
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: k = (t - a) / (b - a); return p + (q - p) * (k * .45 + .55 * k * k * (3 - 2 * k))
    return P[-1][1]
RONG = [(-1500, 96), (-1440, 150), (-1010, 392), (-640, 470), (-280, 690), (240, 712), (705, 706), (1230, 540), (1500, 236)]
DAY = [(-1500, 104), (-1420, 82), (-1180, 14), (-1000, 0), (1200, 0), (1380, 34), (1500, 92)]
NOC = [(-1500, 135), (-1420, 150), (-1000, 214), (-300, 248), (700, 252), (1200, 226), (1500, 150)]
CAT = [(0, 0), (.33, .0), (.60, .004), (.72, .05), (.86, .185), (.97, .36), (1.0, .45), (.965, .56), (.84, .74), (.62, .90), (.34, .98), (0, 1)]
def be(s, y, v, o=0.0):
    """Mặt vỏ: v 0 giữa bụng, 1 giữa lưng; o là khoảng nhô theo pháp tuyến (mét)."""
    def p(y, v):
        i = max(0, min(1, v)) * (len(CAT) - 1); a = min(int(i), len(CAT) - 2); k = i - a; P = [CAT[max(0, min(len(CAT) - 1, a + d))] for d in (-1, 0, 1, 2)]
        f, z = [.5 * (2 * P[1][j] + (P[2][j] - P[0][j]) * k + (2 * P[0][j] - 5 * P[1][j] + 4 * P[2][j] - P[3][j]) * k * k + (3 * P[1][j] - P[0][j] - 3 * P[2][j] + P[3][j]) * k ** 3) for j in (0, 1)]
        zb, zt = noi_(y, DAY), noi_(y, NOC); return Vector((s * noi_(y, RONG) * max(0, f), y, zb + (zt - zb) * z))
    q = p(y, v)
    if o: a, b = p(y + 4, v) - p(y - 4, v), p(y, min(1, v + .01)) - p(y, max(0, v - .01)); n = a.cross(b) * s; q += n.normalized() * o if n.length > 1e-6 else Vector((0, 0, o if v > .5 else -o))
    return q
def tam(L, s, y0, y1, v0, v1, o, k, nx=6, ny=5, vat=3.0, xien=0.0, kv=None, day=-2.0):
    """Tấm giáp ôm mặt vỏ, mép vát; xien kéo hai đầu lệch nhau (mét)."""
    dv = vat / 900; Y = lambda u, v: y0 + (y1 - y0) * u + xien * (v - .5); rows = []
    for m, (e, h) in enumerate(((0, day), (0, o - vat * .6), (1, o))):
        ring = []
        for u, v in [(i / nx, 0) for i in range(nx)] + [(1, j / ny) for j in range(ny)] + [(1 - i / nx, 1) for i in range(nx)] + [(0, 1 - j / ny) for j in range(ny)]:
            uu = min(max(u, e * vat / abs(y1 - y0)), 1 - e * vat / abs(y1 - y0)); vv = min(max(v, e * dv / (v1 - v0)), 1 - e * dv / (v1 - v0)); ring.append(be(s, Y(uu, vv), v0 + (v1 - v0) * vv, h))
        rows.append(ring)
    n = len(rows[0]); V = [p for r in rows for p in r]; F = []
    for r in range(2):
        for i in range(n): a, b, c, d = r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i; F.append((a, b, c, d) if s > 0 else (d, c, b, a))
    L.raw(V, F, kv if kv is not None else k); eu, ev = vat / abs(y1 - y0), dv / (v1 - v0)
    g = [be(s, Y(eu + (1 - 2 * eu) * i / nx, ev + (1 - 2 * ev) * j / ny), v0 + (v1 - v0) * (ev + (1 - 2 * ev) * j / ny), o) for j in range(ny + 1) for i in range(nx + 1)]; q = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; L.raw(g, q if s > 0 else [f[::-1] for f in q], k)

def vl_vo(D, ten, mau=(.86, .885, .90), o=(58., 104., 36.), re=.9, nham=.40, ban=.22):
    """Vỏ sứ trắng: ô tấm nhỏ sáng tối lệch nhau rất nhẹ, đường ghép mảnh, vệt bụi kéo dọc thân, khe tối nhờ AO."""
    v = Vl(D, ten); P = v.g('ShaderNodeTexCoord', ra='Object'); S = v.g('ShaderNodeSeparateXYZ', P, ra=None); N = v.g('ShaderNodeSeparateXYZ', v.g('ShaderNodeNewGeometry', ra='Normal'), ra=None); nz = v.mt('ABSOLUTE', N.outputs[2]); phang = v.map(nz, .55, .60); dk = []; oo = []
    for i, w in enumerate(o):
        q = v.mt('DIVIDE', S.outputs[i], w); f = v.mt('ABSOLUTE', v.mt('SUBTRACT', v.mt('FRACT', q), .5)); dk.append(v.map(f, .5 - re / w, .5 - re / w * .35)); oo.append(v.mt('FLOOR', q))
    ngang = v.g('ShaderNodeMix', phang, dk[2], dk[0], data_type='FLOAT') if False else v.mt('ADD', v.mt('MULTIPLY', dk[0], phang), v.mt('MULTIPLY', dk[2], v.mt('SUBTRACT', 1.0, phang))); duong = v.mt('MAXIMUM', dk[1], ngang)
    c = v.g('ShaderNodeCombineXYZ', v.mt('MULTIPLY', oo[0], phang), oo[1], v.mt('MULTIPLY', oo[2], v.mt('SUBTRACT', 1.0, phang))); ran = v.g('ShaderNodeTexWhiteNoise', c, ra='Value'); keo = v.nhieu(v.g('ShaderNodeVectorMath', P, (1 / o[0] * .55, 1 / o[1] * .05, 1 / o[2] * .55), operation='MULTIPLY'), 1.0, 5, .6); to = v.nhieu(P, 1 / o[1] * .22, 4, .6); ao = v.g('ShaderNodeAmbientOcclusion', Distance=o[1] * .35, ra='AO', samples=4)
    k = v.mt('MULTIPLY', v.map(ran, 0, 1, .86, 1.06), v.map(to, .3, .7, .90, 1.05)); k = v.mt('MULTIPLY', k, v.mt('SUBTRACT', 1.0, v.mt('MULTIPLY', duong, .30))); k = v.mt('MULTIPLY', k, v.map(ao, .25, .85, .5, 1.0)); k = v.mt('MULTIPLY', k, v.mt('SUBTRACT', 1.0, v.mt('MULTIPLY', v.map(keo, .52, .72), ban)))
    b = v.N.new('ShaderNodeBsdfPrincipled'); m = v.g('ShaderNodeVectorMath', (*mau,), v.g('ShaderNodeCombineXYZ', k, k, k), operation='MULTIPLY'); v.K.new(m, b.inputs['Base Color']); v.K.new(v.map(ran, 0, 1, nham - .07, nham + .10), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5; v.m.diffuse_color = (*mau, 1); return v.xong(b.outputs[0])
def vl_sang(D, ten, mau, manh):
    v = Vl(D, ten); x = v.xong(v.sang((*mau, 1), manh)); x.cycles.emission_sampling = 'FRONT_BACK'; x.diffuse_color = (*mau, 1); return x

def m076(D):
    rnd = random.Random(76); VO = vl_vo(D, 'vo_su_trang'); LOT = vl_vo(D, 'lop_lot', (.60, .635, .665), (46., 82., 30.), .8, .46, .22); KHE = vl_vo(D, 'khe_sau', (.040, .052, .066), (9., 12., 6.), .6, .55, .2); XAM = vl_vo(D, 'tam_xam_lanh', (.50, .555, .60), (58., 104., 36.), .9, .42, .3); XANH = vl_sang(D, 'khe_xanh', (.16, .58, 1.0), 9.0); MO = vl_sang(D, 'den_nho', (.45, .78, 1.0), 14.0); vat = (VO, LOT, KHE, XAM, XANH, MO)
    L = Luoi(); Y = [-1500 + 3000 * i / 110 for i in range(111)]
    for s in (-1, 1): L.grid(84, 30, lambda u, v: be(s, -1500 + 3000 * u, v), 1) if s > 0 else L.grid(84, 30, lambda u, v: be(s, 1500 - 3000 * u, v), 1)
    for y in (-1500, 1500): r = [be(1, y, i / 22) for i in range(23)] + [be(-1, y, 1 - i / 22) for i in range(1, 22)]; L.raw(r, [tuple(range(len(r)))[::-1] if y > 0 else tuple(range(len(r)))], 1)
    # các dải tấm giáp lớn; khe giữa các dải lộ lớp lót tối
    DAI = [(.435, .535, 6, 172, 3), (.545, .640, 9, 236, 3), (.652, .742, 11, 300, 4), (.752, .842, 9, 206, 4), (.852, .925, 7, 262, 4), (.933, .996, 10, 148, 3)]
    for i, (v0, v1, o, w, nv) in enumerate(DAI):
        for s in (-1, 1):
            y = -1455 + 38 * (i % 3)
            while y < 1420:
                l = w * rnd.choice((.7, 1.0, 1.0, 1.35)); e = min(1452, y + l); xi = (28 if i in (1, 3) else 0) * (1 if i == 1 else -1)
                if e - y > 50: tam(L, s, y, e - 7, v0, v1, o * rnd.choice((1, 1, .72)), 3 if rnd.random() < .10 else 0, max(3, int((e - y) / 62)), nv, 3.4, xi, 1)
                y = e
    for s in (-1, 1):   # bụng: tấm trắng ôm quanh các khe sáng và hốc đón tàu
        for v0, v1, ya, yb, o in ((.150, .218, -1270, -720, 5), (.224, .300, -1270, -720, 7), (.306, .427, -1270, -505, 6), (.150, .218, 725, 1235, 5), (.224, .300, 725, 1235, 7), (.306, .427, 560, 1235, 6), (.085, .145, 1215, 1240, 4),
                                 (.010, .078, -1290, -1090, 5), (.082, .146, -1290, -1010, 6), (.152, .222, -712, -480, 5), (.228, .300, -712, -505, 6), (.120, .205, -505, 640, 4), (.152, .222, 560, 718, 5), (.228, .300, 640, 718, 6), (.010, .078, 1206, 1244, 4)):
            y = ya
            while y < yb - 20: l = rnd.choice((118, 150, 196)); e = yb if yb - y < l * 1.5 else y + l; tam(L, s, y, e - 7, v0, v1, o * rnd.choice((1, 1, .7)), 3 if rnd.random() < .12 else 0, 3, 2, 3.2, 14, 1); y = e
    D.thay('vo', L, *vat, goc=28); L = Luoi()
    for s in (-1, 1):
        for i in range(5): v0 = .06 + i * .076; tam(L, s, -1488 + 12 * i, -1300 + 34 * i, v0, v0 + .068, 6, 0, 4, 2, 3)
        for i in range(4): v0 = .56 + i * .108; tam(L, s, -1490 + 8 * i, -1310, v0, v0 + .098, 13, 0, 4, 2, 3)
    for j in range(3): L.box((0, -1500.0 + 4, 112 + j * 8), (130 - j * 26, 9, 2.6), .8, 1, None, 4)
    D.thay('mui', L, *vat, goc=28); L = Luoi()   # đuôi: năm cửa đẩy dẹt sáng xanh trong hốc tối
    for i in range(5): x = (i - 2) * 82; L.box((x, 1489, 121), (72, 20, 34 - 5 * abs(i - 2)), 5, 2, None, 0); L.box((x, 1499.2, 121), (60, 1.6, 22 - 4 * abs(i - 2)), .4, 1, None, 2); [L.box((x, 1500.2, 121 + e * (6.6 - 1.2 * abs(i - 2))), (54, .8, 3.0), .3, 1, None, 4) for e in (-1, 0, 1)]
    for s in (-1, 1): [tam(L, s, 1250 + 14 * i, 1472, .06 + i * .076, .128 + i * .076, 7, 0, 4, 2, 3) for i in range(5)]
    D.thay('duoi', L, *vat, goc=28); L = Luoi()   # rãnh bụng: máng sâu, gân ngang, xương sống sáng
    W = lambda y: noi_(y, [(-1080, 30), (-660, 78), (829, 95), (1200, 50)]); n = 64
    for s in (-1, 1):
        L.grid(n, 1, lambda u, v: Vector((s * (W(-1080 + 2280 * u) + 10 * v), -1080 + 2280 * u, -14 * (1 - v) - 1)) if s > 0 else Vector((s * (W(1200 - 2280 * u) + 10 * v), 1200 - 2280 * u, -14 * (1 - v) - 1)), 0); L.grid(n, 1, lambda u, v: Vector((s * W(1200 - 2280 * u) * (1 - .13 * v), 1200 - 2280 * u, -15 + 3 * v)) if s > 0 else Vector((s * W(-1080 + 2280 * u) * (1 - .13 * v), -1080 + 2280 * u, -15 + 3 * v)), 0)
    L.grid(n, 2, lambda u, v: Vector((W(-1080 + 2280 * u) * .88 * (1 - 2 * v), -1080 + 2280 * u, -1.5)), 2)
    for i in range(76): y = -1060 + 2240 * i / 75; w = W(y) * .87; L.box((0, y, -8), (2 * w, 5.5 if i % 5 else 12, 9 if i % 5 else 13), 1.2, 1, None, 3 if i % 5 else 0)
    for i in range(15): y = -1000 + 2120 * i / 14; [L.box((s * W(y) * .42, y + 32, -4.6), (5.5, 92, 2.4), .6, 1, None, 4) for s in (-1, 1)]
    for i in range(7): y = -820 + 1700 * i / 6; r = W(y) * .40; L.cyl((0, y, -15), r, 12, 'Z', 28, 2.0, 0); L.cyl((0, y, -20.5), r * .76, 3, 'Z', 28, .8, 2); L.ring((0, y, -21.4), r * .58, 2.2, 'Z', 28, 6, 4)
    D.thay('song_bung', L, *vat, goc=28)
    V_ = lambda y, x: next((v / 200 for v in range(20, 130) if abs(be(1, y, v / 200).x) >= x), .3)
    for s in (-1, 1):
        for i in range(5):   # mảng bụng: tấm trắng lớn, có hốc đón tàu nhỏ
            y = -385 + i * 210; L = Luoi(); a, b = V_(y, 286), min(.425, V_(y, 421)); tam(L, s, y - 96, y + 84, a, b, 9, 0 if i % 3 else 3, 5, 4, 3.4, 16, 1); c = be(s, y, (a + b) / 2, 9)
            for e in (-1, 1): L.box((c.x, y + e * 34, c.z - .2), (50, 26, 2.2), 2.0, 2, None, 2); [L.box((c.x + q * 22, y + e * 34, c.z - 1.5), (1.8, 20, .8), .2, 1, None, 5) for q in (-1, 1)]
            D.thay(f'mang_bung_{s}_{i}', L, *vat, goc=28)
        for i in range(9):   # khe sáng: máng tối vát mép, dải sáng nằm sâu bên trong
            y = -627 + i * 159; x = s * (176 + 74 * (1 - abs(y) / 1000)); L = Luoi(); q = Matrix.Rotation(R(-s * 7), 3, 'Z')
            for e in (-1, 1): L.box((x + e * 14.5, y, -5), (8, 126, 10), 2.4, 2, q, 0); L.box((x, y + e * 61, -5), (36, 8, 10), 2.4, 2, q, 0)
            L.box((x, y, .4), (24, 118, 1.4), .2, 1, q, 2); [L.box((x, y - 52 + 13 * j, -3.0), (22, 2.2, 4.4), .4, 1, q, 3) for j in range(9)]; D.thay(f'khe_bung_{s}_{i}', L, *vat, goc=28); L = Luoi(); L.box((x, y, -1.2), (9.5, 108, 1.4), .3, 1, q, 4); D.thay(f'den_bung_{s}_{i}', L, *vat, goc=28)
        for i in range(7):   # nắp khoang gập ở sườn dưới, mở ra lộ khoang sáng
            y = -310 + i * 167; L = Luoi(); tam(L, s, y - 58, y + 58, .335 + .095, .335 + .195, 13.5, 3 if i % 3 == 0 else 0, 4, 3, 3.4, 0, 1, 7.0); [L.raw([be(s, y + e * 40 - 3, .455, 14), be(s, y + e * 40 + 3, .455, 14), be(s, y + e * 40 + 3, .505, 14), be(s, y + e * 40 - 3, .505, 14)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 5) for e in (-1, 1)]; o = D.thay(f'tam_xep_{s}_{i}', L, *vat, goc=28)
            H = be(s, y, .53, 13); D.xoay(f'nap_{"T" if s < 0 else "P"}{i + 1}', H, 'Y', [D.o(f'tam_xep_{s}_{i}')], lambda t, s=s, i=i: s * -34 * max(0, min(1, (math.sin(math.pi * t) * 1.7 - .10 * i))) ** 1.0)
            L = Luoi(); a = [be(s, y - 50, .44, 7.2), be(s, y + 50, .44, 7.2), be(s, y + 50, .52, 7.2), be(s, y - 50, .52, 7.2)]; L.raw(a, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 2)
            for j in range(4): L.raw([be(s, y - 42 + 24 * j + q, w, 8.0) for q, w in ((0, .45), (10, .45), (10, .51), (0, .51))], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 4)
            D.them(f'khoang_{s}_{i}', L, *vat, goc=28)
    L = Luoi()   # đèn cửa li ti, cánh cảm biến và mâm phẳng trên lưng để đọc ra cỡ 3 km
    for i in range(420):
        s = rnd.choice((-1, 1)); y = rnd.uniform(-1250, 1380); v = rnd.choice((.541, .646, .747, .847)) + rnd.uniform(-.0015, .0015); a = [be(s, y + q, v + w, 2.5) for q, w in ((0, -.0022), (rnd.choice((5, 9, 16)), -.0022), (6, .0022), (0, .0022))]; L.raw(a, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 5)
    for i in range(9): y = -900 + 235 * i; z = noi_(y, NOC); L.box((0, y, z + 4), (120 + 40 * (i % 2), 150, 16), 6, 2, None, 0); L.box((0, y, z + 13), (30, 96, 4), 1.6, 1, None, 3)
    for s in (-1, 1):
        for i in range(6): y = -200 + 210 * i; tam(L, s, y, y + 96, .655 + .02, .655 + .055, 17, 3, 3, 2, 3, 0, 1)
    D.them('chi_tiet', L, *vat, goc=28)
    gan_bung(D, vat)
    near = next(c for c in bpy.data.collections if c.name == 'MAY-076_canh_gam_30m'); near.hide_render = near.hide_viewport = False
    for o in D.new:
        if o.name.startswith('MAY-076_gam_'):
            for c in list(o.users_collection): c.objects.unlink(o)
            near.objects.link(o)
    gan = {o.name for o in near.objects}
    def truoc(n, q):
        g = n == 'can-canh.png'
        for o in D.v1 + D.new:
            if o.type != 'EMPTY': o.hide_render = (o.name in gan) != g
        for o in bpy.data.objects:
            if o.name.startswith('MAY-076_nen_'): o.hide_render = (o.name.startswith('MAY-076_nen_gan')) != g
        if g: q.data.lens = 22; q.location = Vector((5.6, -13.5, -5.6)); q.rotation_euler = (Vector((-1.6, 1.0, 1.9)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.data.clip_start = .1; q.data.clip_end = 60000
    return dict(goc=((-37, -6.5), (24, -21), (152, -7), (-62, 13)), lens=42, cao_clip=-13, canh_nen=nen_troi, truoc=truoc, khung=24, phong=1.10, note='Hai phần trong một file: collection tau_3000m (cả tàu) và canh_gam_30m (mảng bụng gần, mặc định ẩn). Bầu trời, thành phố chỉ thuộc cảnh chụp thử.')

def gan_bung(D, vat):
    """Mảng bụng gần 29 × 20 m: tấm trắng nhiều lớp, khe sáng có lá chắn, nắp tròn, ray bảo dưỡng, dải cảnh báo."""
    VO = D.vl('006', .16, .22, 0, 2.2, 1); VO2 = D.vl('006', .34, .30, 0, 2.2, 4); X = D.vl('002', .35, .3, .02, 1.6, 3); T = D.vl('019', .3, .3, 0, 1.4, 2); S, M = vat[4], vl_sang(D, 'khe_xanh_gan', (.20, .62, 1.0), 6.0); V = (VO, VO2, X, T, M, S); rnd = random.Random(30)
    for j in range(6):
        x = (j - 2.5) * 4.9; L = Luoi(); y = -10.0; k = j % 2
        L.box((x, 0, 2.42), (4.72, 20, .20), .01, 1, None, 3)
        while y < 9.9:
            l = min(10 - y, rnd.choice((1.9, 2.6, 3.3, 4.4))); a = rnd.choice((0, 0, .05, .10)); cot = [(-1.18, 2.30), (1.18, 2.30)]
            for cx, w in cot:
                if j in (2, 3) and False: continue
                hx = x + cx; tr = (abs(cx) + 0) ; L.box((hx + (.09 if cx < 0 else -.09) * -1, y + l / 2, 2.21 - a), (w - .22, l - .045, .22), .035, 2, None, k)
                if rnd.random() < .42: L.box((hx, y + l / 2, 2.085 - a), (w * .52, min(1.1, l * .45), .05), .02, 2, None, 1 - k)
                if rnd.random() < .5: [L.cyl((hx + e * (w / 2 - .30), y + q, 2.09 - a), .030, .02, 'Z', 12, .005, 2) for e in (-1, 1) for q in (.18, l - .22)]
                if rnd.random() < .11 and l > 2.4: c = (hx, y + l / 2, 2.07 - a); L.cyl(c, .52, .07, 'Z', 36, .02, k); L.ring((c[0], c[1], c[2] - .035), .40, .018, 'Z', 36, 8, 4); L.cyl((c[0], c[1], c[2] - .04), .17, .05, 'Z', 24, .012, 3)
            y += l
        D.thay(f'gam_panel_{j}', L, *V, goc=35); L = Luoi()
        for a, b in ((-9.6, -4.4), (-4.0, 4.0), (4.4, 9.6)):
            for e in (-1, 1): L.box((x + e * .16, (a + b) / 2, 2.03), (.10, b - a, .20), .03, 2, None, 0)
            L.box((x, (a + b) / 2, 2.09), (.22, b - a, .04), .004, 1, None, 4); n = int((b - a) / .30)
            for i in range(n + 1): L.box((x, a + (b - a) * i / n, 2.045), (.24, .022, .09), 0, 1, None, 2)
        D.thay(f'gam_khe_{j}', L, *V, goc=35)
    L = Luoi(); L.box((0, 0, .95), (1.30, 20, 1.5), .10, 3, None, 3)
    for i in range(11): y = -9 + 1.8 * i; L.box((0, y, .16), (1.06, .52, .06), .02, 2, None, 2); L.box((0, y + .9, .165), (.60, .055, .03), .008, 1, None, 4); [L.box((e * .70, y, .95), (.12, .34, 1.36), .03, 2, None, 0) for e in (-1, 1)]
    for e in (-1, 1): L.tube([Vector((e * .52, -10 + q, .10)) for q in range(21)], .045, 10, 2); [L.box((e * .52, -9.5 + q, .15), (.10, .07, .12), .01, 1, None, 2) for q in range(20)]
    for e in (-1, 1):  # chùm cáp chạy dọc sống
        for i in range(3): L.tube([Vector((e * (.80 + .09 * i), -10 + 20 * t / 24, 1.72 - .05 * i + .035 * math.sin(t * math.pi / 2 + i))) for t in range(25)], .032, 8, 3)
    D.thay('gam_canh_bao', L, *V, goc=35)

def nen_troi(D, B, san):
    """Trời hoàng hôn xám thép, thành phố cách bụng tàu 1.500 m, lớp mây mỏng. Chỉ phục vụ ảnh chụp thử."""
    sc = D.sc; rnd = random.Random(9)
    for o in B.col.objects:
        if o.type in ('MESH', 'LIGHT') and o is not san: o.hide_render = True
    hat = bpy.data.objects.new('MAY-076_nen_hat_sang', bpy.data.lights.new('hat_sang', 'SUN')); B.col.objects.link(hat); hat.data.energy = 8.5; hat.data.color = (.86, .90, 1.0); hat.data.angle = R(120); hat.data.use_shadow = False; hat.rotation_euler = (R(168), R(8), 0)   # sáng hắt từ mặt đất lên bụng tàu
    w = bpy.data.worlds.new('MAY-076_troi'); w.use_nodes = True; sc.world = w; v = Vl.__new__(Vl); v.m = w; v.N, v.K = w.node_tree.nodes, w.node_tree.links; v.N.clear(); P = v.g('ShaderNodeTexCoord', ra='Generated'); S = v.g('ShaderNodeSeparateXYZ', P, ra=None); z = S.outputs[2]
    tr = v.dai(v.map(z, -.10, .75), [(0, (.310, .290, .285)), (.118, (.310, .290, .285)), (.20, (.40, .345, .315)), (.38, (.235, .29, .34)), (1, (.085, .13, .185))]); a = v.g('ShaderNodeVectorMath', P, (-.62, .76, .06), operation='DOT_PRODUCT', ra='Value'); mo = v.map(z, 0, .14, 0, 1, 'SMOOTHSTEP'); g = v.mt('MULTIPLY', v.mt('POWER', v.map(a, .2, 1.0), 3.0), mo); c = v.g('ShaderNodeVectorMath', tr, v.g('ShaderNodeVectorMath', (1.5, .62, .20), Scale=g, operation='SCALE'), operation='ADD')
    q = v.g('ShaderNodeVectorMath', P, v.g('ShaderNodeCombineXYZ', 1, 1, 5.0), operation='MULTIPLY'); m = v.mt('MULTIPLY', v.map(v.nhieu(q, 2.6, 7, .62), .48, .70, 0, .55, 'SMOOTHSTEP'), mo); mix = v.g('ShaderNodeMix', data_type='RGBA', ra=None); v.K.new(m, mix.inputs[0]); v.K.new(c, mix.inputs[6]); mix.inputs[7].default_value = (.42, .40, .39, 1); bg = v.g('ShaderNodeBackground', mix.outputs[2], .95); o = v.N.new('ShaderNodeOutputWorld'); v.K.new(bg, o.inputs[0])
    def den(ten, e, col, goc, ag): q = bpy.data.lights.new(f'MAY-076_{ten}', 'SUN'); q.energy = e; q.color = col; q.angle = ag; o = bpy.data.objects.new(q.name, q); B.col.objects.link(o); o.rotation_euler = Vector(goc).to_track_quat('-Z', 'Y').to_euler()
    den('nang_xien', 4.6, (1.0, .70, .44), (.62, .42, -.12), .03); den('hat_tu_dat', 1.9, (.62, .76, .95), (.35, .45, 1), 1.4)
    def suong(ten, mau, xa=9000., cua=None):
        v = Vl(D, ten); d = v.g('ShaderNodeCameraData', ra='View Distance'); f = v.mt('SUBTRACT', 1.0, v.mt('EXPONENT', v.mt('DIVIDE', d, -xa))); b = v.g('ShaderNodeBsdfDiffuse', (*mau, 1))
        if cua: P = v.g('ShaderNodeTexCoord', ra='Object'); n = v.g('ShaderNodeTexWhiteNoise', v.g('ShaderNodeVectorMath', v.g('ShaderNodeVectorMath', P, (9, 9, 7), operation='DIVIDE'), operation='FLOOR'), ra='Value'); b = v.cong(b, v.sang((1, .72, .40, 1), v.mt('MULTIPLY', v.mt('GREATER_THAN', n, .91), v.mt('MULTIPLY', cua, v.mt('SUBTRACT', 1.0, v.mt('ABSOLUTE', v.g('ShaderNodeSeparateXYZ', v.g('ShaderNodeNewGeometry', ra='Normal'), ra=None).outputs[2]))))))
        return v.xong(v.tron(f, b, v.sang((.310, .290, .285, 1), .95)))
    def luoi(ten, L, *mt):
        me = L.mesh('MAY-076_nen_' + ten) if hasattr(L, 'mesh') else None
        if me is None: me = bpy.data.meshes.new('MAY-076_nen_' + ten); me.from_pydata(L.v, [], L.f)
        o = bpy.data.objects.new('MAY-076_nen_' + ten, me); B.col.objects.link(o); [me.materials.append(q) for q in mt]; return o
    for i in range(-2, 3):
        for j in range(-1, 4):
            for g in [g for g in D.v1 + D.new if g.name.startswith('MAY-076_gam_') and (i or j)]: k = bpy.data.objects.new(f'MAY-076_nen_gan_{g.name[8:]}_{i}_{j}', g.data); B.col.objects.link(k); k.location = (i * 29.4, j * 20, 0)
    H = -1500; L = Luoi(); L.raw([Vector((x, y, H)) for x, y in ((-6e4, -6e4), (6e4, -6e4), (6e4, 6e4), (-6e4, 6e4))], [(0, 1, 2, 3)]); luoi('dat', L, suong('nen_dat', (.050, .052, .056))); L = Luoi()
    for i in range(-46, 47):
        for j in range(-46, 47):
            x, y = i * 190 + rnd.uniform(-22, 22), j * 190 + rnd.uniform(-22, 22); r = math.hypot(x, y)
            if r > 8800 or rnd.random() < .10 or abs(x + .35 * y - 1500) < 170: continue
            h = (28 + 90 * rnd.random() ** 2) * (1 + 2.1 * math.exp(-(r / 2600) ** 2)) + (150 * rnd.random() if rnd.random() < .07 else 0); a, b = rnd.uniform(34, 66), rnd.uniform(34, 66); L.raw([Vector((x + p * a, y + q * b, z_)) for z_ in (H, H + h) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    luoi('nha', L, suong('nen_nha', (.085, .088, .095), 9000., 1.1)); v = Vl(D, 'nen_may'); P = v.g('ShaderNodeTexCoord', ra='Object'); n = v.nhieu(P, .00052, 8, .62); a = v.map(n, .55, .74, 0, .62, 'SMOOTHSTEP'); r = v.g('ShaderNodeVectorMath', P, operation='LENGTH', ra='Value'); a = v.mt('MULTIPLY', a, v.map(r, 5200, 13000, 1, 0)); M = v.xong(v.tron(a, v.trong(), v.sang((.40, .365, .34, 1), .85))); L = Luoi(); L.raw([Vector((x, y, -430)) for x, y in ((-14000, -14000), (14000, -14000), (14000, 14000), (-14000, 14000))], [(0, 1, 2, 3)]); luoi('may', L, M)
    q = bpy.data.lights.new('MAY-076_nen_gan_den', 'AREA'); q.energy = 3800; q.size = 26; q.color = (1, .80, .60); o = bpy.data.objects.new(q.name, q); B.col.objects.link(o); o.location = (26, -30, -16); o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
