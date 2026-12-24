"""Bộ vỏ trắng nhẵn của Điều Phối / Bạch Giáp: mặt vỏ theo lát cắt, hốc bánh, khe ghép, dải sáng ôm vỏ, bánh kín."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix
from nhom_076 import noi_, vl_sang
from bo_phan import bo_goc, tam_cong
XANH = (.16, .58, 1.0)
def cr(P, t):
    """Đường cong qua các mốc, t 0..1."""
    i = max(0, min(1, t)) * (len(P) - 1); a = min(int(i), len(P) - 2); k = i - a; q = [P[max(0, min(len(P) - 1, a + d))] for d in (-1, 0, 1, 2)]; return [.5 * (2 * q[1][j] + (q[2][j] - q[0][j]) * k + (2 * q[0][j] - 5 * q[1][j] + 4 * q[2][j] - q[3][j]) * k * k + (3 * q[1][j] - q[0][j] - 3 * q[2][j] + q[3][j]) * k ** 3) for j in range(len(P[0]))]
class Vo:
    """Mặt vỏ đối xứng: cat(y) → các điểm (x, z) từ mép dưới lên giữa nóc. v: −1 mép dưới trái … 0 giữa nóc … 1 mép dưới phải."""
    def __init__(s, y0, y1, cat, bo=.10, n=5):
        s.y0, s.y1 = y0, y1; s.goc = cat; s.bo, s.nb = bo, n; s.nho = {}
    def bien(s, y):
        k = round(y, 5)
        if k not in s.nho:
            P = bo_goc([Vector(p) for p in s.goc(y)], s.bo if not callable(s.bo) else s.bo(y), s.nb, kin=False); d = [0]
            for a, b in zip(P, P[1:]): d.append(d[-1] + (b - a).length)
            s.nho[k] = (P, d)
        return s.nho[k]
    def p0(s, y, v):
        P, d = s.bien(y); t = (1 - min(1, abs(v))) * d[-1]; i = 0
        while i < len(d) - 2 and d[i + 1] < t: i += 1
        q = P[i].lerp(P[i + 1], (t - d[i]) / max(1e-9, d[i + 1] - d[i])); return Vector(((1 if v >= 0 else -1) * q.x, y, q.y))
    def phap(s, y, v):
        e = .012; yy = min(max(y, s.y0 + .004), s.y1 - .004); a = s.p0(yy + .004, v) - s.p0(yy - .004, v); b = s.p0(yy, max(-1, v - e)) - s.p0(yy, min(1, v + e)); n = a.cross(b); return n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
    def p(s, y, v, o=0.0): q = s.p0(y, v); return q + s.phap(y, v) * o if o else q
    def v_z(s, y, z, ben=1):
        """v ứng với cao độ z bên sườn."""
        a, b = 1.0, .0
        for _ in range(26):
            m = (a + b) / 2
            if s.p0(y, m).z < z: a = m
            else: b = m
        return ben * (a + b) / 2
    def luoi(s, L, ny, nv, hoc=(), k=0, k_trong=1, sau=.30, them_y=(), vv=None, dau=(True, True)):
        """Lưới vỏ; hoc = [(y, z, r)] là hốc bánh cắt tròn hai bên, có lòng tối và gờ mềm."""
        Y = sorted({round(s.y0 + (s.y1 - s.y0) * i / ny, 5) for i in range(ny + 1)} | {round(y, 5) for y in them_y}); VV = vv or [-1 + 2 * j / nv for j in range(nv + 1)]; m = len(VV); V = [s.p0(y, v) for y in Y for v in VV]; F = []; dich = {}
        def hut(p): return next(((yc, zc, r) for yc, zc, r in hoc if (p.y - yc) ** 2 + (p.z - zc) ** 2 < r * r and p.z < zc + r and abs(p.x) > (s.xm(p.y) if hasattr(s, 'xm') else .3)), None)
        T = [hut(p) for p in V]
        for i in range(len(Y) - 1):
            for j in range(m - 1):
                f = (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j); t = [T[q] for q in f]
                if all(t): continue
                for q, h in zip(f, t):
                    if h and q not in dich: yc, zc, r = h; d = Vector((V[q].y - yc, V[q].z - zc)); d = d.normalized() * r if d.length > 1e-6 else Vector((0, r)); y, z = yc + d.x, zc + d.y; dich[q] = s.p0(y, s.v_z(y, z, 1 if V[q].x > 0 else -1))
                F.append(f)
        for q, p in dich.items(): V[q] = p
        L.raw(V, F, k)
        for i, c in ((0, dau[0]), (len(Y) - 1, dau[1])):
            if c: r = V[i * m:(i + 1) * m]; L.raw(r, [tuple(range(m)) if i else tuple(range(m))[::-1]], k)
        for yc, zc, r in hoc:
            for sd in (-1, 1):
                A = []; zd = s.p0(yc, 1).z; a0 = math.asin(max(-1, min(1, (zd - zc) / r))); n = 30
                for i in range(n + 1): a = a0 + (math.pi - 2 * a0) * i / n; y, z = yc + r * math.cos(a), zc + r * math.sin(a); A.append(s.p0(min(max(y, s.y0), s.y1), s.v_z(min(max(y, s.y0), s.y1), z, sd)))
                L.raw(A + [Vector((q.x - sd * sau, q.y, q.z)) for q in A], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], k_trong); L.raw([Vector((q.x - sd * sau, q.y, q.z)) for q in A], [tuple(range(n + 1))], k_trong); L.tube([q + Vector((sd * .002, 0, 0)) for q in A], .007, 6, k)
        return L
    def khe(s, L, P, r=.0032, k=1, det=.05):
        """Khe ghép: dây tối chìm nửa trong vỏ qua các mốc (y, v)."""
        Q = []
        for (a, b), (c, d) in zip(P, P[1:]): n = max(1, int(max(abs(c - a), abs(d - b) * 1.6) / det)); Q += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        return L.tube([s.p(y, v) for y, v in Q + [P[-1]]], r, 6, k)
    def dai(s, L, P, h, o=.004, k=0, theo='v', n=40, day=.008, vat=.3):
        """Dải ôm vỏ qua các mốc (y, v): h là bề rộng tính theo y ('y') hoặc theo chiều cao mặt vỏ ('v')."""
        d = [0]
        for a, b in zip(P, P[1:]): d.append(d[-1] + abs(a[0] - b[0]) + abs(a[1] - b[1]) * 1.6)
        def at(t):
            t *= d[-1]; i = 0
            while i < len(d) - 2 and d[i + 1] < t: i += 1
            q = (t - d[i]) / max(1e-9, d[i + 1] - d[i]); return P[i][0] + (P[i + 1][0] - P[i][0]) * q, P[i][1] + (P[i + 1][1] - P[i][1]) * q
        V = []
        for i in range(n + 1):
            y, v = at(i / n); hv = h / 2 / max(.05, s.bien(y)[1][-1]) if theo == 'v' else h / 2; f = (lambda e: (y, v + e * hv)) if theo == 'v' else (lambda e: (y + e * hv, v)); V += [s.p(*f(-1), -day), s.p(*f(-1), o * (1 - vat)), s.p(*f(-1 + vat), o), s.p(*f(1 - vat), o), s.p(*f(1), o * (1 - vat)), s.p(*f(1), -day)]
        F = [(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(n) for j in range(5)] + [tuple(range(6))[::-1], tuple(range(n * 6, n * 6 + 6))]; return L.raw(V, F, k)
    def manh(s, L, y0, y1, v0, v1, o=.004, k=0, ny=14, nv=8, day=.01, ho=None):
        """Mảnh kính, nắp ôm vỏ giữa hai y và hai v; ho(u) đổi (y0, y1) theo v."""
        Y = lambda a, b: (ho(b)[0] + (ho(b)[1] - ho(b)[0]) * a) if ho else y0 + (y1 - y0) * a; V = lambda b: v0 + (v1 - v0) * b; L.grid(ny, nv, lambda a, b: s.p(Y(a, b), V(b), o), k); E = [(i / ny, 0) for i in range(ny)] + [(1, j / nv) for j in range(nv)] + [(1 - i / ny, 1) for i in range(ny)] + [(0, 1 - j / nv) for j in range(nv)]; n = len(E)
        return L.raw([s.p(Y(a, b), V(b), o) for a, b in E] + [s.p(Y(a, b), V(b), -day) for a, b in E], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], k)
def bang_trang(D, ban=.22, xuoc=.18, seed=0., gi=0.):
    """Vật liệu chung: vỏ trắng, lót xám lạnh, đen nhám, kính tối, sáng xanh, cao su, kim loại."""
    return dict(trang=D.vl('006', ban, xuoc, gi, 1.0, seed), lot=D.paint((.30, .335, .37), (.38, .41, .44), rough=.45, ban=ban + .15, xuoc=xuoc, gi=gi, seed=seed + 1, ten='lot_xam'), den=D.vl('019', ban + .15, xuoc, 0, 1.0, seed + 2), kinh=D.tron('kinh_toi', (.010, .014, .019), .06), xanh=vl_sang(D, 'dai_xanh', XANH, 9.0), mo=vl_sang(D, 'den_nho_xanh', (.45, .78, 1.0), 14.0), cao=D.vl('017', ban + .25, .2, 0, 1.0, seed + 3), thep=D.vl('007', ban + .1, .35, 0, 1.0, seed + 4))
def banh_trang(D, B, lop_, mam_, loi_, canh=5, seed=0):
    """Bánh kín khí động: lốp mỏng gai mịn, đĩa trắng có khe xoáy, vành sáng xanh mảnh."""
    c, lo, hi = D.bb(lop_); sd = 1 if c.x > 0 else -1; Ro = (hi.y - lo.y) / 2; hw = (hi.x - lo.x) / 2; ax = 'X' if sd > 0 else '-X'; u = Vector((sd, 0, 0)); ri = Ro * .70; c.z = Ro; g = .006
    pro = [(ri, -hw * .80), (ri + .012, -hw * .92), (ri + (Ro - ri) * .5, -hw), (Ro - .030, -hw * .95), (Ro - .006, -hw * .80)]
    for q in (-.55, -.18, .18, .55): pro += [(Ro, (q - .06) * hw), (Ro - g, (q - .045) * hw), (Ro - g, (q + .045) * hw), (Ro, (q + .06) * hw)]
    pro += [(Ro - .006, hw * .80), (Ro - .030, hw * .95), (ri + (Ro - ri) * .5, hw), (ri + .012, hw * .92), (ri, hw * .80)]; L = Luoi().lathe(pro, c, 'X', 60); n = 46
    for i in range(n):
        for y, w, sk in ((-.72, .22, 14), (.72, .22, -14)): a = 360 * i / n; q = Vector((0, math.cos(R(a)), math.sin(R(a)))); L.box(c + Vector((y * hw, 0, 0)) + q * (Ro - .004), (w * hw, .010, .010), 0, 1, Matrix.Rotation(R(a - 90), 3, 'X') @ Matrix.Rotation(R(sk), 3, 'Z'), 1)
    L.v = [Vector((v.x, v.y, max(.0005, v.z))) for v in L.v]; D.thay(lop_.name, L, B['cao'], B['den'], goc=40); M = Luoi().lathe([(ri * 1.0, hw * .70), (ri * 1.015, hw * .93), (ri * .99, hw * .985), (ri * .955, hw * .97), (ri * .94, hw * .88)], c, ax, 56, 0); M.lathe([(ri * .94, hw * .87), (ri * .925, hw * .90), (ri * .905, hw * .87)], c, ax, 56, 2); M.lathe([(0, hw * .62), (ri * .91, hw * .62), (ri * .94, hw * .86)], c, ax, 40, 1); M.lathe([(0, -hw * .75), (ri * 1.0, -hw * .75), (ri, hw * .75)], c, ax, 24, 1); X = Matrix((u, (0, 1, 0), (0, 0, 1))).transposed()
    for i in range(canh):   # cánh đĩa cong xoáy
        P = []; a0 = 360 / canh * i; t0, t1 = .06, .80
        def d(r, a): a = R(a); return c + u * hw * (.90 - .05 * (r / ri) ** 2) + Vector((0, math.cos(a), math.sin(a))) * r
        nr, na = 7, 8; f = lambda p, q: d(ri * (.20 + .69 * p), a0 + 360 / canh * (t0 + (t1 - t0) * q) + 26 * p * sd); V = [f(p / nr, q / na) for q in range(na + 1) for p in range(nr + 1)]; M.raw(V, [(q * (nr + 1) + p, q * (nr + 1) + p + 1, (q + 1) * (nr + 1) + p + 1, (q + 1) * (nr + 1) + p) for q in range(na) for p in range(nr)], 0); E = [f(p / nr, 0) for p in range(nr)] + [f(1, q / na) for q in range(na)] + [f(1 - p / nr, 1) for p in range(nr)] + [f(0, 1 - q / na) for q in range(na)]; e = len(E); M.raw(E + [p - u * hw * .22 for p in E], [(j, (j + 1) % e, e + (j + 1) % e, e + j) for j in range(e)], 0)
    if mam_: D.thay(mam_.name, M, B['trang'], B['den'], B['xanh'], goc=36)
    H = Luoi().lathe([(ri * .24, hw * .60), (ri * .24, hw * .90), (ri * .22, hw * .96), (ri * .10, hw * .99), (0, hw * .99)], c, ax, 36, 0); H.lathe([(ri * .135, hw * .985), (ri * .13, hw * 1.0), (ri * .11, hw * 1.0), (ri * .105, hw * .985)], c, ax, 32, 1)
    if loi_: D.thay(loi_.name, H, B['lot'], B['xanh'], goc=36); them = ()
    else: them = (D.them(f'nap_moay_o_{seed}', H, B['lot'], B['xanh'], goc=36),)
    return dict(c=c, R=Ro, hw=hw, s=sd, ob=[o for o in (lop_, mam_, loi_) if o] + list(them))
def cum_trang(D, B, ten=('lop_banh', 'mam', 'loi_mam'), **kw):
    A = [D.nhom(t) if t else [] for t in ten]; return [banh_trang(D, B, o, *(min(L, key=lambda q: (D.bb(q)[0] - D.bb(o)[0]).length) if L else None for L in A[1:]), seed=i, **kw) for i, o in enumerate(A[0])]
def phuot(D, B, W, L=None):
    """Giá đỡ, giảm xóc giản lược sau mỗi bánh để không thấy khoảng trống."""
    L = L or Luoi()
    for w in W: c = w['c']; q = c - Vector((w['s'] * (w['hw'] + .10), 0, 0)); L.cyl(q, .055, .20, 'X', 16, .008, 0); L.cyl(q + Vector((w['s'] * .06, 0, 0)), .034, .26, 'X', 16, .004, 1); L.tube([q, q + Vector((-w['s'] * .16, 0, .05)), Vector((0, c.y, c.z + .04))], .030, 8, 0); L.cyl(q + Vector((-w['s'] * .03, .06, w['R'] * .55)), .034, w['R'] * .9, 'Z', 14, .005, 1)
    return D.them('treo_banh', L, B['den'], B['thep'], goc=40)
def lan_lai(D, W, vong=2, lai=14):
    y0 = min(w['c'].y for w in W)
    for i, w in enumerate(W):
        cha = D.xoay(f'lai_{"T" if w["s"] < 0 else "P"}', w['c'], 'Z', [], lambda t: lai * math.sin(t * math.tau)) if lai and abs(w['c'].y - y0) < .1 else None; D.xoay(f'banh_{i + 1}', w['c'], 'X', w['ob'], lambda t: 360 * vong * t, cha)
