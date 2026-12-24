"""Mô phỏng: bụi bánh xe, hơi nước, lửa thùng phuy, đám cháy, nổ nhiên liệu, sóng xung kích, hơi thở."""
import math
import numpy as np
from mo_phong import Khi, F
def nhip(t, *k): return sum(math.sin(t * a + b) for a, b in k) / len(k)

def kx004(bt):  # bụi cuốn sau bánh: bánh ở gốc, xe chạy về -y nên không khí trôi về +y; a chậm, b nhanh
    b = bt == 'b'; V = 4.4 if b else 1.9; s = Khi((46, 112, 44), .055, seed=4, goc=(-1.26, -.60, -.06)); q0 = s.hop((0, .30, .06), (.50, .55, .20), .12); no = s.nhieu(4, 1); no2 = s.nhieu(7, 6)
    def nguon(s, t, dt):
        n = np.clip(.45 + .75 * np.sin(no * 6 + t * 7.3) * np.cos(no2 * 5 - t * 4.1), 0, 1.2); q = (q0 * n).astype(F); s.d = np.maximum(s.d, q); s.h = np.maximum(s.h, q); k = q0 > .15; c1 = math.sin(t * 8.7) + math.sin(t * 13.1 + 1); s.u[2][k] = ((2.7 if b else 1.55) * (.35 + n[k])); s.u[0][k] = (1.3 if b else .75) * (np.sin(no[k] * 9 + t * 6) + .35 * c1); s.u[1][k] = -V * .30 + .6 * c1
    return s, *s.chay(120, nguon, noi=-.10, nong=1.1, xoay=2.0, tan=.40 if b else .50, nguoi=1.6, gio=(.10, V, .05), truoc=40)

def kx006(bt):  # hơi nước áp suất: a phụt đứng từ nắp két, b xì ngang từ khớp ống theo hai đợt
    from scipy import ndimage as nd
    def loang(s, t): s.d = nd.gaussian_filter(s.d, .42)   # hơi loãng dần ra, không vỡ mảnh
    if bt == 'a':
        s = Khi((50, 50, 84), .030, seed=6, goc=(-.75, -.75, -.06)); m = (0, 0, .0)
        def nguon(s, t, dt): p = min(1, t / .25 + .2) * (.72 + .28 * nhip(t, (17, 0), (29, 1))) * (1 if t < 3.4 else max(.12, 1 - (t - 3.4) * .8)); q = s.cau(m, .062, .6); s.d = np.maximum(s.d, q * p); s.h = np.maximum(s.h, q); k = q > .05; r = s.rng.standard_normal(3) * 1.5; s.u[2][k] = 6.4 * p; s.u[0][k] = r[0]; s.u[1][k] = r[1]
        return s, *s.chay(120, nguon, nong=1.0, xoay=.95, tan=.95, nguoi=.8, gio=(.18, .05, 0), sau=loang)
    s = Khi((92, 46, 56), .030, seed=61, goc=(-.12, -.69, -.62)); m = (0, 0, 0)
    def nguon(s, t, dt):
        p = max(0, math.sin(min(1, max(0, (t - .15) / 1.5)) * math.pi)) ** .5 + max(0, math.sin(min(1, max(0, (t - 2.3) / 2.0)) * math.pi)) ** .5; p *= .75 + .25 * nhip(t, (19, 0), (31, 2))
        if p < .03: return
        q = s.cau(m, .062, .6); s.d = np.maximum(s.d, q * min(1, p)); s.h = np.maximum(s.h, q); k = q > .05; r = s.rng.standard_normal(3) * .5; s.u[0][k] = 6.0 * p; s.u[1][k] = r[0]; s.u[2][k] = r[1]
    return s, *s.chay(120, nguon, nong=1.9, xoay=.7, tan=1.2, nguoi=.8, gio=(.1, .0, 0), sau=loang)

def vong(D, n, g):  # nối đuôi clip vào đầu để lặp liền
    A = D[g:g + n].copy(); w = (np.arange(g, dtype=F) / g)[:, None, None, None]; A[-g:] = A[-g:] * (1 - w) + D[:g] * w; return A

def kx007(bt):  # lửa trong thùng phuy, lặp liền 10 giây; b lửa sắp tàn
    b = bt == 'b'; s = Khi((38, 38, 66), .040, buoc=1, seed=7 + b, goc=(-.76, -.76, -.20)); r = np.sqrt(s.X[0] ** 2 + s.X[1] ** 2); dia = np.clip((.255 - r) / .05, 0, 1) * (np.abs(s.X[2] + .06) < .09); no = s.nhieu(3, 2); no2 = s.nhieu(4, 5)
    def nguon(s, t, dt):
        n = np.clip(.62 + .8 * np.sin(no * 4 + t * 4.1) * np.cos(no2 * 5 - t * 2.7), 0, 1.3); q = (dia * n * (.62 if b else 1.0)).astype(F); s.h = np.maximum(s.h, q); s.d = np.maximum(s.d, q * .55); k = dia > .2; s.u[2][k] += dt * 5 * n[k]; j = s.rng.standard_normal(s.n).astype(F); s.u[0] += dt * (2.2 * math.sin(t * 1.3 + 0) + 9 * np.sin(no * 6 + t * 5)) * s.h; s.u[1] += dt * (1.8 * math.cos(t * .9) + 9 * np.cos(no2 * 6 - t * 4.3)) * s.h
    D, H = s.chay(288, nguon, nong=7.5 if not b else 5.5, noi=.4, xoay=2.0, tan=.75, nguoi=3.3 if not b else 4.2, gio=(.10, .06, 0), truoc=30); return s, vong(D, 240, 48), vong(H, 240, 48)

def kx008(bt):  # đám cháy lớn ở dãy nhà thấp: lửa phụt qua cửa sổ và mái; b mới bén
    b = bt == 'b'; s = Khi((76, 40, 76), .150, seed=8, goc=(-5.7, -3.2, -.3)); Q = [((x, .15, 1.75), (1.2, .55, 1.3)) for x in (-3.3, 0, 3.3)] + [((0, 1.0, 3.75), (8.4, 1.5, .5))]; q0 = sum(s.hop(c, k, .25) for c, k in (Q[:2] if b else Q)); q0 = np.clip(q0, 0, 1); no = s.nhieu(3, 1); no2 = s.nhieu(5, 3); s.vat = 1 - np.clip(s.hop((0, 1.35, 1.8), (9.2, 1.9, 3.5), .1) * 1.0, 0, 1) * (q0 < .1)
    def nguon(s, t, dt): n = np.clip(.55 + .8 * np.sin(no * 5 + t * 2.6) * np.cos(no2 * 4 - t * 1.7), 0, 1.2); q = (q0 * n).astype(F); s.h = np.maximum(s.h, q); s.d = np.maximum(s.d, q * .95); k = q0 > .2; s.u[2][k] += dt * 9 * n[k]; s.u[1][k & (s.X[2] < 2.6)] -= dt * 11
    return s, *s.chay(120, nguon, nong=7.5, noi=.5, xoay=1.2, tan=.16, nguoi=1.05 if not b else 1.6, gio=(.75, .1, 0), truoc=40)

def kx009(bt):  # nổ nhiên liệu ba cỡ: nhiều búi lửa cuộn theo vành xoáy, mũ rộng, thân dày, váy bụi sát đất; b nhỏ, a vừa, c lớn
    from mp_028 import nhieu_lap
    k_ = {'a': 1.0, 'b': .45, 'c': 2.1}[bt]; v = math.sqrt(k_) ** .8; n, m = 104, 100; dx = .100 * k_; s = Khi((n, n, m), dx, seed=9, goc=(-n * .40 * dx, -n / 2 * dx, .012)); lay = nhieu_lap(90 + ord(bt), (22,) * 3, (28,) * 3, (34,) * 3); g = np.random.default_rng(400 + ord(bt)); X = [q / k_ for q in s.X]; D, H = [], []; h_ = dx / k_
    N = 74; a0 = np.arange(N) * 2.39996 + g.uniform(-.3, .3, N); p0 = g.uniform(0, math.tau, N); co = g.uniform(.78, 1.25, N); tre = g.uniform(0, .10, N); sau_ = g.uniform(.25, 1.0, N); M = 30; aT = np.arange(M) * 2.39996 + 1; hT = (np.arange(M) + g.uniform(0, 1, M)) / M; cT = g.uniform(.8, 1.25, M); K = 52; aK = np.arange(K) * math.tau * 2 / K + g.uniform(-.2, .2, K); cK = g.uniform(.5, 1.45, K)
    for f in range(120):
        t = f / 24; u = (t - .30) / v; d = np.zeros(s.n, F); lo = np.zeros(s.n, F)
        if u <= 0: D.append(d); H.append(lo); continue
        no = 1 - math.exp(-u / .13); R = 1.15 * no + .62 * (1 - math.exp(-u / .9)) + .16 * u; Z = .80 * no + 2.15 * (1 - math.exp(-u / 1.1)) + .50 * u; troi = (.24 * u + .03 * u * u, .06 * u)
        B = []   # (x, y, z, bán kính, độ nóng): mũ cuộn, thân, váy sát đất
        for i in range(N):
            w = p0[i] + 2.9 * (1 - math.exp(-u / 1.5)) * 1.6; q = .56 + .46 * math.cos(w) * sau_[i]; e = np.clip((u - tre[i]) / .10, 0, 1); B.append((R * q * math.cos(a0[i]) * e, R * q * math.sin(a0[i]) * e, Z + R * (.62 * math.sin(w) * sau_[i]) * e, R * .43 * co[i] * (.55 + .45 * e), 1.0 if sau_[i] < .6 else .8))
        for i in range(M): zt = hT[i] * Z * .92; rt = (.62 + .50 * (1 - hT[i])) * min(1, R); B.append((rt * math.cos(aT[i] + u * .8) * .62, rt * math.sin(aT[i] + u * .8) * .62, zt, (.70 + .12 * u ** .5) * cT[i] * min(1, no * 1.1), .75 - .30 * hT[i]))
        rk = 1.25 * no + .75 * (1 - math.exp(-u / .7)) + .10 * u
        for i in range(K): B.append((rk * math.cos(aK[i]) * (.58 + .34 * cK[i]), rk * math.sin(aK[i]) * (.58 + .34 * cK[i]), .16 * cK[i] + .05 * u, (.32 + .12 * u ** .5) * cK[i] * no, .35))
        for bx, by, bz, r, nong in B:
            fz = np.clip(bz / max(Z, .4), 0, 1.2); bx += troi[0] * fz; by += troi[1] * fz; c = (bx, by, bz); I = tuple(slice(max(0, int((c[j] - r - float(X[j].flat[0])) / h_)), max(0, int((c[j] + r - float(X[j].flat[0])) / h_) + 2)) for j in range(3)); q = np.sqrt(sum((X[j][I] - c[j]) ** 2 for j in range(3))) / r
            if q.size: w = np.clip(1 - q, 0, 1); d[I] = np.maximum(d[I], w) + .22 * np.minimum(d[I], w); lo[I] = np.maximum(lo[I], w * nong)
        I = d > 0; x, y, z = (q[I] for q in X); zz = z - Z * .8; x = x - troi[0]; nh = 0   # mép búi khoét bằng nhiễu gập trôi theo khói: bông cải, không phải bóng tròn
        for i, (w, sc_, vt) in enumerate(((.50, 1.55, .5), (.30, 3.5, .8), (.20, 7.6, 1.2))): nh = nh + w * (1 - np.abs(2 * lay(i, x * sc_ + 3 * i + 40, y * sc_ + 45, zz * sc_ + 40 - u * vt) - 1))
        tan_ = max(0, u - 1.6); q = d[I]; q = np.clip((q - .10 + (nh - .56) * (.66 + .24 * min(u, 3))) * 5.2, 0, 1) * np.clip(1.12 - .15 * tan_ - (1 - nh) * .80 * tan_, 0, 1); d[I] = q
        ng = math.exp(-max(0, u - .30) / .95); b = np.clip((lo[I] * 1.55 + .30 - (1 - nh) * (1.05 + .62 * u)) * 1.9, 0, 1) * ng; b = np.maximum(b, np.clip(1.15 - u * 3.2, 0, 1) * (q > .05)); lo[I] = (b * np.clip(q * 2.2, 0, 1)).astype(F); D.append((d * s.mep).astype(F)); H.append((lo * 1.25).astype(F))
    return s, np.stack(D), np.stack(H)

def kx010(bt):  # sóng xung kích: vành bụi chạy sát đất, trường giải tích theo bán kính nên không cần giải áp suất
    b = bt == 'b'; n = 108; s = Khi((n, n, 20), .20, seed=10, goc=(-10.8, -10.8, .012)); x, y, z = s.X; r = np.sqrt(x * x + y * y); g = np.arctan2(y, x); V = 17 if not b else 10; from scipy import ndimage as nd; rg = np.random.default_rng(3); T = rg.random((48, 128, 12)).astype(F); T2 = rg.random((24, 48, 8)).astype(F); D = []
    def lay(T, a, b_, c): return nd.map_coordinates(T, [a % (T.shape[0] - 1), b_ % (T.shape[1] - 1), c % (T.shape[2] - 1)], order=1, mode='wrap', output=F)
    def sot(t, Rt):   # bụi sót lại sau vành: từng vệt mỏng sát đất, trôi theo gió, tan chậm
        if t < .7: return 0
        w = lay(T2, x * .42 - t * .62 + 60, y * .55 + t * .12 + 60, z * .8 + t * .35) * .62 + lay(T, x * 1.5 - t * 1.9 + 90, y * 1.9 + 90, z * 1.5 + t * .9) * .38; return np.clip((w - .50) / .22, 0, 1) * np.exp(-z / (.45 + .10 * t)) * np.clip((Rt - r) / 2.5, 0, 1) * min(1, (t - .7) / 1.1) * math.exp(-max(0, t - 2) * .16)
    for f in range(120):
        t = f / 24 - .25
        if t <= 0: D.append(np.zeros(s.n, F)); continue
        Rt = .5 + V * .62 * (1 - math.exp(-t / .62)) + V * .10 * t; day = .55 + .75 * min(1, t * 2); cao = .35 + 1.5 * (1 - math.exp(-t * 1.6)); q = r - Rt; u = q / day; cuon = lay(T, (q * 1.7 + z * .9) + 40, (g / math.tau + .5) * 126, z * 1.6 + t * 2.2) * .6 + lay(T2, (q * .7) + 20, (g / math.tau + .5) * 46, z * .7 + t) * .6; hz = np.clip(1 - z / (cao * (.55 + .9 * cuon)), 0, 1); front = np.exp(-np.clip(u, 0, 9) ** 2 * 6) * (.72 * np.exp(-np.clip(-u, 0, 99) * .75) + .28 * np.exp(-np.clip(-u, 0, 99) * .10)); D.append((np.clip(np.clip(front * hz * (.35 + 1.1 * cuon) * 1.5, 0, 1) * math.exp(-t * (.30 if not b else .42)) * min(1, t * 9) + .30 * sot(t, Rt), 0, 1) * np.clip((10.4 - np.maximum(np.abs(x), np.abs(y))) / 1.4, 0, 1)).astype(F))
    return s, np.stack(D), np.zeros_like(np.stack(D))

def kx016(bt):  # hơi thở trong giá lạnh: a nói từng tiếng, b thở dốc. Mỗi hơi là một luồng cụm hơi nhỏ phả ra thành hình nón, chậm dần, nở rộng, rách mép rồi tan
    import json, pathlib; from scipy.ndimage import gaussian_filter as mo, map_coordinates as mc
    s = Khi((76, 44, 52), .0100, seed=16, goc=(-.09, -.22, -.21)); NH = json.loads((pathlib.Path(__file__).parent / 'nhip-016.json').read_text())[bt]; r = s.rng; X, Y, Z = s.X; CUM = []
    for a, d, k in NH:   # hướng cả hơi hơi khác nhau; cụm giữa hơi mạnh nhất
        n = int(150 * d) + 20; hx = r.normal(0, .05), -.16 + r.normal(0, .05)
        for i in range(n): q = (i + .5) / n; p = math.sin(math.pi * q) ** .6; CUM.append((a + d * q, k * p, max(.30, .70 + .42 * p * k + r.normal(0, .24)), hx[0] + r.normal(0, .20), hx[1] + r.normal(0, .19), r.uniform(.55, 1.25)))
    def on(co, n=(150, 60, 68)): q = mo(r.standard_normal(n), co, mode='wrap'); return q / q.std()
    N1, N2, W = on(4.2), on(1.7), [on(5.0) for _ in range(3)]; D = []
    for f in range(120):
        t = f / 24; d = np.zeros(s.n, F)
        for a, k, v, hy, hz, b in CUM:
            u = t - a
            if not 0 < u < 1.9: continue
            c = 3.5; x = v / c * (1 - math.exp(-c * u)); y = x * hy; z = x * hz + .10 * u * u + .035 * u; x += .05 * u; rr = (.0075 + .120 * x + .020 * math.sqrt(u)) * b; lo = [max(0, int((q - rr * 2.4 - g) / s.dx)) for q, g in zip((x - .055, y, z), s.goc)]; hi = [int((q + rr * 2.4 - g) / s.dx) + 2 for q, g in zip((x - .055, y, z), s.goc)]
            if any(h <= l for h, l in zip(hi, lo)): continue
            o = tuple(slice(l, h) for l, h in zip(lo, hi)); d[o] += k * .50 * (1 - math.exp(-(u / .055) ** 2)) * (.012 / rr) ** 1.6 * math.exp(-u / .34) * np.exp(-((X[o] - x + .055) ** 2 + (Y[o] - y) ** 2 + (Z[o] - z) ** 2) / (rr * rr) * 1.5)
        j = lambda q, vx, vz=0: q[np.ix_((np.arange(s.n[0]) - int(vx * t / s.dx)) % q.shape[0], np.arange(s.n[1]) % q.shape[1], (np.arange(s.n[2]) - int(vz * t / s.dx)) % q.shape[2])]; xa = np.clip((X + .03) / .22, 0, 1.6); P = [s.I[i] + j(W[i], .16, .05) * 2.0 * xa for i in range(3)]; d = mc(d, P, order=1).astype(F); d *= np.clip(1 + (.80 * j(N1, .20, .06) + .62 * j(N2, .24, .07)) * np.clip(.55 + xa, 0, 1.15), 0, 2.6); d = 1.15 * (1 - np.exp(-d / 1.15)); D.append((d * s.mep).astype(F))
    D = np.stack(D); return s, D, np.zeros_like(D)
