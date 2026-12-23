"""Bộ phận bối cảnh dùng chung: tường có ô cửa, tôn sóng thủng, cửa sổ thép, ống, dây, lan can."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix
from lo_001 import arc, smooth
from lo_051 import hop_tron, mop
from lo_081 import X90
from nen_may import MX
from bo_phan import bo_goc, vien, dan, nhe

def tuong_lo(L, truc, m, day, a0, a1, z0, z1, lo=(), k=0):
    """Tường phẳng dày `day` tâm tại m theo trục 'X' (mặt vuông góc X) hoặc 'Y', chừa ô lo = [(a0, a1, z0, z1)]."""
    A = sorted({a0, a1, *[q for o in lo for q in o[:2]]}); Z = sorted({z0, z1, *[q for o in lo for q in o[2:]]})
    for i in range(len(A) - 1):
        run = None
        for j in range(len(Z) - 1):
            c = ((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2); ho = any(o[0] < c[0] < o[1] and o[2] < c[1] < o[3] for o in lo)
            if not ho: run = [run[0], Z[j + 1]] if run else [Z[j], Z[j + 1]]
            if (ho or j == len(Z) - 2) and run: d = (day, A[i + 1] - A[i], run[1] - run[0]) if truc == 'X' else (A[i + 1] - A[i], day, run[1] - run[0]); p = (m, c[0], sum(run) / 2) if truc == 'X' else (c[0], m, sum(run) / 2); L.box(p, d, 0, 1, None, k); run = None
    return L
def ton_song(L, x0, x1, y0, y1, zf, buoc=.19, cao=.035, lo=(), k=0, nx=None, ny=14, rnd=random, truc='Y'):
    """Tấm tôn sóng: sóng chạy theo truc; zf(x, y) là cao độ; lo = [(x, y, bán kính)] là lỗ thủng mép cong quăn."""
    n = nx or int((x1 - x0) / buoc * 6); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    for x, y, r in lo: Y += [y + r * t for t in (-1.25, -1, -.8, -.55, -.3, 0, .3, .55, .8, 1, 1.25) if y0 < y + r * t < y1]
    Y = sorted(set(round(q, 3) for q in Y)); pha = [rnd.uniform(0, 6.3) for _ in lo]
    def r_(i, x, y): a = math.atan2(y - lo[i][1], x - lo[i][0]); return lo[i][2] * (1 + .22 * math.sin(3 * a + pha[i]) + .13 * math.sin(7 * a + 2 * pha[i]))
    def z(x, y):
        q = zf(x, y) + cao * .5 * math.sin((x if truc == 'Y' else y) / buoc * math.tau)
        for i, (a, b, r) in enumerate(lo): d = math.hypot(x - a, y - b) / r_(i, x, y); q -= .11 * math.exp(-max(0, d - 1) / .10) * min(1, r * 2.2)
        return q
    V = [Vector((x, y, z(x, y))) for y in Y for x in X]; m = n + 1; F = []
    for j in range(len(Y) - 1):
        for i in range(n):
            cx, cy = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
            if any(math.hypot(cx - lo[q][0], cy - lo[q][1]) < r_(q, cx, cy) for q in range(len(lo))): continue
            F.append((j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i))
    dung = sorted({v for f in F for v in f}); mp = {v: i for i, v in enumerate(dung)}; return L.raw([V[v] for v in dung], [tuple(mp[v] for v in f) for f in F], k)
def cua_so(G, K, truc, m, a0, a1, z0, z1, nx=4, nz=2, k=0, day=.05, vo=()):
    """Cửa sổ khung thép: G nhận khung, K nhận kính (bỏ các ô trong vo)."""
    P = (lambda a, z, of=0: Vector((m + of, a, z))) if truc == 'X' else (lambda a, z, of=0: Vector((a, m + of, z)))
    for i in range(nx + 1): a = a0 + (a1 - a0) * i / nx; dan(G, P(a, z0), P(a, z1), .055 if i in (0, nx) else .028, day, k, .1, .003)
    for j in range(nz + 1): z = z0 + (z1 - z0) * j / nz; dan(G, P(a0, z), P(a1, z), .055 if j in (0, nz) else .028, day, k, .1, .003)
    for i in range(nx):
        for j in range(nz):
            if (i, j) in vo: continue
            b0, b1, c0, c1 = a0 + (a1 - a0) * i / nx, a0 + (a1 - a0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; K.box(P((b0 + b1) / 2, (c0 + c1) / 2), (.004, b1 - b0, c1 - c0) if truc == 'X' else (b1 - b0, .004, c1 - c0), 0, 1)
def day_vong(L, a, b, vong=.25, r=.008, k=0, n=14):
    """Dây võng giữa hai điểm."""
    a, b = Vector(a), Vector(b); return L.tube([a.lerp(b, t / n) - Vector((0, 0, vong * 4 * (t / n) * (1 - t / n))) for t in range(n + 1)], r, 6, k)
def lan_can(L, P, cao=1.0, r=.02, k=0, buoc=1.2, giua=1):
    """Lan can ống theo đường gấp khúc P."""
    P = [Vector(p) for p in P]
    for a, b in zip(P, P[1:]):
        n = max(1, round((b - a).length / buoc)); [L.tube([a.lerp(b, i / n), a.lerp(b, i / n) + Vector((0, 0, cao))], r, 8, k) for i in range(n + 1)]; [L.tube([a + Vector((0, 0, cao * q)), b + Vector((0, 0, cao * q))], r * (1 if q == 1 else .75), 8, k) for q in [1] + [(i + 1) / (giua + 1) for i in range(giua)]]
    return L
def chu_tuong(T, t, k, truc, m, a, z, chieu=1, mk=0, font=None):
    """Chữ sơn phẳng trên tường: chieu = hướng mặt chữ (dấu của trục)."""
    q = Luoi().text(t, k, (0, 0, 0), (0, 0, 0), None, .0001, min_=1)
    if truc == 'X': T.raw([Vector((m, a + chieu * v.x, z + v.y)) for v in q.v], q.f, mk)
    else: T.raw([Vector((a - chieu * v.x, m, z + v.y)) for v in q.v], q.f, mk)
def ong(L, P, r, k=0, noi=1.6, m=14):
    """Ống có mặt bích nối theo chiều dài."""
    L.tube(smooth(P, 2), r, m, k); P = [Vector(p) for p in P]
    for a, b in zip(P, P[1:]):
        l = (b - a).length; d = (b - a).normalized()
        for i in range(1, int(l / noi) + 1):
            if i * noi < l - .1: L.lathe([(r, -.02), (r * 1.35, -.02), (r * 1.35, .02), (r, .02)], a + d * i * noi, tuple(d), 16, k)
    return L

class Ghi:
    """Chạy hàm dựng đạo cụ mà không đụng cảnh: hứng lại từng lưới và vật liệu để ghép vào object của bối cảnh."""
    def __init__(s, D): s.D, s.m, s.v1, s.done, s.new = D, [], [], set(), []
    def __getattr__(s, n): return getattr(s.D, n)
    def thay(s, ten, L, *mats, goc=32): s.m.append((ten, L, mats, goc))
    def them(s, ten, L, *mats, goc=32, cha=None): s.m.append((ten, L, mats, goc))
def muon(D, fn, M=None, loc=(0, 0, 0), chon=None):
    """Mượn lưới của đạo cụ fn, xoay M rồi dời loc; chon(tên) để lọc. Trả (Luoi gộp, danh sách vật liệu)."""
    g = Ghi(D); fn(g); L, mats, q = Luoi(), [], Vector(loc)
    for ten, l, ms, _ in g.m:
        if chon and not chon(ten): continue
        mp = []; [mats.append(m) for m in ms if m not in mats]; mp = [mats.index(m) for m in ms]; b = len(L.v); L.v += [((M @ v) if M else v) + q for v in l.v]; L.f += [[b + i for i in f] for f in l.f]; L.k += [mp[min(k, len(mp) - 1)] for k in l.k]
    return L, mats
def dun_x(L, P, x0, x1, k=0, n=1, f=None):
    """Đùn đường bao kín P = [(y, z)] theo trục X; f(x, y, z) để nắn."""
    m = len(P); f = f or (lambda x, y, z: (x, y, z)); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; return L.raw([f(x, y, z) for x in X for y, z in P], [(m * i + j, m * i + (j + 1) % m, m * i + m + (j + 1) % m, m * i + m + j) for i in range(n) for j in range(m)] + [tuple(range(m)), tuple(range(m * n, m * n + m))], k)
