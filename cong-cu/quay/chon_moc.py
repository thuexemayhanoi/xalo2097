"""Chọn khung mốc theo chỗ khuất: chon_moc.py thu_muc so_moc_dau [nhieu_nhat]. Đọc bản đồ vị trí đã có, thêm khung mốc cho tới khi không khung nào còn mảng hở lớn. Ghi moc.json."""
import sys, json, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
import OpenEXR
D = sys.argv[1]; k = int(sys.argv[2]); NN = int(sys.argv[3]) if len(sys.argv) > 3 else 8; T = json.load(open(f'{D}/tt.json')); F = sorted(map(int, T['cam'])); a, b = F[0], F[-1]; n = len(F)
KH = json.load(open(f'{D}/to_khai.json')) if __import__('os').path.exists(f'{D}/to_khai.json') else {}; DO = [a] + KH.get('doan', []) + [b + 1]
if KH.get('moc') or all(T['cam'][str(f)] == T['cam'][str(a)] for f in F):   # chỉ định sẵn, hoặc máy đứng yên: mỗi đoạn một khung mốc
    moc = KH.get('moc') or [(x + y - 1) // 2 if i else x for i, (x, y) in enumerate(zip(DO, DO[1:]))]; json.dump(moc, open(f'{D}/moc.json', 'w')); print('CHON', moc); sys.exit()
S = sorted({round(a + (b - a) * i / 24) for i in range(25)} | {round(a + (b - a) * i / max(k - 1, 1)) for i in range(k)})
def doc(f):
    c = OpenEXR.File(f'{D}/vt_{f:04d}.exr').channels(); q = next((x for x in ('RGB', 'RGBA') if x in c), None)
    A = c[q].pixels[..., :3] if q else np.stack([c[x].pixels for x in ('RGB' if 'R' in c else 'XYZ')], -1); return np.ascontiguousarray(A[1::4, 1::4], np.float32)
with TP(4) as p: X = dict(zip(S, p.map(doc, S)))
h, w = X[a].shape[:2]; V = {f: np.array(T['cam'][str(f)]['V'], np.float32) for f in S}; M = {f: np.array(T['cam'][str(f)]['P'], np.float32) @ V[f] for f in S}; O = {f: np.linalg.inv(V[f])[:3, 3] for f in S}
def phu(f, m):
    A = X[f]; m4 = M[m]; q = A @ m4[:3, :3].T + m4[:3, 3]; z = A @ m4[3, :3] + m4[3, 3]; s = 1 / np.maximum(z, 1e-4); u = (q[..., 0] * s + 1) * .5 * w - .5; v = (1 - q[..., 1] * s) * .5 * h - .5
    y = cv2.remap(X[m], u, v, cv2.INTER_NEAREST); xa = np.linalg.norm(A - O[m], axis=-1); troi = np.abs(A).sum(-1) < 1e-6
    return troi | ((z > 0) & (u > -.5) & (u < w - .5) & (v > -.5) & (v < h - .5) & (np.linalg.norm(y - A, axis=-1) < .02 * xa + .03))
C = {}
def lay(m):
    if m not in C:
        with TP(4) as p: C[m] = np.stack(list(p.map(lambda f: phu(f, m), S)))
    return C[m]
K = np.ones((3, 3), np.uint8)
def ho(P): return np.array([cv2.morphologyEx((~x).astype(np.uint8), cv2.MORPH_OPEN, K).mean() * 100 for x in P])
moc = sorted({round(a + (b - a) * i / max(k - 1, 1)) for i in range(k)}); P = np.any([lay(m) for m in moc], 0); L = [ho(P).max()]
while ho(P).max() > .06 and len(moc) < NN:
    m = min((x for x in S if x not in moc), key=lambda x: ho(P | lay(x)).sum()); P2 = P | lay(m)
    if ho(P).sum() - ho(P2).sum() < .05: break
    moc = sorted(moc + [m]); P = P2; L.append(ho(P).max())
json.dump(moc, open(f'{D}/moc.json', 'w')); print('CHON', moc, 'mảng hở lớn nhất %:', [round(float(x), 3) for x in L])
