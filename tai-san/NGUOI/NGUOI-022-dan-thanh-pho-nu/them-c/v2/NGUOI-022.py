"""Dựng lại NGUOI-022c V2: blender -b --factory-startup -P <tệp này>"""
import sys, runpy
from pathlib import Path
R = Path(__file__).resolve().parents[5]; sys.argv = sys.argv[:1] + ["--", "NGUOI-022c"]
runpy.run_path(str(R / "cong-cu/v2/nguoi/chay_ng.py"), run_name="__main__")
