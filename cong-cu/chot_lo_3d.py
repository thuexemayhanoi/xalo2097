from pathlib import Path
from openpyxl import load_workbook
from PIL import Image
import sys,json,subprocess
root=Path(__file__).resolve().parents[1]
p=root/'Kho-tai-san-55-phim.xlsx';w=load_workbook(p);s=w['Tài sản']; prefix,lo,next_step=sys.argv[1:4];hold={x for x in sys.argv[4:] if not x.startswith('only=')}; limits=next((x[5:].split(',') for x in sys.argv[4:] if x.startswith('only=')),[]);codes=[]
for i in range(2,s.max_row+1):
 if s.cell(i,7).value!=1 or not s.cell(i,1).value.startswith(prefix+'-'):continue
 code=s.cell(i,1).value
 if limits and code not in limits: continue
 d=root/s.cell(i,15).value; mp=d/'metrics.json'
 if not mp.exists():continue
 metrics=json.loads(mp.read_text()); r=subprocess.run(['blender','-b',str(d/f'{code}.blend'),'--python-exit-code','1','--python-expr','import bpy; assert bpy.context.scene.unit_settings.system=="METRIC" and bpy.context.scene.camera; print("OK_ASSET")'],check=True,capture_output=True,text=True);assert 'OK_ASSET' in r.stdout
 with Image.open(d/'preview.png') as im: im.load(); assert im.size==(640,360)
 assert metrics.get('tam_giac',0)<=100000
 ok=code not in hold
 st=dict(ma=code,cap='V1',trang_thai='Đạt' if ok else 'Lỗi',diem_qa=40 if ok else 0,seed=2097,nguon=metrics['nguon'],giay_phep='Tài sản gốc và biến thể thuộc chủ dự án',phien_ban_cong_cu='Blender '+metrics['blender']+' / Cycles CPU',loi_con_lai=['V2: nâng chi tiết bề mặt và kiểm lại trong cảnh phim.'] if ok else ['Mẫu chưa đúng hình dáng hoặc chưa đạt phong cách, quay lại sau lượt V1.'],cap_nhat='2026-12-22',metrics=metrics)
 (d/'status.json').write_text(json.dumps(st,ensure_ascii=False,indent=2)+'\n');mp.unlink()
 s.cell(i,9).value=st['trang_thai'];s.cell(i,12).value=st['diem_qa'];s.cell(i,17).value=st['nguon']+'; thuộc chủ dự án.';codes.append(code)
w.save(p)
counts={val:sum(s.cell(i,9).value==val for i in range(2,s.max_row+1)) for val in ('Đạt','Lỗi','Chưa làm')}
with (root/'bao-cao/checkpoint.md').open('a') as f:f.write(f"\n- Đợt 1 / V1, lô {lo}: {', '.join(codes)}. Lũy kế {counts['Đạt']}/{s.max_row-1} đạt, {counts['Lỗi']} lỗi; lỗi trong lô: {', '.join(sorted(hold)) or 'không'}.\n- Kế tiếp: {next_step}.\n")
print(counts)
