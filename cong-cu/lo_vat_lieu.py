from pathlib import Path
import sys,subprocess
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]
work=load_workbook(root/'Kho-tai-san-55-phim.xlsx',read_only=True)
a=[r for r in list(work['Tài sản'].values)[1:] if r[6]==1 and r[0].startswith('VL-')]
rows=a[int(sys.argv[1]):int(sys.argv[2])]
args=[]
for r in rows:
 code,dest=r[0],r[14]
 p=root/dest;p.mkdir(parents=True,exist_ok=True)
 (p/f'{code}.py').write_text("from pathlib import Path\nimport runpy\nr=Path(__file__).resolve().parents[3]\nm=runpy.run_path(str(r/'cong-cu/khuon/vat_lieu.py'))\nm['one']("+repr(code)+",Path(__file__).resolve().parent)\n")
 args += [code, dest]
subprocess.run(['blender','-b','-t','8','--python-exit-code','1','--python',str(root/'cong-cu/khuon/vat_lieu.py'),'--',*args],cwd=root,check=True)
