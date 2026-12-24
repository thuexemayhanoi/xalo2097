"""Bụi bê tông: búi bụi sinh đúng lúc, đúng chỗ mảnh chạm (đọc từ kết quả va chạm), lan sát đất rồi loãng dần."""
import json, math, sys
from pathlib import Path
import numpy as np
from mo_phong import Khi, F
from mp_028 import nhieu_lap

def dung_bui(s, X, B, d, dx):
    """Gộp búi (x, y, z, bán kính, độ đặc) vào lưới d, chỉ tính trong hộp quanh từng búi."""
    g0 = [float(q.flat[0]) for q in X]
    for bx, by, bz, r, w0 in B:
        c = (bx, by, bz); I = tuple(slice(max(0, int((c[j] - r - g0[j]) / dx)), max(0, int((c[j] + r - g0[j]) / dx) + 2)) for j in range(3)); q = np.sqrt(sum((X[j][I] - c[j]) ** 2 for j in range(3))) / r
        if q.size: w = np.clip(1 - q, 0, 1) * w0; d[I] = np.maximum(d[I], w) + .30 * np.minimum(d[I], w)
    return d

def kx012(bt):
    dx = .165; s = Khi((148, 104, 66), dx, seed=12, goc=(-12.2, -11.0, .01)); lay = nhieu_lap(120 + ord(bt), (24,) * 3, (30,) * 3, (36,) * 3); g = np.random.default_rng(12 + ord(bt)); f_ = Path(sys.argv[3]).parent / f'va-cham-{bt}.json'
    if not f_.exists(): f_ = next(Path(__file__).resolve().parents[3].glob(f'tai-san/KX/KX-012*/v2/cache/va-cham-{bt}.json'))
    V = json.loads(f_.read_text()); P = []
    for f, x, y, z, e, kieu in V:   # mỗi chỗ chạm nhả vài búi; mạnh thì to và bắn xa
        q = min(1.0, (e / 26000) ** .36)
        for _ in range(1 if kieu else (1 + int(q * 1.9))):
            a = math.atan2(y - 3.6, x) + g.normal(0, .75); v = (0.25 if kieu else .8 + 3.4 * q) * g.uniform(.5, 1.2); P.append((f, x + g.normal(0, .25), y + g.normal(0, .25), z + .05, math.cos(a) * v, math.sin(a) * v, g.uniform(.05, .6) * (.3 + q) * (-.7 if kieu else 1), (.20 if kieu else .34 + .50 * q) * g.uniform(.75, 1.25), (.50 if kieu else .70 + .35 * q), g.uniform(.75, 1.75)))
    P = np.array(P); D = []; X = s.X; x, y, z = X; db = np.minimum(np.minimum(x + 12.2, 12.2 - x), y + 11.0) * np.ones(s.n, F)   # khoảng cách tới thành hộp: bụi phải tan vụn trước khi tới đó
    for f in range(120):
        d = np.zeros(s.n, F); t = (f + 1 - P[:, 0]) / 24; I = t >= 0; Q = P[I]; t = t[I]
        if len(Q):
            di = .62 * (1 - np.exp(-t / .62)) + .06 * t; r = Q[:, 7] * (1 + 1.15 * np.sqrt(t)) * np.clip(t / .10 + .25, 0, 1); w = Q[:, 8] * np.exp(-t / Q[:, 9]) * np.clip(t / .08 + .3, 0, 1); px = Q[:, 1] + Q[:, 4] * di + .16 * t; py = Q[:, 2] + Q[:, 5] * di - .20 * t; pz = np.maximum(r * .32, Q[:, 3] + Q[:, 6] * di + .10 * t - .05 * t * t); k = w > .05; dung_bui(s, X, zip(px[k], np.minimum(py[k], 4.9), pz[k], r[k], w[k]), d, dx)
            I = d > .02; T = f / 24; nh = 0
            for i, (w_, sc, vt) in enumerate(((.50, .85, .35), (.30, 1.9, .6), (.20, 4.3, .9))): nh = nh + w_ * (1 - np.abs(2 * lay(i, (x[I] - .16 * T) * sc + 3 * i + 40, (y[I] + .2 * T) * sc + 45, z[I] * sc + 40 - T * vt) - 1))
            d[I] = np.clip((d[I] * 1.10 - .06 + (nh - .62) * 1.05 - 1.5 * np.clip(1 - db[I] / 2.8, 0, 1) ** 1.6) * 1.6, 0, 1); d[~I] = 0
        D.append((d * s.mep).astype(F))
    return s, np.stack(D), np.zeros((120, 1, 1, 1), F) if False else np.stack([np.zeros(s.n, F)] * 120)
