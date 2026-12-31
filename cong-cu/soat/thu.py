"""Tự thử ba công cụ soát bằng dữ liệu đúng và dữ liệu cố ý sai: thu.py. Mã thoát 0 = cả ba bắt đúng lỗi, không báo nhầm."""
import json, subprocess, sys, tempfile
from pathlib import Path
import cv2, numpy as np
D = Path(__file__).resolve().parent; T = Path(tempfile.mkdtemp()); hong = 0
def chay(ten, mong, cong_cu, *doi, chua=""):
    global hong
    p = subprocess.run([sys.executable, str(D / f"{cong_cu}.py"), *map(str, doi)], capture_output=True, text=True); ok = p.returncode == mong and chua in p.stdout + p.stderr; hong += not ok
    print("ĐẠT " if ok else "HỎNG", cong_cu, "·", ten); ok or print(p.stdout, p.stderr)
def ghi(ten, d): (T / ten).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8"); return T / ten
goc = dict(scene="06", cast=["NGUOI-001"], costumes=["ao-xam"], axis="A", screen_dir="trái", key_light="trái", dur_s=6, size="CU", action="Mắt nhìn vết gãy, hàm siết, tay buông búa")
a, b = {**goc, "id": "06a", "props": {"nhíp": "nguyên>gãy"}}, {**goc, "id": "06b", "props": {"nhíp": "gãy"}}; canh = ghi("canh.json", {"scenes": [{"id": "06", "cast": ["NGUOI-001"], "costumes": ["ao-xam"]}]})
dung = ghi("dung.json", {"shots": [a, b]})
chay("bản đúng", 0, "acting_check", dung); chay("'lắng nghe' không phải tên cảm xúc", 0, "acting_check", ghi("nghe.json", {"shots": [{**a, "action": "Đầu cúi, mắt nhìn sàn, lắng nghe"}]}))
chay("chỉ ghi tên cảm xúc", 1, "acting_check", ghi("cx.json", {"shots": [{**a, "action": "Khải tức giận"}]}), chua="gọi tên cảm xúc")
chay("bản đúng", 0, "continuity_check", dung, "--scenes", canh)
for ten, doi, chua in (("nhảy trục", {"axis": "B"}, "nhảy trục"), ("đổi áo", {"costumes": ["ao-do"]}, "trang phục đổi"), ("đèn đổi bên", {"key_light": "phải"}, "hướng sáng"), ("đạo cụ tự lành", {"props": {"nhíp": "nguyên"}}, "đạo cụ")):
    chay(ten, 1, "continuity_check", ghi("sai.json", {"shots": [a, {**b, **doi}]}), chua=chua)
nv = dict(id="NGUOI-001", age=36, face="gầy", hair="đen ngắn", skin="ngăm", height_m=1.72, build="gầy", costume_ids=["DAOCU-001"], marks="sẹo tay", voice="GIONG-001"); so = ghi("so.json", {"characters": [nv]})
chay("khóa", 0, "identity_lock", "lock", so); chay("kiểm lại", 0, "identity_lock", "verify", so)
d = json.loads(so.read_text()); d["characters"][0]["hair"] = "bạc"; chay("bị sửa sau khi khóa", 1, "identity_lock", "verify", ghi("sua.json", d), chua="đã bị sửa")
chay("mã món không có", 1, "identity_lock", "lock", ghi("ma.json", {"characters": [{**nv, "id": "NGUOI-999"}]}), chua="không có trong tai-san")
def anh(ten, toc, da): im = np.zeros((160, 120, 3), np.uint8); im[:] = da; im[:40] = toc; cv2.imwrite(str(T / ten), im); return T / ten
x = anh("a.png", (20, 20, 25), (90, 120, 180)); chay("cùng người, tối hơn", 0, "identity_lock", "compare", x, anh("b.png", (15, 15, 19), (75, 100, 150))); chay("tóc đỏ", 1, "identity_lock", "compare", x, anh("c.png", (20, 20, 170), (90, 120, 180)), chua="tóc")
sys.exit(hong > 0)
