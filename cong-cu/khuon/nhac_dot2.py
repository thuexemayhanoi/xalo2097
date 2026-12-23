"""Seven original V1 synthetic cues; no recordings or external music inputs."""
from pathlib import Path
import math,sys,subprocess,runpy,json
import numpy as np
root=Path(__file__).resolve().parents[2]
hm=runpy.run_path(str(root/'nguon-co-san/am-thanh/hmusic.py')); SR=48000
params={
 12:(28.,'drone','A',59,.17,[45,52,57,55,62,60,57,52]),
 33:(24.,'folk_lament','G',64,.10,[55,62,59,64,62,57,59,55]),
 11:(25.,'drone','A',73,.13,[45,45,52,50,55,47,52,45]),
 40:(4.,'granular','F',56,.10,[65,62,60,57]),
 42:(26.0, 'folk_lament', 'D', 71, 0.21, [50, 57, 62, 55, 65, 62, 59, 57]),

 18:(24.0, 'pulse', 'F', 138, 0.25, [41, 48, 53, 46, 48, 55, 49, 46]),
 19:(24.0, 'tension_bed', 'E', 58, 0.2, [40, 52, 43, 38]),
 21:(26.0, 'granular', 'C', 71, 0.14, [60, 62, 67, 69, 72, 76]),
 22:(26.0, 'drone', 'G', 78, 0.13, [55, 58, 63, 57, 62, 53, 60, 56]),
 23:(22.0, 'folk_lament', 'A', 53, 0.0, [57, 60, 55, 62, 57, 52, 55]),
 24:(27.0, 'folk_lament', 'F', 63, 0.2, [53, 57, 60, 65, 69, 67, 65, 60]),
 25:(24.0, 'musicbox', 'G', 95, 0.17, [67, 71, 74, 76, 79, 78, 74, 72]),
 30:(28.0, 'drone', 'D', 48, 0.19, [50, 57, 62, 65, 69, 62]),
 31:(23.0, 'pulse', 'B', 155, 0.25, [47, 47, 54, 50, 57, 54, 59, 50]),
 41:(26.0, 'pulse', 'C', 100, 0.19, [36, 36, 43, 39, 36, 46, 41, 38]),

 4:(25.,'folk_lament','G',64,.15,[55,62,57,59,62,64,62,55]),
 6:(21.,'musicbox','C',126,.18,[72,76,79,74,77,84,79,76]),
 8:(27.,'pulse','D',105,.25,[50,57,55,59,57,62,64,62]),
 16:(20.,'pulse','F',124,.30,[41,48,53,48,55,57,60,53]),
 26:(28.,'tension_bed','E',132,.29,[40,47,43,55,52,47,59,55]),
 27:(26.,'folk_lament','A',77,.18,[57,64,69,72,67,64,60,57]),
 32:(24.,'pulse','G',92,.22,[43,43,50,47,45,43,50,55]),
 36:(29.,'tension_bed','D',66,.22,[38,38,41,36,38,45,43,41,50,53,55,48]),

 3:(27.,'granular','A',65,.20,[69,72,76,71,69,67,64,67]),
 7:(25.,'pulse','D',80,.29,[]),
 10:(28.,'tension_bed','E',52,.16,[76,83,88,81]),
 17:(26.,'pulse','F',144,.39,[41,41,44,46,48,46]),
 20:(24.,'silence_room','A',95,.17,[45,57,52,58,45]),
 28:(23.,'musicbox','G',108,.20,[67,71,74,72,69,66,62]),
 29:(28.,'drone','C',43,.13,[60,67,62,65,60]),
}
def run(*argv):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,argv)],check=True)
def hz(m):return 440*2**((m-69)/12)
def make(code,out):
 k=int(code[-3:]);d,typ,key,bpm,weight,notes=params[k];n=int(d*SR);t=np.arange(n)/SR;out=Path(out)
 seed=2097+k*67
 base=hm['render'](dict(type=typ,key=key,bpm=bpm,dur=d,seed=seed,intensity=.43,scale='major' if k==28 else 'minor',peak_db=-7))
 y=np.mean(base,axis=1).astype(float)*weight
 y+=.025*hm['sine'](hz(33 if k==3 else 39 if k==17 else 36),d)
 def add(at,kn,dur,vel,inst='soft'):
  start=int(at*SR); n0=min(int(dur*SR),n-start)
  if n0<=0:return
  u=np.arange(n0)/SR;f=hz(kn);a=min(.44,dur*.17); tail=min(.9,dur*.48)
  env=np.minimum(np.minimum(np.clip(u/a,0,1),np.clip((dur-u)/tail,0,1)),1)*np.exp(-u/dur)
  if inst=='soft':a0=np.sin(math.tau*(f*u+.024*np.sin(2*u)))+.23*np.sin(math.tau*(f*2.002*u+.012*np.sin(2.5*u)))
  elif inst=='tick':a0=np.sin(math.tau*f*u)+.21*np.sin(math.tau*f*2.7*u);env*=np.exp(-u/.11)
  else:a0=np.sin(math.tau*f*u)+.44*np.sin(math.tau*f*2*u)+.17*np.sin(math.tau*f*3*u)
  v=a0*env*vel;y[start:start+n0]+=v
  j=int(.17*SR); ln=min(n0,n-start-j)
  if ln>0:y[start+j:start+j+ln]+=.17*v[:ln]
 if k==3:
  for i,m in enumerate(notes):add(1.4+i*2.8,m,3.2,.17 if i%3==0 else .113)
 elif k==7:
  for i in range(32):add(.55+i*.75,38,.30,.13 if i%4 else .25,'tick')
 elif k==10:
  for i,m in enumerate(notes):add(2.6+i*6.2,m,4.9,.105);add(2.95+i*6.2,m-12,4.2,.062)
 elif k==17:
  for i in range(59):
   j=int(i>=20)+int(i>=43);vel=[.10,.13,.20][j]; a=.22+i*60/bpm
   add(a,notes[i%len(notes)],.34,vel,'drive')
   if j>=1:add(a+.18,notes[i%len(notes)]+12,.18,vel*.55,'tick')
   if j>=2:add(a+.10,27,.22,.27,'drive')
  y*=np.interp(t,[0,8,9,18,19,25,26],[.45,.45,.72,.72,1,1,.80])
 elif k==20:
  for i,at in enumerate([1,2,3.65,6.55,8.3,12.7,13.55,15.6,17.2,21.6]):add(at,notes[i%len(notes)],.52,.125 if i not in (3,8) else .071,'tick')
  y*=np.interp(t,[0,3,4.7,5.7,8.3,9.8,11.2,15,17,18.4,20,23,24],[.38,.92,.12,.21,.91,.10,.36,.83,.78,.09,.28,.57,0])
 elif k==28:
  for i in range(24):
   bt=60/bpm;a=.72+i*bt*1.5+(.045 if i%2 else 0);m=notes[(i+(1 if i>=12 else 0))%len(notes)]
   add(a,m,.57,.14,'tick')
   if i%3==0:add(a+.15,m-12,.31,.099,'tick')
 elif k==29:
  for i,at in enumerate([2.1,7.7,13.9,19.1,25.3]):add(at,notes[i],2.7,.15 if i==0 else .09)
 if k in (4,6,8,16,26,27,32,36):
  # Written-from-scratch notes only; NHAC-036 cites the accepted NHAC-001 eight-note motif.
  y-=.025*hm['sine'](hz(36),d)
  for i in range(round(d*bpm/60)-1):
   at=.68+i*60/bpm
   if k in (4,36) and i%2:continue
   if k==6:at+=.051*(i%2)
   m=notes[(i if k not in (4,36) else i//2)%len(notes)]
   length={4:1.35,6:.39,8:.66,16:.52,26:.58,27:1.04,32:.59,36:1.37}[k]
   gain=.16 if k in (8,16,26) else .123
   if k==27:gain*=max(.30,1-.65*at/d)
   if k==16:gain*=.34+.66*min(at/11,1)
   add(at,m,length,gain,'drive' if k in (8,16,26) else 'tick' if k in (6,32) else 'soft')
   if k in (8,16,26,32) and i%4 in (0,2):add(at+.10,m-12,.54,gain*.73,'drive')
   if k in (26,36) and i%6==0:add(at+.22,m+12,.84,gain*.70,'soft')
  if k==27:y*=np.interp(t,[0,10,17,d],[.74,1,.66,.24])
  if k==16:y*=np.interp(t,[0,5,8,14,d],[.28,.49,.72,1,.47])
 if k in (18,19,21,22,23,24,25,30,31,41):
  if k in (18,31,41):
   for i in range(round((d-.8)*bpm/60)):
    at=.4+i*60/bpm;n0=notes[i%len(notes)]
    add(at,n0,.35 if k!=41 else .67,.22 if i%4==0 else .125,'drive')
    if k==18 and i%2:add(at+.17,n0+19,.17,.087,'tick')
    if k==31 and i%3==0:add(at+.16,n0+12,.24,.127,'drive')
    if k==41:
     add(at+.08,29+(i%2),.32,.17 if i%4==0 else .078,'drive')
     if i%8 in (2,6):add(at+.17,n0-5,1.05,.106,'soft')
   if k==31:y*=np.interp(t,[0,5,10,16,20,d],[.39,.56,.70,.95,1,.05])
  elif k==19:
   for i,a in enumerate((1.7,6.4,13.9,19.7)):add(a,notes[i],3.38,.155,'soft')
  elif k==21:
   for i,n0 in enumerate(notes):
    at=1.55+i*3.62
    add(at,n0,2.26,.08+.020*i,'soft')
    if i>=2:add(at+.38,n0+12,1.63,.062+.009*i,'tick')
   y*=np.interp(t,[0,6,11,19,24,d],[.32,.43,.73,.96,1,.31])
  elif k==22:
   for i in range(12):
    at=1.03+i*1.86;n0=notes[i%len(notes)]
    add(at,n0,1.30,.14,'soft')
    add(at+.64,(64,57,66,62,59,60)[i%6],.64,.13,'tick')
  elif k==23:
   y*=0
   for i,n0 in enumerate(notes):add(1.65+i*2.52,n0,1.78 if i<5 else 2.82,.134,'soft')
  elif k==24:
   for i,n0 in enumerate(notes):
    at=1.36+i*2.8
    add(at,n0,2.58,.093+.011*i,'soft')
    if i>=3:add(at+.57,n0-12,2.76,.078+.011*i)
   y*=np.interp(t,[0,6,13,21,25,d],[.40,.53,.71,.95,1,.37])
  elif k==25:
   for i in range(32):
    at=1+i*.66;n0=notes[i%len(notes)]
    add(at,n0,.46,.152,'tick')
    if i%4==2:add(at-.10,n0-12,.69,.091,'soft')
  elif k==30:
   for i,n0 in enumerate(notes):
    at=1.8+i*4.08
    add(at,n0,4.81,.13,'soft')
    if i: add(at+.56,n0-12,4.0,.10,'soft')
 if k==42:
  for i,n0 in enumerate(notes):
   at=1.20+i*2.78
   add(at,n0,2.45,.16 if i%2==0 else .10,'soft')
   add(at+.27,n0-12,2.90,.12,'drive')
   if i in (1,3,6):add(at+.79,n0+7,1.69,.10,'soft')
 if k==11:
  gen=np.random.default_rng(9211)
  for j in range(30):
   at=.67+j*.762+(.042 if j%2 else 0);z=int(SR*at);m=min(n-z,int(.27*SR))
   if m<1:continue
   u=np.arange(m)/SR
   hit=np.sin(math.tau*(86*u-92*u*u))*np.exp(-u/.090)
   x=gen.standard_normal(m)*np.exp(-u/.028)*.13
   y[z:z+m]+=(hit+x)*(.29 if j%4==0 else .176)
   if j%3==1:add(at+.136,notes[j%len(notes)],.56,.093,'soft')
   if j%8==6:add(at+.27,notes[j%len(notes)]+12,.37,.057,'tick')
 if k==40:
  for i,m in enumerate(notes):add(.13+i*.68,m,1.08,.19 if i==0 else .106,'soft')
  tt=np.minimum(d-.0001,np.maximum(0,t+.009*np.sin(math.tau*t*2.3)))
  y=np.interp(tt,t,y)
 if k in (12,33):
  for i,nn in enumerate(notes):
   at=1.12+i*(3.15 if k==12 else 2.49)
   add(at,nn,3.81 if k==12 else 2.07,.123,'soft')
   if i%2==1:add(at+.44,nn-12,3.1 if k==12 else 1.6,.092,'soft')
   if k==12 and i in (3,6):add(at+.68,nn+9,2.41,.083,'soft')
  if k==12:y*=(.80+.19*np.sin(t*2*math.pi/9.6)**2)
 y-=np.mean(y)
 fader=np.clip(np.minimum(t/.65,(d-t)/.80),0,1); y*=fader
 y*=.660/max(.0001,np.max(np.abs(y)))
 f=out/f'{code}-v1.wav'
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','pcm_s24le',str(f)],input=y.astype('<f4').tobytes(),check=True)
 run('-i',f,'-lavfi','showspectrumpic=s=640x360:legend=disabled:fscale=log',out/'preview.png')
 if k==42:
  # A new young-creature variant: same original motive in soft mallet form, no bed or recording.
  y=np.zeros(n)
  for i,n0 in enumerate(notes):
   add(1.25+i*2.57,n0+12,.94,.16 if i%2 else .12,'tick')
   add(1.74+i*2.57,n0,1.22,.083,'soft')
  y-=np.mean(y);y*=fader
  y*=.615/max(.0001,np.max(np.abs(y)))
  g=out/f'{code}-con-non-v1.wav'
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','pcm_s24le',str(g)],input=y.astype('<f4').tobytes(),check=True)
 (out/'metrics.json').write_text(json.dumps(dict(seed=seed,bpm_cau_hinh=bpm,dur=d,loai=typ,key=key,nguon_noi_bo=None),ensure_ascii=False)+'\n')
if __name__=='__main__':make(*sys.argv[1:])
