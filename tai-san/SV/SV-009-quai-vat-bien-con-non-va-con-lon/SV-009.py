from pathlib import Path
import runpy
p=Path(__file__).resolve()
m=runpy.run_path(str(p.parents[3]/'cong-cu/khuon/sinh_vat_dot6.py'))
m['build'](p.stem,p.parent)
