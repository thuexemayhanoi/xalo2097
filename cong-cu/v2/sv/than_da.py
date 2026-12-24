"""Thân sinh vật V2: da liền từ hàm khoảng cách (khối cơ hoà mềm vào nhau), lưới surface nets, trọng số xương mềm. Chỉ dùng numpy và bpy."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
V = Vector; R = math.radians
F32 = np.float32
def E(p=0., y=0., r=0.):
    """Xoay (độ) theo trục thế giới: p gật (dương: mũi xuống, đuôi lên), y quay ngang, r nghiêng."""
    return Matrix.Rotation(R(y), 3, 'Z') @ Matrix.Rotation(R(p), 3, 'X') @ Matrix.Rotation(R(r), 3, 'Y')
def khung_(d, s): d = d.normalized(); s = (s - d * s.dot(d)).normalized(); t = s.cross(d); return Matrix((s, d, t)).transposed()
def xoay_theo(d0, s0, d1, s1): return khung_(d1, s1) @ khung_(d0, s0).transposed()
def em(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def xung(t, a, b, c, d): return em((t - a) / max(1e-6, b - a)) * (1 - em((t - c) / max(1e-6, d - c)))

class Khoi:
    """Tập khối cơ: mỗi khối là nêm tròn hai đầu a→b, bán kính ra→rb, bề ngang w theo trục phụ s."""
    def __init__(s): s.P, s.C, s.X = [], [], []
    def them(s, xg, a, b, ra, rb=None, w=1., s_=(1, 0, 0), cung=False, doi=False, tl=1.):
        rb = ra if rb is None else rb
        for e in ((1, -1) if doi else (1,)):
            f = lambda p: np.array((p[0] * e, p[1], p[2]), F32)
            t = np.array((s_[0] * e, s_[1], s_[2]), F32); t /= np.linalg.norm(t)
            (s.C if cung else s.P).append((xg if not doi else xg.replace('?', 'L' if e > 0 else 'R'), f(a), f(b), float(ra), float(rb), float(w), t, tl))
    def tru(s, a, b, ra, rb=None, w=1., s_=(1, 0, 0), doi=False):
        rb = ra if rb is None else rb
        for e in ((1, -1) if doi else (1,)): t = np.array((s_[0] * e, s_[1], s_[2]), F32); t /= np.linalg.norm(t); s.X.append((None, np.array((a[0] * e, a[1], a[2]), F32), np.array((b[0] * e, b[1], b[2]), F32), float(ra), float(rb), float(w), t, 1.))
    @staticmethod
    def kc(P, q):
        _, a, b, ra, rb, w, sd, _ = q; pa = P - a; ba = b - a; L = float(ba @ ba); t = np.clip(pa @ ba / L, 0, 1) if L > 1e-12 else np.zeros(len(P), F32); d = pa - t[:, None] * ba
        if w != 1.: d = d + sd * ((d @ sd) * (1 / w - 1))[:, None]
        r = ra + (rb - ra) * t; return (np.sqrt((d * d).sum(1) + 1e-12) - r) * min(1., .5 + .5 * w)
    def _gop(s, P, Q, k, m):
        S = np.full(len(P), math.exp(-m / k), np.float64)
        for q in Q:
            r = max(q[3], q[4]) * max(1, q[5]) + m; lo = np.minimum(q[1], q[2]) - r; hi = np.maximum(q[1], q[2]) + r; I = np.nonzero(((P > lo) & (P < hi)).all(1))[0]
            if len(I): S[I] += np.exp(-np.clip(s.kc(P[I], q), -40 * k, m) / k)
        return -k * np.log(S)
    def f(s, P):
        P = np.asarray(P, F32); f = s._gop(P, s.P, s.k, s.m)
        if s.C: g = s._gop(P, s.C, s.kc_, s.m); h = s.kc_; x = np.minimum(f, g); f = x - h * np.log1p(np.exp(-np.abs(f - g) / h))
        for q in s.X:
            r = max(q[3], q[4]) * max(1, q[5]) + s.m; lo = np.minimum(q[1], q[2]) - r; hi = np.maximum(q[1], q[2]) + r; I = np.nonzero(((P > lo) & (P < hi)).all(1))[0]
            if len(I): g = -s.kc(P[I], q); h = s.kx; f[I] = np.maximum(f[I], g) + h * np.log1p(np.exp(-np.abs(f[I] - g) / h))
        return f
    def grad(s, P, e):
        G = np.stack([s.f(P + d) - s.f(P - d) for d in np.eye(3, dtype=F32) * e], 1) / (2 * e); return G
    def bam(s, P, lan=5, e=None, toi=None):
        e = e or s.k * .12; P = np.asarray(P, F32).copy()
        for _ in range(lan): G = s.grad(P, e); f = s.f(P); st = -(f / np.maximum((G * G).sum(1), .05))[:, None] * G; n = np.linalg.norm(st, axis=1, keepdims=True); st *= np.minimum(1, (toi or s.k) / np.maximum(n, 1e-9)); P += st.astype(F32)
        return P
    def cham(s, p, d, xa=3., buoc=None):
        """Dò tia từ p theo d tới mặt da."""
        d = V(d).normalized(); p = V(p); t = 0.
        for _ in range(220):
            f = float(s.f(np.array([p + d * t], F32))[0])
            if f < s.k * .01: return p + d * t
            t += max(f * .6, s.k * .02)
            if t > xa: return None
        return p + d * t
    def phap(s, p): g = s.grad(np.array([p], F32), s.k * .15)[0]; return V(g).normalized()

def luoi_net(fn, lo, hi, h, c=4):
    """Surface nets: chỉ tính lưới mịn quanh bề mặt."""
    lo, hi = np.array(lo, F32), np.array(hi, F32); n = (np.ceil((hi - lo) / h / c).astype(int) + 1); ax = [np.arange(q + 1, dtype=F32) * h * c + lo[i] for i, q in enumerate(n)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); Fc = fn(G.reshape(-1, 3)).reshape(G.shape[:3]); C = np.stack([Fc[i:Fc.shape[0] - 1 + i, j:Fc.shape[1] - 1 + j, k:Fc.shape[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    gan = np.abs(C).min(0) < c * h * 1.25; nf = n * c + 1; Fm = np.repeat(np.repeat(np.repeat(C.mean(0), c, 0), c, 1), c, 2); Fm = np.pad(Fm, ((0, 1),) * 3, mode='edge'); M = np.zeros(nf, bool); g = np.repeat(np.repeat(np.repeat(gan, c, 0), c, 1), c, 2)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): M[i:nf[0] - 1 + i, j:nf[1] - 1 + j, k:nf[2] - 1 + k] |= g
    I = np.argwhere(M); Q = I.astype(F32) * h + lo; val = np.concatenate([fn(Q[a:a + 400000]) for a in range(0, len(Q), 400000)]); Fm[M] = val; F = Fm; T = F < 0
    cs = np.stack([T[i:T.shape[0] - 1 + i, j:T.shape[1] - 1 + j, k:T.shape[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); act = cs.any(0) & ~cs.all(0); A = np.argwhere(act); idx = np.full(act.shape, -1, np.int64); idx[act] = np.arange(len(A)); S = np.zeros((len(A), 3)); N = np.zeros(len(A))
    for a in range(3):
        o1, o2 = [q for q in range(3) if q != a]
        for u in (0, 1):
            for v in (0, 1):
                p = A.copy(); p[:, o1] += u; p[:, o2] += v; q = p.copy(); q[:, a] += 1; f0, f1 = F[tuple(p.T)], F[tuple(q.T)]; x = (f0 < 0) != (f1 < 0); t = f0[x] / (f0[x] - f1[x]); w = p[x].astype(float); w[:, a] += t; S[x] += w; N[x] += 1
    P = (S / N[:, None] * h + lo).astype(F32); Fa = []
    for a in range(3):
        o1, o2 = (a + 1) % 3, (a + 2) % 3; sl0, sl1 = [slice(None)] * 3, [slice(None)] * 3; sl0[a] = slice(0, -1); sl1[a] = slice(1, None); X = T[tuple(sl0)] != T[tuple(sl1)]; e = np.argwhere(X); e = e[(e[:, o1] > 0) & (e[:, o2] > 0) & (e[:, o1] < act.shape[o1]) & (e[:, o2] < act.shape[o2])]; trong = T[tuple(e.T)]; c4 = []
        for u, v in ((-1, -1), (0, -1), (0, 0), (-1, 0)): q = e.copy(); q[:, o1] += u; q[:, o2] += v; c4.append(idx[tuple(q.T)])
        c4 = np.stack(c4, 1); c4[~trong] = c4[~trong][:, ::-1]; Fa.append(c4[(c4 >= 0).all(1)])
    return P, np.concatenate(Fa)

def lang(n, E_, X, lan, k=.5):
    """Làm mượt thuộc tính theo cạnh lưới."""
    d = np.maximum(np.bincount(E_.ravel(), minlength=n), 1).astype(F32)
    for _ in range(lan):
        A = np.zeros_like(X); np.add.at(A, E_[:, 0], X[E_[:, 1]]); np.add.at(A, E_[:, 1], X[E_[:, 0]]); X = X * (1 - k) + k * A / (d[:, None] if X.ndim > 1 else d)
    return X
def canh_(me): e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def diem_(me): p = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('co', p); return p.reshape(-1, 3)
def phap_(me): p = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('normal', p); return p.reshape(-1, 3)
def tt(me, ten, X):
    v = X.ndim > 1; a = me.attributes.get(ten) or me.attributes.new(ten, 'FLOAT_VECTOR' if v else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if v else 'value', np.asarray(X, F32).ravel())
def tao_me(ten, P, Fa):
    me = bpy.data.meshes.new(ten); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, F32).ravel()); k = Fa.shape[1]; me.loops.add(len(Fa) * k); me.loops.foreach_set('vertex_index', Fa.astype(np.int32).ravel()); me.polygons.add(len(Fa)); me.polygons.foreach_set('loop_start', np.arange(len(Fa), dtype=np.int32) * k); me.polygons.foreach_set('use_smooth', np.ones(len(Fa), bool)); me.update(calc_edges=True); me.validate(); return me
def giam(o, tam):
    """Giảm lưới về số tam giác cho phép, giữ chỗ cong."""
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if t <= tam: return
    m = o.modifiers.new('giam', 'DECIMATE'); m.ratio = tam / t; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
