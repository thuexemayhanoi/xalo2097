from pathlib import Path
import runpy
p=Path(__file__).resolve()
m=runpy.run_path(str(p.parents[3]/'cong-cu/khuon/nhan_vat_v1_dot2.py'))
m['one'](p.stem,p.parent)
