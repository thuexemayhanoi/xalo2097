"""Khoá nhận diện nhân vật bằng mã băm và so gương mặt/màu da/tóc/áo giữa ảnh chuẩn và khung mới. Dùng: identity_lock.py lock bible.json | verify bible.json | compare ref.jpg shot.jpg --ref-box x,y,w,h --box x,y,w,h"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *
import hashlib
KEYS = "id age face hair skin height_m build costume_ids marks voice".split()
def h(c): return hashlib.sha256(json.dumps({k: c.get(k) for k in KEYS}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
a = argparse.ArgumentParser(); a.add_argument("cmd", choices=["lock", "verify", "compare"]); a.add_argument("files", nargs="+"); a.add_argument("--ref-box"); a.add_argument("--box"); a.add_argument("--max-de", type=float, default=14); a = a.parse_args(); R = Report("identity_lock")
if a.cmd != "compare":
    d = load_json(a.files[0]); A = all_assets()
    for c in d["characters"]:
        for k in KEYS: R.need(c.get(k) not in (None, "", []), f"{c.get('id')}: thiếu {k}")
        for k in [c["id"]] + c.get("costume_ids", []): R.need(k in A, f"{c['id']}: {k} không có trong tai-san/")
        if a.cmd == "verify": R.need(c.get("lock") == h(c), f"{c['id']}: nhận diện đã bị sửa sau khi khoá")
        elif not R.errors: c["lock"] = h(c)
    if a.cmd == "lock" and not R.errors: Path(a.files[0]).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    R.data = {"characters": len(d["characters"])}; R.done()
import cv2, numpy as np
def crop(p, b):
    im = imread(p)[..., :3]
    if b: x, y, w, hh = map(int, b.split(",")); im = im[y:y + hh, x:x + w]
    return im
def zones(im):
    lab = cv2.cvtColor(cv2.resize(im, (120, 160)), cv2.COLOR_RGB2LAB).astype(float); H = lab.shape[0]; z = {"tóc": lab[:int(.14 * H), 30:90], "da mặt": lab[int(.42 * H):int(.62 * H), 40:80]}
    return {k: np.median(v.reshape(-1, 3), 0) for k, v in z.items()}
if len(a.files) != 2: die("compare cần 2 ảnh")
x, y = zones(crop(a.files[0], a.ref_box)), zones(crop(a.files[1], a.box)); D = {}
for k in x:
    D[k] = round(float(np.hypot(*(x[k] - y[k])[1:])), 1)   # chỉ so sắc độ a,b; độ sáng do đèn
    R.need(D[k] <= a.max_de, f"{k}: lệch sắc {D[k]} > {a.max_de}")
R.data = {"chroma_delta": D, "note": "chỉ đo màu; danh tính gương mặt vẫn phải do người xem xác nhận"}; R.done()
