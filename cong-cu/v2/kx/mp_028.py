"""Mô phỏng bụi tuyết lở, cột tro núi lửa, sương chân sóng thần, cột khói vụ nổ lớn."""
import math
import numpy as np
from scipy import ndimage as nd
from mo_phong import Khi, F
def nhieu_lap(seed, *co): g = np.random.default_rng(seed); T = [g.random(c).astype(F) for c in co]; return lambda i, *q: nd.map_coordinates(T[i], [w % (m - 1) for w, m in zip(np.broadcast_arrays(*q), T[i].shape)], order=1, mode='wrap', output=F)
def cuon(lay, p, t, tl):
    """Bề mặt cuộn như bông cải: nhiễu gập nhiều tầng, 0…1, cao ở búi tròn, thấp ở khe."""
    x, y, z = p; r = 0
    for i, (w, s, v) in enumerate(((.50, 1.0, .5), (.29, 2.3, .8), (.21, 5.1, 1.3))): r = r + w * (1 - np.abs(2 * lay(i % 3, x * s * tl + 3 * i, y * s * tl + 5, z * s * tl - t * v) - 1) ** 1.0)
    return r
def kx028(bt):  # sóng bụi tuyết bám sườn: tường bụi cuộn cao, mặt trước dốc, đuôi thoải
    b = bt == 'b'; s = Khi((92, 112, 52), 1.0, seed=28, goc=(-46, -24, -1.5)); x, y, z = s.X; lay = nhieu_lap(28, (18, 18, 18), (22, 22, 22), (30, 30, 30)); B = np.maximum(0, y - 6); mat = .012 * B ** 1.72; h = z - mat; D = []; V, yd = (13, 15) if b else (17, -13)
    for f in range(120):
        t = f / 24; q0 = max(74 - V * np.maximum(0, t - .8) * .92, yd + 3 * math.exp(-max(0, t - 3.2))); y0 = q0 + 3.5 * np.sin(x * .11 + 1) + 2.0 * np.sin(x * .23 + t * .7) + .004 * x * x; tr = np.clip(t / 1.2, 0, 1); H = (21 if not b else 13) * tr * (.72 + .28 * np.sin(x * .085 + 2.1 + t * .2)); u = y - y0; c = cuon(lay, (x, y - q0 * .55, h), t * 1.6, .16) - .5; than = 1 - np.sqrt((np.where(u < 7, (u - 7) / 8.5, (u - 7) / (44 if not b else 30))) ** 2 + (np.maximum(h, 0) / np.maximum(H, .5)) ** 2); D.append((np.clip((than + c * 1.05) * 2.6, 0, 1) * np.clip(1 - np.maximum(u - 10, 0) / 60, .15, 1) * (h > -.8) * np.clip((44 - np.abs(x)) / 8, 0, 1) * np.clip((85 - y) / 8, 0, 1) * tr).astype(F))
    D = np.stack(D); return s, D, np.zeros_like(D)
def kx029(bt):  # cột tro: búi cuộn dâng lên từ miệng, nở dần, trên cao xòe tán và ngả theo gió
    b = bt == 'b'; s = Khi((96, 72, 100), 3.8, seed=29, goc=(-150, -137, -10)); x, y, z = s.X; lay = nhieu_lap(29, (18, 18, 18), (22, 22, 22), (30, 30, 30)); D, H = [], []; h = np.maximum(z, 0); V = 34 if b else 25; k = 1.25 if b else 1.0
    for f in range(120):
        t = f / 24; xg = -.00095 * h ** 2.0 * .75 + 5 * np.sin(h * .021 - t * .5); yg = 4 * np.sin(h * .027 + 1 - t * .4); R = k * (13 + .20 * h + 62 * np.clip((h - 190) / 150, 0, 1) ** 1.5); r = np.sqrt((x - xg) ** 2 + (y - yg) ** 2); c = cuon(lay, (x - xg, y - yg, z - V * (t + 5) * (1 - .45 * np.clip(h / 330, 0, 1))), t * .8, .040) - .5; m = np.clip((1 - r / R + c * 1.35) * 3.0, 0, 1) * np.clip((z + 8) / 8, 0, 1) * np.clip((362 - z) / 40, 0, 1) * np.clip((146 - np.abs(x - 32)) / 24, 0, 1) * np.clip((130 - np.abs(y)) / 20, 0, 1); D.append((m * np.clip(1.15 - h / 520, .35, 1)).astype(F)); H.append((m * np.clip(.80 - c * 1.8 - h / (70 if not b else 100), 0, 1)).astype(F))
    return s, np.stack(D), np.stack(H)
def kx030(bt):  # sương trắng ở chân và đỉnh tường nước
    s = Khi((110, 44, 34), 6.0, seed=30, goc=(-330, -120, -4)); x, y, z = s.X; lay = nhieu_lap(30, (60, 24, 30), (40, 20, 30), (90, 40, 50)); D = []
    for f in range(120):
        t = f / 24; y0 = 212 - 34 * t + 10 * np.sin(x * .013 + t * .3); u = y - y0; c = lay(0, x * .055, u * .05 + 4, z * .06 - t * .5) * .6 + lay(2, x * .13, u * .11, z * .13 - t * 1.0) * .4; ch = np.exp(-((u + 88) / 34) ** 2) * np.clip((26 + 40 * (c - .5) * 1.6 - z) / 10, 0, 1); dn = np.exp(-((u + 34) / 26) ** 2) * np.exp(-((z - 104) / 15) ** 2) * .8; D.append((np.clip((ch + dn) * np.clip((c - .34) * 3.2, 0, 1.3), 0, 1) * np.clip((326 - np.abs(x)) / 24, 0, 1)).astype(F))
    D = np.stack(D); return s, D, np.zeros_like(D)
def kx031(bt):  # cầu lửa bốc lên thành nấm: trường giải tích, búi cuộn quanh vành, cuống hút lên, vòng bụi chân lan rộng
    b = bt == 'b'; s = Khi((104, 104, 88), 9.0, seed=31, goc=(-468, -468, -10)); x, y, z = s.X; lay = nhieu_lap(31, (18, 18, 18), (22, 22, 22), (30, 30, 30)); r = np.sqrt(x * x + y * y) + 1e-3; az = np.arctan2(y, x); D, H = [], []; T0 = 13 / 24
    for f in range(120):
        t = f / 24 - T0
        if t <= 0: D.append(np.zeros_like(x)); H.append(np.zeros_like(x)); continue
        no = min(1, t / .16) ** .5; zc = 70 + (400 if not b else 330) * (1 - math.exp(-t * .42)); R = no * (105 + 120 * (1 - math.exp(-t * .55))); a = R * (.80 - .22 * min(1, t / 2.5)); k = min(1, t / 1.8); rr = r - R * .52 * k; hh = (z - zc) * (1.0 + .35 * k); d = np.sqrt((np.where(rr < 0, rr * (1 - .55 * k), rr)) ** 2 + hh ** 2) / a; goc = np.arctan2(hh, rr) + t * 1.1; p = (np.cos(az) * (R + a * .6 * np.cos(goc)), np.sin(az) * (R + a * .6 * np.cos(goc)), a * np.sin(goc)); q = np.clip(d * 3 - .6, 0, 1); p = tuple(u * q + w * (1 - q) for u, w in zip(p, (x, y, z - zc))); c = cuon(lay, p, t * .5, .024 * (1 + .25 * k)) - .50; mu = np.clip((1 - d + c * 1.55) * 3.6, 0, 1)
        rc = 38 + 26 * min(1, t / 3) + 60 * np.exp(-np.maximum(z, 0) / 38) + 40 * np.clip((z - zc + 120) / 120, 0, 1); cot = np.clip((1 - r / rc + (cuon(lay, (x, y, z - t * 95), t, .030) - .5) * 1.7) * 2.8, 0, 1) * np.clip((zc - z) / 40, 0, 1) * min(1, t / .8); Rv = 60 + 345 * t ** .74; av = 26 + 13 * t; v = np.clip((1 - np.sqrt(((r - Rv) / (av * 1.5)) ** 2 + (np.maximum(z, 0) / av) ** 2) + (cuon(lay, (x - np.cos(az) * Rv, y - np.sin(az) * Rv, z), t, .024) - .5) * 1.1) * 2.4, 0, 1) * math.exp(-max(0, t - 2.6) * .4) * .8; nen = np.clip(1 - r / (Rv + 20), 0, 1) * np.exp(-np.maximum(z, 0) / 16) * .30 * min(1, t); bien = np.clip((462 - np.maximum(np.abs(x), np.abs(y))) / 60, 0, 1); den = np.maximum(np.maximum(mu, cot * .85), np.maximum(v, nen)) * bien; khe = np.clip(.62 - c * 1.6 - d * .30, 0, 1); hn = mu * khe * math.exp(-max(0, t - .25) * (.52 if not b else .62)) * 1.25 + cot * .30 * math.exp(-t * .8); D.append(den); H.append(np.clip(hn, 0, 1.2) * bien)
    return s, np.stack(D).astype(F), np.stack(H).astype(F)
