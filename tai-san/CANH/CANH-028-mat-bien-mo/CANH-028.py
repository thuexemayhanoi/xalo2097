from pathlib import Path
import runpy
p = Path(__file__).resolve()
runpy.run_path(str(p.parents[3] / "cong-cu/khuon/boi_canh_bo_sung.py"))["dung"](p.stem, p.parent)
