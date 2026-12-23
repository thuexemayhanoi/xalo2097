"""Dựng lại DAOCU-090 V2: blender -b --factory-startup -P <tệp này>"""
import sys, runpy
from pathlib import Path
R = Path(__file__).resolve().parents[4]; sys.argv = sys.argv[:1] + ["--", "DAOCU-090"]
runpy.run_path(str(R / "cong-cu/v2/dc/nen.py"), run_name="__main__")
