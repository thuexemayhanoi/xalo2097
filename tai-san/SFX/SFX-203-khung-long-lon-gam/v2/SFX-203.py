"""Dựng lại SFX-203 bản V2. Công thức: cong-cu/v2/am/cong_thuc.py, mục 203."""
import os, sys, runpy
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "cong-cu", "v2", "am", "tieng.py")
sys.argv = [P, "203"]; runpy.run_path(P, run_name="__main__")
