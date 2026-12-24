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

def kx009(bt):  # nổ nhiên liệu ba cỡ: khối khí phình nhanh rồi cuộn thành nấm khói; b nhỏ, a vừa, c lớn
    k_ = {'a': 1.0, 'b': .45, 'c': 2.1}[bt]; n = 66; s = Khi((n, n, 72), .118 * k_, seed=9 + ord(bt), goc=(-n * .059 * k_, -n * .059 * k_, .012)); v = math.sqrt(k_); no = s.nhieu(4, 2); no2 = s.nhieu(9, 4)
    def nguon(s, t, dt):
        u = (t - .30) / (.34 * v); s.phun = None
        if 0 <= u < 1: R = (.55 + .9 * u) * k_; q = np.maximum(s.cau((0, 0, .55 * k_), R, .7), s.cau((0, 0, 0), R * 1.25, .6) * np.clip((.42 * k_ - s.X[2]) / (.30 * k_), 0, 1)) * np.clip(.75 + .9 * no + .6 * no2, 0, 1.8); s.phun = (q * s.dx * 13 * (1 - u) ** 1.2 / v).astype(F); s.h = np.maximum(s.h, np.clip(q * 1.25, 0, 1.25)); s.d = np.maximum(s.d, np.clip(q * .9, 0, 1))
        elif 1 <= u < 5: q = s.cau((0, 0, 0), 1.25 * k_, .8) * np.clip(.45 + no, 0, 1); s.h = np.maximum(s.h, q * .75 * (1 - (u - 1) / 4)); s.d = np.maximum(s.d, q * .5)
    return s, *s.chay(120, nguon, nong=5.5 * v / k_ ** .15, noi=.25, xoay=1.5, tan=.07, nguoi=1.25 / v, gio=(.25 * v, 0, 0), can=.15)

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

def kx016(bt):  # hơi thở trong giá lạnh: a nói từng tiếng, b thở dốc
    s = Khi((64, 34, 40), .011, seed=16, goc=(-.05, -.187, -.20)); m = (0, 0, 0); NH = [(.25, .22, .9), (.60, .16, .7), (.92, .30, 1.0), (1.75, .20, .8), (2.10, .18, .7), (2.45, .42, 1.0), (3.70, .20, .8), (4.05, .30, .9)] if bt == 'a' else [(.2 + i * .86, .46, 1.0) for i in range(6)]
    def nguon(s, t, dt):
        p = max([k * math.sin((t - a) / d * math.pi) for a, d, k in NH if a <= t < a + d] or [0])
        if p < .04: return
        q = s.cau(m, .021, .6); s.d = np.maximum(s.d, q * p); s.h = np.maximum(s.h, q); k = q > .05; r = s.rng.standard_normal(3) * .08; s.u[0][k] = 1.05 * p + r[0]; s.u[2][k] = -.34 * p + r[1]; s.u[1][k] = r[2]
    return s, *s.chay(120, nguon, nong=.55, xoay=.9, tan=1.35, nguoi=.7, gio=(.05, .02, .02))
