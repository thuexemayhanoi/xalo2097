"""Hậu xử lý mức nước Mantaflow: làm mượt, làm mỏng, cắt theo bể tròn hoặc mép vũng tự nhiên. python3 nuoc_cat.py <vào.npz> <a|b> <ra.npz>"""
import sys, numpy as np
from scipy import ndimage as nd
z = np.load(sys.argv[1]); bt = sys.argv[2]; dx = float(z['dx']); goc = z['goc']; D = z['d']; n = D.shape[1:]; x, y, h = [goc[i] + dx * (np.arange(n[i]) + .5) for i in range(3)]; X, Y, Z = np.meshgrid(x, y, h, indexing='ij'); r = np.hypot(X, Y); a = np.arctan2(Y, X); ra = np.zeros_like(D)
def vanh(f):  # vành nước dựng lên khi quả tạ chạm mặt: loe ra ngoài, răng cưa, rồi thấp dần và tan vào sóng tròn (khung 20 đến 54)
    t = (f - 19.5) / 24; q = min(1, t / 1.45); c = np.sin(np.pi * q ** .56); H = .30 * (c if q < .29 else c ** 1.6) * (1 + .20 * np.sin(a * 13 + 1) + .13 * np.sin(a * 21 + 2) + .10 * np.sin(a * 7)); Rv = .15 + .30 * t ** .75; s = np.clip((Z - .06) / np.maximum(H, .02), 0, 1.2); day = (.0135 - .0065 * np.clip(s, 0, 1)) * (1 - .25 * q); return np.maximum((np.abs(r - (Rv + .34 * H * s ** 1.6 + .008 * np.sin(a * 13 + 1))) - day) / dx * .8, np.maximum((Z - .06 - H) / dx, (.05 - Z) / dx)).astype(np.float32)
def mat_be(f):  # mặt nước trong bể: luôn đầy tới mép, lõm quanh quả tạ khi chạm, sau đó sóng tròn chạy ra và dội lại
    t = (f - 19.5) / 24; h = .092 + .0012 * np.sin(X * 11 + f * .13) * np.sin(Y * 9 - f * .11)
    if t > 0:
        h = h - .055 * min(1, t * 9) * np.exp(-t / .32) * np.exp(-(r / .20) ** 2)
        for t0, bien in ((.10, .030), (.42, .026), (.78, .019), (1.18, .013), (1.65, .009)):
            u = t - t0
            if u > 0: R0 = .16 + .46 * u; R0 = R0 if R0 < .88 else 1.76 - R0; h = h + bien * min(1, u * 5) * np.exp(-u * .75) * (np.exp(-((r - R0) / .040) ** 2) - .45 * np.exp(-((r - R0 + .075) / .045) ** 2)) * (1 + .12 * np.sin(a * 5 + t0 * 20)) * (R0 > .05)
    return ((Z - h) / dx).astype(np.float32)
for f in range(len(D)):
    A = (.5 - D[f].astype(np.float32) / 63) * 6
    if bt == 'a': A = nd.gaussian_filter(A, .7); A = np.maximum(A, (r - .915) / dx); A = np.maximum(A, -(Z - .004) / dx); A = np.where((r > .80) & (Z < .092), np.minimum(A, np.maximum((Z - .092) / dx, (r - .915) / dx)), A); A = np.where(Z < .115, 9, A) if f >= 20 else np.full_like(A, 9); A = np.minimum(A, np.maximum(mat_be(f), np.maximum((r - .915) / dx, -(Z - .004) / dx))); A = np.minimum(A, vanh(f)) if 20 <= f <= 54 else A
    else:
        t = f / 24; t2 = max(0, (f - 17) / 24); R = .265 + .435 * (1 - np.exp(-t2 * .80)) + min(1, t2 * 1.3) * (.050 * np.sin(a * 3 + 1) + .035 * np.sin(a * 5 + 2.2) + .020 * np.sin(a * 9 + .4) + .012 * np.sin(a * 17));   # vũng chỉ bắt đầu loang khi nước đã chảy hết thành thùng
        A = nd.gaussian_filter(A, .75) + .35 * np.exp(-((r - .27) / .05) ** 2) * (Z > .05); san = np.maximum(-A, -99); mong = (Z - (.018 + .010 * np.clip(1 - (r - .27) / np.maximum(R - .27, .05), 0, 1) + .004 * np.sin(X * 60 + t * 7) * np.sin(Y * 52 - t * 6))) / dx; vung = np.maximum(mong, (r - R) / dx * .6); A = np.where((r > .30) & (Z < .16), np.maximum(A, np.minimum(mong - 1.4 * np.clip((A < -.3) * np.exp(-((r - .33) / .06) ** 2), 0, 1), 9)), A); A = np.minimum(A, vung) if t2 > 0 else A; ngoai_ = np.where(Z < .07, R + .02, np.maximum(R, .40) + .04); A = np.where(r > ngoai_, np.maximum(A, (r - ngoai_) / dx), A)
    ra[f] = np.round(np.clip(.5 - A / 6, 0, 1) * 63)
np.savez_compressed(sys.argv[3], **{k: (ra if k == 'd' else z[k]) for k in z.files}); print('cắt', bt, ra.shape)
