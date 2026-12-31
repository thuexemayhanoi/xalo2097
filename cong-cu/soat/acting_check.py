"""Diễn xuất phải viết bằng hành vi, không bằng tên cảm xúc. Dùng: acting_check.py shots.json"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *
import re
FEEL = "buồn|vui|giận|sợ|yêu|ghét|đau khổ|tức giận|lo lắng|hạnh phúc".split("|")
BODY = "mắt nhìn hơi thở tay bàn vai hàm môi cằm đầu chân bước quay cúi ngước siết nắm buông nuốt đứng ngồi quỳ đặt kéo đẩy chạy lùi dắt bế".split()
a = argparse.ArgumentParser(); a.add_argument("shots"); a.add_argument("--out"); a = a.parse_args(); R = Report("acting_check"); n = 0
for s in load_json(a.shots)["shots"]:
    if not s.get("cast"): continue
    n += 1; t = s.get("action", "").lower(); W = set(re.findall(r"[a-zà-ỹ]+", t)); b = W & set(BODY); f = [x for x in FEEL if re.search(rf"(?<!\w){x}(?!\w)", t)]
    R.need(len(b) >= 2, f"{s['id']}: mới có {len(b)} hành vi cơ thể, cần ít nhất 2 (mắt, hơi thở, tay…)")
    if f: R.err(f"{s['id']}: gọi tên cảm xúc {sorted(set(f))}, đổi thành hành vi")
    acts = [x for x in re.split(r",|;| rồi | và ", t) if x.strip()]
    if len(acts) > 4: R.err(f"{s['id']}: {len(acts)} hành động trong một shot, tối đa 4")
    elif len(acts) / s["dur_s"] > .9: R.warn(f"{s['id']}: {len(acts)} hành động trong {s['dur_s']}s, quá dày")
    if s.get("size") in ("CU", "ECU") and not W & {"mắt", "nhìn", "môi", "hàm", "hơi"}: R.err(f"{s['id']}: cận mặt mà không chỉ định mắt/miệng/hơi thở")
R.data = {"acted_shots": n}; R.done(a.out)
