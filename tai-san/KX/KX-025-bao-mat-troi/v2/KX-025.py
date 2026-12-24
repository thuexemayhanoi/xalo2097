"""Dựng lại KX-025 V2: blender -b --factory-startup -P <tệp này>"""
import sys, runpy
from pathlib import Path
R = Path(__file__).resolve().parents[4]; sys.argv = sys.argv[:1] + ["--", "KX-025"]
runpy.run_path(str(R / "cong-cu/v2/kx/nen_kx.py"), run_name="__main__")
