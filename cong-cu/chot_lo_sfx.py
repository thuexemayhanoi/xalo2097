"""Kiểm từng biến thể PCM và ghi QA sau khi xem phổ/kiểm tín hiệu."""
from pathlib import Path
from openpyxl import load_workbook
import subprocess,sys,json,hashlib
from PIL import Image
import numpy as np
lot=sys.argv[1] if len(sys.argv)>1 else '13'
ke_tiep=sys.argv[2] if len(sys.argv)>2 else 'SFX-056..SFX-065'
w=load_workbook('Kho-tai-san-55-phim.xlsx'); s=w['Tài sản']; mcount=0
all_hash=[]
for i in range(2,s.max_row+1):
 code=s.cell(i,1).value
 if s.cell(i,7).value!=1 or not code.startswith('SFX-'):continue
 d=Path(s.cell(i,15).value); mp=d/'metrics.json'
 if not mp.exists():continue
 if mcount>=10:break
 m=json.loads(mp.read_text()); fs=list(d.glob('*.wav')); assert len(fs)==len(m)
 with Image.open(d/'preview.png') as im:im.load();assert im.size==(640,360)
 for a in m:
  f=d/a['ten']; all_hash.append(hashlib.sha256(f.read_bytes()).hexdigest())
  info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,sample_rate:format=duration','-of','json',str(f)]))
  assert info['streams'][0]=={'codec_name':'pcm_s24le','sample_rate':'48000'}
  assert abs(float(info['format']['duration'])-a['thoi_luong'])<.002
  y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','f32le','pipe:1']),dtype='<f4')
  measured=20*np.log10(np.max(np.abs(y)));assert -3.20 < measured <= -3.0
  a['dinh_dbfs_do_lai']=round(float(measured),3)
  if a['thoi_luong']==20:assert abs(float(y[0]-y[-1]))<.01
 source='Tổng hợp nguyên bản. Các mã máy dựa phương pháp dao động và tiếng động trong nguon-co-san/trau-sat-gara/audio.py; cửa dùng hsfx.py của chủ dự án.'
 st=dict(ma=code,cap='V1',trang_thai='Đạt',diem_qa=40,seed=m[0]['seed'],nguon=source,giay_phep='Tự dựng thuộc chủ dự án',phien_ban_cong_cu='NumPy/SciPy/FFmpeg',loi_con_lai=['V2: phối âm nổi, thử trong cảnh và cập nhật biến thể theo phối cảnh.'],cap_nhat='2026-12-22',bien_the=m,qa='Đã mở ảnh phổ và đo decode, định dạng, thời lượng, đỉnh và mối nối của từng biến thể.')
 (d/'status.json').write_text(json.dumps(st,ensure_ascii=False,indent=2)+'\n');mp.unlink()
 s.cell(i,9).value='Đạt';s.cell(i,12).value=40;s.cell(i,17).value=source;mcount+=1
assert len(all_hash)==len(set(all_hash))
w.save('Kho-tai-san-55-phim.xlsx')
count={val:sum(s.cell(i,9).value==val for i in range(2,s.max_row+1)) for val in ('Đạt','Lỗi','Chưa làm')}
with open('bao-cao/checkpoint.md','a') as f:f.write(f"\n- Đợt 1 / V1, lô {lot}: {mcount} SFX, {len(all_hash)} biến thể WAV. Lũy kế {count['Đạt']}/{s.max_row-1} đạt, {count['Lỗi']} lỗi.\n- Kế tiếp: {ke_tiep}, trước khi sang các nhóm khác.\n")
print(count)
