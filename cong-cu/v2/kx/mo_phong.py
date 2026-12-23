"""Mô phỏng khói, lửa, bụi trên lưới (numpy + scipy, CPU), ghi bộ nhớ đệm .npz để Blender đổi sang VDB.
python3 cong-cu/v2/kx/mo_phong.py KX-002 a <tệp ra.npz>   Cùng seed cho cùng kết quả."""
import sys, math, time, json
import numpy as np
from scipy import fft, ndimage as nd
F = np.float32

class Khi:
    """Khí trong hộp kín nx × ny × nz ô cạnh dx (m): vận tốc đặt ở mặt ô, áp suất giải bằng biến đổi cosin."""
    def __init__(s, n, dx, dt=1 / 24, buoc=2, seed=0, goc=(0, 0, 0)):
        s.n, s.dx, s.buoc, s.dt = tuple(n), dx, buoc, dt / buoc; s.u = [np.zeros(n, F) for _ in range(3)]; s.d = np.zeros(n, F); s.h = np.zeros(n, F); s.rng = np.random.default_rng(seed); s.t = 0.0; s.goc = np.array(goc, F)
        s.I = np.meshgrid(*[np.arange(k, dtype=F) for k in n], indexing='ij'); s.X = [s.I[i] * dx + dx / 2 + s.goc[i] for i in range(3)]  # tọa độ mét của tâm ô
        E = [2 * np.cos(np.pi * np.arange(k) / k) - 2 for k in n]; s.eig = (E[0][:, None, None] + E[1][None, :, None] + E[2][None, None, :]).astype(F); s.eig[0, 0, 0] = 1; s.vat = None; s.phun = None; s.mep = np.ones(n, F)
        for i, k in enumerate(n):
            w = np.minimum(np.arange(k), np.arange(k)[::-1]).astype(F); w = np.clip(w / (.07 * k), 0, 1)
            if i == 2: w[:k // 2] = 1
            s.mep *= w.reshape([-1 if j == i else 1 for j in range(3)])
    def nhieu(s, k=3, seed=0):
        """Nhiễu mượt −1..1 theo cỡ k ô."""
        r = np.random.default_rng(seed + 7919); q = nd.zoom(r.random([max(2, a // k + 2) for a in s.n]).astype(F), [a / max(2, a // k + 2) for a in s.n], order=1)[:s.n[0], :s.n[1], :s.n[2]]; return q * 2 - 1
    def tam(s):
        o = []
        for i in range(3): b = np.zeros_like(s.u[i]); sl = [slice(None)] * 3; sl[i] = slice(1, None); sr = [slice(None)] * 3; sr[i] = slice(None, -1); b[tuple(sl)] = s.u[i][tuple(sr)]; o.append((s.u[i] + b) * .5)
        return o
    def keo(s, f, P): return nd.map_coordinates(f, P, order=1, mode='nearest', prefilter=False, output=F)
    def chieu(s):
        for i in range(3): sl = [slice(None)] * 3; sl[i] = -1; s.u[i][tuple(sl)] = 0
        if s.vat is not None:
            for i in range(3): s.u[i] *= s.vat
        dv = np.zeros(s.n, F)
        for i in range(3): dv += s.u[i]; a = [slice(None)] * 3; b = [slice(None)] * 3; a[i] = slice(1, None); b[i] = slice(None, -1); dv[tuple(a)] -= s.u[i][tuple(b)]
        if s.phun is not None: dv -= s.phun  # nguồn nở: khối khí phình ra khi nổ, m/s mỗi ô
        q = fft.dctn(dv, type=2, workers=2, overwrite_x=True) / s.eig; q[0, 0, 0] = 0; p = fft.idctn(q, type=2, workers=2, overwrite_x=True).astype(F)
        for i in range(3): a = [slice(None)] * 3; b = [slice(None)] * 3; a[i] = slice(None, -1); b[i] = slice(1, None); s.u[i][tuple(a)] -= p[tuple(b)] - p[tuple(a)]
    def xoay(s, k):
        """Giữ xoáy nhỏ để mép khói cuộn rõ."""
        c = s.tam(); g = [np.gradient(q) for q in c]; w = [g[2][1] - g[1][2], g[0][2] - g[2][0], g[1][0] - g[0][1]]; m = np.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2); N = np.gradient(m); l = np.sqrt(N[0] ** 2 + N[1] ** 2 + N[2] ** 2) + 1e-4; N = [q / l for q in N]
        for i, (a, b) in enumerate(((1, 2), (2, 0), (0, 1))): s.u[i] += k * s.dt * (N[a] * w[b] - N[b] * w[a])
    def chay(s, khung, nguon, noi=0., nong=0., xoay=.8, tan=.2, nguoi=1.0, gio=None, can=0.0, truoc=0, sau=None):
        """nguon(s, t, dt): thêm chất vào s.d, s.h và ép vận tốc. noi: khối lượng khói (âm là nặng), nong: sức nâng của nhiệt."""
        D, H = [], []; dt = s.dt
        for f in range(-truoc, khung):
            for _ in range(s.buoc):
                nguon(s, s.t, dt); s.u[2] += dt * (noi * s.d + nong * s.h)
                if xoay: s.xoay(xoay)
                if can: [np.multiply(q, 1 - can * dt, out=q) for q in s.u]
                s.chieu(); c = s.tam(); k = dt / s.dx
                if gio is not None: G = gio(s, s.t) if callable(gio) else gio; c = [c[i] + G[i] for i in range(3)]  # gió đều cộng vào vận tốc kéo: hộp kín không tự có gió
                P = [s.I[i] - c[i] * k for i in range(3)]; s.u = [s.keo(q, P) for q in s.u]
                for ten, giam in (('d', tan), ('h', nguoi)):
                    q = getattr(s, ten)
                    if not q.any(): continue
                    a = s.keo(q, P); B = [s.I[i] + c[i] * k for i in range(3)]; b = s.keo(a, B); r = a + .45 * (q - b); lo = nd.minimum_filter(q, 2); hi = nd.maximum_filter(q, 2); r = np.clip(r, s.keo(lo, P), s.keo(hi, P)); setattr(s, ten, np.maximum(0, r * (1 - giam * dt)) * (s.mep if _ == 0 else 1))
                s.t += dt
            if sau: sau(s, s.t)
            if f >= 0: D.append(s.d.copy()); H.append(s.h.copy())
        return np.stack(D), np.stack(H)
    def cau(s, c, r, mem=.35): q = np.sqrt(sum((s.X[i] - c[i]) ** 2 for i in range(3))) / r; return np.clip((1 - q) / mem, 0, 1).astype(F)
    def hop(s, c, k, mem=.04): q = np.max([np.abs(s.X[i] - c[i]) - k[i] / 2 for i in range(3)], axis=0); return np.clip(-q / mem, 0, 1).astype(F)

def ghi(ra, s, D, H, **kw):
    """Nén 8 bit, cắt hộp trống chung cho cả clip."""
    m = float(np.percentile(D[D > 1e-3], 99.7)) if (D > 1e-3).any() else 1.0; q = np.clip(D / m, 0, 1); q[q < .012] = 0; h = float(H.max()) or 1.0; g = np.clip(H / h, 0, 1); g[g < .02] = 0; a = (q.max(0) > 0) | (g.max(0) > 0); lo = [int(np.argmax(a.any(tuple(j for j in range(3) if j != i)))) for i in range(3)]; hi = [int(s.n[i] - np.argmax(a.any(tuple(j for j in range(3) if j != i))[::-1])) for i in range(3)]; c = (slice(None),) + tuple(slice(l, t) for l, t in zip(lo, hi))
    np.savez_compressed(ra, d=np.round(q[c] * 63).astype(np.uint8), h=np.round(g[c] * 63).astype(np.uint8) if (g > 0).any() else np.zeros(0, np.uint8), dx=s.dx, goc=s.goc + np.array(lo) * s.dx, dmax=m, hmax=h, meta=json.dumps(kw))

def kx002(bt):  # khói xả diesel từ ống đứng: a xe nổ tại chỗ, b tăng tốc có gió lùa
    b = bt == 'b'; s = Khi((48, 104, 72), .036, seed=2, goc=(-.86, -.36, 1.14)); m = (0, .055, 1.27)
    def nguon(s, t, dt):
        nhip = .60 + .40 * max(0, math.sin(t * math.tau * (3.2 if b else 2.0))) ** 2; tang = (1.0 if b else .40 + .60 * math.exp(-((t + 1.2) % 2.4) * 2.0)); q = s.cau(m, .088, .6); s.d = np.maximum(s.d, q * nhip * tang * 1.4); s.h = np.maximum(s.h, q * nhip); v = (2.8 if b else 1.7) * nhip; k = q > .05; j = .30 * s.rng.standard_normal(3); s.u[2][k] = v; s.u[1][k] = v * .5 + j[1]; s.u[0][k] = j[0]
    return s, *s.chay(120, nguon, nong=3.4, xoay=1.1, tan=.35 if b else .45, nguoi=.9, gio=(0, 1.9, .15) if b else (.04, .30, .10), truoc=36)

MO = {k: v for k, v in list(globals().items()) if k.startswith('kx') and callable(v)}
if __name__ == '__main__':
    ma, bt, ra = sys.argv[1:4]; t = time.time()
    if 'kx' + ma[-3:] not in MO:
        import importlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.modules['mo_phong'] = sys.modules['__main__']
        for f in sorted(Path(__file__).parent.glob('mp_*.py')): m = importlib.import_module(f.stem); MO.update({k: v for k, v in vars(m).items() if k.startswith('kx') and callable(v)})
    s, D, H = MO['kx' + ma[-3:]](bt)[:3]; ghi(ra, s, D, H, ma=ma, bien_the=bt, o=s.n); print('MP', ma, bt, s.n, 'khung', len(D), 'đầy', round(float((D > .02).mean()), 3), round(time.time() - t, 1), 's')
