import numpy as np, json, sys, glob, soundfile as sf
from scipy import signal

SR=48000; D=10.0; n=int(SR*D); t=np.arange(n)/SR; rng=np.random.default_rng(3); st=json.load(open("state.json")); FT=lambda f:(f-1)/24
def filt(x,k,fc,o=2): return signal.sosfilt(signal.butter(o,np.array(fc)/(SR/2),btype=k,output="sos"),x)
def nz(m): return rng.standard_normal(m)
def pan(x,p=0.0,w=0.0):
    a=(p+1)*np.pi/4; L=x*np.cos(a); R_=x*np.sin(a)
    if w: k=int(.011*SR); L=L+w*np.roll(x,k)*.5; R_=R_+w*np.roll(x,int(.017*SR))*.5
    return np.stack([L,R_],1)
def ir(rt,seed,lo=200,hi=5200):
    r=np.random.default_rng(seed); m=int(rt*SR); tt=np.arange(m)/SR; x=np.stack([filt(r.standard_normal(m),"bandpass",[lo,hi]) for _ in range(2)],1)*np.exp(-6.9*tt/rt)[:,None]; x[:int(.012*SR)]*=.15; return x/np.sqrt((x**2).sum()/2)
IR=ir(1.5,1)
def rev(x,wet): return x+wet*np.stack([signal.fftconvolve(x[:,i],IR[:,i])[:len(x)] for i in range(2)],1)
def place(tr,x,at,g=1):
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    m=min(len(x),len(tr)-i); 
    if m>0: tr[i:i+m]+=g*x[:m]
def env(pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def modal(fs,ds,gs,dur,hit=.002):
    m=int(dur*SR); tt=np.arange(m)/SR; x=sum(g*np.sin(2*np.pi*f*tt+rng.uniform(0,6))*np.exp(-tt/d) for f,d,g in zip(fs,ds,gs)); return x*(1-np.exp(-tt/hit*3))+.25*nz(m)*np.exp(-tt/.006)
mix={}
# 1 room bed: air, mains hum, wind through the tin roof
bed=filt(nz(n),"lowpass",180)*2.2+.10*np.sin(2*np.pi*50*t)+.05*np.sin(2*np.pi*100*t); wind=filt(nz(n),"bandpass",[260,620])*(.5+.5*np.sin(2*np.pi*.13*t+1))**2
mix["nen"]=np.stack([bed*.030+wind*.035,np.roll(bed,911)*.030+np.roll(wind,1700)*.035],1)
# 2 electric arc: 100 Hz buzz and crackle gated by the same weld curve as the picture
wv=np.interp(t,[FT(f) for f in range(len(st["weld"]))],st["weld"]); g=signal.sosfiltfilt(signal.butter(2,60/(SR/2),output="sos"),(wv>.3)*wv).clip(0)
buzz=signal.sawtooth(2*np.pi*100*t+.6*np.cumsum(filt(nz(n),"lowpass",30))/40)*.5+signal.square(2*np.pi*200*t)*.2; crk=nz(n)*(rng.random(n)<.02)*4; arc=filt(buzz,"bandpass",[180,3800])*.95+filt(crk,"bandpass",[1800,8500])*1.1+filt(nz(n),"bandpass",[2600,7800])*.38
arc*=g*(.75+.25*np.abs(filt(nz(n),"lowpass",22))*9).clip(.3,1.6); mix["han"]=rev(pan(arc*.30,-.35),.30)
sp=np.zeros((n,2))
for a,b in((4,25),(33,47),(53,66)):
    place(sp,pan(filt(nz(int(.06*SR)),"highpass",1500)*np.exp(-np.arange(int(.06*SR))/SR/.012),-.35),FT(a),.55)
    for _ in range(int((b-a)*1.6)):   # falling sparks ticking on concrete
        f0=rng.uniform(3500,8200); m=int(.05*SR); tt=np.arange(m)/SR; place(sp,pan(np.sin(2*np.pi*f0*tt)*np.exp(-tt/rng.uniform(.004,.012)),rng.uniform(-.8,.3)),FT(rng.uniform(a+4,b+12)),rng.uniform(.02,.09))
mix["tia_lua"]=rev(sp,.35)
# 3 cooling metal ticks + chain, in the silence before the truck wakes
q=np.zeros((n,2))
for at,f0,g_ in((2.98,2350,.10),(3.22,1870,.07),(3.40,2900,.05)): place(q,pan(modal([f0,f0*2.7],[.05,.02],[1,.4],.25),-.3),at,g_)
place(q,pan(modal([640,1010,1730,2660],[.5,.35,.22,.12],[.5,.6,.4,.3],1.0),.2),FT(85),.10)   # relay clack at the cut
mix["chi_tiet"]=rev(q,.6)
# 4 starter motor: four strokes then the engine catches
stt=np.zeros((n,2))
for i,f in enumerate((91,100,109,118)):
    m=int((.33 if i<3 else .44)*SR); tt=np.arange(m)/SR; sag=1-.18*np.exp(-tt/.05)+.05*np.sin(2*np.pi*9*tt); ph=2*np.pi*np.cumsum(118*sag*(1+.03*i))/SR
    x=signal.sawtooth(ph)*.5+signal.square(ph*2.98)*.22+np.sin(ph*.5)*.5; x=filt(x,"bandpass",[90,3000])*(.55+.45*np.sin(2*np.pi*(11.5+i)*tt)**2); x+=filt(nz(m),"bandpass",[1500,5200])*.12; e=np.minimum(1,tt/.012)*np.minimum(1,(m/SR-tt)/.05); place(stt,pan(x*e,.05),FT(f),.50)
    place(stt,pan(modal([190,420,980,1900],[.10,.07,.04,.02],[1,.7,.5,.3],.3),.05),FT(f)-.012,.42)
mix["de_may"]=rev(stt,.28)
# 5 diesel: firing pulses through exhaust and block resonators, rpm follows the headlight surge
rp=env([(0,0),(FT(128),7),(FT(131),19),(FT(137),27),(FT(152),15.5),(FT(194),15),(FT(202),27),(FT(209),33),(FT(216),25),(FT(226),16),(10,15.3)]); e0=env([(0,0),(FT(128)-.001,0),(FT(128)+.03,.9),(FT(137),1),(FT(152),.62),(FT(194),.60),(FT(202),1.15),(FT(209),1.45),(FT(217),1.2),(FT(224),.70),(10,.60)])
ph=np.cumsum(rp*(1+.012*filt(nz(n),"lowpass",6)*30))/SR; fire=np.floor(ph); idx=np.where(np.diff(fire)>0)[0]; ex=np.zeros(n)
for k,i in enumerate(idx): m=min(int(.05*SR),n-i); tt=np.arange(m)/SR; a=(1,.82,.93,.74)[k%4]*rng.uniform(.9,1.1); ex[i:i+m]+=a*(np.exp(-tt/.006)-.55*np.exp(-tt/.013))+a*.22*nz(m)*np.exp(-tt/.009)
def rs(x,f,q): b,a=signal.iirpeak(f,q,fs=SR); return signal.lfilter(b,a,x)
eng=rs(ex,46,2.2)*2.6+rs(ex,92,3)*2.6+rs(ex,178,3)*4.2+rs(ex,330,4)*3.6+rs(ex,610,5)*2.6
air=nz(n)*np.abs(signal.sosfilt(signal.butter(1,90/(SR/2),output="sos"),np.abs(ex)))*5
clat=filt(ex,"bandpass",[900,2600])*2.6+rs(ex,1480,9)*1.5+rs(ex,2350,11)*1.2+filt(ex,"bandpass",[2600,6500])*1.5+filt(air,"bandpass",[500,4200])*.9
eng=np.tanh(eng*1.25*e0)*.50+np.tanh(clat*1.1*e0)*.30
sub=np.sin(2*np.pi*ph)*.16*e0+np.sin(4*np.pi*ph)*.12*e0; turbo=np.sin(2*np.pi*np.cumsum(900+rp*46)/SR)*.012*e0*(rp>20)
boom=env([(0,0),(FT(128)-.001,0),(FT(128),1),(FT(128)+.6,0),(10,0)])**2*np.sin(2*np.pi*np.cumsum(38+40*np.exp(-np.maximum(0,t-FT(128))/.06))/SR)*.62
near=np.where(t<FT(151),1.0,.86); mix["dong_co"]=rev(pan(((eng*1.9+sub+turbo)*near+boom)*.80,0,.35),.22)
# 6 body rattle and chains once it runs; lamp click + rising power hum
rt=np.zeros((n,2))
for _ in range(95): at=rng.uniform(FT(128),9.9); f0=rng.choice([720,1180,1640,2350]); place(rt,pan(modal([f0,f0*1.52,f0*2.31],[.05,.04,.02],[1,.6,.4],.16),rng.uniform(-.7,.7)),at,rng.uniform(.008,.035)*(1.5 if at<FT(140) else 1))
place(rt,pan(modal([95,210,530,1240],[.35,.22,.12,.06],[1,.8,.5,.3],1.0),.1),FT(128),.55)
mix["rung"]=rev(rt,.45)
# 7 original score: low drone that swells to the light, one brass-like hit on the wide shot
dr=sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((36.7,1,0),(55,.6,1),(73.4,.45,2),(110.2,.16,.5),(146.6,.09,1.4))); ens=env([(0,.10),(2.7,.16),(3.4,.22),(FT(127),.85),(FT(128),.25),(FT(150),.45),(FT(152),.8),(8.6,.62),(9.4,.30),(10,0)])
tens=filt(sum(signal.sawtooth(2*np.pi*f*t+k) for k,f in enumerate((146.8,147.7,155.4,220.3)))*.12,"lowpass",900)*env([(0,0),(3.5,0),(FT(127),.9),(FT(128),0),(10,0)])
i0=FT(151); tt=np.maximum(0,t-i0); hit=(t>=i0)*(np.exp(-tt/1.5)*(1-np.exp(-tt/.03)))*filt(sum(signal.sawtooth(2*np.pi*f*t+k) for k,f in enumerate((55.0,55.3,82.4,110.2,164.8,165.5))),"lowpass",720)*.20+(t>=i0)*np.sin(2*np.pi*np.cumsum(33+26*np.exp(-tt/.08))/SR)*np.exp(-tt/.8)*.75
mix["nhac"]=rev(pan(dr*ens*.115+tens*.32+hit*.44,0,.5),.35)
out=sum(mix.values()); fade=env([(0,0),(.05,1),(9.55,1),(9.99,0)]); out=out*fade[:,None]; out=signal.sosfilt(signal.butter(2,24/(SR/2),btype="highpass",output="sos"),out,axis=0)
# glue compressor + ceiling
lv=np.sqrt(signal.sosfilt(signal.butter(1,8/(SR/2),output="sos"),(out**2).mean(1)).clip(1e-9)); th=.16; gr=np.where(lv>th,(lv/th)**-.42,1); out=np.tanh(out*gr[:,None]*1.35)*.9
sf.write("tieng_raw.wav",out*.8/np.abs(out).max(),SR,subtype="PCM_24")
for k,v in mix.items(): print(k,round(20*np.log10(np.sqrt((v**2).mean())+1e-9),1),"dB rms; peak",round(float(np.abs(v).max()),2))
