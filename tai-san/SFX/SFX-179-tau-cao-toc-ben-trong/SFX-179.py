from pathlib import Path
import runpy
p=Path(__file__).resolve()
m=runpy.run_path(str(p.parents[3]/'cong-cu/khuon/am_gara.py'))
m['asset'](p.stem,p.parent)
