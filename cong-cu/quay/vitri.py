"""Đọc bản đồ vị trí bề mặt: tệp vt_*.exr chỉ giữ chiều sâu (nhẹ bằng một phần ba), dựng lại tọa độ thế giới bằng máy quay của khung đó. Trời là (0, 0, 0)."""
import OpenEXR, numpy as np
def doc(p, cam, buoc=1):
    c = OpenEXR.File(p).channels(); k = next((x for x in ('RGB', 'RGBA') if x in c), None)
    if k or len(c) >= 3:
        A = c[k].pixels[..., :3] if k else np.stack([c[x].pixels for x in ('RGB' if 'R' in c else 'XYZ')], -1); return np.ascontiguousarray(A[buoc // 4::buoc, buoc // 4::buoc], np.float32)
    z = next(iter(c.values())).pixels; z = z[..., 0] if z.ndim == 3 else z; h, w = z.shape; a = buoc // 4; z = z[a::buoc, a::buoc]; P = np.array(cam['P']); M = np.linalg.inv(np.array(cam['V'])); troi = z > 1e8
    x = ((np.arange(w)[a::buoc] + .5) / w * 2 - 1 + P[0][2]) / P[0][0]; y = ((1 - (np.arange(h)[a::buoc] + .5) / h * 2) + P[1][2]) / P[1][1]
    d = np.stack(np.broadcast_arrays(x[None, :], y[:, None], -1.), -1) @ M[:3, :3].T; X = (d * np.where(troi, 0, z)[..., None] + M[:3, 3]).astype(np.float32); X[troi] = 0; return X
