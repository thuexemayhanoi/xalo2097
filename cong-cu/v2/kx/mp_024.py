"""Mô phỏng: đuôi lửa của tàu vào khí quyển, chảy theo +x trong hệ gắn với tàu."""
import math
import numpy as np
from mo_phong import Khi, F
def kx024(bt):
    s = Khi((116, 50, 50), .125, seed=24, goc=(-2.2, -3.1, -3.1)); x, y, z = s.X; r = np.sqrt(y * y + z * z); s.vat = (1 - (np.clip((1.30 - r) / .15, 0, 1) * (np.abs(x + .1) < 1.2))).astype(F); vo = (np.clip(1 - np.abs(r - 1.48) / .26, 0, 1) * np.clip((x + 1.5) / .2, 0, 1) * np.clip((1.3 - x) / .5, 0, 1)).astype(F); no = s.nhieu(4, 1); no2 = s.nhieu(7, 5)
    def nguon(s, t, dt): n = np.clip(.45 + .8 * np.sin(no * 7 + t * 17) * np.cos(no2 * 6 - t * 11), 0, 1.25); q = (vo * n).astype(F); s.h = np.maximum(s.h, q); s.d = np.maximum(s.d, q * .7); k = vo > .2; s.u[1][k] += dt * 26 * (no[k]) - dt * 7 * (y / (r + .1))[k]; s.u[2][k] += dt * 26 * (no2[k]) - dt * 7 * (z / (r + .1))[k]
    return s, *s.chay(120, nguon, nong=0, xoay=2.6, tan=1.2, nguoi=1.5, gio=(9.5, 0, 0), truoc=30)
