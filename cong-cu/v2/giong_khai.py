"""GIONG-001: kiểm giọng Khải theo 5 cung sắc, 10 câu nguyên bản; không dùng giọng người thật làm mẫu."""
import json,sys,wave,subprocess,tempfile,math,os
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
# (mã cảm xúc, câu, tốc độ tương đối, bán âm lên/xuống, độ lợi dB)
LINES=[
 ('dien_tinh','Đừng tắt đèn. Để tôi xem lại hộp cầu chì.',.96,-.22,0),
 ('dien_tinh','Đặt cờ lê xuống bàn, ngay cạnh tấm thép.',.97,-.22,0),
 ('cang_thang','Khoan đã. Kim đồng hồ đang chạy ngược.',1.08,.17,.4),
 ('cang_thang','Lùi lại! Đừng chạm vào sợi dây ấy.',1.09,.24,.4),
 ('quyet_doan','Khóa cửa gara. Tôi sẽ đưa Trâu Sắt ra ngoài.',1.02,-.13,1),
 ('quyet_doan','Còn bảy ngày. Chúng ta bắt đầu ngay bây giờ.',1.035,-.13,1),
 ('met_moi','Tôi chưa ngủ. Chỉ cần ngồi yên một lát thôi.',.90,-.42,-1.1),
 ('met_moi','Buổi sáng ở Thành Phố Số Chín từng yên tĩnh hơn thế này.',.89,-.39,-1.0),
 ('nhe_nhom','Nổ rồi. Tôi nghe thấy nó chạy đều.',.99,.27,.12),
 ('nhe_nhom','Tốt rồi, Trâu Sắt. Mình còn đi được.',.98,.30,.14),
]
def read_x(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar','48000','-ac','1','-f','f32le','pipe:1']),dtype='<f4').copy()
def rms(x):return float(np.sqrt(np.mean(x.astype('float64')**2)))
def db(v):return round(20*math.log10(max(v,1e-10)),3)
def run():
 from vieneu import Vieneu
 a=next(a for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets'] if a['code']=='GIONG-001')
 d=ROOT/a['dir']/'v2';d.mkdir(parents=True,exist_ok=True)
 t=Vieneu(); key='Thiện Minh';samples=[]
 for j,(em,line,speed,pitch,gain) in enumerate(LINES,1):
  with tempfile.TemporaryDirectory() as q:
   raw=Path(q)/'raw.wav'; fx=Path(q)/'fx.wav'
   y=t.infer(line,voice=key);t.save(y,str(raw))
   p=2**(pitch/12)
   cmd=f'aresample=48000,asetrate={round(48000*p)},aresample=48000,atempo={speed/p:.6f},highpass=f=70'
   if em=='met_moi':cmd+=',lowpass=f=7800'
   subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-filter:a',cmd,'-c:a','pcm_s24le',str(fx)],check=True)
   y=read_x(fx)
  activity=np.flatnonzero(np.abs(y)>max(.004,np.abs(y).max()*.03))
  assert len(activity)>900
  y=y[max(0,activity[0]-4800):min(len(y),activity[-1]+8160)]
  y=np.pad(y,(int(.09*48000),int(.16*48000)))
  vol=min(10**((-21+gain)/20)/max(rms(y),1e-6),10**(-3.75/20)/max(float(np.abs(y).max()),1e-6))
  y*=vol; p=d/f'GIONG-001-{j:02}.wav'
  with wave.open(str(p),'wb') as wf:
   wf.setparams((1,3,48000,0,'NONE','not compressed'));wf.writeframes(np.round(y*8388607).astype('<i4').view('uint8').reshape(-1,4)[:,:3].copy().tobytes())
  assert db(float(np.max(np.abs(y))))<=-3
  samples.append(dict(tep=p.name,cau=line,cam_xuc=em,tempo=speed,pitch_semitone=pitch,them_db=gain,giay=round(len(y)/48000,3),peak_dbfs=db(float(np.abs(y).max())),rms_dbfs=db(rms(y))))
  print('V2_VOICE',j,samples[-1]['giay'],flush=True)
 (d/'voice.json').write_text(json.dumps(dict(id='GIONG-001',nhan_vat='Khải',preset=key,engine='VieNeu-TTS v3 Turbo',cam_xuc=sorted({l[0] for l in LINES}),beat='Tốc độ, cao độ nhẹ và cách ngắt theo câu. Không gắn khung hình.',samples=samples),ensure_ascii=False,indent=2)+'\n')
 (d/'status.json').write_text(json.dumps(dict(ma='GIONG-001',cap='V2',trang_thai='Chờ QA độc lập',so_cau=len(samples),so_cam_xuc=len({l[0] for l in LINES}),nguon='Kịch thoại tự viết cho dự án, preset tổng hợp Thiện Minh.',giay_phep='VieNeu-TTS v3 Turbo Apache-2.0 theo danh mục voice_director; không clone giọng hoặc dùng bản thu ngoài.',ghi_chu='Đã soát thông số âm lượng và định dạng. Cần đối chiếu phát âm thực tế, nhất là Trâu Sắt và tên thành phố.'),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':run()
