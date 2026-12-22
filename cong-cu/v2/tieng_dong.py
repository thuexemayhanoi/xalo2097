"""Phối hai khoảng cách cho từng tiếng động V2 từ nguồn tổng hợp của dự án."""
import runpy,os,sys,tempfile,math,json,subprocess,wave,hashlib
from pathlib import Path
import numpy as np
from scipy import signal
ROOT=Path(__file__).resolve().parents[2]; FS=48000
CACHE=Path(tempfile.gettempdir())/'xalo2087-v2-sfx-nguon'
LOOPS={3,4,56,57,58,66,68,71,82,90,94,113,122,155}
def dtype_mono(path):
 raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-ar',str(FS),'-ac','1','-f','f32le','pipe:1'])
 return np.frombuffer(raw,dtype='<f4').astype('float64')
def db(a):return round(20*math.log10(max(float(a),1.e-10)),3)
def highlow(x,lo,hi,loop):
 sos=signal.butter(3,[lo,hi],fs=FS,btype='bandpass',output='sos')
 if loop:
  ext=np.concatenate((x[-FS//2:],x,x[:FS//2]));return signal.sosfilt(sos,ext)[FS//2:-FS//2]
 return signal.sosfilt(sos,x)
def shift(x,d,loop):
 n=round(d*FS)
 if loop:return np.roll(x,n)
 return np.concatenate([np.zeros(n),x[:-n]])
def soften(y,loop):
 n=int(FS*(.005 if loop else .016))
 s=np.linspace(0,1,n).reshape(-1,1);s=0.5-0.5*np.cos(np.pi*s)
 if loop:
  mid=(y[0]+y[-1])/2
  y[:n]=y[:n]*s+mid*(1-s); y[-n:]=y[-n:]*(1-s)+mid*s
 else:y[:n]*=s;y[-n:]*=1-s
 return y
def run(a):
 c=a['code']; k=int(c[-3:]); d=ROOT/a['dir']; out=d/'v2';out.mkdir(parents=True,exist_ok=True)
 source=sorted(d.glob(c+'-*.wav')); rebuilt=not source
 if rebuilt:
  local=CACHE/c;local.mkdir(parents=True,exist_ok=True);source=sorted(local.glob(c+'-*.wav'))
  if len(source)!=(2 if k in LOOPS else 3):
   m=runpy.run_path(str(ROOT/'cong-cu/khuon/am_gara.py'));m['asset'](c,local)
   source=sorted(local.glob(c+'-*.wav'))
 loop=k in LOOPS; expect_d=20 if loop else 8 if k==2 else 2.5
 assert len(source)==(2 if loop else 3),(c,len(source))
 variants=[]
 for j,src in enumerate(source,1):
  m=dtype_mono(src);assert m.size==FS*expect_d,(c,src,m.size);m-=m.mean()
  cat='May' if k<28 else 'Moi_truong' if k in (82,90,94,122,155) else 'Dung_cu'
  near=highlow(m,27 if cat=='May' else 38,14000 if cat=='Moi_truong' else 11200,loop)
  far=highlow(m,42 if cat=='May' else 110,2100 if cat=='May' else 2900 if cat=='Moi_truong' else 2500,loop)
  body=highlow(m,55,670,loop)
  nL=near*.85+shift(near,.012,loop)*.075+shift(body,.034,loop)*.21
  nR=near*.85+shift(near,.016,loop)*.088+shift(body,.028,loop)*.17
  fL=far*.57+shift(far,.033,loop)*.22+shift(far,.074,loop)*.110+shift(body,.13,loop)*.16
  fR=far*.55+shift(far,.041,loop)*.24+shift(far,.089,loop)*.108+shift(body,.15,loop)*.15
  for distance,x in [('gan',np.stack([nL,nR],axis=-1)),('xa',np.stack([fL,fR],axis=-1))]:
   x=soften(x,loop)
   peak=np.abs(x).max();wanted=10**((-4.0 if distance=='gan' else -12.0)/20);assert peak>.000005
   x=x*(wanted/peak)
   path=out/f'{c}-{j:02}-{distance}.wav'
   with wave.open(str(path),'wb') as wf:
    wf.setnchannels(2);wf.setsampwidth(3);wf.setframerate(FS)
    zz=np.round(x*8388607).astype('<i4').view('uint8').reshape(-1,4)[:,:3].copy()
    wf.writeframes(zz.tobytes())
   with wave.open(str(path),'rb') as wf:
    assert (wf.getnchannels(),wf.getsampwidth(),wf.getframerate(),wf.getnframes())==(2,3,FS,FS*expect_d)
   jump=float(np.max(np.abs(x[0]-x[-1])))
   assert np.isfinite(x).all() and (not loop or jump<.000003) and db(np.abs(x).max())<=-3
   variants.append(dict(tep=path.name,vi_tri=distance,thoi_luong_giay=expect_d,peak_dbfs=db(np.abs(x).max()),rms_dbfs=db(np.sqrt(np.mean(x*x))),noi_vong_chenh=round(jump,8) if loop else None,bytes=path.stat().st_size))
 if os.getenv("XALO_SFX_SPECTRA","1")=="1":
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(out/f'{c}-01-gan.wav'),'-lavfi','showspectrumpic=s=640x360:legend=disabled',str(out/'preview.png')],check=True)
 (out/'status.json').write_text(json.dumps(dict(ma=c,cap='V2',trang_thai='Chờ QA độc lập',nguon='Tổng hợp của dự án; '+('tái kết xuất từ am_gara.py có sẵn, không thay V1' if rebuilt else 'phối từ WAV V1'),giay_phep='Âm thanh tự tổng hợp, không chứa bản thu bên ngoài.',dinh_dang='WAV stereo PCM24 48 kHz',so_bien_the_goc=len(source),kiem_noi_vong=loop,tep=variants),ensure_ascii=False,indent=2)+'\n')
 print('V2_SFX',c,len(variants),'regenerated' if rebuilt else 'original',flush=True)
if __name__=='__main__':
 req=set(sys.argv[1:])
 for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
  if a['group']=='SFX' and (not req or a['code'] in req):run(a)
