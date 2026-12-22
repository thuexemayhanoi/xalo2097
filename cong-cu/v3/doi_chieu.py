"""Đối chiếu 22 dòng V3 của phim 01; chỉ cập nhật cột V3 trên bản sao Excel."""
import argparse, collections, hashlib, json, re, wave
from pathlib import Path
from openpyxl import load_workbook
from PIL import Image
P=Path(__file__).resolve().parents[2]
D=P/'bao-cao/v3-phim-01'
A=json.loads((P/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']
p=argparse.ArgumentParser()
p.add_argument('workbook');p.add_argument('--excel-out')
opts=p.parse_args()
mat={r['code']:r for r in A}
w=load_workbook(opts.workbook)
s=w['Tài sản'];v3rows={}
for i in range(2,s.max_row+1):
 c=s.cell(i,1).value;v=s.cell(i,11).value
 if c in mat and v!='Không cần': v3rows[c]=(i,v,s.cell(i,16).value)
assert len(v3rows)==22
qafile=D/'qa-doc-lap.json'
qa=json.loads(qafile.read_text()) if qafile.is_file() else {'v3':{}}
errs=[];out={};count=collections.Counter()
for c,(i,old,dep) in v3rows.items():
 d=P/mat[c]['dir']/'v3'
 which=mat[c]['group'];assessment=qa.get('v3',{}).get(c,{})
 o={'ma':c,'ten':mat[c]['name'],'nhom':which,'phu_thuoc':dep,'files':[],'qa':assessment}
 status=d/'status.json'
 if not status.exists():
  o['trang_thai']='Chờ điều kiện' if dep else 'Chưa có đủ kết xuất'
  out[c]=o;count[o['trang_thai']]+=1
  continue
 tech=json.loads(status.read_text())
 fp=[f for f in sorted(d.rglob('*')) if f.is_file() and f.suffix not in ['.pyc','.blend1']]
 for f in fp:
  ext=f.suffix.lower()
  if ext in ('.mp4','.mkv','.avi','.mov','.webm'):errs.append([c,'Có clip ngoài phạm vi: '+f.name])
  if f.stat().st_size>=50_000_000:errs.append([c,'Tệp >=50 MB: '+f.name])
  if ext in ('.png','.jpg'):
   try:
    with Image.open(f) as im: im.verify()
   except Exception as e:errs.append([c,'Ảnh không mở được: '+str(e)])
  if ext=='.wav':
   try:
    with wave.open(str(f),'rb') as a:
     if a.getframerate()!=48000 or a.getsampwidth()!=3 or not a.getnframes():errs.append([c,'Không phải WAV PCM24 48 kHz: '+f.name])
   except Exception as e:errs.append([c,'WAV lỗi: '+str(e)])
  o['files'].append({'ten':str(f.relative_to(d)),'byte':f.stat().st_size})
 if which in ('SFX','NHAC','GIONG') and not any(f.suffix=='.wav' for f in fp):errs.append([c,'Thiếu WAV'])
 if which not in ('SFX','NHAC','GIONG') and not any(f.suffix=='.blend' for f in fp):errs.append([c,'Thiếu dự án Blender'])
 if str(tech.get('trang_thai','')).strip()=='Đạt' and not assessment.get('certified'):errs.append([c,'Tự ghi Đạt khi chưa có đánh giá độc lập'])
 o['trang_thai']= 'Xung đột tiêu chuẩn, đã có bản thử' if which=='SFX' else ('Đạt' if assessment.get('certified') and assessment.get('score',0)>=92 else 'Bản thử chưa đạt hoặc chưa đủ bằng chứng QA')
 if dep:errs.append([c,'Không được đưa vào bước này trước khi mã phụ thuộc đạt'])
 if opts.excel_out and old not in ('Đạt','Đang làm'):
  before=tuple(x.value for x in s[i]);s.cell(i,11,'Đang làm');assert [j for j,(x,y) in enumerate(zip(before,[x.value for x in s[i]])) if x!=y]==[10]
 out[c]=o;count[o['trang_thai']]+=1
(D/'doi-chieu.json').write_text(json.dumps(dict(pham_vi_22=len(out),dem=dict(count),loi_ky_thuat=errs,ma=out,khong_dung_phim=True),ensure_ascii=False,indent=2)+'\n')
if opts.excel_out:
 w.save(opts.excel_out)
 check=load_workbook(opts.excel_out,read_only=True);cs=list(check['Tài sản'].values)[1:]
 assert sum(r[8]=='Đạt' for r in cs)==640
print(dict(count));print('Lỗi kỹ thuật:',errs)
raise SystemExit(bool(errs))
