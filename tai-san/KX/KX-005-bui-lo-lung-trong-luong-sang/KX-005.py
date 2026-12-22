from pathlib import Path
import runpy
r=Path(__file__).resolve().parents[3]
m=runpy.run_path(str(r/'cong-cu/khuon/ky_xao.py'))
m['build']('KX-005',Path(__file__).resolve().parent)
