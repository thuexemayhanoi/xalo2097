from pathlib import Path
import runpy
r=Path(__file__).resolve().parents[3]
m=runpy.run_path(str(r/'cong-cu/khuon/dao_cu.py'))
m['build']('DAOCU-001',Path(__file__).resolve().parent)
