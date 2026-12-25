"""Dựng lại GIONG-024 bản V2. Lời và chất giọng: cong-cu/v2/am/loi_thoai.py, giong.py, mục 24."""
import os, sys, runpy
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "cong-cu", "v2", "am", "giong.py")
sys.argv = [P, "24"]; runpy.run_path(P, run_name="__main__")
