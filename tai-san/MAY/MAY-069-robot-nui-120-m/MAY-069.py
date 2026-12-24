"""Nền V1 MAY-069: chạy bằng Blender, dựng lại đúng thư mục này."""
from pathlib import Path
import runpy
p = Path(__file__).resolve()
runpy.run_path(str(p.parents[3] / "cong-cu/khuon/xe_bo_sung.py"))["dung"](p.stem, p.parent)
