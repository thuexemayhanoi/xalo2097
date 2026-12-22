"""Chỉ chạy sau khi người kiểm tra đã mở và xem ảnh ghép của đúng lô."""
from pathlib import Path
import sys,json,subprocess,os
from datetime import date
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]
p=root/'Kho-tai-san-55-phim.xlsx'; w=load_workbook(p); s=w['Tài sản']
rows=[i for i in range(2,s.max_row+1) if s.cell(i,7).value==1 and s.cell(i,1).value.startswith('VL-')]
a,b=map(int,sys.argv[1:3]); failures=set(sys.argv[3:]); codes=[]
for i in rows[a:b]:
 code=s.cell(i,1).value;codes.append(code); d=root/s.cell(i,15).value
 result=subprocess.run(['blender','-b',str(d/f'{code}.blend'),'--python-exit-code','1','--python-expr',f'import bpy; assert bpy.data.materials.get("{code}_vat_lieu") and bpy.data.materials.get("{code}_ban"); assert bpy.context.scene.unit_settings.system=="METRIC"; print("OK_ASSET")'],capture_output=True,text=True,check=True)
 assert 'OK_ASSET' in result.stdout
 metrics=json.loads((d/'metrics.json').read_text());ok=code not in failures
 status={'ma':code,'cap':'V1','trang_thai':'Đạt' if ok else 'Lỗi','diem_qa':40 if ok else 0,'seed':11,'nguon':metrics['nguon'],'giay_phep':'Tài sản tự dựng thuộc chủ dự án; tái sử dụng code shader gara của chủ dự án','phien_ban_cong_cu':'Blender '+metrics['blender']+' / Cycles CPU','qa':'Đã mở preview 640×360; kiểm Blender mở được, mẫu sạch/bẩn, mét và nền trung tính.','loi_con_lai':['V2: tăng chi tiết, dùng OpenImageDenoise và kiểm dưới ánh sáng cảnh.'] if ok else ['Mẫu ảnh chưa nhận ra đúng chất liệu.'],'cap_nhat':'2026-12-22','metrics':metrics}
 (d/'status.json').write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n');(d/'metrics.json').unlink()
 s.cell(i,9).value=status['trang_thai'];s.cell(i,12).value=status['diem_qa'];s.cell(i,17).value=status['nguon']+'; '+status['giay_phep']
w.save(p)
count=sum(s.cell(i,9).value=='Đạt' for i in range(2,s.max_row+1))
todo=','.join(s.cell(i,1).value for i in rows[b:b+10]) if b<len(rows) else 'MAY-001, MAY-002 (MAY-001 trước)'
with (root/'bao-cao/checkpoint.md').open('a') as out:
 out.write(f"\n- Đợt 1 / V1, lô vật liệu {(a//10)+1}: kiểm xong {', '.join(codes)}. Đạt lũy kế {count}/{s.max_row-1}. Lỗi lô: {', '.join(sorted(failures)) or 'không'}.\n- Kế tiếp: {todo}.\n")
print(f'{count}/{s.max_row-1}')
