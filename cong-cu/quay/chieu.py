"""Bước 2: chiếu màu từ khung mốc lên từng khung. python3 chieu.py thu_muc ra.mp4 [fps]"""
import os, cv2, OpenEXR, numpy as np, json, sys, subprocess, time
D, ra = sys.argv[1:3]; fps = sys.argv[3] if len(sys.argv) > 3 else '24'
T = json.load(open(f'{D}/tt.json')); W, H, moc = T['W'], T['H'], T['moc']; w2, h2 = W * 2, H * 2
def doc(p):
    c = OpenEXR.File(p).channels(); k = 'RGB' if 'RGB' in c else 'RGBA' if 'RGBA' in c else None
    a = c[k].pixels[..., :3] if k else np.stack([c[x].pixels for x in ('RGB' if 'R' in c else 'XYZ')], -1)
    return np.ascontiguousarray(a, dtype=np.float32)
MP = {f: np.array(c['P'], np.float32) @ np.array(c['V'], np.float32) for f, c in T['cam'].items()}
VI = {f: np.linalg.inv(np.array(c['V'])) for f, c in T['cam'].items()}
K = {m: (cv2.imread(f'{D}/moc_{m:04d}.png')[:, :, :3].astype(np.float32), doc(f'{D}/vt_{m:04d}.exr'), VI[str(m)][:3, 3].astype(np.float32)) for m in moc}
yy, xx = np.mgrid[0:h2, 0:w2]; nd = np.stack([(xx + .5) / w2 * 2 - 1, 1 - (yy + .5) / h2 * 2], -1).astype(np.float32)
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', fps, '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', ra], stdin=subprocess.PIPE)
lo = []; t0 = time.time()
for f in sorted(T['cam'], key=int):
    X = doc(f'{D}/vt_{int(f):04d}.exr'); troi = (np.abs(X).sum(-1) < 1e-6)
    if troi.any():
        P = np.array(T['cam'][f]['P']); R = VI[f][:3, :3]; d = np.stack([(nd[..., 0] + P[0][2]) / P[0][0], (nd[..., 1] + P[1][2]) / P[1][1], -np.ones((h2, w2))], -1) @ R.T; X[troi] = (VI[f][:3, 3] + d * 1e5)[troi]
    ac = np.zeros((h2, w2, 3), np.float32); aw = np.zeros((h2, w2, 1), np.float32); du = ac.copy(); dw = aw.copy()
    for m in moc:
        w = max(1 - abs(int(f) - m) / max((moc[-1] - moc[0]) / max(len(moc) - 1, 1), 1), .02)
        A, B, o = K[m]; M = MP[str(m)]; q = X @ M[:3, :3].T + M[:3, 3]; z = X @ M[3, :3] + M[3, 3]; s = 1 / np.maximum(z, 1e-4)
        u = ((q[..., 0] * s + 1) * .5 * W - .5).astype(np.float32); v = ((1 - q[..., 1] * s) * .5 * H - .5).astype(np.float32)
        tr = (z > 0) & (u > -.5) & (u < W - .5) & (v > -.5) & (v < H - .5)
        mau = cv2.remap(A, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); y = cv2.remap(B, u * 2 + .5, v * 2 + .5, cv2.INTER_NEAREST)
        xa = np.linalg.norm(X - o, axis=-1); lech = np.linalg.norm(y - X, axis=-1); ok = tr & ((lech < .006 * xa + .008) | (troi & (np.abs(y).sum(-1) < 1e-6)))
        g = ok[..., None] * w; ac += mau * g; aw += g; g = tr[..., None] * w * 1e-3; du += mau * g; dw += g
    lo.append(float((aw[..., 0] == 0).mean())); I = np.where(aw > 0, ac / np.maximum(aw, 1e-9), 0)
    I = cv2.resize(I, (W, H), interpolation=cv2.INTER_AREA); L = cv2.resize((aw[..., 0] == 0).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    I = np.clip(np.where(L[..., None] < 1, I / np.maximum(1 - L[..., None], 1e-3), 0), 0, 255).astype(np.uint8)
    if (L > .5).any(): I = cv2.inpaint(I, (L > .5).astype(np.uint8), 4, cv2.INPAINT_TELEA)
    q = int(f)
    while q > 0 and not os.path.exists(f'{D}/lop_{q:04d}.png') and int(f) - q < 6: q -= 1
    if os.path.exists(f'{D}/lop_{q:04d}.png'):
        s = q
        while s > 1 and not os.path.exists(f'{D}/bongb_{s:04d}.png') and q - s < 8: s -= 1
        ba, bb = (cv2.GaussianBlur(cv2.imread(f'{D}/bong{x}_{s:04d}.png').astype(np.float32), (0, 0), 1.2) for x in 'ab')
        R = np.where(bb > 4, (ba + 3) / (bb + 3), 1); I = I * cv2.resize(np.clip(R, .1, 1.6), (W, H), interpolation=cv2.INTER_CUBIC)
        G = cv2.imread(f'{D}/lop_{q:04d}.png', cv2.IMREAD_UNCHANGED).astype(np.float32); al = G[..., 3:] / 255; I = np.clip(I * (1 - al) + G[..., :3] * al, 0, 255).astype(np.uint8)
    ff.stdin.write(I.tobytes())
ff.stdin.close(); ff.wait(); print(json.dumps({'khung': len(lo), 'lo_tb_%': round(100 * np.mean(lo), 2), 'lo_max_%': round(100 * max(lo), 2), 'giay_chieu_moi_khung': round((time.time() - t0) / len(lo), 2), 'giay_moc': T['giay_moc'], 'giay_vitri_tb': round(float(np.mean(T['giay_vitri'])), 2)}))
