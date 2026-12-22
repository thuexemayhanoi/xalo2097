from pathlib import Path
import runpy
p=Path(__file__).resolve()
m=runpy.run_path(str(p.parents[3]/'cong-cu/khuon/vat_lieu_dot2.py'))
m['make'](p.stem,p.parent)
