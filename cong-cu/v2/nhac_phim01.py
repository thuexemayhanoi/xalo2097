"""Bản phối V2 mới cho phim 01. Ba stem thật, hết sức dùng CPU; không ghép phim."""
from pathlib import Path
import json, math, sys, wave, subprocess
import numpy as np
from scipy import signal
ROOT=Path(__file__).resolve().parents[2]; SR=48000
# dur, bpm, key MIDI, motif riêng, kích thước phân đoạn, chất phối
SPECS={
 1:(40,58,38,[0,0,3,-2,0,7,5,3],10,'diesel'),
 2:(36,70,50,[0,2,8,7,5,1,8,2],12,'moc'),
 9:(60,84,40,[0,0,1,7,3,1,0,5],15,'nhap_tram'),
 14:(180,92,38,[0,7,1,3,0,8,5,2],30,'dem_ngay'),
 15:(33,118,45,[0,7,3,9,2,5,12,7],11,'may_len'),
 34:(6,62,38,[0,0,3,-2],3,'intro'),
 # 035 tương lai chỉ phối sau khi QA độc lập NHAC-001 đạt; không đổi mô-típ nguồn.
 38:(3,74,40,[0,-2,-5,-3],1.5,'nhan_nang'),
 39:(3,64,51,[0,4,11,7],1.5,'nhan_nhe')
}
def peak(y):return float(np.abs(y).max())
def db(y):return round(20*math.log10(max(peak(y),1.e-10)),3)
def write(path, y):
 with wave.open(str(path),'wb') as w:
  w.setparams((2,3,SR,0,'NONE','not compressed'))
  for j in range(0,len(y),SR*4):
   a=np.round(y[j:j+SR*4]*8388607).astype('<i4').view('uint8').reshape(-1,4)[:,:3].copy()
   w.writeframes(a.tobytes())
 with wave.open(str(path),'rb') as w:assert w.getnframes()==len(y) and w.getsampwidth()==3 and w.getframerate()==SR
def f(m):return 440*2**((m-69)/12)
def put(dst,x,at,pan):
 start=round(at*SR);x=x[:max(0,len(dst)-start)]
 a=(pan+1)*math.pi/4
 if len(x):
  dst[start:start+len(x),0]+=x*math.cos(a)
  dst[start:start+len(x),1]+=x*math.sin(a)
def env(t,length,attack,release):
 return np.minimum(np.clip(t/attack,0,1),np.clip((length-t)/release,0,1))
def synth(code,d):
 k=int(code[-3:]);seconds,bpm,key,motif,cut,flavor=SPECS[k];n=int(seconds*SR);rng=np.random.default_rng(22092097+k)
 pulse=np.zeros((n,2),np.float32); mattress=pulse.copy();lead=pulse.copy()
 def array(t):return np.arange(max(1,round(t*SR)),dtype='float64')/SR
 def hit(at,h,dur=.50,g=.20,pan=0,mode='steel'):
  tt=array(dur);base=(.28 if mode=='wood' else .61)*np.sin(2*np.pi*(h*tt+3*(1-np.exp(-tt*12))))*np.exp(-tt/(.21 if mode=='wood' else .13))
  for i,p in enumerate([2.32,4.18,7.59]):base+=.19/(1+i)*np.sin(2*np.pi*h*p*tt+i)*np.exp(-tt/(.075+i*.006))
  if mode not in ('soft','wood'):base+=.14*signal.sosfilt(signal.butter(2,[1300,6500],fs=SR,btype='bandpass',output='sos'),rng.standard_normal(len(tt)))*np.exp(-tt/.014)
  put(pulse,base*(1-np.exp(-tt/.003))*g,at,pan)
 def tone(which,at,note,length,kind,g,pan=0):
  t=array(length);hz=f(note);p=2*np.pi*t*hz
  if kind=='pad':
   y=(.49*np.sin(p)+.16*np.sin(p*1.003+.7)+.14*np.sin(p*1.998)+.07*np.sin(p*3.004+.33))*(.92+.08*np.sin(2*np.pi*.47*t))
   y*=env(t,length,.39,.6)
  elif kind=='wood':
   y=(.85*np.sin(p)+.21*np.sin(p*2.03)+.071*np.sin(p*4.19))*np.exp(-t/.42)*env(t,length,.013,.22)
  else:
   y=sum(c*np.sin(p*h+pp)*np.exp(-t*d) for c,h,d,pp in [(.63,1,.95,0),(.26,2.004,1.65,1),(.11,3.07,2.81,2),(.043,5.03,4.50,.35)])
   y*=env(t,length,.020,.23)
  put(which,y*g,at,pan)
 beat=60/bpm
 for j,at in enumerate(np.arange(0,seconds,beat)):
  u=at/seconds; note=motif[j%len(motif)]; m=j%4
  if flavor in ('diesel','dem_ngay','may_len','nhap_tram','intro','nhan_nang'):
   if m in (0,2) or flavor=='may_len':
    hit(at,46+5*(j%3),.71 if flavor=='diesel' else .41,(.245 if m==0 else .11)*(0.64+.7*u if flavor=='dem_ngay' else 1),0)
   if flavor in ('dem_ngay','nhap_tram','may_len'):
    hit(at+beat*.34,380+35*(j%5),.16,.07 if flavor!='dem_ngay' else .05+.09*u,(-1)**j*.43)
    if flavor=='may_len':hit(at+beat*.78,510,.16,.08,.42)
  else:
   if m in (0,3):hit(at+.03,183 if flavor=='moc' else 215,.25,.09,(-1)**j*.25,'wood')
  if m==0 or (seconds<7 and m==2):
   n0=key+note-5
   for off,g,pan in [(0,.165,0),(7,.085,-.37),(12,.051,.36)]:
    tone(mattress,at,n0+off,min(3.8,beat*4.2), 'pad',g*(.52+.46*u if flavor=='dem_ngay' else 1),pan)
  play=(m in (0,2,3) if flavor in ('moc','may_len','intro','nhan_nhe') else m in (0,3))
  if play:
   tone(lead,at+.036,key+note+(12 if flavor not in ('diesel','nhan_nang') else 0),min(2.8,beat*2.2),'wood' if flavor=='moc' else 'bell',.195 if m==0 else .13,(-1)**j*.28)
   if flavor in ('nhan_nhe','nhap_tram'):tone(lead,at+.16,key+note+19,.89,'bell',.061,.47)
 for z in (pulse,mattress,lead):
  firs=int(.08*SR);last=int(SR*min(.95,seconds*.19));z[:firs]*=np.linspace(0,1,firs)[:,None];z[-last:]*=np.linspace(1,0,last)[:,None]
 mix=pulse+mattress+lead
 gain=(10**(-4.1/20))/max(peak(mix),1.e-8)
 out=d/'v2';out.mkdir(parents=True,exist_ok=True)
 files=[]
 for name,z in [('nhip',pulse),('nen',mattress),('chu_de',lead),('mix',mix)]:
  y=z*gain;fn=out/f'{code}-{name}.wav';assert db(y)<=-3
  if seconds*SR*6+44<50_000_000:
   write(fn,y);files.append(dict(tep=fn.name,peak_dbfs=db(y),thoi_luong=seconds,bytes=fn.stat().st_size))
  else:
   for j,at in enumerate(range(0,seconds,30)):
    segment=y[at*SR:(at+30)*SR];p=out/f'{code}-{name}-{j+1:02}.wav';write(p,segment)
    files.append(dict(tep=p.name,offset_giay=at,peak_dbfs=db(segment),thoi_luong=len(segment)/SR,bytes=p.stat().st_size))
   if name=='mix':preview_input=out/f'{code}-mix-01.wav'
 if k==1:
  y=mix[:5*SR].copy()*gain;y[-int(.31*SR):]*=np.linspace(1,0,int(.31*SR))[:,None]
  write(out/f'{code}-dau-hieu-5s.wav',y);files.append(dict(tep=f'{code}-dau-hieu-5s.wav',peak_dbfs=db(y),thoi_luong=5))
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(out/f'{code}-mix.wav' if seconds*SR*6+44<50_000_000 else preview_input),'-lavfi','showspectrumpic=s=640x360:legend=disabled',str(out/'preview.png')],check=True)
 (out/'status.json').write_text(json.dumps(dict(ma=code,cap='V2',trang_thai='Chờ QA độc lập',nguon='Giai điệu, nhịp, nhạc cụ tổng hợp và phối khí mới của Xá Lộ 2097.',giay_phep='Bản nhạc nguyên bản của dự án, không dùng sample ngoài.',dinh_dang='WAV PCM24 48 kHz stereo',nhip_bpm=bpm,diem_cat_giay=list(np.arange(cut,seconds,cut,dtype=float)),so_stem=3,note_gioi_han='NHAC-014 tách sáu tệp 30 giây cho mỗi stem và mix; nối theo tên/offset, không lặp hay cắt fade ở ranh.' if k==14 else '',file=files),ensure_ascii=False,indent=2)+'\n')
 print('V2_MUSIC',code,seconds,db(mix*gain),flush=True)
if __name__=='__main__':
 for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
  if a['group']=='NHAC' and int(a['code'][-3:]) in SPECS and (len(sys.argv)==1 or a['code'] in sys.argv[1:]):synth(a['code'],ROOT/a['dir'])
