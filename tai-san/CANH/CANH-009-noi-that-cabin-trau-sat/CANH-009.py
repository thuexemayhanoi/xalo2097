from pathlib import Path
import runpy
r=Path(__file__).resolve().parents[3]
m=runpy.run_path(str(r/'cong-cu/khuon/boi_canh.py'))
m['build']('CANH-009',Path(__file__).resolve().parent)
