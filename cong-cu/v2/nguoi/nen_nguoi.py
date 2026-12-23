"""Cửa vào chung cho hàng render: blender -b -P nen_nguoi.py -- NGUOI-001 … Gọi lại Blender kèm MPFB2 qua chay.sh.
Đường dẫn bộ MPFB2 + tài sản CC0 lấy từ biến MPFB_NHA hoặc tệp ~/.xalo_mpfb."""
import os, subprocess, sys
from pathlib import Path
import bpy
H = Path(__file__).resolve().parent; e = dict(os.environ); f = Path.home() / '.xalo_mpfb'
if 'MPFB_NHA' not in e and f.exists(): e['MPFB_NHA'] = f.read_text().strip()
e.setdefault('BLENDER', bpy.app.binary_path); e.setdefault('LUONG', '2')
p = subprocess.run(['sh', str(H / 'chay.sh'), str(H / 'chay_ng.py'), *sys.argv[sys.argv.index('--') + 1:]], env=e)
sys.exit(p.returncode)
