from pathlib import Path
import runpy
r=Path(__file__).resolve().parents[3]
m=runpy.run_path(str(r/'cong-cu/khuon/nhan_vat.py'))
m['build']('NGUOI-001',Path(__file__).resolve().parent)
