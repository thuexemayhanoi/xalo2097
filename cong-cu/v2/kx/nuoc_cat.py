"""Hậu xử lý mức nước Mantaflow: làm mượt, làm mỏng, cắt theo bể tròn hoặc mép vũng tự nhiên. python3 nuoc_cat.py <vào.npz> <a|b> <ra.npz>"""
import sys, numpy as np
from scipy import ndimage as nd
z = np.load(sys.argv[1]); bt = sys.argv[2]; dx = float(z['dx']); goc = z['goc']; D = z['d']; n = D.shape[1:]; x, y, h = [goc[i] + dx * (np.arange(n[i]) + .5) for i in range(3)]; X, Y, Z = np.meshgrid(x, y, h, indexing='ij'); r = np.hypot(X, Y); a = np.arctan2(Y, X); ra = np.zeros_like(D)
def vanh(f):  # vành nước dựng lên khi quả tạ chạm mặt: loe ra ngoài, răng cưa, mỏng dần rồi sụp
    t = (f - 19.5) / 24; q = t / .88; Rv = .15 + .30 * t ** .75; H = .30 * np.sin(np.pi * min(1, q) ** .75) * (1 + .20 * np.sin(a * 13 + 1) + .13 * np.sin(a * 21 + 2) + .10 * np.sin(a * 7)); s = np.clip((Z - .06) / np.maximum(H, .02), 0, 1.2); day = (.0135 - .0065 * np.clip(s, 0, 1)) * (1 - .35 * q); return np.maximum((np.abs(r - (Rv + .34 * H * s ** 1.6 + .008 * np.sin(a * 13 + 1))) - day) / dx * .8, np.maximum((Z - .06 - H) / dx, (.05 - Z) / dx)).astype(np.float32)
for f in range(len(D)):
    A = (.5 - D[f].astype(np.float32) / 63) * 6
    if bt == 'a': A = nd.gaussian_filter(A, .7); A = np.maximum(A, (r - .915) / dx); A = np.maximum(A, -(Z - .004) / dx); A = np.where((r > .80) & (Z < .092), np.minimum(A, np.maximum((Z - .092) / dx, (r - .915) / dx)), A); A = np.minimum(A, vanh(f)) if 20 <= f <= 40 else A
    else:
        t = f / 24; R = .40 + .30 * (1 - np.exp(-t * .55)) + .050 * np.sin(a * 3 + 1) + .035 * np.sin(a * 5 + 2.2) + .020 * np.sin(a * 9 + .4) + .012 * np.sin(a * 17); A = nd.gaussian_filter(A, .75) + .35 * np.exp(-((r - .27) / .05) ** 2) * (Z > .05); san = np.maximum(-A, -99); mong = (Z - (.018 + .010 * np.clip(1 - (r - .27) / np.maximum(R - .27, .05), 0, 1) + .004 * np.sin(X * 60 + t * 7) * np.sin(Y * 52 - t * 6))) / dx; vung = np.maximum(mong, (r - R) / dx * .6); A = np.where((r > .30) & (Z < .16), np.maximum(A, np.minimum(mong - 1.4 * np.clip((A < -.3) * np.exp(-((r - .33) / .06) ** 2), 0, 1), 9)), A); A = np.minimum(A, vung) if t > 0 else A; A = np.where(r > R + .04, np.maximum(A, (r - R - .04) / dx), A)
    ra[f] = np.round(np.clip(.5 - A / 6, 0, 1) * 63)
np.savez_compressed(sys.argv[3], **{k: (ra if k == 'd' else z[k]) for k in z.files}); print('cắt', bt, ra.shape)
