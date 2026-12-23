"""Mô phỏng: bức tường cát, bụi cát sau bánh."""
import math
import numpy as np
from mo_phong import Khi, F
def kx017(bt):  # tường cát lăn về phía máy quay (-y): trường giải tích cuộn theo mặt trước, không cần giải áp suất
    s = Khi((72, 66, 40), .38, seed=17, goc=(-13.7, -11.0, -.3)); x, y, z = s.X; from scipy import ndimage as nd; g = np.random.default_rng(17); T = [g.random((40, 24, 40)).astype(F), g.random((26, 18, 26)).astype(F), g.random((60, 40, 60)).astype(F)]; lay = lambda i, *q: nd.map_coordinates(T[i], [w % (m - 1) for w, m in zip(np.broadcast_arrays(*q), T[i].shape)], order=1, mode='wrap', output=F); D = []
    for f in range(120):
        t = f / 24; y0 = 9.5 - 2.9 * t + .9 * np.sin(x * .32 + t * .5) + 1.0 * (lay(1, x * .16 + 9, z * .20 + t * .55, t * .25) * 2 - 1); H = 11.5 + 3.4 * lay(0, x * .14 + 5, y * .05 + 3, t * .22) + 1.5 * np.sin(x * .7 + 2); goc_ = y - y0 + .55 * np.maximum(0, z - 4) * .9 - 1.6 * np.exp(-((z - 1.6) / 1.9) ** 2)
        cuon = lay(0, x * .50 + 3, (goc_ * .30) + 7, z * .34 - t * .8) * .60 + lay(2, x * 1.2 + 1, goc_ * .6 + 2, z * .85 - t * 1.6) * .40; q = np.clip((goc_ + 7.5 * (cuon - .5)) / 1.3, 0, 1) * np.clip((H - z + 4.5 * (cuon - .5)) / 2.2, 0, 1); chan = np.exp(-np.clip(-goc_, 0, 99) * .55) * np.exp(-np.clip(z, 0, 9) / (.12 + 2.2 * lay(1, x * .42 + 3, goc_ * .28 + 1, t * .5) ** 2)) * .5; D.append((np.clip(np.maximum(q * (.55 + .8 * cuon), chan * cuon), 0, 1) * np.clip((13.4 - np.abs(x)) / .8, 0, 1) * np.clip((13.6 - y) / 1.5, 0, 1)).astype(F))
    D = np.stack(D); return s, D, np.zeros_like(D)
def kx018(bt):  # bụi cát mịn bay theo vòi cát
    b = bt == 'b'; V = 2.2 if b else 1.4; s = Khi((40, 100, 48), .058, seed=18, goc=(-1.16, -.35, -.06)); q0 = s.hop((0, .30, .08), (.36, .30, .20), .10); no = s.nhieu(4, 1); no2 = s.nhieu(6, 3)
    def nguon(s, t, dt):
        n = np.clip(.5 + .7 * np.sin(no * 6 + t * 9) * np.cos(no2 * 5 - t * 5), 0, 1.2); q = (q0 * n).astype(F); s.d = np.maximum(s.d, q); k = q0 > .15; c1 = math.sin(t * 9.1) + math.sin(t * 14.3); s.u[1][k] = (3.4 if b else 2.0) * (.5 + .6 * n[k]); s.u[2][k] = (3.3 if b else 1.5) * (.4 + .7 * n[k]) + .3 * c1; s.u[0][k] = .8 * np.sin(no[k] * 9 + t * 7)
    return s, *s.chay(120, nguon, noi=-.35, xoay=1.8, tan=.50, gio=(.15, V, 0), truoc=36)
