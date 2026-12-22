"""Kiểm phạm vi phim 01, dò nguồn/file hiện có, xuất Excel V2 riêng. Không tự chấm Đạt."""
import sys,json,wave
from collections import Counter
from pathlib import Path
from PIL import Image
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[2];folder=root/'bao-cao/v2-phim-01'
rs=json.loads((folder/'ma-tran.json').read_text())['assets'];assert len(rs)==134
rmap={a['code']:a for a in rs};out={};counts=Counter(); issues=[];wav_count=0
def qua_gate(code):
 a=rmap.get(code)
 if not a:return False
 d=root/a['dir']/'v2'
 x=d/'status.json'
 if not x.exists():return False
 j=json.loads(x.read_text());q=j.get('qa_doc_lap',{})
 return j.get('trang_thai')=='Đạt' and q.get('dat_chinh_thuc') and q.get('diem',0)>=85 and bool(q.get('tep')) and (d/q['tep']).is_file()
for a in rs:
 c=a['code'];p=root/a['dir']/'v2';st=p/'status.json'
 if not st.exists():
  level=('Sẵn sàng, chưa dựng' if qua_gate(a['dep']) else 'Chờ điều kiện') if a['dep'] else 'Chưa kết xuất'
  out[c]={'loai':a['group'],'trang_thai':level,'phu_thuoc':a['dep'],'ten':a['name']}
  counts[a['group'],level]+=1
  continue
 record=json.loads(st.read_text())
 if record['ma']!=c or record['cap']!='V2':issues.append([c,'Sai mã/cấp trong status.json'])
 if record['trang_thai']=='Đạt':
  qa=record.get('qa_doc_lap',{})
  media=p/str(qa.get('tep',''))
  if not (qa.get('dat_chinh_thuc') and qa.get('diem',0)>=85 and media.is_file()):
   issues.append([c,'Không ghi Đạt khi chưa có QA độc lập kèm bằng chứng'])
 for f in p.glob('*.png'):
  try:
   with Image.open(f) as im:
    if im.size!=(640,360):issues.append([c,'Sai kích cỡ '+f.name])
    im.verify()
  except Exception as exc:issues.append([c,'Ảnh lỗi '+str(exc)])
 if a['group'] in ('SFX','NHAC','GIONG'):
  paths=list(p.glob('*.wav'))
  if not paths:issues.append([c,'Thiếu WAV'])
  for f in paths:
   if f.stat().st_size>50_000_000:issues.append([c,'WAV quá 50 MB '+f.name])
   try:
    with wave.open(str(f),'rb') as w:
     if w.getsampwidth()!=3 or w.getframerate()!=48000 or w.getnframes()<=0:issues.append([c,'Sai PCM24 48 kHz '+f.name])
    wav_count+=1
   except Exception as exc:issues.append([c,'WAV lỗi '+str(exc)])
 if a['group'] not in ('SFX','NHAC','GIONG'):
  if not (p/(c+'.blend')).exists():issues.append([c,'Thiếu asset .blend'])
  if not (p/'preview.png').exists():issues.append([c,'Thiếu preview'])
 if a['group']=='VL' and not (p/'kiem-cau-mat-phang.png').exists():
  record['yeu_cau_con_thieu']='Chưa có ảnh thử quả cầu/mặt phẳng riêng.'
 if a['group']=='KX' and not (p/'fx-alpha.png').exists():issues.append([c,'Thiếu ảnh RGBA'])
 level=record['trang_thai'];out[c]={'loai':a['group'],'trang_thai':level,'ten':a['name'],'trang_thai_v1':a['v1'],'ref':str(st.relative_to(root)), 'bo_sung_can_xem':record.get('yeu_cau_con_thieu')}
 counts[a['group'],level]+=1
states=['Chờ QA độc lập','Cần tối ưu','Chờ điều kiện','Chưa kết xuất','Đạt','Sẵn sàng, chưa dựng']
res=dict(tong=134,co_ban_nang=sum(1 for x in out.values() if x['trang_thai'] in (*states[:2],'Đạt')),chung_nhan_V2=sum(x['trang_thai']=='Đạt' for x in out.values()),so_wav_dung_dinh_dang=wav_count,loi_ky_thuat=issues,nhom={g:{j:counts[g,j] for j in states} for g in sorted({a['group'] for a in rs})},danh_muc=out)
(folder/'doi-chieu.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
if len(sys.argv)>2:
 w=load_workbook(sys.argv[1]);s=w['Tài sản'];changed=[]
 for i in range(2,s.max_row+1):
  c=s.cell(i,1).value
  if c not in out:continue
  level=out[c]['trang_thai']
  target='Đạt' if level=='Đạt' else ('Đang làm' if level in states[:2] else None)
  if target and s.cell(i,10).value!=target and s.cell(i,10).value!='Đạt':
   old=tuple(c.value for c in s[i]);s.cell(i,10,target)
   now=tuple(c.value for c in s[i]);assert [j for j,(x,y) in enumerate(zip(old,now)) if x!=y]==[9];changed.append(c)
 w.save(sys.argv[2]);w.close()
 check=load_workbook(sys.argv[2],read_only=True);assert sum(r[8]=='Đạt' for r in list(check['Tài sản'].values)[1:])==640
 print('Excel mới thay đổi V2 ở',len(changed),'mã; giữ 640 Đạt V1.')
print({k:v for k,v in res.items() if k!='danh_muc'})
if issues:sys.exit(1)
