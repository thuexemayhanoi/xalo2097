"""Mô phỏng bụi bê tông: phụt ngang khi từng sàn chạm xuống."""
import math
import numpy as np
from mo_phong import Khi, F
def kx012(bt):
    b = bt == 'b'; s = Khi((76, 72, 56), .235, seed=12, goc=(-8.9, -9.2, -.25)); no = s.nhieu(5, 2); no2 = s.nhieu(8, 4); S0 = s.hop((0, 1.8, .7), (3.7, 2.9, .8), .5); S1 = s.hop((0, 1.8, 3.2), (3.7, 2.9, .7), .5); S2 = s.hop((0, 4.8, 6.2), (3.6, .5, 2.6), .4); TT = ((22, S1, .8, 5), (34, S0, 1.0, 9), (48, S0, 1.2, 11)) if not b else ((26, S1, .6, 3), (84, S0, .8, 6)); x, y, z = s.X
    def nguon(s, t, dt):
        f = t * 24; w = np.clip(.4 + .9 * np.sin(no * 6 + t * 3) * np.cos(no2 * 5 - t * 2), 0, 1.2)
        for t0, S_, m, v in TT:
            q = (f - t0) / 24
            if 0 <= q < .55: k = S_ > .15; p = (1 - q / .55); s.d = np.maximum(s.d, (S_ * w * m).astype(F)); r = np.sqrt(x ** 2 + (y - 2) ** 2) + .4; s.u[0][k] += (dt * 9 * v * p * x / r)[k]; s.u[1][k] += (dt * 9 * v * p * (y - 3.4) / r)[k]; s.u[2][k] += dt * 9 * v * p * .30 * (w[k] - .2)
        if TT[0][0] - 14 < f < TT[-1][0] + 30: s.d = np.maximum(s.d, (S2 * w * .22).astype(F))
    return s, *s.chay(120, nguon, noi=-.12, nong=.8, xoay=1.6, tan=.16, gio=(.25, -.35, .02))
