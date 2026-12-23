"""Mô phỏng bụi đất và đổ sập."""
import math
import numpy as np
from mo_phong import Khi
def nut_x(y): return .35 * np.sin(y * .9) + .16 * np.sin(y * 2.7 + 1) + .05 * np.sin(y * 7.3)
def kx026(bt):  # bụi phụt lên dọc vết nứt theo nhịp nứt chạy, cuộn rồi lắng
    a = bt == 'a'; s = Khi((60, 104, 34), .155, seed=26, goc=(-4.6, -5.2, -.9)); d = np.abs(s.X[0] - nut_x(s.X[1])); z = s.X[2]; mang = (np.clip(1 - d / (.55 if a else .28), 0, 1) * (np.abs(z + .10) < .22)).astype(np.float32); no = s.nhieu(4, 3)
    def nguon(s, t, dt):
        yf = -4 + 6.2 * (t - .35); song = np.exp(-((s.X[1] - yf) / 1.0) ** 2) + (.55 if a else .16) * (s.X[1] < yf) * np.exp(-(yf - s.X[1]) / 5.5) * (.5 + .5 * np.sin(s.X[1] * 2.1 + t * 5 + no * 2)); q = mang * np.clip(song * (1 + no * .55), 0, 1.4); s.d += q * dt * (4.6 if a else 3.4); k = q > .12; s.u[2][k] = np.maximum(s.u[2][k], (2.6 * q + .35 * s.rng.standard_normal(s.n).astype(np.float32) * q)[k])
    return s, *s.chay(120, nguon, noi=-.35, xoay=.9, tan=.30, gio=(.25, .15, 0))
