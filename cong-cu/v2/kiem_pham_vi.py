from pathlib import Path
from collections import Counter
import json,sys
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[2]
w=load_workbook(sys.argv[1],read_only=True)
rs=list(w['Tài sản'].values)[1:]
def contains(x):
 return str(x).strip().casefold()=="tất cả" or '1' in [v.strip() for v in str(x).split(',')]
assets=[]
for r in rs:
 if not contains(r[4]):continue
 d=root/r[14];code=r[0];g=code.split('-')[0]
 inp=d/(code+'.blend')
 if g in ('SFX','NHAC','GIONG'): available=bool(list(d.glob('*.wav')))
 else:available=inp.is_file()
 assets.append(dict(code=code,group=g,name=r[1],epsilon='V2',need=r[7],dir=r[14].rstrip('/'),dep=r[15],source=r[16],v1=r[8],input_available=available))
assert len(rs)==640 and len(assets)==134 and len({a['code'] for a in assets})==134
p=root/'bao-cao/v2-phim-01/ma-tran.json'
p.write_text(json.dumps(dict(phim=1,ten=list(w['55 phim'].values)[1][1],v2='Tài sản riêng. Không dựng phim, không đăng.',assets=assets),ensure_ascii=False,indent=2)+'\n')
for g in sorted({a['group'] for a in assets}):
 q=[a for a in assets if a['group']==g]
 print(g,len(q),sum(a['input_available'] for a in q)," ".join(a["code"] for a in q if not a['input_available']))
