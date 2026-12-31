"""Lớp hạt 3D vẽ khi ghép khung: tia lửa, bụi, khói, mưa, sương, đèn chớp. Hạt sống trong tọa độ thế giới, chiếu theo máy quay thật, bị vật tĩnh che đúng chỗ.
Tờ khai: "hat": [{"loai": "tia_lua", "vt": [x,y,z], "huong": [x,y,z], "tu": 1, "den": 96, "day": 14, "toc": 3.2}, {"loai": "bui", "hop": [[x0,y0,z0],[x1,y1,z1]], "n": 260, "sang": 60, "bay_len": 0}, {"loai": "khoi", "vt", "huong", "tu", "den", "mau": [b,g,r], "co": .25, "no": .5, "dam": .5},
{"loai": "mua", ...}, {"loai": "suong", "mau": [b,g,r], "xa": 40, "nhat": .8}, {"loai": "den", "vt", "mau": [b,g,r], "tam": 3, "manh": 1.5, "nhip": [[khung, 0..1], ...] | "han"}]"""
import numpy as np, cv2, math
class Hat:
    def __init__(s, K, MP, VI, W, H):
        s.L = K.get('hat', []); s.MP, s.VI, s.W, s.H = MP, VI, W, H; s.n = len(MP); s.TT = []; g = np.random.default_rng(K.get('hat_giong', 7))
        for h in s.L:
            r = np.random.default_rng(h.get('giong', int(g.integers(1 << 30)))); t = {}
            if h['loai'] == 'tia_lua':
                a, b = h.get('tu', 1), h.get('den', s.n); m = int((b - a + 1) * h.get('day', 14)); d = np.array(h.get('huong', [0, 0, 1]), float); d /= np.linalg.norm(d)
                t = dict(f0=a + np.sort(r.random(m)) * (b - a), v=(d * h.get('hep', .7) + r.normal(0, .55, (m, 3))) * h.get('toc', 3.2) * r.uniform(.35, 1.15, (m, 1)), s=r.uniform(6, 20, m) * h.get('song', 1), k=r.uniform(.4, 1, m))
            elif h['loai'] in ('bui', 'mua'):
                A, B = np.array(h['hop'], float); m = h.get('n', 260); t = dict(p=A + r.random((m, 3)) * (B - A), v=r.normal(0, 1, (m, 3)) * h.get('troi', .012), k=r.uniform(.25, 1, m) ** 2, ph=r.random(m) * 6.28, A=A, B=B)
            elif h['loai'] == 'khoi':
                a, b = h.get('tu', 1), h.get('den', s.n); m = int((b - a + 1) * h.get('day', 1.2)) + 1; d = np.array(h.get('huong', [0, 0, 1]), float)
                t = dict(f0=np.linspace(a, b, m) + r.uniform(-.5, .5, m), v=d * h.get('toc', .9) * r.uniform(.7, 1.2, (m, 1)) + r.normal(0, .16, (m, 3)) * h.get('toa', 1), q=r.integers(0, 6, m), g=r.random(m) * 360, k=r.uniform(.7, 1.1, m), o=r.normal(0, 1, (m, 3)) * h.get('rong', .05))
            s.TT.append(t)
        r = np.random.default_rng(3); s.KH = []
        for i in range(6):   # sáu mẫu cụm khói mềm
            z = sum(cv2.resize(r.random((q, q)).astype(np.float32), (128, 128), interpolation=cv2.INTER_CUBIC) / 1.8 ** j for j, q in enumerate((4, 8, 16, 32))); z = (z - z.min()) / (z.max() - z.min()); y, x = np.mgrid[-1:1:128j, -1:1:128j]; s.KH.append((np.clip(1 - np.hypot(x, y) - .35 * (1 - z), 0, 1) ** .8 * (.55 + .45 * z)).astype(np.float32))
        s.rong = False
    def chieu(s, f, P):
        q = np.c_[P, np.ones(len(P))] @ s.MP[str(f)].T; z = q[:, 3]; w = np.maximum(z, 1e-4); return np.c_[(q[:, 0] / w + 1) * .5 * s.W, (1 - q[:, 1] / w) * .5 * s.H], z
    def sau(s, f, X):
        """Bản đồ độ sâu cỡ ảnh từ bản đồ vị trí."""
        M = s.MP[str(f)]; Y = X[::2, ::2]; return (Y @ M[3, :3] + M[3, 3]).astype(np.float32)
    def thay(s, uv, z, S, du=.03):
        u, v = uv[:, 0].astype(int), uv[:, 1].astype(int); ok = (z > .06) & (u >= 0) & (u < s.W) & (v >= 0) & (v < s.H); k = np.zeros(len(z), bool); k[ok] = z[ok] < S[v[ok], u[ok]] + du; return k
    def nen(s, f, I, X):
        """Áp lên nền tĩnh, trước lớp vật động: sương và đèn chớp."""
        for h in s.L:
            if h['loai'] == 'den':
                N = h.get('nhip', 'han'); m = han(f, h) if N == 'han' else np.interp(f, [k[0] for k in N], [k[1] for k in N])
                if m <= 0: continue
                Y = X[::2, ::2]; d = np.array(h['vt'], np.float32) - Y; k = np.linalg.norm(d, axis=-1); e = cv2.GaussianBlur(Y, (0, 0), 1.); nx = np.cross(np.gradient(e, axis=1), np.gradient(e, axis=0)); nx /= np.maximum(np.linalg.norm(nx, axis=-1, keepdims=True), 1e-9); ma = s.VI[str(f)][:3, 3] - Y; nx *= np.sign((nx * ma).sum(-1, keepdims=True)); nd = np.clip((nx * d).sum(-1) / np.maximum(k, 1e-3), 0, 1) * .8 + .2
                T = h.get('tam', 3.); g = cv2.GaussianBlur((nd / (1 + (k / T * 2.2) ** 2) * np.clip(1.6 - k / T / 1.6, 0, 1)).astype(np.float32), (0, 0), 1.5) * m * h.get('manh', 1.5); I = I + (I * .85 + 14) * g[..., None] * np.array(h.get('mau', [.35, .62, 1.]), np.float32)
            elif h['loai'] == 'suong': a = (1 - np.exp(-np.maximum(np.where(np.abs(X[::2, ::2]).max(-1) > 5e4, h.get('troi', 200), s.sau(f, X)) - h.get('gan', 0), 0) / h['xa'])) * h.get('nhat', .8); a = a[..., None]; I = I * (1 - a) + np.array(h['mau'], np.float32) * a
        return I
    def suong_vat(s, xa):
        r = 0; c = np.zeros(3, np.float32)
        for h in s.L:
            if h['loai'] == 'suong': a = (1 - math.exp(-max(xa - h.get('gan', 0), 0) / h['xa'])) * h.get('nhat', .8); c = c * (1 - a) + np.array(h['mau'], np.float32) * a; r = r + a - r * a
        return r, c
    def tren(s, f, I, X, truoc_vat=None):
        """Áp sau lớp vật động. truoc_vat: alpha 0..1 của lớp vật động."""
        S = None; C = np.zeros((s.H, s.W, 3), np.float32); co = False
        for h, t in zip(s.L, s.TT):
            if h['loai'] in ('den', 'suong'): continue
            S = s.sau(f, X) if S is None else S; che = truoc_vat if h.get('sau_vat') else None
            if h['loai'] == 'tia_lua':
                T = (f - t['f0']); k = (T >= 0) & (T < t['s'])
                if not k.any(): continue
                g = 9.8 / 24 / 24 / 2; o = np.array(h['vt'], float); o = o if o.ndim == 1 else np.array([np.interp(f, o[:, 0], o[:, i]) for i in (1, 2, 3)]); T = T[k]; v = t['v'][k] / 24; dl = h.get('dai', .8)
                p = lambda T: (lambda q: np.c_[q[:, :2], np.where(q[:, 2] < h.get('san', 0), h.get('san', 0) + np.abs(q[:, 2] - h.get('san', 0)) * .22, q[:, 2])])(o + v * T[:, None] * (1 - T[:, None] * .012) - np.array([0, 0, g]) * T[:, None] ** 2)
                a, za = s.chieu(f, p(T)); b, _ = s.chieu(f, p(np.maximum(T - dl, 0))); ok = s.thay(a, za, S); L = np.zeros_like(C); tu = T / t['s'][k]
                for (x0, y0), (x1, y1), u, sg, q in zip(b[ok], a[ok], tu[ok], t['k'][k][ok], za[ok]):
                    m = np.array([70 + 120 * (1 - u) ** 2, 150 + 80 * (1 - u), 255.]) * (1 - u ** 3) * sg * h.get('sang', 1.); cv2.line(L, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), m.tolist(), max(1, round(s.H / 720 * h.get('net', .012) * 900 / max(q, .5) / 8)), cv2.LINE_AA, 3)
                L = L if che is None else L * (1 - che[..., None]); C += L + cv2.GaussianBlur(L, (0, 0), s.H / 240) * .9 + cv2.GaussianBlur(L, (0, 0), s.H / 60) * .8; co = True
                u, z = s.chieu(f, o[None])
                if s.thay(u, z, S, .3)[0] and h.get('loi', 1) and h.get('tu', 1) <= f <= h.get('den', s.n):
                    yy, xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32); d = np.hypot(xx - u[0, 0], yy - u[0, 1]) * z[0] / s.H * 1.4; k_ = han(f, h) * h.get('loi', 1); C += (np.exp(-(d / .035) ** 2)[..., None] * 255 + (np.exp(-d / .09) * 105)[..., None] * np.array([1., .8, .62], np.float32) + (np.exp(-d / .45) * 26)[..., None] * np.array([1., .75, .5], np.float32)) * k_ * (1 if che is None else (1 - che[..., None]))
            elif h['loai'] == 'bui':
                e = h.get('bay_len', 0); tl = f / 24; k_ = np.interp(f, *zip(*h['nhip'])) if 'nhip' in h else 1; v = t['v'] * 24; p = t['p'] + v * tl + np.c_[np.sin(tl * .7 + t['ph']), np.cos(tl * .6 + t['ph'] * 2), np.sin(tl * .5 + t['ph'] * 3)] * .05
                if e: tt = max(0., tl - h.get('tu', 1) / 24); p[:, 2] += e * (tt ** 1.7) * (.35 + t['k'])
                else: p = t['A'] + np.mod(p - t['A'], t['B'] - t['A'])
                a, z = s.chieu(f, p); ok = s.thay(a, z, S)
                if che is not None: i = np.where(ok)[0]; ok[i] &= che[a[i, 1].astype(int), a[i, 0].astype(int)] < .5
                L = np.zeros_like(C); m = np.array(h.get('mau', [.72, .88, 1.]))
                for (x, y), q, sg, ph in zip(a[ok], z[ok], t['k'][ok], t['ph'][ok]): R = s.H * h.get('co', .0035) * (.5 + sg) / max(q, .15); g = h.get('sang', 60) * sg * k_ * (.75 + .25 * math.sin(tl * 1.3 + ph)) * min(1, (R / .55) ** 2) * min(1, 2 / max(R, 1e-3)) ** .5; cv2.circle(L, (int(x * 16), int(y * 16)), int(max(R, .6) * 16), (m * g).tolist(), -1, cv2.LINE_AA, 4)
                C += cv2.GaussianBlur(L, (0, 0), s.H / 900) ; co = True
            elif h['loai'] == 'mua':
                p = t['p'].copy(); cao = t['B'][2] - t['A'][2]; vz = h.get('toc', 7.) / 24; p[:, 2] = t['A'][2] + np.mod(p[:, 2] - t['A'][2] - f * vz * (.85 + .3 * t['k']), cao); q = p + np.array([.02, 0, vz * .8]); a, z = s.chieu(f, p); b, _ = s.chieu(f, q); ok = s.thay(a, z, S); L = np.zeros_like(C)
                for (x0, y0), (x1, y1), q_, sg in zip(b[ok], a[ok], z[ok], t['k'][ok]): cv2.line(L, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), (np.array(h.get('mau', [1., .9, .8])) * h.get('sang', 45) * (.4 + sg) * min(1, 4 / q_)).tolist(), 1, cv2.LINE_AA, 3)
                C += cv2.GaussianBlur(L, (0, 0), .7); co = True
            elif h['loai'] == 'khoi':
                T = f - t['f0']; so = h.get('song', 60); k = np.where((T >= 0) & (T < so))[0]
                if not len(k): continue
                o = np.array(h['vt'], float); T_ = T[k] / 24; O = o[None] if o.ndim == 1 else np.c_[[np.interp(t['f0'][k], o[:, 0], o[:, i]) for i in (1, 2, 3)]].T; p = O + t['o'][k] + t['v'][k] * ((1 - np.exp(-1.6 * T_)) / 1.6)[:, None] + np.array(h.get('gio', [0, 0, .12])) * (T_ ** 1.3)[:, None]; a, z = s.chieu(f, p); c_ = np.array(h.get('mau', [70, 74, 80]), np.float32)
                for i in np.argsort(-z):
                    if z[i] < .3: continue
                    j = k[i]; u = T[j] / so; R = (h.get('co', .2) + h.get('no', .5) * (1 - math.exp(-2.2 * u))) * t['k'][j]; r = s.H * R / z[i] * 1.2 / 2 * 1.0; r = min(r * 1.6, s.H * .9)
                    if r < 1: continue
                    M = cv2.getRotationMatrix2D((64, 64), float(t['g'][j] + T[j] * .5), r / 64); M[:, 2] += [a[i, 0] - 64, a[i, 1] - 64]; x0, x1 = max(0, int(a[i, 0] - r * 1.45)), min(s.W, int(a[i, 0] + r * 1.45) + 1); y0, y1 = max(0, int(a[i, 1] - r * 1.45)), min(s.H, int(a[i, 1] + r * 1.45) + 1)
                    if x1 - x0 < 2 or y1 - y0 < 2: continue
                    M[:, 2] -= [x0, y0]; A = cv2.warpAffine(s.KH[t['q'][j]], M, (x1 - x0, y1 - y0)); A = A * np.clip((S[y0:y1, x0:x1] - z[i]) / max(R, .05) + .6, 0, 1) * h.get('dam', .5) * min(1, u * 9) * (1 - u) ** 1.2
                    if che is not None: A = A * (1 - che[y0:y1, x0:x1])
                    I[y0:y1, x0:x1] = I[y0:y1, x0:x1] * (1 - A[..., None]) + c_ * A[..., None]
        return I + C * (1 - I / 340) if co else I
def han(f, h):
    """Ánh hàn: rung dưới 3 lần mỗi giây, có lúc nhấc que."""
    p = h.get('pha', 0); a = .82 + .13 * math.sin(f / 24 * 2 * math.pi * 2.3 + p) + .05 * math.sin(f / 24 * 2 * math.pi * 1.1 + p * 2)
    for x, y in h.get('nghi', []): a *= 1 - max(0., min(1., min(f - x + 2, y - f + 2) / 4))
    return max(0., a) * (h.get('tu', 1) <= f <= h.get('den', 1e9))
