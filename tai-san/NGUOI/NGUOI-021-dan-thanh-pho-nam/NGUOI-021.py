from pathlib import Path
import runpy
p=Path(__file__).resolve()
m=runpy.run_path(str(p.parents[3]/'cong-cu/khuon/dan_thanh_pho_mpfb.py'))
m['one'](p.stem,p.parent)
