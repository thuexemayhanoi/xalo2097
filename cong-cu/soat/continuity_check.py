"""Soát liên tục giữa các shot cùng cảnh: trục, hướng, trang phục, sáng, trạng thái đạo cụ. Dùng: continuity_check.py shots.json [--scenes scenes.json]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *
a = argparse.ArgumentParser(); a.add_argument("shots"); a.add_argument("--scenes"); a.add_argument("--out"); a = a.parse_args(); R = Report("continuity_check"); S = load_json(a.shots)["shots"]
sc = {s["id"]: s for s in load_json(a.scenes)["scenes"]} if a.scenes else {}; pairs = 0
for s in S:
    c = sc.get(s["scene"])
    if sc and not c: R.err(f"{s['id']}: cảnh {s['scene']} không có trong dàn cảnh"); continue
    if c:
        for k, vn in (("cast", "nhân vật"), ("costumes", "trang phục")):
            x = set(s.get(k, [])) - set(c.get(k, []))
            if x: R.err(f"{s['id']}: {vn} {sorted(x)} không thuộc cảnh {c['id']}")
for x, y in zip(S, S[1:]):
    if x["scene"] != y["scene"]: continue
    pairs += 1; t = f"{x['id']}→{y['id']}"; cut = y.get("axis_reset")
    if x.get("axis") != y.get("axis") and not cut: R.err(f"{t}: nhảy trục {x.get('axis')}→{y.get('axis')} (cần shot trung gian hoặc axis_reset)")
    common = set(x.get("cast", [])) & set(y.get("cast", []))
    if common and x.get("screen_dir") != y.get("screen_dir") and "" not in (x.get("screen_dir"), y.get("screen_dir")) and not cut: R.err(f"{t}: đổi hướng nhìn/di chuyển {x['screen_dir']}→{y['screen_dir']}")
    if common and set(x.get("costumes", [])) != set(y.get("costumes", [])): R.err(f"{t}: trang phục đổi giữa cảnh")
    if x.get("key_light") != y.get("key_light"): R.err(f"{t}: hướng sáng chính đổi {x.get('key_light')}→{y.get('key_light')}")
    px, py = x.get("props", {}), y.get("props", {})
    for k in set(px) & set(py):
        if px[k].split(">")[-1] != py[k].split(">")[0]: R.err(f"{t}: đạo cụ {k} “{px[k]}” không nối “{py[k]}”")
R.data = {"shots": len(S), "pairs_same_scene": pairs}; R.done(a.out)
