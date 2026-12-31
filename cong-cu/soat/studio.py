"""Phần dùng chung của các công cụ soát. Rút gọn từ skills/_shared/studio.py, repo youtube-phimtruong của chủ dự án.

Mã thoát: 0 = đạt, 1 = có lỗi phải sửa, 2 = gọi sai hoặc thiếu đầu vào.
"""
import json, os, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def die(msg):
    print("LỖI GỌI: " + msg, file=sys.stderr); sys.exit(2)


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"không thấy {path}")
    except json.JSONDecodeError as e:
        die(f"{path} không phải JSON hợp lệ: {e}")


def all_assets():
    """Mã món -> thư mục, đọc từ tai-san/<nhóm>/<mã>-<tên>/."""
    return {"-".join(p.name.split("-")[:2]): p for p in (REPO / "tai-san").glob("*/*-*") if p.is_dir()}


class Report:
    """Gom lỗi, lưu ý, số đo rồi in một dòng JSON ngắn."""
    def __init__(self, tool):
        self.tool, self.errors, self.warnings, self.data = tool, [], [], {}

    def err(self, m): self.errors.append(m)
    def warn(self, m): self.warnings.append(m)
    def need(self, ok, m):
        if not ok: self.errors.append(m)
        return ok

    def done(self, out=None, limit=12):
        r = {"tool": self.tool, "ok": not self.errors, "errors": len(self.errors), "warnings": len(self.warnings), **self.data}
        if out:
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_text(json.dumps({**r, "error_list": self.errors, "warning_list": self.warnings}, ensure_ascii=False, indent=1), encoding="utf-8")
        for m in self.errors[:limit]: print("  LỖI  " + m)
        for m in self.warnings[:limit]: print("  LƯU Ý " + m)
        print(json.dumps(r, ensure_ascii=False))
        sys.exit(1 if self.errors else 0)


def imread(path):
    import cv2
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None: die(f"không đọc được ảnh {path}")
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
