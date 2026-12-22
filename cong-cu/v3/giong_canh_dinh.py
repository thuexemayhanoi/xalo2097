"""Mười câu lẻ cho Khải trong cảnh cao trào; không tạo video/nhạc nền."""
import json, math, os, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
from scipy import signal
ROOT=Path(__file__).resolve().parents[2]
SR=48000
# Cung, hướng diễn, văn bản, tốc độ, bán âm, mức RMS mục tiêu.
LINES=[
 ('điềm tĩnh','Giữ hơi thấp. Nhắc để người bên cạnh nghe, không ra lệnh.',
  'Giữ đèn ở đây. Đừng soi vào mắt tôi.',.91,-.25,-23.0),
 ('điềm tĩnh','Nói như nghe bằng tay; đừng nhấn từ cuối.',
  'Đặt tay lên vỏ máy. Nghe nhịp của nó.',.94,-.13,-22.8),
 ('căng thẳng','Nghe thấy dấu hiệu lạ. Dừng sau câu đầu, vế sau ngắn và gọn.',
  'Khoan. Kim dầu chưa nhúc nhích.',1.01,.14,-21.6),
 ('căng thẳng','Một cảnh báo bật ra; không hét, phụ âm đầu rõ.',
  'Lùi lại. Trâu Sắt sắp rung mạnh.',1.04,.20,-20.9),
 ('quyết đoán','Từ chối sự do dự, nhấn hành động vừa đủ.',
  'Mở cửa xưởng. Tôi đưa Trâu Sắt ra.',.98,-.03,-20.3),
 ('quyết đoán','Rõ hai mệnh đề, ngắn và chắc.',
  'Giữ lối trống. Khi đèn vàng lên, đi theo tôi.',1.00,.03,-20.5),
 ('mệt mỏi','Nói thấp, chừa một nhịp nghỉ trước khi nói tiếp.',
  'Tôi mệt. Nhưng tay tôi vẫn còn vững.',.88,-.43,-24.2),
 ('mệt mỏi','Giọng kể sát tai, không uỷ mị, hạ âm cuối.',
  'Thành Phố Số Chín yên lặng. Tôi nghe rõ từng tiếng máy.',.90,-.39,-23.9),
 ('nhẹ nhõm','Kìm nhẹ tiếng cười trong giọng; chưa ăn mừng.',
  'Nghe này. Nó đã nổ đều rồi.',.94,.23,-22.6),
 ('nhẹ nhõm','Nói với cái xe, âm đầu ấm, hạ câu cuối chậm.',
  'Tốt rồi, Trâu Sắt. Mình về nhà.',.93,.17,-22.8),
]
def db(v): return round(20*math.log10(max(v,1e-10)),3)
def read(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-ar',str(SR),'-ac','1','-f','f32le','pipe:1']),dtype='<f4').astype(np.float64)
def smooth(y,j=144): return signal.convolve(y,np.ones(j)/j,mode='same')
def pcm24(path,y):
    with wave.open(str(path),'wb') as w:
        w.setparams((1,3,SR,0,'NONE','not compressed'))
        w.writeframes(np.round(y*8388607).astype('<i4').view('uint8').reshape(-1,4)[:,:3].copy().tobytes())
    with wave.open(str(path)) as w: assert (w.getsampwidth(),w.getframerate(),w.getnframes(),w.getnchannels())==(3,SR,len(y),1)
def run():
    from vieneu import Vieneu
    a=next(a for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets'] if a['code']=='GIONG-001')
    d=ROOT/a['dir']/'v3'; d.mkdir(exist_ok=True)
    engine=Vieneu(); key='Thiện Minh'; samples=[]; last=[]
    for j,(em,style,line,speed,pitch,target) in enumerate(LINES,1):
        with tempfile.TemporaryDirectory() as temp:
            raw=Path(temp)/'raw.wav'; fx=Path(temp)/'fx.wav'
            engine.save(engine.infer(line,voice=key),str(raw))
            factor=2**(pitch/12)
            low=8350 if em=='mệt mỏi' else 11500
            presence=1.6 if em in ('căng thẳng','quyết đoán') else .7
            chain=f'aresample={SR},asetrate={round(SR*factor)},aresample={SR},atempo={speed/factor:.6f},highpass=f=72,lowpass=f={low},equalizer=f=2350:t=q:w=1.12:g={presence}'
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(raw),'-af',chain,'-c:a','pcm_s24le',str(fx)],check=True)
            x=read(fx)
        power=np.sqrt(np.maximum(smooth(x*x,512),0)); active=np.flatnonzero(power>max(.0015,float(np.max(power))*.055)); assert len(active)>3500
        x=x[max(0,active[0]-int(.07*SR)):min(len(x),active[-1]+int(.13*SR))]
        # Nén nhẹ âm bật; không noise gate, không xóa hơi tự nhiên.
        x=np.tanh(x/(max(np.max(np.abs(x)),1e-6)*1.38))*max(np.max(np.abs(x)),1e-6)*1.38
        t=np.linspace(0.,1.,len(x))
        contour=({1:(.96,1.00,.92),2:(.96,1.02,.90),3:(.98,.98,1.07),4:(1.08,.99,.96),5:(.92,1.12,.95),6:(.95,1.08,.94),7:(.91,.99,.90),8:(.95,1.03,.94),9:(.91,1.07,1.01),10:(.92,1.02,.89)})[j]
        x*=np.interp(t,[0,.43,1.],contour)
        fade=np.sin(np.linspace(0,np.pi/2,int(.013*SR)))**2; x[:len(fade)]*=fade; x[-len(fade):]*=fade[::-1]
        active=x[np.abs(x)>.01*np.max(np.abs(x))]; rms=float(np.sqrt(np.mean(active*active)))
        true=float(np.max(np.abs(signal.resample_poly(x,4,1))))
        x*=min(10**(target/20)/rms,10**(-3.95/20)/true)
        x=np.pad(x,(int(.080*SR),int(.15*SR)))
        p=d/f'GIONG-001-{j:02}.wav'; pcm24(p,x)
        measured=read(p); assert db(np.max(np.abs(measured))) <= -3
        tp=db(np.max(np.abs(signal.resample_poly(measured,4,1))))
        samples.append(dict(tep=p.name,cau=line,cung=em,chi_dao=style,tempo=speed,pitch_semitone=pitch,do_dai_giay=round(len(x)/SR,3),dinh_dbfs=db(np.max(np.abs(measured))),true_peak_4x_dbtp=tp,giay_chan=len(x)/SR))
        last += [x,np.zeros(int(.31*SR))]
        print('V3_VOICE',j,round(len(x)/SR,3),tp,flush=True)
    reel=d/'GIONG-001-nghe-10-cau.wav'; pcm24(reel,np.concatenate(last[:-1]))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(reel),'-lavfi','showspectrumpic=s=640x360:legend=disabled',str(d/'preview.png')],check=True)
    license='VieNeu-TTS v3 Turbo và preset Thiện Minh: Apache-2.0, Phạm Nguyễn Ngọc Bảo. Xem nguon-co-san/nguoi-va-giong/voice_director/LICENSES.md. Không clone, không bản thu người thật, không phát tán weights.'
    (d/'voice.json').write_text(json.dumps(dict(ma='GIONG-001',nhan_vat='Khải',preset=key,engine='vieneu 3.8.7 / VieNeu-TTS v3 Turbo',giay_phep=license,cam_xuc=sorted({l[0] for l in LINES}),canh='Gara hư cấu, từ nghe máy đến nhẹ nhõm; chỉ 10 câu thoại lẻ, không ghép phim',samples=samples),ensure_ascii=False,indent=2)+'\n')
    (d/'status.json').write_text(json.dumps(dict(ma='GIONG-001',cap='V3',trang_thai='Chờ QA độc lập',nguon='Thoại tự viết cho Xá Lộ 2097, tái dùng preset trong thư viện dự án.',giay_phep=license,dinh_dang='PCM24 48 kHz mono',so_cau=len(samples),so_cam_xuc=5,dinh_cao_nhat_dbtp=max(s['true_peak_4x_dbtp'] for s in samples),ghi_chu='Chưa xác nhận nghệ thuật và phát âm; người chấm cần nghe từng câu, nhất là Trâu Sắt và Thành Phố Số Chín.',mau_nghe=reel.name,bang_thoai='voice.json'),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':run()
