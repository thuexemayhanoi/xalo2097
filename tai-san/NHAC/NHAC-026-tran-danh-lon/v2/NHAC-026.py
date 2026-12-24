"""Dựng lại NHAC-026 bản V2. Nốt nhạc: cong-cu/v2/am/ban_nhac.py, hàm n026."""
import os, sys, runpy
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "cong-cu", "v2", "am", "nhac.py")
sys.argv = [P, "26"]; runpy.run_path(P, run_name="__main__")
