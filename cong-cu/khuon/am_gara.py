"""Tiếng gara V1, tổng hợp nguyên bản; WAV PCM24/48 kHz, không dùng bản ghi."""
from pathlib import Path
import sys,subprocess,json,importlib.util,math
import numpy as np
from scipy import signal
root=Path(__file__).resolve().parents[2]
src=root/'nguon-co-san/am-thanh/hsfx.py'
spec=importlib.util.spec_from_file_location("hsfx",src);hs=importlib.util.module_from_spec(spec);spec.loader.exec_module(hs)
SR=48000
def asset(code,out):
 k=int(code[-3:]); loop=k in (3,4);dur=20 if loop else (8 if k==2 else 2.5)
 n=int(SR*dur);t=np.arange(n)/SR;count=2 if loop else 3
 out.mkdir(parents=True,exist_ok=True);stats=[]
 for a in range(count):
  seed=2097+37*k+a;rng=np.random.default_rng(seed);noise=rng.standard_normal(n)
  def bp(lo,hi):return hs.filt(noise,'bandpass',[lo,hi])
  def e(pts):return np.interp(t,[i[0] for i in pts],[i[1] for i in pts])
  def tap(at,hz,beta=.075):
   u=np.maximum(0,t-at);return (t>=at)*np.sin(2*np.pi*hz*u)*np.exp(-u/beta)
  def truck(f):
   ph=2*np.pi*np.cumsum(f)/SR
   y=(.23+.77*np.clip(np.cos(ph),0,1)**8)*bp(48,700)
   return .49*np.sin(ph)+.28*np.sin(2*ph)+.13*np.sin(5*ph)+.55*y+.12*np.clip(np.cos(ph),0,1)**5*bp(850,2300)
  if k==1:
   gate=e([(0,0),(.10,0),(.14,1),(.51,.68),(.54,0),(.80,0),(.84,1),(1.34,.55),(1.47,0),(2.5,0)])
   f=(119+a*9)*(1-.17*np.exp(-np.mod(t,.72)/.055));ph=2*np.pi*np.cumsum(f)/SR
   x=gate*(.55*signal.sawtooth(ph)+.23*signal.square(ph*2.98)+.17*bp(850,3400))+.32*tap(.10,430)+.3*tap(.80,390)
  elif k==2:
   gate=e([(0,0),(.12,0),(.22,1),(.45,0),(.59,0),(.66,1),(.90,0),(1.14,0),(1.35,1),(2.75,.78),(8,.75)])
   f=e([(0,21),(.95,21),(1.14,9),(1.53,29),(2.30,16),(8,15.8+a*.45)])
   x=truck(f)*gate+.22*tap(1.14,75,.3)
  elif k==3:
   x=truck(15.5+a*.8+.30*np.sin(2*np.pi*t/4)+.12*np.sin(2*np.pi*t/1.25))
  elif k==4:
   x=truck(21+7.9*np.sin(2*np.pi*t/10-np.pi/2)+a*.6)+.11*bp(950,2800)*(.5+.5*np.sin(2*np.pi*t/10-np.pi/2))
  elif k==6:
   x=.31*truck(e([(0,24),(.56,21),(.70,12),(1.1,18),(2,19),(2.5,16)]))
   x*=e([(0,0),(.10,1),(.56,.88),(.72,.17),(.93,.86),(1.65,.55),(2.5,0)])
   x+=.77*tap(.64,181+a*12,.06)+.33*tap(.68,477,.032)
  elif k==7:
   f=e([(0,950),(1.03,550-a*28),(1.49,310),(2.5,200)])
   ph=2*np.pi*np.cumsum(f)/SR
   x=(.35*np.sin(ph)+.18*np.sin(2.25*ph)+.62*bp(540,2700))*e([(0,0),(.15,0),(.24,1),(.66,.49),(1.10,.64),(1.55,0),(2.5,0)])
  elif k==8:
   x=truck(e([(0,15.9),(1.12,14),(1.65,5),(2,1),(2.5,1)]))*e([(0,.49),(.16,1),(.80,.83),(1.38,.43),(1.69,.07),(2.1,0)])
   x+=.19*tap(1.21,95,.16)
  elif k==9:
   gate=e([(0,0),(.20,0),(.30,1),(1.22+a*.14,.9),(1.34+a*.14,.2),(1.75+a*.14,0),(2.5,0)])
   x=gate*(.58*np.sin(2*np.pi*(151+a*7)*t)+.46*np.sin(2*np.pi*(224+a*5)*t)+.16*np.sin(2*np.pi*451*t)+.08*bp(500,1400))
  elif k==28:
   x=.52*hs.door_creak(2.5,rng,pitch=.73+a*.07,intensity=.77)+.65*tap(.27,192,.12)+.38*tap(1.42,260,.11)
  elif k==29:
   x=.59*hs.door_slam(2.5,rng)+.39*tap(.83,110,.19)+.17*tap(.85,292,.10)
  else:raise ValueError(code)
  x=np.asarray(x,dtype='float64');x-=x.mean()
  if loop:
   ln=int(.14*SR);u=np.linspace(0,1,ln,endpoint=False);x[-ln:]=x[-ln:]*(1-u)+np.resize(x[:ln//4],ln)*u
   q=int(.015*SR);x[-q:]=np.linspace(x[-q],x[0],q,endpoint=False)
  else:
   ln=int(.012*SR);x[:ln]*=np.linspace(0,1,ln);x[-ln:]*=np.linspace(1,0,ln)
  x*=.695/max(1e-8,np.max(np.abs(x)))
  name=f'{code}-{a+1:02}.wav'; path=out/name
  subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','pipe:0','-c:a','pcm_s24le',str(path)],input=x.astype('<f4').tobytes(),check=True)
  stats.append(dict(ten=name,seed=seed,thoi_luong=dur,dinh_dbfs=round(20*math.log10(np.max(np.abs(x))),3),rms_dbfs=round(20*math.log10(np.sqrt(np.mean(x*x))),2),lech_noi_vong=round(float(abs(x[0]-x[-1])),7) if loop else None))
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/f'{code}-01.wav'),'-lavfi','showspectrumpic=s=640x360:legend=disabled',str(out/'preview.png')],check=True)
 (out/'metrics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':asset(sys.argv[-2],Path(sys.argv[-1]))
