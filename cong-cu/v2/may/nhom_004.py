"""MAY-003 (và nền cho MAY-008): Trâu Sắt dạng robot 9 m. Cabin, thùng, gầm và bánh là lưới V2 của MAY-001, đi trọn đường về đúng dạng xe; tay chân, thân, đầu dựng mới."""
import math, random, bpy, numpy as np
from nen import Luoi, R, Vector, Matrix, noise
from lo_001 import arc, smooth
from nhom_002 import goc_trau_sat, moi_han
from nhom_003 import tam_giap
from bo_phan import *
from mathutils import Euler, Quaternion

def khoi(L, S, c=.08, k=0, b=.022, kin=(True, True)):
    """Khối vát tám cạnh theo chiều đứng: S = [(z, x0, x1, y0, y1[, vát])]; mép trên dưới bo b."""
    S = [tuple(s) if len(s) > 5 else (*s, c) for s in sorted(S)]
    if b:
        th = lambda s, z, e: (z, s[1] + e, s[2] - e, s[3] + e, s[4] - e, s[5]); S = [th(S[0], S[0][0], b)] + [th(S[0], S[0][0] + b, 0)] + S[1:-1] + [th(S[-1], S[-1][0] - b, 0)] + [th(S[-1], S[-1][0], b)]
    V, F = [], []
    for z, x0, x1, y0, y1, q in S: q = min(q, (x1 - x0) * .45, (y1 - y0) * .45); V += [(x0 + q, y0, z), (x1 - q, y0, z), (x1, y0 + q, z), (x1, y1 - q, z), (x1 - q, y1, z), (x0 + q, y1, z), (x0, y1 - q, z), (x0, y0 + q, z)]
    n = len(S); F = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(n - 1) for j in range(8)]
    if kin[0]: F.append(tuple(range(8))[::-1])
    if kin[1]: F.append(tuple(range((n - 1) * 8, n * 8)))
    return L.raw(V, F, k)
def tam_truoc(L, P, o, day=.10, k=0, bev=.022, huong='-Y', nghieng=0):
    """Tấm giáp đùn theo hướng nhìn; P = đa giác (ngang, đứng) quanh điểm o."""
    M = {'-Y': Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))), 'X': Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))), '-X': Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))), 'Y': Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))}[huong]
    return L.nhap(Luoi().prism(P, day, bev=bev, seg=2), k, M @ Matrix.Rotation(R(nghieng), 3, 'X'), Vector(o))
def dinh(L, P, r=.020, k=0, huong=(0, -1, 0)): [L.lathe([(r, 0), (r * .80, r * .42), (r * .35, r * .62), (0, r * .66)], p, huong, 8, k) for p in P]
def guong_(L):
    """Bản soi gương qua mặt phẳng x = 0."""
    Q = Luoi(); Q.v = [Vector((-v[0], v[1], v[2])) for v in L.v]; Q.f = [list(f)[::-1] for f in L.f]; Q.k = list(L.k); return Q
def pit(L, a, b, r, k0=0, k1=1, day=.58):
    """Xi lanh tĩnh trong một đốt."""
    a, b = Vector(a), Vector(b); d = b - a; l = d.length; d.normalize(); L.lathe([(0, 0), (r, 0), (r, l * day - .02), (r * 1.14, l * day - .015), (r * 1.14, l * day), (r * .6, l * day)], a, tuple(d), 14, k0); L.lathe([(r * .55, 0), (r * .55, l * (1 - day)), (0, l * (1 - day))], a + d * l * day, tuple(d), 12, k1); [L.ell(p, (r * 1.15,) * 3, k=k0, u=12, v=7) for p in (a, b)]
def duong(K):
    """Đường đi mượt, không vọt quá mốc: K = [(s, (x,y,z), (rx,ry,rz) độ, cỡ)] → hàm s → ma trận."""
    X = np.array([k[0] for k in K], float); A = np.array([[*k[1], *k[2], k[3]] for k in K], float); h = np.diff(X)[:, None]; d = np.diff(A, axis=0) / h; m = np.zeros_like(A); m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(np.abs(d[:-1] + d[1:]) < 1e-9, 1, d[:-1] + d[1:]), 0)
    def f(s):
        s = max(X[0], min(X[-1], s)); i = min(len(X) - 2, int(np.searchsorted(X, s, 'right')) - 1); H = X[i + 1] - X[i]; t = (s - X[i]) / H; a = (2 * t ** 3 - 3 * t * t + 1) * A[i] + (t ** 3 - 2 * t * t + t) * H * m[i] + (-2 * t ** 3 + 3 * t * t) * A[i + 1] + (t ** 3 - t * t) * H * m[i + 1]
        return Matrix.LocRotScale(Vector(a[:3]), Euler([R(q) for q in a[3:6]]), Vector((a[6],) * 3))
    return f
def buoc_bien(t):
    """0 = robot, 1 = xe. Clip: robot → xe → robot rồi thử khớp tay chân."""
    m = lambda x: x * x * (3 - 2 * x); return m(min(1, t / .37)) if t < .37 else 1 if t < .43 else 1 - m((t - .43) / .37) if t < .80 else 0
def the(t, a=.80, b=.89, c=.95):
    """Nhịp thử khớp cuối clip: lên, giữ, về."""
    m = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x))); return m((t - a) / (b - a)) * (1 - m((t - c) / (1 - c)))

buoc_mem = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x)))
def vat_lieu(D):
    return dict(thep=D.vl('001', .5, .62, .26, .55, 2), gam=D.paint((.040, .043, .046), (.10, .10, .095), ban=.6, xuoc=.6, gi=.30, rough=.55, tl=.45, ten='khung_gam'), cam=D.paint((.36, .125, .035), (.48, .24, .11), ban=.62, xuoc=.68, gi=.34, tl=.42, seed=3, ten='giap_cam'), xam=D.paint((.20, .215, .22), (.33, .335, .32), ban=.58, xuoc=.72, gi=.28, tl=.42, seed=4, ten='giap_xam'), crom=D.vl('010', .3, .35, .10), kem=D.paint((.58, .53, .42), ban=.4, xuoc=.6, gi=.05, ten='chu_kem'), cao=D.vl('021', .6, .4), khe=D.tron('khe_toi', (.008, .008, .009), .95), ong=D.tron('ong_cao_su', (.020, .020, .021), .55), den=D.tron('kinh_mat_robot', (1, .50, .13), .35, 0, 6.5), vang=D.paint((.50, .30, .035), (.58, .42, .16), ban=.55, xuoc=.7, gi=.22, tl=.5, seed=5, ten='soc_vang'))

def dan_robot(D, B):
    """Phần mở rộng của robot, dựng ở dáng đứng; trả các vật thêm theo khớp."""
    T, G, C, X, CR, KE, CA, KH, ON, DE, VA = (B[k] for k in ('thep', 'gam', 'cam', 'xam', 'crom', 'kem', 'cao', 'khe', 'ong', 'den', 'vang')); TH = {}; rnd = random.Random(3)
    def doi(goc, fn, *mat, ang=32, them=None):
        """Dựng bên trái (x > 0) một lần, soi gương sang phải; chữ thêm sau để không bị ngược."""
        for i, o in enumerate(D.nhom(goc)): c = D.bb(o)[0]; L = fn(); s = 1 if c.x > 0 else -1; L = L if s > 0 else guong_(L); them and them(L, s); D.thay(o.name, L, *mat, goc=ang)
    def moi(ten, fn, *mat, ang=32, them=None):
        for s, h in ((1, 'L'), (-1, 'R')): L = fn(); L = L if s > 0 else guong_(L); them and them(L, s); TH[f'{ten}_{h}'] = D.them(f'{ten}_{h}', L, *mat, goc=ang)
    # ---- đùi
    def dui():
        L = khoi(Luoi(), [(3.02, .56, 1.22, -.30, .32), (3.22, .44, 1.34, -.40, .42), (3.62, .39, 1.41, -.44, .47), (4.02, .40, 1.40, -.42, .46), (4.30, .52, 1.27, -.33, .35)], .12, 0); [khoi(L, [(3.30, x0, x1, -.27, .30), (4.00, x0 + .01, x1 - .01, -.30, .32)], .05, 1, .015) for x0, x1 in ((.345, .42), (1.38, 1.47))]
        for y in (-.16, .02, .20): L.box((1.475, y, 3.62), (.020, .055, .42), .008, 1, None, 2)
        L.cyl((1.33, 0, 4.21), .27, .22, 'X', 30, .025, 1); L.cyl((1.45, 0, 4.21), .15, .05, 'X', 24, .012, 0); [L.hexb((1.44, .205 * math.cos(a), 4.21 + .205 * math.sin(a)), .024, .020, 'X', 0, False) for a in [math.tau * i / 8 for i in range(8)]]; [pit(L, (x, .50, 4.02), (x, .43, 3.10), .062, 1, 3) for x in (.66, 1.10)]; L.tube(smooth([(.88, .40, 4.22), (.88, .62, 4.00), (.92, .60, 3.55), (.90, .46, 3.12)], 2), .034, 9, 4); return L
    doi('dui_tam', dui, T, G, KH, CR, ON)
    def cap():
        L = Luoi(); P = [(-.40, .49), (.40, .49), (.47, .34), (.38, -.27), (.24, -.47), (-.24, -.47), (-.38, -.27), (-.47, .34)]; tam_truoc(L, P, (.89, -.50, 3.76), .11, 0, .028); tam_truoc(L, [(x * .62, z * .66 + .02) for x, z in P], (.89, -.575, 3.77), .06, 0, .018); [L.box((.89 + x, -.606, 3.90), (.045, .030, .24), .008, 1, None, 1) for x in (-.14, -.05, .05, .14)]
        dinh(L, [(.89 + x * .87, -.556, 3.76 + z * .87) for x, z in P], .024, 2); [L.box((.89 + s * .30, -.45, z), (.10, .16, .07), .012, 1, None, 2) for s in (-1, 1) for z in (3.50, 4.05)]; return L
    doi('cap_dui', cap, C, KH, T)
    # ---- gối và ống chân
    def goi():
        L = Luoi(); L.lathe([(0, -.40), (.17, -.40), (.20, -.37), (.20, -.33), (.285, -.32), (.30, -.29), (.30, -.10), (.255, -.09), (.255, .09), (.30, .10), (.30, .29), (.285, .32), (.20, .33), (.20, .37), (.17, .40), (0, .40)], (.89, .06, 2.80), 'X', 30, 0); [L.hexb((.89 + s * .315, .06 + .235 * math.cos(a), 2.80 + .235 * math.sin(a)), .022, .018, (s, 0, 0), 1, False) for s in (-1, 1) for a in [math.tau * i / 8 for i in range(8)]]; khoi(L, [(2.86, .70, 1.08, -.13, .26), (3.10, .62, 1.16, -.20, .30)], .05, 0); return L
    doi('khop_goi_tach', goi, G, T)
    def ong():
        L = khoi(Luoi(), [(.62, .52, 1.36, -.22, .44), (.80, .42, 1.46, -.32, .56), (1.22, .38, 1.50, -.37, .62), (1.70, .44, 1.44, -.35, .56), (2.10, .54, 1.33, -.26, .42), (2.44, .62, 1.18, -.18, .32), (2.62, .68, 1.10, -.12, .24)], .13, 0)
        for x in (.70, 1.18): L.tube(smooth([(x, .46, 2.30), (x, .64, 2.12), (x, .74, 1.70), (x, .72, 1.10)], 2), .074, 14, 1); L.lathe([(.074, 0), (.098, .02), (.098, .16), (.078, .18), (.060, .17), (.060, .03)], (x, .72, 1.12), (0, .04, -1), 16, 1)
        khoi(L, [(1.00, 1.46, 1.55, -.26, .44, .05), (1.50, 1.44, 1.53, -.30, .46, .05), (1.98, 1.36, 1.45, -.20, .34, .05)], .05, 2, .016); khoi(L, [(1.00, .335, .42, -.22, .40, .05), (1.98, .45, .53, -.16, .30, .05)], .05, 2, .016); [L.box((1.548 - .010 * i, .10, 1.62 - .075 * i), (.016, .36, .030), .005, 1, (0, 4, 0), 3) for i in range(4)]; dinh(L, [(1.545, y, z) for y in (-.20, .38) for z in (1.10, 1.36)], .022, 1, (1, 0, 0)); pit(L, (.94, .58, 2.20), (.94, .54, .74), .060, 1, 4); return L
    doi('ong_chan', ong, G, T, C, KH, CR, them=lambda L, s: L.text('09', .30, (s * 1.553, .09, 1.22), (90, 0, 90 * s), 1, .006, min_=4))
    def giuong():
        L = Luoi(); P = [(-.30, .50), (.30, .50), (.42, .30), (.45, -.22), (.33, -.50), (-.33, -.50), (-.45, -.22), (-.42, .30)]; tam_truoc(L, P, (.94, -.43, 1.46), .12, 0, .030); tam_truoc(L, [(-.10, .44), (.10, .44), (.17, -.30), (.09, -.46), (-.09, -.46), (-.17, -.30)], (.94, -.51, 1.46), .07, 1, .020); [L.box((.94 + s * .275, -.500, 1.44 - .085 * i), (.17, .030, .032), .008, 1, (0, s * 12, 0), 2) for s in (-1, 1) for i in range(4)]; dinh(L, [(.94 + x * .88, -.492, 1.46 + z * .89) for x, z in P], .024, 1); return L
    doi('giuong_ong_chan', giuong, C, T, KH)
    # ---- bàn chân
    def de():
        L = khoi(Luoi(), [(.05, .36, 1.52, -.66, .46), (.17, .34, 1.54, -.70, .50), (.30, .38, 1.50, -.62, .47), (.46, .50, 1.38, -.38, .36), (.60, .62, 1.26, -.24, .28)], .12, 0); khoi(L, [(.0, .34, 1.54, -.68, .48), (.055, .34, 1.54, -.68, .48)], .12, 1, .010); L.cyl((.94, .06, .62), .19, .92, 'X', 26, .025, 2); [L.cyl((x, .06, .62), .11, .05, 'X', 20, .010, 0) for x in (.455, 1.425)]; [pit(L, (.94 + s * .33, -.44, .30), (.94 + s * .30, -.27, .82), .042, 2, 3) for s in (-1, 1)]
        khoi(L, [(.10, .60, 1.28, .42, .66), (.34, .66, 1.22, .40, .60)], .08, 2); [L.box((x, .667, .20), (.05, .016, .15), .004, 1, None, 4) for x in (.78, .94, 1.10)]; return L
    doi('de_chan', de, G, CA, T, CR, KH)
    def mui():
        L = Luoi()
        for x0, x1 in ((.335, .925), (.955, 1.545)):
            a, b = x0, x1; V = lambda y, z0, z1, e: [(a + e, y, z0), (b - e, y, z0), (b - e, y, z1), (a + e, y, z1)]; S = [V(-.68, .06, .43, .0), V(-.92, .06, .40, .0), V(-1.18, .06, .28, .015), V(-1.32, .07, .18, .05), V(-1.36, .09, .14, .08)]; L.raw([p for s in S for p in s], [(i * 4 + (j + 1) % 4, i * 4 + j, i * 4 + 4 + j, i * 4 + 4 + (j + 1) % 4) for i in range(4) for j in range(4)] + [(0, 1, 2, 3), (19, 18, 17, 16)], 0); c = (a + b) / 2; L.box((c, -.95, .405), (.36, .34, .030), .012, 2, (7, 0, 0), 1); dinh(L, [(c + e * .13, -.95 + f * .11, .420 - f * .013) for e in (-1, 1) for f in (-1, 1)], .018, 0, (0, 0, 1))
        L.cyl((.94, -.70, .24), .13, 1.16, 'X', 22, .02, 1); return L
    doi('mui_chan', mui, C, T, ang=28)
    for i, o in enumerate(D.nhom('gai_chan')): c, lo, hi = D.bb(o); L = Luoi(); y = c.y + .02; [L.nhap(Luoi().prism([(-.26, -.055), (.26, -.055), (.23, .055), (-.23, .055)], .07, bev=.012), 0, Matrix(), Vector((c.x + e * .30, y, .036))) for e in (-1, 1)]; D.thay(o.name, L, CA, goc=30)
    # ---- chậu, thân, bụng
    o = D.o('giuong_chau'); L = khoi(Luoi(), [(4.06, -.36, .36, -.36, .42), (4.20, -.50, .50, -.46, .50), (4.52, -.72, .72, -.50, .52), (4.70, -.66, .66, -.44, .46)], .12, 0); L.cyl((0, 0, 4.21), .20, 1.52, 'X', 28, .03, 1); [L.ring((s * x, 0, 4.21), .215, .024, 'X', 28, 7, 1) for s in (-1, 1) for x in (.56, .66, .74)]; tam_truoc(L, [(-.40, .26), (.40, .26), (.30, -.12), (.13, -.34), (-.13, -.34), (-.30, -.12)], (0, -.52, 4.44), .12, 2, .028); [tam_truoc(L, [(-.20, .20), (.20, .20), (.17, -.22), (-.09, -.22)] if s > 0 else [(-.20, .20), (.20, .20), (.09, -.22), (-.17, -.22)], (s * .74, -.44, 4.50), .09, 2, .02, nghieng=-6) for s in (-1, 1)]
    L.ring((0, -.60, 4.40), .10, .026, 'Y', 26, 9, 1); L.text('9', .13, (0, -.590, 4.40), (90, 0, 0), 3, .006, min_=4); dinh(L, [(x, -.585, 4.64) for x in (-.33, -.22, .22, .33)], .020, 1); D.thay(o.name, L, G, T, C, KE, goc=32)
    o = D.o('soi_lung'); L = khoi(Luoi(), [(4.60, -.46, .46, -.24, .38), (4.95, -.40, .40, -.20, .40), (5.40, -.56, .56, -.28, .46), (5.80, -.82, .82, -.42, .52), (6.20, -.92, .92, -.48, .56)], .12, 0); [khoi(L, [(4.70 + .19 * i, -.30, .30, .34, .52), (4.83 + .19 * i, -.26, .26, .34, .55)], .06, 1, .015) for i in range(8)]; [pit(L, (s * .56, .02, 4.62), (s * .74, .04, 5.72), .075, 0, 2) for s in (-1, 1)]; [L.tube(smooth([(s * .40, -.26, 4.62), (s * (.60 + .05 * i), -.36 - .03 * i, 5.0), (s * (.50 + .05 * i), -.38, 5.45), (s * .55, -.34, 5.85)], 2), .030, 8, 3) for s in (-1, 1) for i in range(2)]; D.thay(o.name, L, G, T, CR, ON, goc=32)
    o = D.o('mang_bung'); L = Luoi()
    for i, (z, w) in enumerate(((4.80, .44), (5.03, .50), (5.26, .57), (5.49, .64))): tam_truoc(L, [(-w, .085), (w, .085), (w * .94, -.075), (.12, -.115), (-.12, -.115), (-w * .94, -.075)], (0, -.40 - .035 * i, z), .10, 0 if i % 2 else 1, .022, nghieng=-8); dinh(L, [(s * w * .84, -.462 - .035 * i, z) for s in (-1, 1)], .020, 2)
    D.thay(o.name, L, C, X, T, goc=32)
    for i, o in enumerate(D.nhom('khe_bung')): L = khoi(Luoi(), [(4.67 + .23 * i, -.40 - .06 * i, .40 + .06 * i, -.38 - .02 * i, -.10), (4.75 + .23 * i, -.42 - .06 * i, .42 + .06 * i, -.40 - .02 * i, -.10)], .08, 0, .012); D.thay(o.name, L, KH, goc=32)
    # ---- đầu: mũ thợ hàn, tấm che nắng như trên cabin, dải kính hổ phách
    o = D.o('co_tron'); L = Luoi().lathe([(.27, -.32)] + [p for i in range(5) for p in ((.27, -.27 + .10 * i), (.235, -.25 + .10 * i), (.235, -.20 + .10 * i), (.27, -.18 + .10 * i))] + [(.27, .26), (0, .26)], (0, -.08, 7.86), 'Z', 26, 0); L.lathe([(.44, -.36), (.44, -.29), (.33, -.24), (.27, -.24)], (0, -.08, 7.86), 'Z', 30, 1); [L.tube(smooth([(s * .20, -.34, 8.06), (s * .33, -.42, 7.90), (s * .35, -.36, 7.66), (s * .30, -.22, 7.56)], 2), .034, 8, 2) for s in (-1, 1)]; [pit(L, (s * .30, .18, 7.56), (s * .22, .14, 8.08), .038, 0, 3) for s in (-1, 1)]; D.thay(o.name, L, G, T, ON, CR, goc=32)
    o = D.o('mu_dau'); L = khoi(Luoi(), [(7.99, -.24, .24, -.36, .16), (8.12, -.37, .37, -.44, .26), (8.44, -.45, .45, -.47, .32), (8.72, -.45, .45, -.47, .33), (8.88, -.38, .38, -.38, .27), (8.96, -.24, .24, -.24, .18)], .13, 0); L.box((0, -.05, 8.945), (.11, .62, .07), .020, 2, None, 1); [L.box((s * .25, -.04, 8.86), (.04, .56, .05), .010, 1, (0, s * 32, 0), 1) for s in (-1, 1)]; khoi(L, [(8.10, -.28, .28, .26, .42), (8.62, -.32, .32, .28, .46)], .07, 1); [L.box((0, .455, 8.20 + .09 * i), (.42, .018, .035), .005, 1, (-4, 0, 0), 2) for i in range(5)]; D.thay(o.name, L, C, T, KH, goc=30)
    o = D.o('mat_ngan'); L = khoi(Luoi(), [(8.03, -.21, .21, -.58, -.40), (8.12, -.29, .29, -.62, -.40), (8.34, -.33, .33, -.62, -.40), (8.42, -.35, .35, -.58, -.40)], .07, 0, .015); [L.box((0, -.625, 8.115 + .052 * i), (.40 + .022 * i, .030, .026), .007, 1, None, 1) for i in range(5)]; [L.box((s * .285, -.60, 8.22), (.055, .07, .26), .012, 1, (0, -s * 7, 0), 1) for s in (-1, 1)]; D.thay(o.name, L, KH, T, goc=32)
    o = D.o('kinh_hien_thi'); L = Luoi().prism([(-.335, -.050), (.335, -.050), (.355, .035), (.30, .060), (-.30, .060), (-.355, .035)], .05, (0, -.485, 8.535), (90, 0, 0), .012, 0, 2); [L.lathe([(0, .050), (.052, .046), (.066, .022), (.070, 0)], (s * .19, -.505, 8.535), '-Y', 22, 0) for s in (-1, 1)]; D.thay(o.name, L, DE, goc=40)
    L = Luoi(); tam_truoc(L, [(-.42, .115), (.42, .115), (.42, .085), (.385, -.075), (.40, -.10), (-.40, -.10), (-.385, -.075), (-.42, .085)], (0, -.462, 8.535), .05, 0, .010); L.nhap(Luoi().prism([(-.47, 0), (.47, 0), (.42, -.27), (-.42, -.27)], .035, bev=.010), 1, Matrix.Rotation(R(-13), 3, 'X') , Vector((0, -.44, 8.665))); [L.ring((s * .19, -.520, 8.535), .080, .013, 'Y', 24, 7, 2) for s in (-1, 1)]; [L.lathe([(0, .055), (.022, .05), (.034, .03), (.036, 0)], (x, -.40, 8.80), (0, -.8, .6), 12, 3) for x in (-.26, -.13, 0, .13, .26)]; TH['vien_mat'] = D.them('vien_mat', L, KH, C, T, DE, goc=34)
    def tai():
        L = khoi(Luoi(), [(8.06, .37, .47, -.40, .10), (8.20, .42, .54, -.44, .20), (8.62, .44, .57, -.42, .26), (8.78, .42, .50, -.32, .20)], .06, 0, .016); L.lathe([(.15, 0), (.15, .035), (.12, .050), (.12, .020), (.045, .020), (.045, .055), (0, .060)], (.555, -.06, 8.42), 'X', 26, 1); [L.box((.578, -.06 + .083 * math.cos(a), 8.42 + .083 * math.sin(a)), (.012, .05, .018), .004, 1, (math.degrees(a), 0, 0), 2) for a in [math.tau * i / 6 for i in range(6)]]; dinh(L, [(.560, -.32, 8.30), (.565, -.32, 8.58), (.565, .17, 8.58)], .016, 1, (1, 0, 0)); return L
    doi('op_mang', tai, X, T, KH)
    # ---- vai và tay
    def vai():
        L = Luoi(); P = [(1.40, 6.62), (1.42, 6.98), (1.54, 7.22), (1.78, 7.37), (2.14, 7.41), (2.52, 7.36), (2.82, 7.24), (2.86, 7.18), (2.50, 7.24), (2.20, 7.23), (1.98, 7.14), (1.86, 6.98), (1.84, 6.62)]; L.nhap(Luoi().prism(P, 1.46, bev=.030), 0, Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))), Vector((0, .06, 0))); [L.nhap(Luoi().prism([(p[0] * 1.0, p[1] + .014) for p in P[2:8]] + [(q[0], q[1] + .035) for q in P[8:11]], .06, bev=.012), 1, Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))), Vector((0, y, 0))) for y in (-.52, .06, .64)]
        L.lathe([(0, -.52), (.30, -.52), (.36, -.46), (.36, -.30), (.42, -.28), (.42, .10), (.36, .12), (.36, .28), (0, .28)], (2.02, .0, 6.62), 'X', 30, 2); tam_truoc(L, [(-.21, .30), (.21, .34), (.21, -.10), (.08, -.30), (-.21, -.26)], (1.64, -.69, 6.92), .06, 0, .02); dinh(L, [(1.64 + x, -.722, 6.92 + z) for x, z in ((-.16, .22), (.16, .26), (.15, -.06), (-.16, -.20))], .022, 1); L.box((1.80, .02, 6.30), (.62, .62, .20), .05, 2, None, 2); [L.raw([(1.52 + .17 * i + a, -.7215, 6.86 + b) for a, b in ((0, -.05), (.055, -.05), (.105, .05), (.05, .05))], [(0, 1, 2, 3)], 3) for i in range(2)]; return L
    doi('vai_op', vai, C, T, G, VA)
    def tren():
        L = khoi(Luoi(), [(5.42, 2.14, 2.62, -.22, .22), (5.60, 2.04, 2.70, -.30, .30), (5.98, 2.00, 2.70, -.31, .31), (6.14, 1.98, 2.40, -.28, .28), (6.44, 1.94, 2.22, -.22, .22)], .09, 0); tam_truoc(L, [(-.24, .24), (.24, .20), (.27, -.12), (.15, -.26), (-.15, -.26), (-.27, -.12)], (2.36, -.33, 5.82), .08, 1, .02); khoi(L, [(5.62, 2.69, 2.76, -.20, .20, .04), (6.00, 2.69, 2.76, -.22, .22, .04)], .04, 1, .012); [pit(L, (2.12 + .42 * i, .36, 6.04 - .02 * i), (2.16 + .40 * i, .27, 5.36), .046, 2, 3) for i in range(2)]; dinh(L, [(2.36 + x, -.374, 5.82 + z) for x, z in ((-.18, .16), (.18, .13), (-.10, -.19), (.10, -.19))], .018, 2); L.tube(smooth([(2.02, -.26, 6.30), (1.90, -.40, 6.05), (1.97, -.38, 5.70), (2.12, -.26, 5.45)], 2), .032, 8, 4); return L
    doi('tay_tren', tren, G, X, T, CR, ON)
    def cui(): L = Luoi(); L.lathe([(0, -.36), (.14, -.36), (.16, -.33), (.16, -.29), (.255, -.28), (.27, -.25), (.27, -.10), (.22, -.09), (.22, .09), (.27, .10), (.27, .25), (.255, .28), (.16, .29), (.16, .33), (.14, .36), (0, .36)], (2.40, 0, 5.29), 'X', 28, 0); [L.hexb((2.40 + s * .275, .20 * math.cos(a), 5.29 + .20 * math.sin(a)), .020, .016, (s, 0, 0), 1, False) for s in (-1, 1) for a in [math.tau * i / 6 for i in range(6)]]; return L
    doi('cui_cho_tach', cui, T, G)
    def duoi():
        L = khoi(Luoi(), [(3.98, 2.40, 2.84, -.40, .06), (4.12, 2.30, 2.90, -.50, .14), (4.50, 2.22, 2.93, -.56, .22), (4.86, 2.20, 2.88, -.50, .24), (5.06, 2.26, 2.74, -.32, .20), (5.22, 2.30, 2.58, -.18, .16)], .11, 0); khoi(L, [(4.10, 2.86, 2.97, -.42, .06, .06), (4.55, 2.89, 3.00, -.48, .14, .06), (4.98, 2.80, 2.91, -.36, .12, .06)], .06, 1, .018); tam_truoc(L, [(-.24, .36), (.24, .36), (.30, .10), (.24, -.36), (-.24, -.36), (-.30, .10)], (2.58, -.57, 4.52), .09, 1, .022); [L.box((2.58, -.618, 4.70 - .08 * i), (.26, .022, .034), .006, 1, None, 3) for i in range(4)]; dinh(L, [(2.58 + x, -.617, 4.52 + z) for x, z in ((-.19, .29), (.19, .29), (-.19, -.29), (.19, -.29))], .018, 2)
        [pit(L, (2.44 + .24 * i, .28, 4.92), (2.48 + .20 * i, .15, 4.06), .046, 2, 4) for i in range(2)]; L.lathe([(.235, 0), (.26, .02), (.26, .09), (.235, .11)], (2.62, -.17, 3.93), 'Z', 26, 2); [L.box((2.985, -.17 + .10 * i, 4.72), (.012, .05, .16), .004, 1, (0, 4, 0), 3) for i in (-1, 0, 1)]; return L
    doi('tay_duoi', duoi, G, C, T, KH, CR, them=lambda L, s: L.text('TRÂU SẮT', .115, (s * 3.0005, -.17, 4.42), (90, 0, 90 * s), 2, .005, min_=4))
    def ban(): L = khoi(Luoi(), [(3.66, 2.36, 2.96, -.33, .01), (3.80, 2.33, 2.98, -.36, .04), (3.94, 2.42, 2.86, -.34, .02), (4.02, 2.48, 2.78, -.30, -.02)], .06, 0, .016); khoi(L, [(3.70, 2.40, 2.92, .0, .07), (3.92, 2.46, 2.84, .0, .08)], .04, 1, .014); L.cyl((2.65, -.17, 3.68), .055, .60, 'X', 16, .01, 2); return L   # mu bàn tay quay ra sau
    doi('ban_tay', ban, G, X, T)
    NG = D.nhom('ngon_tach_tao_hinh')
    for o in NG: c = D.bb(o)[0]; L = khoi(Luoi(), [(3.40, c.x - .046, c.x + .046, -.225, -.115), (3.64, c.x - .053, c.x + .053, -.235, -.105)], .022, 0, .010); L.cyl((c.x, -.17, 3.665), .062, .10, 'X', 16, .008, 1); L.box((c.x, -.098, 3.53), (.075, .020, .17), .008, 1, None, 2); D.thay(o.name, L, G, T, X, goc=32)
    def dot():
        L = Luoi()
        for x in sorted({round(abs(D.bb(o)[0].x), 3) for o in NG}): khoi(L, [(3.13, x - .030, x + .030, -.215, -.135), (3.20, x - .040, x + .040, -.225, -.120), (3.36, x - .046, x + .046, -.230, -.112)], .020, 0, .010); L.cyl((x, -.17, 3.385), .056, .095, 'X', 16, .008, 1); L.box((x, -.108, 3.26), (.065, .018, .13), .006, 1, None, 2)
        return L
    moi('dot_ngon', dot, G, T, X)
    def cai(): L = Luoi(); L.ell((2.36, -.26, 3.84), (.085, .085, .085), k=1, u=16, v=9); M = Matrix.Rotation(R(-24), 3, 'Y') @ Matrix.Rotation(R(-16), 3, 'X'); Q = khoi(Luoi(), [(-.30, -.045, .045, -.05, .05), (-.06, -.055, .055, -.058, .058)], .022, 0, .010); khoi(Q, [(-.50, -.032, .032, -.04, .04), (-.33, -.044, .044, -.05, .05)], .020, 2, .010); Q.cyl((0, 0, -.315), .052, .095, 'X', 14, .008, 1); [L.nhap(Q, None, M, Vector((2.36, -.27, 3.86)))]; return L
    moi('ngon_cai', cai, G, T, X)
    return TH

def m003(D):
    B = vat_lieu(D); E = {e.name[8:]: e for e in D.v1 if e.type == 'EMPTY'}; ten = [n for n in E if n.startswith('khop_')]; W51 = {n: E[n].matrix_world.copy() for n in E}; P1 = {}
    for n in ten:   # vị trí mốc trên xe đọc từ hoạt hình V1
        a = next(a for a in bpy.data.actions if a.name.startswith(E[n].name)); P1[n] = Vector([next(c for c in a.fcurves if c.data_path == 'location' and c.array_index == i).evaluate(1) for i in range(3)])
    TJ = {n: W51[n] @ Matrix.Translation(P1[n]).inverted() for n in ten}; cha = {}
    def vai_tro(o):
        p = o.parent
        while p and p.name[8:] not in TJ: p = p.parent
        return p.name[8:] if p else None
    VT = {o.name: vai_tro(o) for o in D.v1}; NH = {}
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); KH_ = {}
    for o in D.v1:   # lưới V1 ở dáng xe, gom theo khớp: chi tiết nhỏ bám theo khối gần nhất
        n = VT.get(o.name)
        if n and o.type == 'MESH' and not o.hide_render: V, F = KH_.setdefault(n, ([], [])); k = len(V); M = TJ[n].inverted() @ o.matrix_world; V += [M @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in f.vertices) for f in o.data.polygons]
    KH_ = {n: BVHTree.FromPolygons(V, F) for n, (V, F) in KH_.items()}
    def moi(q, W, banh_):
        P = [W @ Vector(b) for b in q.bound_box]; c = sum(P, Vector()) / 8
        if not banh_ and max((a - c).length for a in P) < .16:
            n = min((h[3], n) for n, t in KH_.items() for h in [t.find_nearest(c)] if h[0])[1]; NH[f'{D.ma}_{q.name[8:]}'] = n; return TJ[n]
        if banh_: n = ('khop_goi_' if c.y < 0 else 'khop_vai_') + ('L' if c.x > 0 else 'R')
        elif c.y > .12 and c.z > 1.31: n = 'khop_lung'
        elif c.y < -.68 and c.z > 1.01: n = 'khop_nguc'
        else: n = 'khop_khung_sau'
        NH[f'{D.ma}_{q.name[8:]}'] = n; return TJ[n]
    dz = P1['khop_nguc'].z - 1.79   # V1 nhấc xe lên cho bánh chạm đất
    con = goc_trau_sat(D, khop=False, dz=dz, dat=lambda o: TJ.get(VT.get(o.name), Matrix()), moi=moi); print('MAY-003 dz', round(dz, 4), 'chưa khớp', len([n for n in con if VT.get(f'{D.ma}_{n}')]), [n for n in con if VT.get(f'{D.ma}_{n}')][:12], flush=True)
    TH = dan_robot(D, B); s_ = buoc_bien; pg = lambda n: tuple(P1[n]); po = lambda n: tuple(W51[n].translation)
    FN = {}
    def noi(n, K, them=None):
        """K = mốc giữa đường; hai đầu lấy đúng dáng robot và đúng dạng xe."""
        ha = lambda u, p: (p[0], p[1], p[2] - dz * buoc_mem((u - .80) / .16))   # chân co hết mới hạ xe xuống đúng độ cao MAY-001: bàn chân không lún sàn, lốp đáp sau cùng
        K = [(u, ha(u, p), r, *c) for u, p, r, *c in K]; W = W51[n]; e = [math.degrees(q) for q in W.to_euler()]; cuoi = [(1, ha(1, pg(n)), (0, 0, 0), 1)] if n in P1 else []; f = duong([(0, tuple(W.translation), tuple(e), 1)] + K + cuoi); I = W.inverted(); c_ = E[n]; assert not c_.parent or all(abs(a - b) < 1e-4 for x, y in zip(c_.parent.matrix_world @ c_.matrix_parent_inverse, Matrix()) for a, b in zip(x, y)); g_ = (lambda t: them(t) @ f(s_(t)) @ I) if them else (lambda t: f(s_(t)) @ I); D.tu_do(E[n], g_); FN[n] = g_
    noi('khop_nguc', [(.14, (0, -.72, 6.45), (-2, 0, 0), 1), (.32, (0, -1.15, 5.95), (5, 0, 0), 1), (.52, (0, -1.72, 4.25), (3, 0, 0), 1), (.72, (0, -1.85, 2.72), (0, 0, 0), 1), (.88, (0, -1.85, 2.14), (0, 0, 0), 1)])
    noi('khop_lung', [(.14, (0, 1.20, 6.22), (90, 0, 0), 1), (.32, (0, 1.85, 6.00), (78, 0, 0), 1), (.52, (0, 2.05, 4.50), (42, 0, 0), 1), (.72, (0, 1.56, 2.72), (6, 0, 0), 1), (.88, (0, 1.45, 2.11), (0, 0, 0), 1)])
    noi('khop_khung_sau', [(.14, (0, 1.30, 4.52), (84, 0, 0), 1), (.32, (0, 1.95, 4.10), (72, 0, 0), 1), (.52, (0, 2.0, 2.95), (36, 0, 0), 1), (.72, (0, 1.30, 1.67), (4, 0, 0), 1), (.88, (0, .11, 1.09), (0, 0, 0), 1)])   # lùi hẳn ra sau lưng rồi mới gập, chân co xong mới trượt vào gầm
    nang = lambda t: 34 * the(t)
    for h, si in (('L', 1), ('R', -1)):
        dui_ = (lambda t: Matrix.Translation((0, 0, 4.21)) @ Matrix.Rotation(R(-nang(t)), 4, 'X') @ Matrix.Translation((0, 0, -4.21))) if h == 'L' else None
        noi('khop_goi_' + h, [(.14, (si * 1.12, -.55, 2.60), (0, 0, si * 78), 1), (.32, (si * 1.75, -1.10, 2.15), (0, 0, si * 52), 1), (.52, (si * 1.78, -1.72, 1.25), (0, 0, si * 18), 1), (.72, (si * 1.30, -1.90, .70), (0, 0, 0), 1), (.88, (si * .96, -1.90, .69), (0, 0, 0), 1)], dui_)
        noi('khop_vai_' + h, [(.14, (si * 2.72, .62, 6.55), (0, si * 6, 0), 1), (.32, (si * 2.95, 1.30, 5.60), (0, si * 3, 0), 1), (.52, (si * 2.35, 1.72, 2.90), (0, 0, 0), 1), (.72, (si * 1.36, 1.75, .70), (0, 0, 0), 1), (.88, (si * .94, 1.75, .69), (0, 0, 0), 1)])
        x = si * .89; noi('mo_rong_chan_' + h, [(.14, (x, 0, 2.05), (0, 0, 0), 1), (.32, (x * .96, .02, 1.945), (0, 0, 0), .92), (.52, (x * .68, .05, 1.345), (0, 0, 0), .63), (.72, (x * .29, -.10, .865), (0, 0, 0), .36), (.88, (si * .24, .45, .85), (62, 0, 0), .31), (1, (si * .22, .80, .80), (90, 0, 0), .27)])
        noi('mo_rong_tay_' + h, [(.14, (si * 2.20, .02, 5.95), (-6, 0, 0), .94), (.32, (si * 1.62, -.15, 5.10), (-10, 0, 0), .74), (.52, (si * 1.02, -.35, 3.60), (-14, 0, 0), .46), (.72, (si * .68, -.65, 2.60), (-10, 0, 0), .28), (.82, (si * .46, -.55, 2.40), (20, 0, 0), .26), (.91, (si * .25, .90, 1.15), (88, 0, 0), .25), (1, (si * .24, 2.12, .80), (90, 0, 0), .25)])   # ép sát thân, chờ khung sau vào chỗ rồi luồn dọc gầm
    noi('mo_rong_than', [(.14, (0, .02, 5.12), (0, 0, 0), .98), (.32, (0, .08, 4.72), (0, 0, 0), .84), (.52, (0, -.02, 3.30), (0, 0, 0), .58), (.72, (0, -.20, 1.72), (0, 0, 0), .38), (.88, (0, -.28, .98), (0, 0, 0), .30), (1, (0, -.30, .80), (0, 0, 0), .26)])
    noi('mo_rong_dau', [(.14, (0, -.42, 7.45), (0, 0, 0), .86), (.32, (0, -1.05, 6.00), (0, 0, 0), .66), (.52, (0, -1.62, 4.15), (0, 0, 0), .56), (.72, (0, -1.74, 2.55), (0, 0, 0), .52), (1, (0, -1.74, 1.78), (0, 0, 0), .50)])
    for o in D.new: o.name in NH and D.gan(o, E[NH[o.name]])
    # gân khung dưới sàn thùng: ở dạng robot thành tấm lưng
    TL = TJ['khop_lung']; P_ = [TL.inverted() @ (o.matrix_world @ Vector(b)) for o in D.nhom('box') if VT.get(o.name) == 'khop_lung' and not o.hide_render for b in o.bound_box]; y0, y1, zs = min(p.y for p in P_), max(p.y for p in P_), min(p.z for p in P_); L = Luoi(); w = .98
    [L.box((s * .70, (y0 + y1) / 2, zs - .030), (.11, y1 - y0 - .10, .060), .010, 1, None, 0) for s in (-1, 1)]; YB = sorted({round((lo_ + hi_) / 2, 2) for o in D.nhom('box') if VT.get(o.name) == 'khop_lung' and not o.hide_render for Q in [[TL.inverted() @ (o.matrix_world @ v.co) for v in o.data.vertices]] for lo_, hi_ in [(min(q.y for q in Q), max(q.y for q in Q))] if min(q.z for q in Q) < 1.25 and hi_ - lo_ < .2}); [L.box((0, y, zs - .024), (2 * 1.196, .085, .052), .010, 1, None, 0) for y in YB]; [L.box((s * 1.180, y, zs + .055), (.050, .100, .120), .006, 1, None, 2) for s in (-1, 1) for y in YB]; [L.box((0, y0 + .14 + (y1 - y0 - .28) * i / 6, zs - .028), (2 * w, .085, .052), .010, 1, None, 0) for i in range(7) if all(abs(y0 + .14 + (y1 - y0 - .28) * i / 6 - y) > .16 for y in YB)]; [L.box((s * .30, y0 + .14 + (y1 - y0 - .28) * (i + .5) / 6, zs - .010), (.46, .24, .014), .008, 1, None, 1 + (i + (s > 0)) % 2) for s in (-1, 1) for i in range(6)]; [L.hexb((s * x, y0 + .14 + (y1 - y0 - .28) * i / 6, zs - .054), .018, .014, (0, 0, -1), 2, False) for s in (-1, 1) for x in (.55, .88) for i in range(7)]; L.v = [TL @ Vector(v) for v in L.v]; D.gan(D.them('gan_lung', L, B['gam'], B['cam'], B['thep'], goc=32), E['khop_lung'])
    # xà gầm lồng: dạng robot rút ngắn cho khỏi thò xuống giữa hai chân, dạng xe dài đủ như cũ
    for i, n in enumerate(('box.061', 'box.062')):
        o = D.o(n); W = o.matrix_world.copy(); P = [W @ v.co for v in o.data.vertices]; tr_ = sum(sorted(P, key=lambda p: -p.z)[:max(4, len(P) // 4)], Vector()) / max(4, len(P) // 4); du_ = sum(sorted(P, key=lambda p: p.z)[:max(4, len(P) // 4)], Vector()) / max(4, len(P) // 4); d_ = du_ - tr_; ti = (tr_.z - 4.05) / -d_.z; q0 = d_.to_track_quat('Z', 'Y'); W0 = Matrix.LocRotScale(tr_, q0, None); W0I = W0.inverted()
        o.data = o.data.copy(); o.data.transform(W.inverted() @ W0 @ Matrix.Scale(ti, 4, (0, 0, 1)) @ W0I @ W); e = bpy.data.objects.new(f'{D.ma}_khop_xa_{i}', None); D.col.objects.link(e); e.matrix_world = W0; bpy.context.view_layer.update()
        D.tu_do(e, (lambda t, W0=W0, W0I=W0I, ti=ti: FN['khop_khung_sau'](t) @ W0 @ Matrix.Scale(1 + (1 / ti - 1) * s_(t), 4, (0, 0, 1)) @ W0I)); D.gan(o, e); print('MAY-003 xà', n, round(ti, 3), flush=True)
    # đòn ống lồng nối bánh với chân và lưng, dài ra khi bánh rời chỗ
    def don(ten, n1, a, n2, b, r=.075):
        a, b = Vector(a), Vector(b); e = bpy.data.objects.new(f'{D.ma}_khop_don_{ten}', None); D.col.objects.link(e); d0 = b - a; q0 = d0.to_track_quat('Z', 'Y'); e.matrix_world = Matrix.LocRotScale(a, q0, None); bpy.context.view_layer.update(); l0 = d0.length; L = Luoi(); L.lathe([(0, 0), (r * 1.5, 0), (r * 1.5, .10 * l0), (r, .12 * l0), (r, .55 * l0), (r * .72, .56 * l0), (r * .72, .90 * l0), (r * 1.4, .91 * l0), (r * 1.4, l0), (0, l0)], (0, 0, 0), 'Z', 14, 0); L.v = [e.matrix_world @ Vector(v) for v in L.v]; o = D.them(f'don_{ten}', L, B['thep'], goc=36); W0I = e.matrix_world.inverted()
        def g(t): p, q = FN[n1](t) @ a, FN[n2](t) @ b; d = q - p; return Matrix.LocRotScale(p, d.to_track_quat('Z', 'Y'), Vector((1, 1, max(.05, d.length / l0)))) @ W0I
        D.tu_do(e, g); D.gan(o, e)
    for h, si in (('L', 1), ('R', -1)): don('goi_' + h, 'mo_rong_chan_' + h, (si * 1.02, .06, 2.98), 'khop_goi_' + h, (si * .91, -.20, 2.64)); don('vai_' + h, 'khop_khung_sau', (si * .62, 1.02, 5.95), 'khop_vai_' + h, (si * 2.30, .34, 6.58))
    for h, si in (('L', 1), ('R', -1)): don('cabin_' + h, 'khop_lung', TJ['khop_lung'] @ Vector((si * .46, .30, 1.13 + dz)), 'khop_nguc', TJ['khop_nguc'] @ Vector((si * .46, -1.10, 1.12 + dz)), .062)   # tay đòn giữ cabin với lưng suốt lúc biến hình
    n_ = lambda *a: [q for q in (D.o(x) for x in a) if q]; ten_ = lambda g, h: [o for o in D.nhom(g) if (D.bb(o)[0].x > 0) == (h == 'L')]
    for h, si in (('L', 1), ('R', -1)):   # chuỗi khớp tay chân để diễn
        k = h == 'L'; Ch, Ta = E['mo_rong_chan_' + h], E['mo_rong_tay_' + h]
        hg = D.xoay('hang_' + h, (si * .89, 0, 4.21), 'X', ten_('dui_tam', h) + ten_('cap_dui', h) + ten_('khop_goi_tach', h), (lambda t: -nang(t)) if k else (lambda t: 0), Ch); gp = (lambda t: 52 * the(t)) if k else (lambda t: 0)
        gg = D.xoay('goi_gap_' + h, (si * .89, .06, 2.80), 'X', ten_('ong_chan', h) + ten_('giuong_ong_chan', h), gp, hg); cc = D.xoay('co_chan_' + h, (si * .94, .06, .62), 'X', ten_('de_chan', h), (lambda t: -14 * the(t)) if k else (lambda t: 0), gg); D.xoay('mui_chan_' + h, (si * .94, -.70, .24), 'X', ten_('mui_chan', h) + ten_('gai_chan', h), (lambda t: 12 * the(t)) if k else (lambda t: 0), cc)
        va_ = D.xoay('vai_vung_' + h, (si * 2.05, 0, 6.62), 'X', ten_('tay_tren', h) + ten_('cui_cho_tach', h), (lambda t: 18 * the(t)) if k else (lambda t: -38 * the(t)), Ta); ck = D.xoay('khuyu_' + h, (si * 2.40, 0, 5.29), 'X', ten_('tay_duoi', h), (lambda t: -24 * the(t)) if k else (lambda t: -78 * the(t)), va_); ct = D.xoay('co_tay_' + h, (si * 2.62, -.17, 3.98), 'Z', ten_('ban_tay', h), (lambda t: 0) if k else (lambda t: 55 * the(t)), ck)
        nam = lambda t, m: m * the(t, .82, .92, .96); kg = D.xoay('ngon_' + h, (si * 2.65, -.17, 3.665), 'X', ten_('ngon_tach_tao_hinh', h), lambda t: -nam(t, 62), ct); D.xoay('dot_ngon_' + h, (si * 2.65, -.17, 3.385), 'X', [TH['dot_ngon_' + h]], lambda t: -nam(t, 84), kg); D.xoay('ngon_cai_' + h, (si * 2.36, -.26, 3.84), 'X', [TH['ngon_cai_' + h]], lambda t: -nam(t, 34), ct)
    D.xoay('co_quay', (0, -.08, 8.0), 'Z', n_('mu_dau', 'mat_ngan', 'kinh_hien_thi') + D.nhom('op_mang') + [TH['vien_mat']], lambda t: -28 * the(t, .81, .88, .93), E['mo_rong_dau'])
    return dict(goc=((-33, 6), (35, 6), (150, 10), (-90, 4)), can=((0, -.6, 6.9), .40, -20, 2), khung=84, thu=True, moc=(('DANG_ROBOT', 0), ('DANG_XE', .355), ('VE_ROBOT', .47)), nguon='Cabin, thùng, gầm, bánh: lưới MAY-001 V2 của dự án; thân, đầu, tay, chân dựng mới bằng mã', note='Biến hình là diễn hoạt điện ảnh hư cấu: phần tay chân thu nhỏ còn khoảng 0,27 lần, nằm trong khoang gầm khi ở dạng xe; mọi khối của xe về đúng vị trí của MAY-001.')

def cabin_goc(D, dich, ten='cab', vai=lambda c: c.y < -.68 and c.z > 1.01):
    """Nướng cụm cabin 1998 của MAY-001 V2 (cửa kính đã cắt, đèn, lưới, giá nóc) và đặt vào khung bao dich = (lo, hi) của cabin V1."""
    f = next((nen_goc() / 'tai-san/MAY').glob('MAY-001-*')) / 'v2/MAY-001.blend'
    with bpy.data.libraries.load(str(f)) as (a, b): b.objects = [n for n in a.objects if n.startswith('MAY-001_')]
    N = [o for o in b.objects if o]; tam = bpy.data.collections.new('tam_cab'); D.sc.collection.children.link(tam); [tam.objects.link(o) for o in N]; D.sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    c = next(o for o in N if o.name[8:] == 'cabin'); P = [c.matrix_world @ v.co for v in c.evaluated_get(dg).data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); a, b = Vector(dich[0]), Vector(dich[1]); T = Matrix.Translation(Vector(((a.x + b.x) / 2 - (lo.x + hi.x) / 2, a.y - lo.y, a.z - lo.z))); R_ = []
    for o in N:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
        Q = [o.matrix_world @ Vector(q) for q in o.bound_box]; q = sum(Q, Vector()) / 8
        if not vai(q): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(T @ o.matrix_world); R_.append((o.name[8:], me))
    [bpy.data.objects.remove(q) for q in list(tam.objects)]; bpy.data.collections.remove(tam); out = []
    for m in bpy.data.materials:
        if m.name.startswith('MAY-001_'): m.name = D.ma + m.name[7:]
    for n, me in R_:
        v1 = D.o('cabin') if n == 'cabin' else None
        if v1: me.transform(v1.matrix_world.inverted()); v1.data = me; [v1.modifiers.remove(m) for m in list(v1.modifiers)]; D.done.add(v1.name); out.append(v1); continue
        o = bpy.data.objects.new(f'{D.ma}_{ten}_{n}', me); D.col.objects.link(o); D.new.append(o); out.append(o)
    bpy.context.view_layer.update(); return out, T
def nen_goc():
    from pathlib import Path
    return Path(__file__).resolve().parents[3]

def m007(D):  # tầng đẩy quỹ đạo (đạo cụ phim hư cấu): cabin 1998 trên ba tầng vòng, đủ 40 cụm đẩy, tầng nào cũng tách rời được
    B = vat_lieu(D); T, G, C, X, CR, KE, CA, KH, ON, DE, VA = (B[k] for k in ('thep', 'gam', 'cam', 'xam', 'crom', 'kem', 'cao', 'khe', 'ong', 'den', 'vang')); rnd = random.Random(7)
    ngoc = D.paint((.045, .150, .150), (.12, .25, .24), ban=.6, xuoc=.7, gi=.32, tl=.5, seed=6, ten='vo_ngoc'); xam2 = D.paint((.30, .32, .33), (.42, .42, .40), ban=.58, xuoc=.7, gi=.30, tl=.5, seed=8, ten='vo_xam'); chay = D.paint((.045, .038, .034), (.12, .08, .05), ban=.7, xuoc=.4, gi=.35, rough=.6, tl=.4, seed=9, ten='loa_chay'); cach = D.paint((.42, .34, .17), (.55, .47, .28), ban=.35, xuoc=.35, gi=0, rough=.38, tl=.6, seed=11, ten='bat_cach_nhiet'); nong = D.tron('long_loa', (1, .30, .06), .6, 0, 1.6); E = {e.name[8:]: e for e in D.v1 if e.type == 'EMPTY'}; TG = [E[f'tang_san_khau_0{i}'] for i in (1, 2, 3)]; MAU = (xam2, VA, ngoc)
    # ---- cụm đẩy: x = hướng ra ngoài, gốc ở tâm khối V1
    def cum(k):
        L = Luoi(); L.lathe([(.080, -.02), (.165, -.22), (.225, -.39), (.250, -.50), (.264, -.50), (.264, -.46), (.226, -.34), (.176, -.20), (.095, .02)], (0, 0, -.34), 'Z', 16, 1); L.lathe([(.0, -.10), (.105, -.10)], (0, 0, -.34), (0, 0, -1), 12, 6); [L.lathe([(r_, -.014), (r_ + .016, 0), (r_, .014)], (0, 0, -.34 + z), 'Z', 16, 2) for z, r_ in ((-.17, .160), (-.33, .222))]
        L.lathe([(.150, -.12), (.150, 0), (.180, .01), (.180, .06), (.150, .07)], (0, 0, -.17), 'Z', 16, 3)
        khoi(L, [(-.10, -.235, .165, -.285, .285), (.02, -.260, .205, -.310, .310), (.58, -.260, .205, -.310, .310), (.78, -.225, .130, -.255, .255)], .085, 0, .018); tam_truoc(L, [(-.21, .21), (.21, .21), (.235, .12), (.235, -.17), (.14, -.24), (-.14, -.24), (-.235, -.17), (-.235, .12)], (.215, 0, .32), .045, 0, .012, 'X'); L.box((.243, 0, .42), (.012, .24, .10), 0, 0, None, 5); [L.box((.243, 0, .16 + .055 * i), (.014, .28 - .04 * i, .022), 0, 0, None, 5) for i in range(2)]; [L.box((-.03, s * .312, .30), (.20, .016, .40), 0, 0, None, 3) for s in (-1, 1)]
        [L.tube(smooth([(-.04 + .03 * i, s * .20, .02), (.02, s * (.29 + .02 * i), -.10), (.03, s * .24, -.22), (.03, s * .13, -.30)], 1), .022, 5, 4) for s in (-1, 1) for i in range(1)]; L.ell((-.17, .0, -.24), (.085, .11, .11), k=2, u=8, v=5); return L
    CU = {k: cum(k) for k in range(3)}; K_ = D.nhom('khoi_son_khep'); Z_ = {}
    for o, d in zip(K_, D.nhom('decal_den_am')):
        c, lo, hi = D.bb(o); t = 0 if c.z < 2.6 else 1 if c.z < 5.6 else 2; a = math.atan2(c.y, c.x); M = Matrix.Rotation(a, 3, 'Z'); D.thay(o.name, Luoi().nhap(CU[t], None, M, Vector((c.x, c.y, c.z + .06))), MAU[t], chay, T, G, ON, KH, nong, goc=36); L = Luoi().box((.268, 0, -.055), (.020, .19, .050), .006, 1, None, 0); L.box((.258, 0, -.055), (.018, .23, .085), .008, 1, None, 1); D.thay(d.name, Luoi().nhap(L, None, M, Vector((c.x, c.y, c.z + .06)) - Vector((math.cos(a) * .035, math.sin(a) * .035, 0))), DE, G); Z_.setdefault(t, []).append((a, math.hypot(c.x, c.y), c.z))
    print('MAY-007 cụm đẩy mỗi tầng', {t: len(v) for t, v in Z_.items()}, flush=True); assert sum(len(v) for v in Z_.values()) == 40
    # ---- vòng sàn và vòng đai mỗi tầng, bồn giữa
    for t, (o, d) in enumerate(zip(D.nhom('dia_bo_cuc'), D.nhom('dia_day_doc'))):
        c, lo, hi = D.bb(o); r = hi.x; z0, z1 = lo.z, hi.z; rm = Z_[t][0][1]; n = len(Z_[t]); L = Luoi().lathe([(rm - .62, z0 + .05), (rm - .30, z0 + .05), (rm - .30, z0 + .12), (rm + .30, z0 + .12), (rm + .30, z0 + .05), (r - .06, z0), (r, z0 + .05), (r, z0 + .16), (r - .035, z0 + .18), (r - .035, z1 - .18), (r, z1 - .16), (r, z1 - .05), (r - .06, z1), (rm - .56, z1), (rm - .62, z1 - .06), (rm - .62, z0 + .05)], (0, 0, 0), 'Z', 72, 0)
        for i in range(n * 2): a = math.tau * (i + .5) / (n * 2); L.nhap(Luoi().box((r - .025, 0, (z0 + z1) / 2), (.05, .06, z1 - z0 - .16), .010, 1), 1, Matrix.Rotation(a, 3, 'Z')); L.hexb(((r - .10) * math.cos(a), (r - .10) * math.sin(a), z1), .026, .022, 'Z', 1, False)
        for i in range(n):   # sọc cảnh báo trên vành
            a0 = Z_[t][i][0] + math.pi / n
            for k in (-1, 0, 1): a = a0 + k * .055; L.raw([((r + .0025) * math.cos(a + q + e * .03), (r + .0025) * math.sin(a + q + e * .03), z0 + .03 + e * .11) for q, e in ((-.012, 0), (.012, 0), (.012, 1), (-.012, 1))], [(0, 1, 2, 3)], 2)
        D.thay(o.name, L, MAU[t] if t else X, T, KE if t != 1 else KH, goc=34); c, lo, hi = D.bb(d); r2 = hi.x; L = Luoi().lathe([(rm - .56, lo.z), (r2 - .03, lo.z), (r2, lo.z + .03), (r2, hi.z - .03), (r2 - .03, hi.z), (rm - .56, hi.z), (rm - .56, lo.z)], (0, 0, 0), 'Z', 72, 0); [L.nhap(Luoi().box((r2 + .008, 0, (lo.z + hi.z) / 2), (.05, .13, hi.z - lo.z + .04), .012, 1), 1, Matrix.Rotation(Z_[t][i][0] + math.pi / n, 3, 'Z')) for i in range(n)]; [L.hexb(((r2 - .12) * math.cos(a), (r2 - .12) * math.sin(a), hi.z), .022, .020, 'Z', 1, False) for a in [math.tau * i / (n * 2) for i in range(n * 2)]]; D.thay(d.name, L, G, T, goc=34)
        zt = {0: 3.42, 1: 6.32, 2: 7.80}[t]; rb = rm - .72; L = Luoi().lathe([(0, z0 - .02), (rb * .55, z0 + .02), (rb * .88, z0 + .20), (rb, z0 + .50), (rb, zt - .52), (rb * .88, zt - .20), (rb * .5, zt - .03), (0, zt)], (0, 0, 0), 'Z', 40, 0); [L.lathe([(rb + .002, -.05), (rb + .028, -.04), (rb + .028, .04), (rb + .002, .05)], (0, 0, z), 'Z', 40, 1) for z in np.linspace(z0 + .56, zt - .58, 3)]
        for i in range(6): a = math.tau * (i + .5) / 6; L.tube([((rb + .05) * math.cos(a), (rb + .05) * math.sin(a), z0 + .40), ((rb + .05) * math.cos(a), (rb + .05) * math.sin(a), zt - .42)], .035, 8, 2)
        for i in range(n): a = Z_[t][i][0]; e = Vector((math.cos(a), math.sin(a), 0)); zc = Z_[t][i][2]; L.tube(smooth([e * (rm - .24) + Vector((0, 0, zc + .55)), e * (rm - .46) + Vector((0, 0, zc + .74)), e * (rb + .10) + Vector((0, 0, zc + .70)), e * (rb - .02) + Vector((0, 0, zc + .60))], 2), .045, 8, 1 if i % 2 else 2)
        D.gan_v1(D.them(f'bon_giua_{t + 1}', L, cach, T, ON, goc=40), TG[t]) if hasattr(D, 'gan_v1') else TH7.append((D.them(f'bon_giua_{t + 1}', L, cach, T, ON, goc=40), TG[t]))
    for o in D.nhom('thanh_canh_canh'):   # thanh nối tầng: ống, tai khớp, vòng tách có sọc
        c, lo, hi = D.bb(o); a = math.atan2(c.y, c.x); q = math.hypot(c.x, c.y); L = Luoi(); z0, z1 = lo.z, hi.z; l = z1 - z0; L.lathe([(0, 0), (.055, 0), (.075, .05), (.075, l - .05), (.055, l), (0, l)], (0, 0, z0), 'Z', 12, 0); [L.box((0, 0, z), (.16, .10, .13), .015, 1, None, 1) for z in (z0 + .06, z1 - .06)]; L.lathe([(.075, -.12), (.105, -.11), (.105, .11), (.075, .12)], (0, 0, z1 - .42), 'Z', 12, 2); [L.lathe([(.108, z), (.108, z + .035)], (0, 0, z1 - .42), 'Z', 12, 3) for z in (-.085, -.018, .050)]; [L.hexb((.105 * math.cos(b), .105 * math.sin(b), z1 - .42), .016, .018, (math.cos(b), math.sin(b), 0), 1, False) for b in (0, 1.571, 3.142, 4.712)]; D.thay(o.name, Luoi().nhap(L, None, Matrix.Rotation(a, 3, 'Z'), Vector((q * math.cos(a), q * math.sin(a), 0))), T, G, VA, KH, goc=36)
    # ---- bệ đặt, khung giữ cabin, máng bên, cabin
    o = D.o('de_dat_canh'); c, lo, hi = D.bb(o); L = Luoi(); w, d = hi.x, hi.y; khoi(L, [(0, -w, w, -d, d), (.30, -w, w, -d, d), (.40, -w + .10, w - .10, -d + .10, d - .10)], .55, 0, .03); L.lathe([(1.62, .40), (2.02, .40), (2.06, .44), (2.06, .47), (1.58, .47), (1.62, .40)], (0, 0, 0), 'Z', 48, 1); L.lathe([(0, .402), (1.60, .402)], (0, 0, 0), 'Z', 40, 4)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; e = Matrix.Rotation(a, 3, 'Z'); q = Luoi().box((2.98, 0, .30), (.52, .46, .34), .03, 2, None, 1); q.prism([(-.16, 0), (.16, 0), (.10, .52), (-.02, .58), (-.10, .50)], .18, (3.02, 0, .44), (90, 0, 0), .02, 2); pit(q, (3.20, 0, .40), (3.05, 0, .80), .045, 1, 3); L.nhap(q, None, e, Vector((-.32 * math.cos(a), -.32 * math.sin(a), 0)))
    for s in (-1, 1): [L.raw([(x + a, s * (d + .002), .06 + b) for a, b in ((0, 0), (.12, 0), (.22, .18), (.10, .18))], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 2) for x in [-2.2 + .30 * i for i in range(14)]]
    D.thay(o.name, L, X, T, VA, CR, KH, goc=32)
    o = D.o('de_khung_giu_cabin'); c, lo, hi = D.bb(o); L = Luoi(); z0, z1 = lo.z, hi.z; [L.box((x, .35, z1 - .09), (.16, 2.50, .18), .012, 1, None, 0) for x in (-1.10, 1.10)]; [L.box((0, y, z1 - .09), (3.30, .15, .17), .012, 1, None, 0) for y in (-.80, .35, 1.50)]; [dan(L, Vector((x, y, z1 - .16)), Vector((x * .72, y * .62 + .12, z0 - .02)), .13, .13, 1) for x in (-1.45, 1.45) for y in (-.70, .35, 1.40)]; [dan(L, Vector((x, y0, z1 - .16)), Vector((x * .72, y1 * .62 + .12, z0)), .075, .05, 1) for x in (-1.45, 1.45) for y0, y1 in ((-.70, .35), (.35, 1.40), (1.40, .35), (.35, -.70))]; L.lathe([(1.02, z0 - .06), (1.34, z0 - .06), (1.36, z0 - .03), (1.36, z0 + .05), (1.02, z0 + .05), (1.02, z0 - .06)], (0, 0, 0), 'Z', 48, 2); L.box((0, .35, z1 + .008), (2.9, 2.2, .020), .004, 1, None, 0); [L.hexb((x, y, z1 + .018), .022, .018, 'Z', 2, False) for x in (-1.35, -.45, .45, 1.35) for y in (-.65, .35, 1.35)]; D.thay(o.name, L, G, T, C, goc=32)
    for o in D.nhom('be_vo_xe'): c, lo, hi = D.bb(o); L = Luoi(); khoi(L, [(lo.z, lo.x + .04, hi.x - .04, lo.y, hi.y), (lo.z + .10, lo.x, hi.x, lo.y - .02, hi.y + .02), (hi.z, lo.x + .03, hi.x - .03, lo.y + .05, hi.y - .05)], .07, 0, .015); [L.box((c.x, lo.y + (hi.y - lo.y) * (i + .5) / 6, hi.z + .004), (.30, .22, .014), .005, 1, None, 1) for i in range(6)]; [L.hexb(((hi.x if c.x > 0 else lo.x), lo.y + .2 + .42 * i, c.z), .022, .018, (1 if c.x > 0 else -1, 0, 0), 1, False) for i in range(6)]; D.thay(o.name, L, C, T, goc=32)
    for o in D.nhom('duong_vien_rong'): P = sorted((o.matrix_world @ (p.co.xyz) for q in o.data.splines for p in (q.bezier_points or q.points)), key=lambda p: p.z); s = 1 if P[0].x > 0 else -1; T_ = smooth([P[0] - Vector((0, 0, .10)), P[0] + Vector((0, 0, .10)), P[1], P[-1], P[-1] + Vector((-s * .16, -.10, .18)), P[-1] + Vector((-s * .42, -.12, .14)), P[-1] + Vector((-s * .56, -.10, -.10))], 3); L = Luoi().tube(T_, .055, 10, 0, rf=lambda t: 1 + .06 * math.sin(t * 170)); [L.lathe([(.050, -.05), (.085, -.045), (.085, .045), (.050, .05)], tuple(p), tuple(d), 14, 1) for p, d in ((T_[1], T_[2] - T_[0]), (T_[-2], T_[-1] - T_[-3]))]; D.thay(o.name, L, ON, T)
    cab = D.o('cabin'); _, lo, hi = D.bb(cab); CB, _ = cabin_goc(D, (lo, hi)); zc = lo.z
    L = Luoi(); [L.lathe([(0, -.62), (.14, -.60), (.21, -.50), (.21, .50), (.14, .60), (.05, .63), (.05, .70), (0, .70)], (x, y, zc + .56), 'Z', 22, 1 if (i + j) % 2 else 0) for i, x in enumerate((-.66, -.22, .22, .66)) for j, y in enumerate((-.06, .42))]; [L.box((0, .18, zc + z), (1.86, 1.00, .07), .012, 1, None, 2) for z in (.22, .88)]; [L.box((s * .95, .18, zc + .52), (.06, 1.00, 1.24), .012, 1, None, 2) for s in (-1, 1)]; [L.tube(smooth([(x, .18, zc + 1.24), (x, .18, zc + 1.38), (x * .6, -.10, zc + 1.44), (x * .4, -.40, zc + 1.36)], 2), .028, 8, 3) for x in (-.66, -.22, .22, .66)]; L.box((0, .74, zc + .56), (1.30, .05, .62), .012, 1, None, 4); L.text('SỐ 9', .36, (0, .768, zc + .56), (90, 0, 180), 5, .006, min_=5); L.box((0, 1.12, zc + .02), (1.7, .56, .30), .03, 2, None, 4); [L.box((x, 1.41, zc + .02), (.34, .02, .18), .006, 1, None, 6) for x in (-.5, 0, .5)]; kk = D.them('khoang_binh_khi', L, xam2, cach, G, ON, C, KE, KH, goc=36)
    L = Luoi(); [L.tube(smooth([(s * 1.30, -.50, zc - .30), (s * 1.48, -.95, zc - .10), (s * 1.30, -1.30, zc + .10), (s * 1.06, -1.40, zc + .16)], 2), .045, 9, 0) for s in (-1, 1)]; [L.box((s * 1.06, y, zc + .02), (.20, .16, .32), .02, 2, None, 1) for s in (-1, 1) for y in (-1.80, -.75)]; [L.lathe([(0, 0), (.05, 0), (.05, .02), (0, .02)], (s * 1.165, y, zc + .06), 'X', 14, 2) for s in (-1, 1) for y in (-1.80, -.75)]; L.box((0, -1.30, zc - .10), (2.0, 1.60, .10), .02, 1, None, 1); [dan(L, Vector((s * .80, -2.0, zc - .14)), Vector((s * .80, -.80, zc - .62)), .10, .10, 1) for s in (-1, 1)]; kc = D.them('ngam_cabin', L, ON, G, VA, goc=36)
    mo = lambda t, cao: cao * nhe(t, .06, .38); DI = {TG[1]: 2.4, TG[2]: 4.8, E['can_day']: 7.2}; de_ = [o for o in (D.o('de_dat_canh'),) if o]
    for e in [TG[0], *DI]:
        h = DI.get(e, 0.); D.tu_do(e, (lambda t, h=h: Matrix.Translation((0, 0, mo(t, h)))))
    for o in de_: D.gan(o, TG[0])   # bệ đứng yên cùng tầng dưới, không bay theo cabin
    for o, e in TH7: D.gan(o, e)
    TH7.clear(); [D.gan(o, E['can_day']) for o in [q for q in CB if q.name != cab.name] + [kk, kc]]
    return dict(goc=((-33, 9), (35, 9), (150, 14), (-90, 3)), can=((0, -1.6, 9.0), .34, -30, 6), khung=48, thu=True, nguon='Cabin: lưới MAY-001 V2 của dự án; ba tầng vòng, 40 cụm đẩy, bồn, khung giữ dựng mới bằng mã', note='Đạo cụ phim hư cấu: chỉ có vỏ ngoài và ánh đèn, không mô tả động cơ thật. Ba tầng và cabin tách rời bằng bốn khớp trượt.')
TH7 = []

F40, DZ40 = 4.4354, -.022   # tỉ lệ đo từ V1: MAY-008 = MAY-003 (dáng robot) x F40
def m008(D):  # dạng cuối 40 m: lấy nguyên lưới robot 9 m V2, thêm chi tiết cỡ người (thang, lan can, cửa) và mảng vá của cả đoàn xe
    from mathutils.bvhtree import BVHTree
    f = next((nen_goc() / 'tai-san/MAY').glob('MAY-003-*')) / 'v2/MAY-003.blend'; cu_m, cu_g = set(bpy.data.materials), set(bpy.data.node_groups)
    with bpy.data.libraries.load(str(f)) as (a, b): b.objects = [n for n in a.objects if n.startswith('MAY-003_')]
    N = [o for o in b.objects if o]; tam = bpy.data.collections.new('tam_003'); D.sc.collection.children.link(tam); [tam.objects.link(o) for o in N if not o.users_collection]; D.sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    q_ = {o.name[8:]: o for o in N}; cp = [(o.matrix_world, q_[o.name[8:]].matrix_world) for o in D.v1 if o.type == 'MESH' and o.name[8:] in q_]; f_ = sorted(a.col[0].length / b.col[0].length for a, b in cp)[len(cp) // 2]; dz_ = sorted(a.translation.z - f_ * b.translation.z for a, b in cp)[len(cp) // 2]; assert abs(f_ - F40) < .01 and abs(dz_ - DZ40) < .05, (f_, dz_); T8 = Matrix.Translation((0, 0, dz_)) @ Matrix.Scale(f_, 4); P3 = lambda *p: tuple(T8 @ Vector(p))
    NHIP = lambda t: the(t, .04, .40, .55); X_ = 'X'; KH8 = {}
    for h, si, k in (('L', 1, 1), ('R', -1, 0)):   # chuỗi khớp giống bản 9 m, nhịp chậm và nặng hơn
        KH8 |= {'hang_' + h: ((si * .89, 0, 4.21), X_, None, (lambda t: -26 * NHIP(t)) if k else (lambda t: 0)), 'goi_gap_' + h: ((si * .89, .06, 2.80), X_, 'hang_' + h, (lambda t: 40 * NHIP(t)) if k else (lambda t: 0)), 'co_chan_' + h: ((si * .94, .06, .62), X_, 'goi_gap_' + h, (lambda t: -12 * NHIP(t)) if k else (lambda t: 0)), 'mui_chan_' + h: ((si * .94, -.70, .24), X_, 'co_chan_' + h, (lambda t: 9 * NHIP(t)) if k else (lambda t: 0)),
                'vai_vung_' + h: ((si * 2.05, 0, 6.62), X_, None, (lambda t: 14 * NHIP(t)) if k else (lambda t: -30 * NHIP(t))), 'khuyu_' + h: ((si * 2.40, 0, 5.29), X_, 'vai_vung_' + h, (lambda t: -18 * NHIP(t)) if k else (lambda t: -62 * NHIP(t))), 'co_tay_' + h: ((si * 2.62, -.17, 3.98), 'Z', 'khuyu_' + h, (lambda t: 0) if k else (lambda t: -30 * NHIP(t))), 'ngon_' + h: ((si * 2.65, -.17, 3.665), X_, 'co_tay_' + h, lambda t: -46 * the(t, .30, .60, .72)), 'dot_ngon_' + h: ((si * 2.65, -.17, 3.385), X_, 'ngon_' + h, lambda t: -60 * the(t, .30, .60, .72)), 'ngon_cai_' + h: ((si * 2.36, -.26, 3.84), X_, 'co_tay_' + h, lambda t: -26 * the(t, .30, .60, .72))}
    KH8['co_quay'] = ((0, -.08, 8.0), 'Z', None, lambda t: 24 * the(t, .10, .50, .70)); KE_ = {'khop_goi_L': 'hang_L', 'khop_goi_R': 'hang_R', 'khop_don_goi_L': 'hang_L', 'khop_don_goi_R': 'hang_R'}
    J = {}; [J.__setitem__(n, D.xoay(n, P3(*g), tr, [], fn, J.get(ch))) for n, (g, tr, ch, fn) in KH8.items()]
    def khop_cua(o):
        while o:
            n = o.name[8:]
            if n in KE_: return KE_[n]
            if n.startswith('khop_') and n[5:] in KH8: return n[5:]
            o = o.parent
    GOM, VT8, TR = {}, {}, {o.name[8:]: o for o in D.v1 if o.type != 'EMPTY'}; lech = 0
    for q in N:
        if q.type not in ('MESH', 'CURVE', 'FONT'): continue
        n = q.name[8:]; W = T8 @ q.matrix_world; o = TR.get(n); j = khop_cua(q)
        if o and q.hide_render: o.hide_render = True; D.done.add(o.name); continue   # khối cắt ẩn: không cần lưới mới, ma trận trong file nguồn không được tính
        if not o and max(q.dimensions) > 12: print('MAY-008 bỏ phông', n, flush=True); continue
        d = bpy.data.meshes.new_from_object(q.evaluated_get(dg), depsgraph=dg) if q.type == 'MESH' and q.modifiers else q.data
        if o and o.type == q.type:
            le_ = max(abs(o.matrix_world[a][b] - W[a][b]) for a in range(3) for b in range(4)); lech = max(lech, le_); le_ > .05 and print('MAY-008 lệch', n, round(le_, 3), flush=True); [o.modifiers.remove(m) for m in list(o.modifiers)]
            o.data = d; o.hide_render = q.hide_render; D.done.add(o.name)
        else:
            if q.hide_render: continue
            assert not o, n; o = bpy.data.objects.new(f'{D.ma}_{n}', d); o.matrix_world = W; D.col.objects.link(o); D.new.append(o)
        d.name = o.name; VT8[o.name] = j
        if o.type == 'MESH' and not o.hide_render: V, F = GOM.setdefault(j, ([], [])); k = len(V); V += [W @ v.co for v in d.vertices]; F += [tuple(k + i for i in p.vertices) for p in d.polygons]
    print('MAY-008 lệch gốc V1', round(lech, 4), 'm', flush=True); assert lech < .05
    [bpy.data.objects.remove(q) for q in list(tam.objects)]; bpy.data.collections.remove(tam); bpy.context.view_layer.update()
    for n, j in VT8.items(): j and D.gan(bpy.data.objects[n], J[j])
    for m in set(bpy.data.materials) - cu_m:   # vân sơn, xước, gỉ mịn hơn theo cỡ khổng lồ
        m.name = m.name.replace('MAY-003_', D.ma + '_')
        for g in (m.node_tree.nodes if m.node_tree else ()):
            if g.type == 'GROUP' and 'Ti_le' in g.inputs: g.inputs['Ti_le'].default_value = min(10, g.inputs['Ti_le'].default_value * 2.6)
    for g in set(bpy.data.node_groups) - cu_g: g.name = g.name.replace('MAY-003_', D.ma + '_')
    CAY = {j: BVHTree.FromPolygons(V, F) for j, (V, F) in GOM.items()}
    def cham(j, p, d):
        h = CAY[j].ray_cast(Vector(p), Vector(d).normalized()); assert h[0], (j, p, d); return h[0], h[1] if h[1].dot(Vector(d)) < 0 else -h[1]
    def khung(o, n, len_=(0, 0, 1)):   # hệ trục tại điểm chạm: x ngang, y đứng, z ra ngoài
        n = n.normalized(); x = Vector(len_).cross(n).normalized(); y = n.cross(x); return Matrix((x, y, n)).transposed(), o
    B = vat_lieu(D); THEP, G, C, X, CR, KE, CA, KHE, ON, DE, VA = (B[k] for k in ('thep', 'gam', 'cam', 'xam', 'crom', 'kem', 'cao', 'khe', 'ong', 'den', 'vang')); rnd = random.Random(8)
    ngoc = D.paint((.045, .150, .150), (.12, .25, .24), ban=.6, xuoc=.7, gi=.32, tl=.5, seed=6, ten='va_ngoc'); do = D.paint((.24, .040, .030), (.34, .12, .08), ban=.6, xuoc=.7, gi=.35, tl=.5, seed=12, ten='va_do'); kem = D.paint((.52, .47, .36), (.60, .56, .46), ban=.6, xuoc=.7, gi=.25, tl=.5, seed=13, ten='va_kem'); mau = (ngoc, VA, kem, do, X)
    CH = {}   # chi tiết gom theo khớp: 0 thép, 1 gầm, 2 vàng cảnh báo, 3 đèn, 4 khe tối, 5 ống, 6 crôm, 7 cam
    def Lk(j): return CH.setdefault(j, Luoi())
    def tam_va(j, p, d, w, h, m, so=None, day=.10):   # mảng vá của xe bạn: bám mặt giáp, bắt bu lông, có số hiệu
        o, n = cham(j, p, d); M, o = khung(o, n); L = Luoi(); c = min(w, h) * .16; P = [(-w / 2 + c, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2 + c)]; L.prism(P, day, (0, 0, .02), bev=.022, k=0); [L.lathe([(.050, 0), (.046, .03), (0, .036)], (x, y, day / 2 + .02), 'Z', 8, 1) for x in (-w / 2 + .15, 0, w / 2 - .15) for y in (-h / 2 + .15, h / 2 - .15) if not (abs(x) < .01 and w < 1.3)]
        L.box((0, 0, -.12), (w * .72, h * .72, .22), 0, 0, None, 1); so and L.text(so, h * .42, (0, 0, day / 2 + .024), (0, 0, 0), 2, .006, min_=4); q = D.them(f'mang_va_{len(VA8)}', Luoi().nhap(L, None, M, o), m, THEP, KE if m not in (kem, VA) else KHE); VA8.append(q); j and D.gan(q, J[j]); return q
    VA8 = []
    def thang(j, p0, p1, n, w=.55):   # thang trèo cỡ người: hai thành, bậc cách 0,34 m, vòng bảo hộ
        L = Lk(j); p0, p1, n = Vector(p0), Vector(p1), Vector(n).normalized(); u = (p1 - p0).normalized(); x = u.cross(n).normalized(); l = (p1 - p0).length; [L.tube([p0 + x * s * w / 2, p1 + x * s * w / 2 + u * .5], .045, 5, 2) for s in (-1, 1)]; [L.tube([p0 + u * (.2 + .34 * i) - x * w / 2, p0 + u * (.2 + .34 * i) + x * w / 2], .024, 4, 2) for i in range(int((l - .2) / .34) + 1)]
        m = max(2, int(l / 2.2)); [L.tube([p0 + u * (l * (i + .5) / m) + x * s * w / 2, p0 + u * (l * (i + .5) / m) + x * s * w / 2 - n * .40], .036, 4, 1) for i in range(m) for s in (-1, 1)]
        if l > 5: V_ = [[p0 + u * z + x * (w * .72 * math.cos(a)) + n * (.08 + .72 * math.sin(a)) for a in np.linspace(0, math.pi, 7)] for z in np.arange(2.3, l, 1.35)]; [L.tube(v, .026, 4, 2) for v in V_]; [L.tube([v[i] for v in V_], .020, 4, 2) for i in (1, 3, 5)]
    def cua(j, p, d):   # cửa kiểm tra 0,9 x 2,0 m có khung, tay nắm, đèn vàng, bục đứng và lan can
        o, n = cham(j, p, d); n = Vector((n.x, n.y, 0)).normalized(); M, o = khung(o, n); L = Luoi(); L.box((0, 1.0, -.02), (1.24, 2.40, .30), .03, 1, None, 0); L.box((0, 1.0, .10), (.92, 2.02, .14), .03, 1, None, 7); L.box((0, 1.55, .175), (.44, .34, .03), .01, 1, None, 3); [L.box((-.40, 1.0 + s * .62, .18), (.10, .22, .06), .01, 1, None, 6) for s in (-1, 1)]; L.tube([(.30, .92, .17), (.30, .92, .24), (.30, 1.16, .24), (.30, 1.16, .17)], .020, 5, 6); L.box((0, 2.34, .16), (.46, .13, .16), .02, 1, None, 3); L.box((0, -.10, .55), (1.9, .09, 1.15), .02, 1, None, 1); [L.box((x, -.054, .55), (.05, .012, 1.05), 0, 0, None, 0) for x in np.linspace(-.8, .8, 7)]; [L.prism([(0, 0), (.95, 0), (0, -.75)], .07, (x, -.14, .02), (0, -90, 0), .008, 1) for x in (-.8, .8)]
        T_ = [(-.90, -.06, .10), (-.90, -.06, 1.08), (.90, -.06, 1.08), (.90, -.06, .10)]; [L.tube([Vector(T_[i]) + Vector((0, y, 0)) for i in range(4)], .026, 4, 2) for y in (.55, 1.05)]; [L.tube([(x, -.06, z), (x, 1.05, z)], .028, 4, 2) for x, z in ((-.90, .10), (-.90, 1.08), (0, 1.08), (.90, 1.08), (.90, .10))]; Lk(j).nhap(L, None, M, o)
    def den_(j, p, d, r=.16):   # đèn báo vàng
        o, n = cham(j, p, d); L = Lk(j); L.lathe([(r * 1.35, -.05), (r * 1.35, .06), (r, .08), (0, .08)], o, tuple(n), 12, 1); L.ell(o + n * .12, (r, r, r), k=3, u=10, v=6)
    for h, si in (('L', 1), ('R', -1)):
        a = lambda *q: (si * q[0], q[1], q[2])
        # cẳng chân: thang mặt ngoài lên đầu gối, cửa kiểm tra, mảng vá
        jc = 'goi_gap_' + h; xs = [cham(jc, a(15, .75, z), (-si, 0, 0))[0] for z in np.linspace(3.6, 10.2, 9)]; xm = max(abs(p.x) for p in xs) + .42; thang(jc, a(xm, .75, 3.1), a(xm, .75, 10.6), (si, 0, 0)); cua(jc, a(15, -.95, 5.2), (-si, 0, 0)); tam_va(jc, a(4.75, -15, 7.6), (0, 1, 0), 1.25, 1.1, mau[0 if si > 0 else 3], '41' if si > 0 else '17'); [den_(jc, a(15, y, 10.0), (-si, 0, 0)) for y in (-.6, 1.9)]
        jd = 'hang_' + h; tam_va(jd, a(5.3, -15, 17.9), (0, 1, 0), 1.6, 1.2, mau[2 if si > 0 else 0], '26' if si > 0 else '08'); tam_va(jd, a(15, .3, 16.6), (-si, 0, 0), 2.0, 2.2, mau[3 if si > 0 else 1], '9'); den_(jd, a(15, 1.4, 18.6), (-si, 0, 0))
        jk = 'khuyu_' + h; tam_va(jk, a(11.4, -15, 22.0), (0, 1, 0), 1.7, 1.1, mau[1 if si > 0 else 0], '33' if si > 0 else '52'); den_(jk, a(18, .4, 23.0), (-si, 0, 0)); jt = 'vai_vung_' + h; tam_va(jt, a(18, .1, 25.3), (-si, 0, 0), 1.5, 1.1, mau[0 if si > 0 else 3], '09')
        jb = 'co_chan_' + h; [den_(jb, a(x, 15, 1.2), (0, -1, 0), .13) for x in (3.0, 5.2)]
        # vai: sàn đi bộ và lan can bám theo lưng giáp vai
        L = Lk(None); Q = [cham(None, a(x, y, 45), (0, 0, -1))[0] for y in (-1.6, .9) for x in np.linspace(6.7, 10.2, 8)]; A_, B_ = Q[:8], Q[8:]
        for i in range(7): z_ = Vector((0, 0, .10)); L.raw([A_[i] + z_, A_[i + 1] + z_, B_[i + 1] + z_, B_[i] + z_, A_[i] + z_ * 2.2, A_[i + 1] + z_ * 2.2, B_[i + 1] + z_ * 2.2, B_[i] + z_ * 2.2], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 1)
        for R_ in (A_, B_): [L.tube([p + Vector((0, 0, .1)), p + Vector((0, 0, 1.30))], .038, 4, 2) for p in R_]; [L.tube([p + Vector((0, 0, z)) for p in R_], .030, 4, 2) for z in (.72, 1.30)]
        L.tube([A_[-1] + Vector((0, 0, 1.30)), B_[-1] + Vector((0, 0, 1.30))], .030, 4, 2); den_(None, a(10.6, -.3, 45), (0, 0, -1), .22)
        # ống xả đứng sau vai, miệng cháy đen, có chụp
        x = 5.55; L.lathe([(0, 26.6), (.62, 26.6), (.62, 34.6), (.70, 34.7), (.70, 35.2), (.52, 35.3), (.52, 37.1), (.58, 37.2), (.46, 37.2), (.42, 35.4), (0, 35.3)], a(x, 5.35, 0), 'Z', 20, 0); [L.lathe([(.62, z), (.72, z + .05), (.72, z + .30), (.62, z + .35)], a(x, 5.35, 0), 'Z', 20, 1) for z in (27.4, 30.2, 33.0)]; [L.tube([a(x - .1, 5.0, z), a(x - .75, 4.2, z - .15)], .13, 7, 1) for z in (27.6, 30.4, 33.2)]; [L.box(a(x + .60, 5.35, 28.6 + .42 * i), (.06, .55, .16), .01, 1, None, 4) for i in range(9)]
        for y in (1.55, 2.35): L.tube(smooth([a(6.4, y, 29.0), a(6.0, y + .5, 26.8), a(5.0, y + .4, 24.6), a(4.4, y - .3, 22.8)], 2), .19, 8, 5)
    # lưng: thang giữa có vòng bảo hộ, cửa kiểm tra, biển số hiệu
    yb = max(cham(None, (0.0, 25, z), (0, -1, 0))[0].y for z in np.linspace(19.5, 34.0, 14)); thang(None, (0, yb + .42, 17.8), (0, yb + .42, 35.2), (0, 1, 0), .62)
    n_ = lambda *q: [o for o in (D.o(x) for x in q) if o]
    for j, L in CH.items(): q = D.them('chi_tiet_' + (j or 'than'), L, THEP, G, VA, DE, KHE, ON, CR, C, goc=36); j and D.gan(q, J[j])
    va_mon = D.paint((.26, .13, .022), (.36, .22, .065), rough=.7, ban=.9, xuoc=.8, gi=.55, tl=.5, seed=8.8, ten='tam_va_vang_mon', chip=.02)
    mi = [o for o in D.v1 if 'mieng_son_phim' in o.name]
    for o in mi: c, lo, hi = D.bb(o); s_ = 1 if c.x > 0 else -1; hit, n = cham(None, (c.x, -40, c.z), (0, 1, 0)); M, p = khung(hit, n); Q_ = Luoi(); Q_.box((0, 0, 0), (.50, .40, .06), .02, 1, None, 0); [Q_.hexb((x * .19, y * .14, .030), .035, .030, 'Z', 1) for x in (-1, 1) for y in (-1, 1)]; Q_.box((0, 0, .034), (.22, .10, .010), .004, 1, None, 2); L = Luoi().nhap(Q_, None, M @ Matrix.Rotation(.10 * s_, 3, 'Z'), p); D.thay(o.name, L, va_mon, THEP, KHE)
    return dict(goc=((-33, 5), (35, 5), (150, 9), (-90, 3)), can=((0, -2.6, 29.8), .36, -20, 0), khung=72, thu=True, nguon='Lưới MAY-003 V2 của dự án phóng đúng tỉ lệ V1 (4,4354 lần), thêm chi tiết cỡ người và mảng vá dựng bằng mã', note='Dáng và tỉ lệ giữ nguyên V1; thang, lan can, cửa 2 m và đèn báo cho thấy cỡ 40 m. Chuyển động chậm để thấy trọng lượng.')
