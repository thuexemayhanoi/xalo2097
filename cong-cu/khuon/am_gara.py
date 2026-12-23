"""Tiếng gara V1, tổng hợp nguyên bản; WAV PCM24/48 kHz, không dùng bản ghi."""
from pathlib import Path
import sys,subprocess,json,importlib.util,math
from math import pi
import numpy as np
from scipy import signal
root=Path(__file__).resolve().parents[2]
src=root/'nguon-co-san/am-thanh/hsfx.py'
spec=importlib.util.spec_from_file_location("hsfx",src);hs=importlib.util.module_from_spec(spec);spec.loader.exec_module(hs)
SR=48000
def asset(code,out):
 k=int(code[-3:]); loop=k in (3,4,56,57,58,66,68,71,82,90,94,113,122,155,208,212,5,13,14,18,101,105,123,125,156,157,164,191,10,11,17,74,91,95,96,124,145,150,166,21,25,27,40,41,76,83,84,102,210,26,50,81,88,89,97,98,103,173,174,207,214,20,46,49,99,100,104,176,179,182,186,187,189,190,193,195);dur=20 if loop else ({2:8,203:4.0,204:1.75,205:5.35,209:10.7,206:5.2,211:10.4,47:18.4,142:16}.get(k,2.5))
 n=int(SR*dur);t=np.arange(n)/SR;count=2 if loop or k in (205,209,211) else (4 if k==204 else 3)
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
  elif k==56:
   hum=signal.sawtooth(2*np.pi*(100+a*8)*t); crack=noise*(rng.random(n)<.014)
   x=(.37*hum+.93*crack+.14*bp(2050,7200))*(.60+.32*np.sin(2*np.pi*.40*t)**2)
  elif k==57:
   f=1480+220*np.sin(t*math.tau/4);x=.44*np.sin(math.tau*np.cumsum(f)/SR)+.93*bp(2700,10400)
   x*=.38+.46*np.sin(t*math.tau/2.5)**4
  elif k==58:
   f=330+42*np.sin(t*math.tau/5);ph=math.tau*np.cumsum(f)/SR
   x=(.24*np.sin(ph)+.12*np.sin(2.53*ph)+.60*bp(1100,3400))*(.55+.44*np.sin(t*math.tau/4+.4)**2)
  elif k==59:
   x=np.zeros(n)
   for at,amp in [(.23,1),(.70,.84),(1.21,.92)]:
    for f,pow in [(235,.8),(921,.52),(1630,.35),(2730,.19)]:x+=amp*pow*tap(at+a*.019,f*(1+a*.025),.12 if f<1000 else .055)
  elif k==60:
   x=np.zeros(n)
   for t0 in [.26,.95]:
    for j in range(8):x+=(1-j*.05)*tap(t0+j*(.051+a*.004),306+(j%3)*190,.019)
   x+=.12*bp(450,1650)*e([(0,0),(.26,0),(.30,1),(1.3,1),(1.40,0),(2.5,0)])
  elif k==61:
   x=np.zeros(n)
   for t0 in [.33,.97,1.55]:
    for j in range(4):x+=.40*tap(t0+j*.056,980+j*140+a*10,.018)
  elif k==62:
   x=np.zeros(n)
   for j,at in enumerate([.22,.35,.45,.53,.62,.70,.77,.82]):
    x+=sum((.81**j)*gain*tap(at+a*.019,hz*(1+.028*j),.057) for hz,gain in [(1270,.56),(2330,.42),(4010,.21)])
  elif k==63:
   x=.8*tap(.36,76,.23)+.54*tap(.36,160,.27)+.41*tap(.37,620,.14)+.25*tap(.40,1380,.07)
   x+=.48*tap(.68,107,.19)+.30*tap(.69,483,.10)+.09*hs.chains(2.5,rng,density=4)
  elif k==64:
   x=.64*hs.metal_scrape(2.5,rng)*e([(0,0),(.21,0),(.27,.7),(.63,.9),(1.23,.41),(1.65,.8),(2.3,0),(2.5,0)])
   x+=.26*tap(.23,361,.12)+.31*tap(1.67,520,.089)
  elif k==65:
   x=.54*hs.chains(2.5,rng,density=11)*e([(0,0),(.29,0),(.49,.82),(1.4,1),(1.6,.1),(2.5,0)])
   x+=.46*tap(1.26,640+a*20,.14)+.25*tap(1.27,1240,.10)
  elif k==66:
   x=.11*hs.chains(dur,rng,density=7)
   for at in np.arange(.10,19.95,.34+a*.019):
    x+=.34*tap(at,402,.049)+.21*tap(at+.039,1390,.028)
   x+=.24*bp(200,790)*(.22+.78*np.sin(2*np.pi*t/5)**2)
  elif k==67:
   x=np.zeros(n)
   for at in [.30,.74,1.17,1.61]:
    u=np.maximum(t-at,0)
    x+=(t>=at)*np.exp(-u/.090)*(.11*bp(240,670)+.24*bp(800,4900))+.48*tap(at+.083,280+a*10,.057)
  elif k==68:
   x=truck(35.4+a*2+.12*np.sin(t*math.tau/5))*.60+.3*bp(550,1100)*(.63+.37*np.sin(t*math.tau/2.5)**2)
   x+=.09*np.sin(t*math.tau*(100+a*18))
  elif k==69:
   x=tap(.27,584,.074)+.68*tap(.29,1520,.071)+.40*tap(.78,310,.11)
   x+=.31*bp(400,1400)*e([(0,0),(.30,0),(.33,.8),(.58,.55),(.83,0),(2.5,0)])
  elif k==70:
   x=np.zeros(n)
   for j in range(17):
    at=.25+j*.082+rng.uniform(0,.06)
    x+=rng.uniform(.1,.6)*tap(at,rng.uniform(510,3600),rng.uniform(.038,.079))
   x+=.11*bp(560,3400)*e([(0,0),(.27,0),(.46,1),(1.6,.3),(1.9,0),(2.5,0)])
  elif k==71:
   f=286+a*23+58*np.sin(t*math.tau/5);ph=math.tau*np.cumsum(f)/SR
   x=(.40*np.sin(ph)+.14*np.sin(ph*2)+.25*bp(1100,3800))*(.42+.58*np.sin(t*math.tau/10)**2)
  elif k==72:
   x=np.zeros(n)
   for j in range(7):
    at=.28+j*.25;u=np.maximum(0,t-at)
    x+=((u>0)&(u<.21))*np.sin(np.pi*np.minimum(1,u/.21))*(.45*bp(1200,5600)+.24*np.sin(t*math.tau*(503+j*32+a*3)))
  elif k==77:
   x=(.38*bp(220,490)+.19*bp(650,1900))*e([(0,0),(.26,0),(.42,.75),(.84,1),(1.61,.72),(2.03,.13),(2.3,0),(2.5,0)])
   for at in [.39,.50,.64,.81,1.03,1.24,1.52,2.12]:x+=.22*tap(at,105+rng.uniform(0,105),.082)
  elif k==78:
   x=.55*hs.door_creak(2.5,rng,pitch=.56+a*.041,intensity=.68)+.44*tap(.24,520,.08)+.31*tap(1.58,225,.15)
  elif k==79:
   x=.48*hs.door_slam(2.5,rng)+.78*tap(.85,89,.25)+.39*tap(.86,349,.085)+.21*tap(.91,1260,.06)
  elif k==82:
   x=hs.wind(dur,rng,intensity=.38)+.12*bp(720,1200)*(.45+.45*np.sin(t*math.tau/5)**2)
  elif k==90:
   x=.60*hs.rain(dur,rng,intensity=.52)
   for at in np.arange(.12,19.85,.18):
    x+=rng.uniform(.03,.21)*tap(at+rng.uniform(0,.13),rng.uniform(700,3300),.025)
  elif k==94:
   x=.75*bp(49,260)*e([(0,.52),(5,.75),(10,.49),(15,.81),(20,.52)])+.17*bp(335,810)
   for at in [2.6,6.2,12,15.5,18.2]:
    x+=.25*np.exp(-np.abs(t-at)/.71)*truck(11+2*np.cos(2*t))
  elif k in (106,107):
   x=np.zeros(n)
   for j in range(21):
    at=.18+j*(.062 if k==106 else .070);x+=(.22+.11*np.sin(j))*tap(at,341+j*8+a*11,.048)
   if k==107:x+=.64*tap(1.75,102,.19)+.35*tap(1.76,498,.092)
   else:x+=.37*tap(.22,157,.11)+.31*tap(1.63,355,.07)
  elif k==110:
   x=hs.footsteps(2.5,rng,surface='concrete',pace=1.72+a*.09,intensity=.65)
  elif k==113:
   x=hs.footsteps(dur,rng,surface='concrete',pace=3.12+a*.17,intensity=.78)
  elif k==114:
   x=.67*bp(750,3150)*(.48+.51*np.sin(19*t)**2)*e([(0,0),(.13,0),(.19,.87),(.65,.31),(1.1,.91),(1.6,0),(2.5,0)])
  elif k==115:
   x=np.zeros(n)
   for j in range(30):
    at=.37+j*.020+.0002*j*j;x+=(.5+.34*np.sin(j*.30))*tap(at,1100+j*24+a*10,.016)
   x+=.22*tap(1.17,402,.05)
  elif k==116:
   x=.43*tap(.31,729,.095)+.6*tap(.38,1567,.098)+.37*bp(1600,5800)*e([(0,0),(.54,0),(.57,.6),(.84,1),(1.03,.1),(1.2,0),(2.5,0)])
   x+=.29*tap(1.06,2054,.057)
  elif k==117:
   x=.49*bp(380,2700)*e([(0,0),(.22,0),(.38,.8),(1.65,1),(1.82,.42),(2.14,0),(2.5,0)])
   for at in [.30,.45,.56,.81,1.26,1.41,1.76,2.04,2.21]:x+=.21*tap(at,rng.uniform(450,1200),.044)
  elif k==118:
   u=np.maximum(0,t-.38);x=.86*tap(.36,1215,.022)+(t>.38)*np.exp(-u/.25)*.7*bp(740,2500)
  elif k==122:
   x=.08*bp(180,1450)+.035*bp(1700,2950)
   for j in range(6):
    who=hs.whisper(dur,rng,density=.52+j*.047)
    x+=np.roll(who,int((.38*j+.12*a)*SR))*(.15+.032*j)*(.58+.42*np.sin(t*math.tau/(3.1+j*.47)+j)**2)
   for j,f in enumerate([123,162,198,219,248]):x+=.04*np.sin(t*math.tau*f)*(.6+.4*np.sin(t*math.tau*(.45+j*.19))**2)
  elif k==154:
   x=np.zeros(n)
   for idx,at in enumerate([.25,.47,.81,1.30]):
    u=t-at;x+=((u>=0)&(u<.14))*(.54*np.sin(np.pi*np.clip(u/.14,0,1))*(.8*np.sin(u*math.tau*(570+idx*144+a*20))+.23*np.sin(u*math.tau*1070)))
  elif k==155:
   x=hs.clock(dur,rng,bpm=60 if a==0 else 66)
  elif k==208:
   # Fictional ground rumble: bowed low noise and several rock-like transients.
   env=e([(0,.16),(2,.19),(5,.33),(8,.55),(12,1),(14,.95),(16,.60),(18,.30),(20,.16)])
   bass=.58*bp(26,103)+.16*bp(98,282)
   f=32+a*4+7*np.sin(2*np.pi*t/20)
   x=env*(bass+.15*np.sin(2*np.pi*np.cumsum(f)/SR)+.11*bp(285,955))
   for pos,gain in [(4.8,.04),(7.6,.09),(10.7,.17),(12.2,.34),(12.8,.19),(15.4,.11)]:
    at=pos+.18*a
    x+=gain*(tap(at,57+a*12,.31)+.42*tap(at+.012,281+a*39,.14))
  elif k==212:
   # Suspended mothership: stable motor-like partials and slow sidebands, no real source samples.
   f=38+a*5+.70*np.sin(math.tau*t/10)+.22*np.sin(math.tau*t/4)
   ph=math.tau*np.cumsum(f)/SR
   pulse=.71+.22*np.sin(math.tau*t/5+.9*a)+.04*np.cos(math.tau*t/2.5)
   x=pulse*(.77*np.sin(ph)+.32*np.sin(2*ph+.4)+.13*np.sin(3.05*ph+.8))
   x+=.18*np.sin(2.17*ph)*(.6+.4*np.sin(math.tau*t/10+.5)**2)+.19*bp(44,176)+.05*bp(215,510)
  elif k==5:
   # Fictional interior whoosh plus the original truck voice at higher pitch.
   gate=.85+.12*np.sin(math.tau*t/4)
   f=32+2.9*np.sin(math.tau*t/5+n*.000001)+a*1.7
   p=math.tau*np.cumsum(f)/SR
   x=gate*(truck(f)*.66+.35*bp(180,1650)+.08*bp(680,2450))+.065*np.sin(3*p)*(1+.18*np.sin(math.tau*t/.80))
  elif k==13:
   # A quiet electric glide: balanced sparse sinusoidal sidebands and a soft tyre bed.
   f=184+a*14+18*np.sin(math.tau*t/10)+7*np.sin(math.tau*t/4);p=math.tau*np.cumsum(f)/SR
   x=(.51*np.sin(p)+.20*np.sin(2.004*p+.53)+.088*np.sin(3.06*p))*((.78+.20*np.sin(math.tau*t/5)**2))
   x+=.33*bp(205,790)+.16*bp(730,1250)
  elif k==14:
   # Layer three different passes, each returning to the low tone at loop start.
   x=.27*bp(51,390)
   for j,at in enumerate((4.0,9.2,14.4)):
    u=t-at-.19*a;bell=np.exp(-.5*(u/(2.10+j*.18))**2)
    f=24+j*6+6*np.tanh(u/1.15)-2.4*np.tanh((u-2.2)/.85)
    p=math.tau*np.cumsum(f)/SR
    x+=bell*(.37*np.sin(p)+.18*np.sin(2*p+.13)+.09*np.sin(4.02*p)+.34*bp(86+j*30,510+j*130))
  elif k==15:
   # Stylized prop Foley, not linked to a real vehicle control system.
   rise=e([(0,0),(.13,.03),(.26,.9),(.81,.95),(1.05,.37),(1.15,0),(2.5,0)])
   f=e([(0,201),(.28,388+a*37),(.73,522+a*19),(1.16,224),(2.5,204)])
   x=rise*(.43*np.sin(math.tau*np.cumsum(f)/SR)+.23*bp(980,2330))
   x+=.42*tap(.91,174+a*11,.16)+.24*tap(.95,608,.074)+.12*tap(1.12,123,.32)
  elif k==18:
   gate=.56+.25*np.sin(math.tau*t/5)**2; f=27+a*2+3.4*np.sin(math.tau*t/10)
   p=math.tau*np.cumsum(f)/SR
   x=gate*(.62*truck(f)+.33*np.sin(p*7.13)+.17*np.sin(p*11.01)+.19*bp(540,1900))
   for at in [.36,5.36,10.36,15.36]:x+=.12*tap(at,470+a*21,.14)
  elif k==24:
   at=.47+.13*a;u=np.maximum(0,t-at)
   transient=np.exp(-u/.067)*e([(0,0),(at-.003,0),(at,1),(2.5,1)])
   ring=e([(0,0),(at,0),(at+.027,.63),(at+.22,.38),(at+.57,0),(2.5,0)])
   x=(.72*bp(820,5790)+.46*bp(88,331))*transient+.68*tap(at,76+a*17,.13)+.30*ring*bp(1100,3320)
  elif k==30:
   gate=e([(0,0),(.18,0),(.26,.38),(.39,.84),(1.87,.90),(2.03,.30),(2.13,0),(2.5,0)])
   x=(.42*bp(420,2320)+.43*hs.drip(dur,rng,rate=13+a*1.5))*gate
   x+=.27*tap(.21,1026+a*120,.031)+.30*tap(2.04,681+a*83,.048)
  elif k==80:
   spec=importlib.util.spec_from_file_location("ocean_audio",root/'nguon-co-san/am-thanh/ocean_audio.py')
   ocean=importlib.util.module_from_spec(spec);spec.loader.exec_module(ocean)
   x=.27*np.roll(ocean.cue('metal_creak',dur,SR),int(.032*a*SR)).astype('float64')
   for j,at in enumerate((.30,.88,1.37,1.88)):
    d=max(.041,.19-j*.025);u=np.maximum(0,t-at)
    p=math.tau*((154+58*j+13*a)*u+(32+j*10)*(1-np.exp(-u*12))*.052)
    x+=(t>=at)*np.exp(-u/d)*(.39*np.sin(p)+.19*np.sin(2.43*p)+.23*bp(280,1390))
   x*=e([(0,0),(.28,.7),(.75,.50),(1.17,.72),(1.92,1),(2.5,0)])
  elif k==101:
   early=np.zeros(n)
   for i,at in enumerate([1.1,7.7,13.0,17.1]):
    response=(.43+.08*(i%2))*hs.door_slam(1.05,rng);start=int(at*SR);end=min(start+len(response),n)
    early[start:end]+=response[:end-start]
   x=hs.reverb(np.column_stack([early,early]),rt60=2.2,wet=.68,predelay=.063,damp=3250,seed=seed)[:n].mean(axis=1)+.084*bp(104,510)
  elif k==105:
   x=.24*hs.wind(dur,rng,intensity=.21)+.15*bp(200,1240)
   for j,at in enumerate((1.90,2.28,2.66,8.61,9.12,14.34,14.66,17.90)):
    u=t-at-(a*.08);u0=np.maximum(0,u);length=.112+.030*(j%3);flag=(u>=0)&(u<length)
    freq=(1170+110*(j%4)+55*a)*u0+(480+80*(j%2))*u0**2/length
    x+=.14*flag*np.sin(pi*np.clip(u0/length,0,1))**1.5*(np.sin(math.tau*freq)+.32*np.sin(math.tau*2.11*freq))
  elif k==120:
   x=np.zeros(n)
   for j,start in enumerate((.24,.54,.79,1.14,1.54,1.89)):
    at=start+(a-1)*.037;u=t-at;length=.12+.031*(j%3)
    flag=(u>=0)&(u<length); pct=np.clip(u/length,0,1)
    texture=(.61*bp(1150,4720)+.13*bp(740,1150))
    x+=flag*np.sin(pi*pct)**(.57+.1*(j%2))*texture*(.51+.45*np.sin(t*(56+j*13))**2)
   x+=.12*tap(2.06,510+a*43,.032)
  elif k==123:
   scene=.75+.18*np.sin(math.tau*t/10)+.061*np.sin(math.tau*t/4)
   x=.12*scene*bp(88,1680)+.13*hs.footsteps(dur,rng,surface='concrete',pace=2.66+a*.19,intensity=.85)
   for j in range(8):
    y=hs.whisper(dur,rng,density=.72+j*.02);phase=j*2.71
    # Synthetic murmurs are intentionally wordless, no recorded speech.
    x+=(.13+.020*j)*np.roll(y,int(SR*j*.56))*(.42+.57*np.sin(t*math.tau/(3.1+.38*j)+phase)**2)
    at=(1.7+j*2.19+.14*a)%20;g=np.exp(-.5*((t-at)/(.22+.035*(j%3)))**2)
    f=233+j*35+26*np.sin(t*3.18+phase);x+=.048*g*(np.sin(math.tau*np.cumsum(f)/SR)+.26*bp(900,2651))
   x=signal.sosfilt(signal.butter(3,5700,fs=SR,output='sos'),x)
  elif k==125:
   bed=.27*bp(250,970)+.18*bp(1050,2400);x=bed*(.76+.20*np.sin(math.tau*t/5)**2)
   for j in range(68):
    at=rng.uniform(.06,19.9);x+=rng.uniform(.024,.060)*tap(at,rng.uniform(407,1440),rng.uniform(.013,.038))
   for at in (1.36,6.35,12.45,16.89):x+=.13*tap(at+.22*a,693+a*54,.14)+.052*tap(at+.008,2014,.12)
  elif k in (126,127,128):
   at=.47+a*.11;u=np.maximum(0,t-at); flag=t>=at
   if k==126:
    x=.56*tap(at,95+a*8,.20)+.27*tap(at+.025,251,.11)+.19*flag*np.exp(-u/.096)*bp(590,1980)+.12*tap(at+.43,379,.095)
   elif k==127:
    x=.83*tap(at,54+a*7,.36)+.49*tap(at+.027,89,.22)+flag*np.exp(-u/.158)*(.49*bp(80,640)+.43*bp(740,5400))
    for j,delay in enumerate((.11,.24,.35,.62)):x+=(.28/(1+j*.41))*tap(at+delay,240+j*143,.14-j*.013)
   else:
    x=.39*bp(360,2170)*e([(0,0),(at-.2,0),(at,.70),(at+.58,.96),(at+1.02,.30),(at+1.34,0),(2.5,0)])
    for j,delay in enumerate((0,.42,.79,1.08)):
     x+=(.65/(1+.35*j))*tap(at+delay,83-8*j+a*5,.18)+(.20/(1+.21*j))*tap(at+delay+.026,404-j*41,.12)
  elif k in (129,130):
   x=np.zeros(n);origin=.39+a*.12
   if k==129:x+=.43*tap(origin,723,.031)+.73*bp(1700,8190)*e([(0,0),(origin-.003,0),(origin,1),(origin+.11,.19),(origin+.30,0),(2.5,0)])
   for j in range(24):
    a0=origin+(.12 if k==130 else .024)+rng.uniform(.0,.65 if k==129 else 1.13)
    freq=rng.uniform(1330,6700); amp=rng.uniform(.03,.18)*math.exp(-.6*(a0-origin))
    x+=amp*(tap(a0,freq,rng.uniform(.021,.055))+.31*tap(a0+.012,freq*1.31,.035))
  elif k in (135,136):
   # An entirely synthetic cinema impact patch; not a recording or model of a real device.
   at=.49+.11*a;u=np.maximum(0,t-at); gate=(t>=at)*(1-np.exp(-u/.012))*np.exp(-u/(.25 if k==135 else .48))
   if k==135:
    x=gate*(.40*bp(45,260)+.74*bp(510,5700))+.73*tap(at,49+a*6,.30)+.22*tap(at+.14,105,.17)
   else:
    x=gate*(.58*bp(38,280)+.23*bp(200,640))+.56*tap(at,39+a*3,.48)+.16*tap(at+.27,76,.34)
  elif k==137:
   # Low cinema pressure cue only: artistic two-band swell with decay.
   at=.45+.10*a;u=np.maximum(0,t-at);env=(t>=at)*(1-np.exp(-u/.055))*np.exp(-u/.59)
   x=env*(.90*bp(32,112)+.21*bp(116,238))+.47*tap(at+.066,46+a*4,.60)
  elif k==138:
   x=np.zeros(n)
   for j in range(21):
    at=.30+.021*j+rng.uniform(0,.82);r=rng.uniform(.05,.23);u=np.maximum(0,t-at)
    x+=r*(tap(at,rng.uniform(137,712),.10)+.29*tap(at+.012,rng.uniform(810,2767),.06))
    if j%3==0:x+=.16*r*(t>=at)*np.exp(-u/.15)*bp(710,5080)
  elif k==139:
   env=e([(0,0),(.22,0),(.38,.49),(.81,.76),(1.27,.14),(2.0,0),(2.5,0)])
   f=e([(0,340),(.42,378+a*30),(.64,133),(.83,212),(1.4,60),(2.5,60)])
   x=env*(.37*np.sin(math.tau*np.cumsum(f)/SR)+.49*bp(540,2960))
   for j,delay in enumerate((.76,.86,1.02,1.31)):
    x+=(.62/(1+.48*j))*tap(delay+.06*a,91+j*13,.22)+(.26/(1+.21*j))*tap(delay+.054+.06*a,560+j*71,.14)
  elif k==156:
   phase=math.tau*(t/(.96+a*.088))
   sweep=295+372*(.5+.5*np.sin(phase))**2+77*np.sin(phase*.5)
   p=math.tau*np.cumsum(sweep)/SR
   envelope=.34+.62*np.sin(math.tau*t/4)**4
   x=.43*bp(690,4300)+envelope*(.30*np.sin(p)+.17*np.sin(p*1.63)+.082*bp(240,903))
  elif k==157:
   x=.72*bp(810,5100)*(.7+.18*np.sin(math.tau*t/5)**2)+.14*bp(351,1210)
   for at in (.78,2.77,5.03,7.9,10.5,15.1,17.5):x+=.051*tap(at+a*.022,857+a*91,.043)
  elif k==158:
   # Wordless, original phoneme-like oscillator and a brief radio static frame.
   edges=[(.27,.36),(.64,.25),(.98,.27),(1.33,.19),(1.62,.38)]
   x=.20*bp(810,3300)*e([(0,0),(.19,0),(.25,.7),(.6,.36),(1.96,.64),(2.14,0),(2.5,0)])
   for j,(at,ln) in enumerate(edges):
    u=t-at;w=np.clip(u/ln,0,1);g=(u>=0)*(u<ln)*np.sin(pi*w)**1.4;f=113+a*8+17*math.sin(.61*j)+12*np.sin(5*u)
    p=math.tau*np.cumsum(f)/SR
    x+=.56*g*(.44*np.sin(4.6*p)+.42*np.sin(6.8*p+.7)+.19*np.sin(12.4*p+1.2))*np.sin(pi*w)**.3
   x+=.13*tap(.209,980,.059)+.15*tap(2.11,751,.04)
  elif k==160:
   x=np.zeros(n)
   for j,at in enumerate((.44,.60,1.06)):
    u=t-at;ln=.10 if j!=2 else .21;gate=(u>=0)*(u<ln)*np.sin(pi*np.clip(u/ln,0,1))
    x+=gate*(.67*np.sin(math.tau*(718+a*35+j*231)*u)+.16*np.sin(math.tau*1770*u))* (.56 if j!=2 else .99)
  elif k==164:
   f=25.2+a*.9+.16*np.sin(math.tau*t/5)+.21*np.sin(math.tau*t/.50);p=math.tau*np.cumsum(f)/SR
   x=(.69*truck(f)+.28*np.sin(3.99*p)+.11*np.sin(12.09*p))*(.78+.20*np.sin(math.tau*t/10)**2)+.24*bp(465,1270)
  elif k==191:
   raw=hs.drip(dur,rng,rate=2.72+a*.25)+.070*bp(470,1110)
   x=hs.reverb(np.column_stack([raw,raw]),rt60=1.18,wet=.46,predelay=.046,damp=2850,seed=seed)[:n].mean(axis=1)+.055*bp(179,537)
  elif k in (10,11):
   # Fabricated convoy beds: synthesis only, no field audio.
   x=np.zeros(n)
   for j in range(5):
    q=math.tau*(t-j*1.32)/(7.8+j*.24)
    f=22+j*3.4+(4.1 if k==10 else 9.3)*np.sin(q)
    level=(.26+.37*np.sin(q+.73)**2) if k==10 else (.14+.69*np.maximum(0,np.sin(q+.21))**3)
    x+=(.149+.023*j)*level*truck(f+a*.9)
   x=.57*x+(.052 if k==10 else .17)*bp(670,2310)
   if k==10:x=hs.filt(x,'lowpass',615)
  elif k==12:
   x=np.zeros(n)
   for j in range(12):
    u=t-(.12+j*.177+a*.007);v=np.clip(u/.15,0,1);p=math.tau*(263+((j*57)%244)+a*7)*np.maximum(0,u)
    x+=(u>=0)*(u<.15)*np.sin(np.pi*v)**1.24*(.48*np.sin(p)+.34*np.sin(1.52*p)+.16*np.sin(2.04*p))
  elif k in (16,17):
   f=36.3+5.3*np.sin(math.tau*t/4)+2.06*np.sin(math.tau*t/.47)
   if k==16:
    f=e([(0,21),(.16,23),(.38,26),(.57,37),(.88,30),(1.65,43),(2.15,39),(2.5,38)])
    gate=e([(0,0),(.14,0),(.18,.6),(.31,.5),(.44,.9),(.60,.33),(.78,.88),(1.44,1),(2.26,.60),(2.50,0)])
   else:gate=.74+.22*np.sin(math.tau*t/1.7)**2
   p=np.cumsum(f+a*.64)*math.tau/SR
   x=gate*(.41*np.sin(p)+.27*np.sin(2*p+.06)+.13*np.sin(4.04*p)+.36*np.clip(np.cos(p),0,1)**5*bp(241,1880))
   if k==17:
    for j in range(23):x+=.10*tap(.32+.78*j+.023*(j%3),160+17*(j%6),.097)
  elif k==31:
   z0=importlib.util.spec_from_file_location("ocean_audio",root/'nguon-co-san/am-thanh/ocean_audio.py')
   ocean=importlib.util.module_from_spec(z0);z0.loader.exec_module(ocean)
   x=.30*ocean.cue('metal_creak',dur,SR)
   for j,at in enumerate([.24,.53,.79,1.10,1.51,1.81,2.11]):
    u=np.maximum(0,t-at);env=(t>=at)*np.exp(-u/(.16+j*.011));f=200+j*67+a*18
    x+=env*(.215*np.sin(math.tau*f*u)+.10*np.sin(math.tau*f*2.30*u)+.16*bp(117,650))
  elif k==32:
   at=.51+a*.035;u=np.maximum(0,t-at)
   x=.49*tap(at,172+a*12,.073)+.43*tap(at+.024,876,.055)+.57*(t>=at)*np.exp(-u/.068)*bp(588,4505)
   x+=.37*tap(at+.102,288,.061)
  elif k==33:
   at=.43+a*.032;u=np.maximum(0,t-at);env=(t>=at)*np.exp(-u/(.26+.068*a))
   x=env*(.71*bp(29,133)+.29*bp(143,418))+.32*tap(at+.022,54-4*a,.34)+.09*tap(at+.48,103,.17)
  elif k==36:
   gate=e([(0,0),(.18,0),(.53,.76),(.98,1),(1.58,.63),(2.02,.14),(2.5,0)])
   f=91+44*np.sin(np.pi*t/2.8)+a*5;p=math.tau*np.cumsum(f)/SR
   x=gate*(.36*np.sin(p)+.18*np.sin(3.97*p)+.38*bp(210,1080))+.33*tap(1.78,118,.21)
  elif k==37:
   a0=.31+.05*a;x=.18*np.sin(math.tau*(129*t-24*t*t))*e([(0,0),(.16,.12),(.42,.63),(.83,0),(2.50,0)])
   for j,at in enumerate([.81+a0,1.03+a0,1.21+a0,1.51+a0]):
    u=np.maximum(0,t-at);x+=(t>=at)*np.exp(-u/(.19/(1+j*.27)))*((.76-j*.12)*bp(44,270)+.24*bp(660,2360))
  elif k in (38,39):
   gate=e([(0,0),(.22,0),(.40,.76),(1.54,.81),(1.91,.29),(2.20,0),(2.5,0)])
   f=(120+79*np.clip((t-.25)/1.55,0,1) if k==38 else 208-86*np.clip((t-.25)/1.57,0,1))+a*13
   p=math.tau*np.cumsum(f)/SR
   x=gate*(.19*np.sin(p)+.14*np.sin(4.1*p)+(.53 if k==38 else .35)*bp(640,2730))
   x+=.12*tap(1.95 if k==38 else 1.51,118+a*12,.069)
  elif k==42:
   x=np.zeros(n)
   for j in range(23):
    at=.43+j*.039+(j/30)**2*.15
    x+=(.22+.27*np.cos(j*.38)**2)*tap(at,650+43*j+a*32,.042)+(0.04+.09*(j%4==0))*tap(at+.008,1751+j*64,.024)
  elif k==43:
   at=.63+.045*a;u=np.maximum(0,t-at)
   x=.61*tap(at,640+a*63,.080)+.26*tap(at+.039,307,.091)+.38*(t>=at)*np.exp(-u/.051)*bp(950,7430)
  elif k==45:
   x=.44*tap(.35,583+a*26,.078)+.36*tap(.48,982+a*27,.114)+.21*tap(.67,1550+a*36,.193)
   x+=.06*bp(880,2710)*e([(0,0),(.31,0),(.35,.74),(1.12,.14),(1.43,0),(2.5,0)])
  elif k==52:
   z0=importlib.util.spec_from_file_location("ocean_audio",root/'nguon-co-san/am-thanh/ocean_audio.py')
   ocean=importlib.util.module_from_spec(z0);z0.loader.exec_module(ocean)
   x=.39*np.roll(ocean.cue('metal_creak',dur,SR),int(.054*a*SR))
   f=(67+312*np.clip((t-.27)/1.46,0,1))*(1+.036*np.sin(t*83))
   p=math.tau*np.cumsum(f)/SR
   x+=.33*np.sin(p)*e([(0,0),(.13,0),(.38,.41),(1.58,1),(1.77,.60),(2.28,0),(2.5,0)])
  elif k==53:
   u=np.maximum(0,t-.489);h=(t>.489)*(1-np.exp(-u/.026))*np.exp(-u/(.25+a*.08))
   x=.81*h*bp(927,4830)+.20*tap(.44,674,.053)
  elif k==55:
   u=np.maximum(0,t-.28);h=(t>.28)*np.exp(-u/.63)
   f=186-103*np.clip(u/.87,0,1);p=math.tau*np.cumsum(f)/SR
   x=h*(.32*np.sin(p)+.28*np.sin(2.66*p)+.11*bp(320,1428))+.27*tap(.91+a*.085,111,.088)
  elif k==73:
   u=np.maximum(0,t-.32);x=.36*np.sin(math.tau*(74*u+113*u*u))*e([(0,0),(.31,0),(.67,.49),(1.02,1),(1.18,.53),(1.56,0),(2.5,0)])
   for j in range(19):
    at=.63+j*.030+rng.uniform(.12,.30);x+=(.05+.016*j)*tap(at,520+58*j+a*32,.069)
   x+=.28*tap(1.73,89,.18)
  elif k==74:
   gate=.63+.25*np.sin(math.tau*t/5)**2+.10*np.sin(math.tau*t/2.5+.9*a)
   ph=math.tau*np.cumsum(44+a*3+.85*np.sin(math.tau*t/10))/SR
   x=gate*(.46*bp(37,228)+.22*np.sin(ph)+.18*np.sin(2.0*ph+.4)+.095*bp(490,1200))
  elif k==75:
   x=.23*bp(220,960)*e([(0,0),(.24,0),(.42,.7),(.86,1),(1.26,.42),(1.42,0),(2.5,0)])
   for j,at in enumerate((.41,.64,.92,1.14,1.41)):
    u=np.maximum(0,t-at);x+=(t>=at)*np.exp(-u/(.096+.026*j))*((.29+.07*j)*bp(92,464)+.19*bp(522,1480))
   x+=.23*tap(1.72,87+a*11,.16)
  elif k==91:
   x=hs.rain(dur,rng,intensity=.38+a*.09)
   q=hs.drip(dur,rng,rate=11+a*1.8)
   x=.58*hs.filt(x,'bandpass',[287,5700])+.34*hs.filt(q,'bandpass',[420,6300])
  elif k==92:
   x=hs.thunder(dur,rng,distance=.82+a*.053)
   x=hs.filt(x,'lowpass',350-a*35)
   x*=e([(0,.001),(.32,.03),(.62,.62),(1.03,1),(1.75,.49),(2.29,.10),(2.5,0)])
  elif k==95:
   # audio.py named in the original matrix is absent; use an existing synth layer rather than recordings.
   z0=importlib.util.spec_from_file_location("ocean_audio",root/'nguon-co-san/am-thanh/ocean_audio.py')
   ocean=importlib.util.module_from_spec(z0);z0.loader.exec_module(ocean)
   x=.43*ocean.cue('vent_ambience',dur,SR)+.24*bp(91,870)
   f=39+a*6+9*np.sin(math.tau*t/20);x+=.23*truck(f)*(.43+.51*np.sin(math.tau*t/8)**2)
   for j,at in enumerate([2.2,5.8,12.3,17.7]):x+=.055*tap(at,450+j*151,.16)
  elif k==96:
   f=46+a*2.9-.43*np.sin(math.tau*t/5);ph=math.tau*np.cumsum(f)/SR
   gate=.21+.69*np.clip((7.6-t)/2.6,0,1)
   x=gate*(.61*np.sin(ph)+.11*np.sin(2.01*ph+.81)+.16*bp(83,481))+.13*hs.wind(dur,rng,intensity=.31)
   x+=.21*tap(7.36,241+a*41,.38)+.19*tap(7.45,51,.73)
  elif k==108:
   x=.54*hs.door_slam(dur,rng)
   x+=.37*tap(.54+a*.035,111,.31)+.24*tap(.56+a*.035,359,.15)+.17*tap(.67+a*.035,725,.066)
  elif k==109:
   x=.77*hs.knock(dur,rng,count=3+a%2,interval=.29+.04*a,wood=False)
   x=.78*x+.13*np.roll(x,int(.168*SR))+.070*np.roll(x,int(.28*SR))
  elif k==111:
   x=.703*hs.footsteps(dur,rng,surface='metal',pace=1.65+a*.12,intensity=.42)
   for j in range(4):x+=.14*tap((.22+.55*j)+.022*a,392+49*j,.101)
   x=signal.sosfilt(signal.butter(3,5700,fs=SR,output='sos'),x)
  elif k==119:
   x=np.zeros(n)
   for j,at in enumerate((.34,.61,.89,1.31,1.62)):
    u=t-at;ln=.19+.029*(j%3);phase=np.sin(np.pi*np.clip(u/ln,0,1))
    x+=(u>=0)*(u<ln)*phase**.71*(.14+.69*np.sin(u*(43+6*j))**4)*(.69*bp(920,4300)+.27*bp(470,1360))
   x+=.14*tap(1.87,461+a*23,.045)
  elif k==124:
   x=np.zeros(n)
   for j in range(4):
    b=hs.breath(dur,rng,rate=.21+j*.058,shaky=.11+j*.033)
    b=hs.filt(b,'lowpass',1820-j*290)
    z=np.roll(b,int((.89*j+.27*a)*SR))
    x+=(.44/(1+j*.43))*z*(.73+.27*np.sin(math.tau*t/(5+j*.8)+j)**2)
   x+=.043*bp(92,450)
  elif k==131:
   x=np.zeros(n)
   for j in range(15):
    at=.41+.025*j+.027*a+rng.uniform(0,.065);u=np.maximum(0,t-at)
    x+=(.12+.021*j)*(t>=at)*np.exp(-u/.074)*(.66*bp(350,1920)+.25*bp(132,462))
   x+=.24*tap(.94,128+a*14,.17)
  elif k==132:
   x=.34*bp(65,213)*e([(0,0),(.42,0),(.67,.93),(1.09,1),(1.42,.47),(2.3,.08),(2.5,0)])
   for j in range(11):
    at=.46+.084*j+rng.uniform(.02,.29);u=np.maximum(0,t-at)
    x+=(.10+.021*j)*(t>=at)*np.exp(-u/(.112+.016*j))*(.61*bp(190,648)+.22*bp(1160,3290))
  elif k==133:
   at=.71+.042*a;u=np.maximum(0,t-at);f=515+310*np.exp(-u*5);p=math.tau*np.cumsum(f)/SR
   x=.62*(t>=at)*np.exp(-u/.13)*np.sin(p)+.36*tap(at+.007,1632,.027)+.39*(t>=at)*np.exp(-u/.063)*bp(470,3630)
  elif k==134:
   x=bp(260,1820)*e([(0,0),(.19,0),(.30,.28),(.40,.76),(.53,.47),(.68,.84),(1.09,1),(1.33,.26),(1.60,0),(2.5,0)])
   p=math.tau*np.cumsum(152+532*np.clip((t-.22)/1.1,0,1)+24*np.sin(61*t))/SR
   x+=.36*np.sin(p)*e([(0,0),(.27,0),(.45,.53),(1.01,.83),(1.33,0),(2.5,0)])
  elif k==143:
   at=.54+a*.052;u=np.maximum(0,t-at)
   x=.59*tap(at,76+a*8,.296)+.32*tap(at+.023,285,.167)+.56*(t>=at)*np.exp(-u/.19)*bp(114,718)
   x+=.34*tap(at+.155,437,.095)+.11*tap(at+.201,723,.067)
  elif k==144:
   # Stage-light motif, deliberately unlike physical weapon recordings.
   u=np.maximum(0,t-.34);p=math.tau*(660*u+330*u*u)
   x=.66*(t>=.34)*np.exp(-u/.11)*np.sin(p)+.19*tap(.49,1356+a*82,.092)
   x+=.16*(t>=.38)*np.exp(-np.maximum(0,t-.38)/.19)*bp(1240,3370)
  elif k==145:
   gate=.62+.26*np.sin(math.tau*t/4)**2+.10*np.sin(math.tau*t/5+.82*a)
   x=gate*(.43*bp(960,4260)+.29*bp(209,839))
   for j in range(20):x+=.051*tap((.71+.91*j+.13*a)%20,1420+(j%6)*221,.040)
  elif k in (146,147,148):
   # Audio-only UI motifs and fictional light cues. No real signaling, targeting, or technical reproduction.
   table={
    146:([.24,.46,.71,1.04],[213,419,580,718],[.079,.117,.17,.28]),
    147:([.28,.52,.79,1.08],[714,509,714,509],[.102,.114,.125,.181]),
    148:([.34,.49,.72],[610,885,1316],[.076,.104,.133]),
    149:([.32,.50,.67,.86,1.22],[995,851,630,382,151],[.083,.09,.11,.16,.21]),
    151:([.28,.49,.68],[432,694,1008],[.092,.127,.22]),
    152:([.23,.49,.67,.89,1.24],[490,618,731,923,1287],[.095,.099,.113,.18,.22]),
    167:([.27,.40,.56,.73],[714,951,1107,1429],[.082,.092,.112,.151]),
    168:([.33,.63,.99],[671,531,384],[.18,.22,.29]),
    169:([.32,.42,.58,.87],[1320,892,1510,731],[.074,.078,.091,.14]),
    170:([.34,.63,1.03],[581,718,941],[.091,.11,.17]),
    175:([.31,.52,.78],[622,634,932],[.082,.084,.151]),
    201:([.39,.48],[1069,497],[.079,.231]),
    202:([.33,.45],[581,1047],[.086,.207]),
   }
   at,hz,dc=table[k];x=np.zeros(n)
   for j,(a0,f,d0) in enumerate(zip(at,hz,dc)):
    z=a0+.022*a
    x+=(.46+.06*(j%3))*tap(z,f+a*(.024*f),d0)+.15*tap(z+.009,f*1.52,d0*.61)
    u=np.maximum(0,t-z)
    x+=.073*(t>=z)*np.exp(-u/(d0*.49))*bp(1140+28*j,2870+51*j)
   if k==149:x+=.19*hs.bulb_flicker(dur,rng,mains=50)*e([(0,0),(.32,.32),(1.41,.71),(1.98,0),(2.5,0)])
  elif k in (149,151,152,167,168,169):
   # Audio-only UI motifs and fictional light cues. No real signaling, targeting, or technical reproduction.
   table={
    146:([.24,.46,.71,1.04],[213,419,580,718],[.079,.117,.17,.28]),
    147:([.28,.52,.79,1.08],[714,509,714,509],[.102,.114,.125,.181]),
    148:([.34,.49,.72],[610,885,1316],[.076,.104,.133]),
    149:([.32,.50,.67,.86,1.22],[995,851,630,382,151],[.083,.09,.11,.16,.21]),
    151:([.28,.49,.68],[432,694,1008],[.092,.127,.22]),
    152:([.23,.49,.67,.89,1.24],[490,618,731,923,1287],[.095,.099,.113,.18,.22]),
    167:([.27,.40,.56,.73],[714,951,1107,1429],[.082,.092,.112,.151]),
    168:([.33,.63,.99],[671,531,384],[.18,.22,.29]),
    169:([.32,.42,.58,.87],[1320,892,1510,731],[.074,.078,.091,.14]),
    170:([.34,.63,1.03],[581,718,941],[.091,.11,.17]),
    175:([.31,.52,.78],[622,634,932],[.082,.084,.151]),
    201:([.39,.48],[1069,497],[.079,.231]),
    202:([.33,.45],[581,1047],[.086,.207]),
   }
   at,hz,dc=table[k];x=np.zeros(n)
   for j,(a0,f,d0) in enumerate(zip(at,hz,dc)):
    z=a0+.022*a
    x+=(.46+.06*(j%3))*tap(z,f+a*(.024*f),d0)+.15*tap(z+.009,f*1.52,d0*.61)
    u=np.maximum(0,t-z)
    x+=.073*(t>=z)*np.exp(-u/(d0*.49))*bp(1140+28*j,2870+51*j)
   if k==149:x+=.19*hs.bulb_flicker(dur,rng,mains=50)*e([(0,0),(.32,.32),(1.41,.71),(1.98,0),(2.5,0)])
  elif k==150:
   f=51.4+a*.8+.28*np.sin(math.tau*t/5);p=math.tau*np.cumsum(f)/SR
   x=.38*np.sin(p)+.16*np.sin(p*2.16)+.12*np.sin(p*4.6)+.31*bp(168,914)*(.75+.18*np.sin(math.tau*t/4)**2)
   x*=.91+.086*np.cos(math.tau*t/10)+.018*np.sin(math.tau*t/4)
  elif k==163:
   x=.26*tap(.63,519,.047)+.21*hs.bulb_flicker(dur,rng,mains=50)
   for j,at in enumerate((.38,.48,.62,.72,.83,1.12)):
    u=np.maximum(0,t-at)
    x+=((.41+.094*(j%3))*(t>=at)*np.exp(-u/(.040+.008*j)))*(bp(1020,7400)+.10*np.sin(u*math.tau*(473+j*162)))
  elif k==165:
   f=58+a*.65+.12*np.sin(t*1.75);p=math.tau*np.cumsum(f)/SR
   x=(.53*np.sin(p)+.14*np.sin(2*p)+.21*bp(280,1250))*e([(0,.41),(.32,.81),(.62,.92),(.65,.16),(.73,0),(2.5,0)])
   x+=.25*tap(.66,104,.19)+.18*tap(.69,608,.07)
  elif k==166:
   f=169+a*9+16*np.sin(math.tau*t/4)+10*np.sin(math.tau*t/10)
   p=math.tau*np.cumsum(f)/SR
   x=(.63*np.sin(p)+.15*np.sin(p*2.74)+.07*np.sin(p*4.02))*(.81+.15*np.sin(math.tau*t/2.5)**2)+.12*bp(602,2390)
  elif k in (170,175,201,202):
   # Audio-only UI motifs and fictional light cues. No real signaling, targeting, or technical reproduction.
   table={
    146:([.24,.46,.71,1.04],[213,419,580,718],[.079,.117,.17,.28]),
    147:([.28,.52,.79,1.08],[714,509,714,509],[.102,.114,.125,.181]),
    148:([.34,.49,.72],[610,885,1316],[.076,.104,.133]),
    149:([.32,.50,.67,.86,1.22],[995,851,630,382,151],[.083,.09,.11,.16,.21]),
    151:([.28,.49,.68],[432,694,1008],[.092,.127,.22]),
    152:([.23,.49,.67,.89,1.24],[490,618,731,923,1287],[.095,.099,.113,.18,.22]),
    167:([.27,.40,.56,.73],[714,951,1107,1429],[.082,.092,.112,.151]),
    168:([.33,.63,.99],[671,531,384],[.18,.22,.29]),
    169:([.32,.42,.58,.87],[1320,892,1510,731],[.074,.078,.091,.14]),
    170:([.34,.63,1.03],[581,718,941],[.091,.11,.17]),
    175:([.31,.52,.78],[622,634,932],[.082,.084,.151]),
    201:([.39,.48],[1069,497],[.079,.231]),
    202:([.33,.45],[581,1047],[.086,.207]),
   }
   at,hz,dc=table[k];x=np.zeros(n)
   for j,(a0,f,d0) in enumerate(zip(at,hz,dc)):
    z=a0+.022*a
    x+=(.46+.06*(j%3))*tap(z,f+a*(.024*f),d0)+.15*tap(z+.009,f*1.52,d0*.61)
    u=np.maximum(0,t-z)
    x+=.073*(t>=z)*np.exp(-u/(d0*.49))*bp(1140+28*j,2870+51*j)
   if k==149:x+=.19*hs.bulb_flicker(dur,rng,mains=50)*e([(0,0),(.32,.32),(1.41,.71),(1.98,0),(2.5,0)])
  elif k==171:
   x=.39*np.sin(math.tau*(581*t-216*t*t))*e([(0,0),(.27,0),(.41,1),(.80,0),(2.5,0)])
   for y,amp,fr in ((.81,.49,307),(.97,.28,446),(1.21,.13,634)):x+=amp*tap(y+a*.04,fr+a*12,.12)
  elif k in (172,213):
   # Stylized flyby, no hardware, control or maneuver model.
   a0=.95+.098*a;u=t-a0
   f=(188 if k==172 else 306)-((96 if k==172 else 157)*np.tanh(u*(1.44 if k==172 else 3.9)))
   ph=math.tau*np.cumsum(f)/SR
   gate=np.exp(-.5*(u/(.38 if k==172 else .29))**2)*e([(0,0),(.38,.67),(.58,1),(2.02,.86),(2.5,0)])
   x=gate*(.47*np.sin(ph)+.24*np.sin(ph*(2.01 if k==172 else 2.83))+.31*bp(486,2100))
   if k==172:x+=.27*hs.impact_whoosh(dur,rng)
  elif k==21:
   x=.93*truck(18.4+a*1.15+.55*np.sin(math.tau*t/10))
   x*=.81+.15*np.cos(math.tau*t/5)+.11*np.sin(math.tau*t/4)
   x+=.34*bp(56,290)*(.54+.37*np.sin(math.tau*t/.50)**8)
   for j in range(14):x+=.12*tap(.36+j*1.31,194+15*(j%3),.13)
  elif k==25:
   x=.61*bp(288,3690)*(.52+.33*np.cos(math.tau*t/2.5)**2)+.43*bp(37,230)
   x*=.82+.14*np.cos(math.tau*t/5)+.13*np.cos(math.tau*t/10)
   for j in range(32):x+=.15*tap(.14+j*.617,601+67*(j%5),.025)
  elif k==27:
   x=.73*hs.chains(dur,rng,density=11+a*1.4)+.35*bp(185,1900)
   x*=.77+.18*np.cos(math.tau*t/5)
   for j in range(31):x+=.15*tap(.18+j*.61,632+127*(j%4),.110)
  elif k in (40,41):
   f0=64+a*3 if k==40 else 289+a*21
   f=f0*(1+.036*np.sin(math.tau*t/10)+.011*np.sin(math.tau*t/2.5));ph=math.tau*np.cumsum(f)/SR
   x=.59*np.sin(ph)+.16*np.sin(2*ph)+.13*np.sin(4*ph)+(.094 if k==40 else .21)*bp(460,2800)
   x*=.91+.14*np.cos(math.tau*t/4)-.071*np.cos(math.tau*t/10)
   if k==41:x*=.91+.15*np.sin(math.tau*t*.40)**6
  elif k==54:
   x=(.24*bp(99,470)+.58*bp(410,5900))*e([(0,0),(.43,0),(.52,.89),(.69,.41),(.83,.62),(1.1,0),(2.5,0)])
   for j,at in enumerate([.41,.57,.62,.76,.95,1.05]):
    x+=(.59 if j==0 else .31)*tap(at+a*.05,305+111*(j%4),.086 if j<3 else .059)
  elif k==76:
   f=61+a*11+4.1*np.sin(math.tau*t/4);ph=math.tau*np.cumsum(f)/SR
   x=(.46*np.sin(ph)+.34*np.sin(ph*2.8)+.22*bp(431,6950))*(.83+.19*np.sin(math.tau*t/4)+.12*np.sin(math.tau*t/.80)**2)
   for j in range(40):x+=.039*tap(.16+j*.49,989+40*(j%7),.057)
  elif k in (83,84):
   w=hs.wind(dur,rng,intensity=.60 if k==83 else .83)
   f=108+a*17+(35 if k==83 else 72)*np.sin(math.tau*t/10+.6*a)+6*np.sin(math.tau*t/2.5)
   ph=math.tau*np.cumsum(f)/SR
   if k==83:x=(.73*hs.filt(w,'bandpass',[60,2040])+.19*np.sin(ph)+.11*bp(2200,4900))*(.71+.27*np.cos(math.tau*t/5))
   else:x=(.64*hs.filt(w,'bandpass',[52,4350])+.39*bp(2400,7800)+.07*np.sin(ph))*(.67+.18*np.cos(math.tau*t/4)+.14*np.sin(math.tau*t/10))
  elif k==85:
   x=np.zeros(n);wet=bp(750,4620);low=bp(83,520)
   for j,v in enumerate((.28,.77,1.28,1.86)):
    z=v+a*.017;u=np.maximum(0,t-z);cr=(t>=z)*np.exp(-u/(.091+.017*(j%3)))
    x+=cr*(wet*(.60+.18*np.sin(u*310)**4)+.52*low)+.45*tap(z,93+j*13,.062)
   x+=.38*hs.filt(hs.footsteps(dur,rng,surface='snow',pace=1.96+a*.13,intensity=.37),'lowpass',605)
  elif k in (86,87):
   x=np.zeros(n);distance=k==86
   for j,z in enumerate((.49,.59,.74,.95,1.29) if distance else (.39,.424,.51,.62,.71,1.16)):
    z+=a*.024;u=np.maximum(0,t-z)
    x+=(.69-.047*j)*(t>=z)*np.exp(-u/(.048+j*.022))*bp(374 if distance else 490,2290 if distance else 7350)
    x+=.20*tap(z,101+j*(11 if distance else 53),.14 if distance else .11)
   for j in range(4):x+=.11*tap(.98+j*.22,359+j*61,.091)
   if distance:x=hs.filt(x,'lowpass',1490)+.21*np.roll(x,int(.23*SR))
  elif k==102:
   x=.39*hs.filt(hs.wind(dur,rng,intensity=.42),'lowpass',700)+.15*bp(90,540)
   x*=.89+.17*np.cos(math.tau*t/4)
   y=np.zeros(n)
   for j in range(8):
    at=.66+j*2.48
    for h in range(1,6):y+=(.28/h**1.3)*tap(at+.132*h+(j%2)*.12,583+j*49+24*h,.29/h**.47)
   x+=y
  elif k==153:
   x=np.zeros(n)
   for j,at in enumerate((.27,.42,.92,1.07,1.45)):
    hz=(479,414,479,414,302)[j]+a*25
    u=np.maximum(t-at,0)
    x+=(t>=at)*np.exp(-u/.10)*(.61*np.sin(math.tau*hz*u)+.21*np.sin(math.tau*(hz*2.35)*u))
  elif k==159:
   z0=importlib.util.spec_from_file_location("ocean_audio",root/'nguon-co-san/am-thanh/ocean_audio.py')
   ocean=importlib.util.module_from_spec(z0);z0.loader.exec_module(ocean)
   z=.46+a*.047;u=np.maximum(0,t-z)
   f=220+(1080+a*35)*(1-np.clip(u/.60,0,1))
   ph=math.tau*np.cumsum(f)/SR
   x=(t>=z)*np.exp(-u/.34)*(.58*np.sin(ph)+.075*bp(510,2900))
   x+=.11*ocean.cue('vent_ambience',dur,SR)*e([(0,0),(.17,.31),(.64,.89),(1.33,.37),(1.96,0),(2.5,0)])
  elif k==203:
   f=73+a*7+24*np.sin(math.tau*t/dur)-17*np.clip(t/dur,0,1);p=math.tau*np.cumsum(f)/SR
   growl=.54*np.sin(p)+.25*np.sin(1.98*p+.4)+.12*np.sin(3.03*p)+.36*bp(87,589)+.20*bp(532,1540)
   x=growl*e([(0,0),(.24,.23),(.79,.67),(1.26,1),(2.04,.71),(2.83,.44),(3.45,0),(4.,0)])
  elif k==204:
   x=np.zeros(n)
   for j,at in enumerate((.17,.48,.86,1.18)):
    u=np.maximum(0,t-at-.026*a);env=(t>=at+.026*a)*np.sin(pi*np.clip(u/.25,0,1))**.7
    ph=math.tau*(u*(604+52*(j%3)+23*a)-550*u*u)
    x+=env*(.57*np.sin(ph)+.28*np.sin(2.01*ph)+.12*bp(1350,3920))
  elif k==209:
   f=28+a*6+26*np.clip(t/6.3,0,1);p=math.tau*np.cumsum(f)/SR
   x=(.28*np.sin(p)+.59*bp(36,469)+.42*bp(459,1979))*e([(0,0),(.77,.1),(2.09,.37),(4.61,.69),(6.23,1),(8.33,.55),(9.79,.15),(10.7,0)])
   for j in range(24):
    z=1.55+j*.30+a*.05;u=np.maximum(0,t-z);x+=(t>=z)*.35*np.exp(-u/(.13+.09*rng.random()))*bp(224,2370)
  elif k==210:
   x=(.55*bp(28,190)+.52*bp(137,785)+.14*bp(714,2910))*(.74+.32*np.sin(math.tau*t/5)+.14*np.cos(math.tau*t/10))
   for j in range(11):
    z=.66+j*1.70;u=np.maximum(0,t-z);x+=(t>=z)*.18*np.exp(-u/.52)*bp(62,771)
  elif k==19:
   f=e([(0,19),(.23,12),(.31,27),(.48,12),(.63,31),(.72,15),(1.02,25),(1.40,23),(2.5,23)])+a
   x=truck(f)*e([(0,0),(.14,0),(.29,.81),(.52,.34),(.69,.89),(1.01,.62),(1.34,.94),(2.27,.75),(2.5,0)])
   x+=.23*tap(.31,133,.07)+.21*tap(.67,155,.054)
  elif k in (22,23):
   u=(21+3.3*a if k==22 else 49+a*4); f=u+(86 if k==22 else 47)*e([(0,0),(.22,.10),(.73,.52),(1.22,1),(1.56,.81),(1.83,.48),(2.5,.39)])
   if k==23:f*=e([(0,1.51),(.80,1.39),(1.23,.78),(2.5,.55)])
   ph=math.tau*np.cumsum(f)/SR
   if k==22:v=e([(0,0),(.22,.03),(.84,.51),(1.38,1),(1.96,.70),(2.47,0)])
   else:v=e([(0,0),(.41,.08),(.92,.77),(1.06,1),(1.24,.46),(1.48,.18),(2.5,0)])
   x=v*(.51*np.sin(ph)+.22*np.sin(ph*3)+.14*np.sin(ph*5)+.29*bp(290,3220))
  elif k==26:
   x=(.69*bp(190,2200)+.43*bp(37,209))*(.88+.19*np.cos(math.tau*t/4)+.10*np.sin(math.tau*t/5))
   x+=.17*truck(27+a*2+1.12*np.sin(math.tau*t/10))
  elif k in (35,48):
   x=np.zeros(n)
   pts=(.32,.94,1.54,2.04) if k==35 else (.35,.46,.65,.83,.96,1.18,1.42,1.57,1.72,1.89)
   for j,at in enumerate(pts):
    z=at+.018*a; u=np.maximum(t-z,0)
    x+=(t>=z)*np.exp(-u/(.056 if k==35 else .115))*(.23*bp(94,560)+.29*bp(430,2300))
    x+=.46*tap(z,195+j*(24 if k==35 else 9),.067)+.17*tap(z+.017,745+j*23,.033)
  elif k==44:
   u=np.maximum(0,t-.36);f=270+32*a+105*np.clip(u/.64,0,1);ph=math.tau*np.cumsum(f)/SR
   x=e([(0,0),(.33,0),(.38,.79),(.60,1),(.90,.58),(1.19,0),(2.5,0)])*(.38*np.sin(ph)+.19*np.sin(ph*2.1)+.39*bp(503,2860))
   x+=.31*tap(1.09,658,.077)+.13*tap(.34,271,.052)
  elif k==50:
   f=43+a*5+4*np.cos(math.tau*t/10);p=math.tau*np.cumsum(f)/SR
   x=(.38*np.sin(p)+.21*np.sin(2*p)+.44*bp(69,423))*(.82+.18*np.cos(math.tau*t/5)+.13*np.sin(math.tau*t/4))
   for j in range(12):x+=.32*tap(.58+j*1.62,181+(j%3)*19,.24)
  elif k in (81,88):
   w=hs.wind(dur,rng,intensity=.40 if k==81 else .77)
   if k==81:x=(.64*hs.filt(w,'bandpass',[114,1630])+.25*bp(100,793))*(.74+.26*np.cos(math.tau*t/10))
   else:
    v=.49+.29*np.sin(math.tau*t/10)+.22*np.sin(math.tau*t/5)
    x=(.58*hs.filt(w,'bandpass',[68,2820])+.51*bp(567,6020))*(.63+.40*abs(v))
  elif k==89:
   x=(.49*bp(680,3790)+.31*bp(1600,7950))*(.67+.19*np.cos(math.tau*t/5)+.17*np.sin(math.tau*t/4))
   for j in range(27):x+=.102*tap(.54+j*.71,1483+71*(j%4),.047)
  elif k in (97,98,103):
   x=.37*hs.filt(hs.wind(dur,rng,intensity=.39),'lowpass',1040)+.34*bp(83,406)
   if k==97:
    y=np.zeros(n)
    # Synthetic, unintelligible layers. No recordings or personal speech.
    for j in range(46):
     at=(.42+j*.42+(.05*rng.random()));u=np.maximum(t-at,0)
     hz=86+17*(j%7)+21*rng.random()
     L=.15+.23*rng.random()
     v=np.sin(pi*np.clip(u/L,0,1))**1.04
     y+=v*(.15*np.sin(math.tau*(hz*u+.08*np.sin(25*u)))+.12*np.sin(math.tau*2.41*hz*u)+.13*bp(620+j%4*90,1670+j%4*75))
    x+=y+.14*hs.chains(dur,rng,density=2.17)
   elif k==98:
    for j in range(21):
     at=.38+j*.86+.07*(j%3);u=np.maximum(t-at,0)
     x+=(t>=at)*np.exp(-u/.12)*(.076*np.sin(math.tau*(1900*u-4660*u*u))+.047*np.sin(math.tau*(2530*u-3660*u*u)))
    x+=.24*hs.footsteps(dur,rng,surface='gravel',pace=.81,intensity=.43)
   else:
    for j in range(8):
     at=.65+j*2.35;u=np.maximum(t-at,0)
     x+=(t>=at)*np.exp(-u/.08)*.091*np.sin(math.tau*(3180*u-5900*u*u))
    x+=.071*bp(641,2920)
   x*=.89+.16*np.cos(math.tau*t/5)+.077*np.sin(math.tau*t/4)
  elif k==112:
   x=.32*hs.footsteps(dur,rng,surface='gravel',pace=1.77+a*.10,intensity=.49)
   for j,at in enumerate((.25,.82,1.31,1.91)):
    z=at+a*.022;u=np.maximum(t-z,0)
    x+=(t>=z)*np.exp(-u/.096)*(.39*bp(87,510)+.72*bp(677,3170))
  elif k in (140,141):
   at=.58+a*.04;u=np.maximum(0,t-at)
   if k==140:
    x=.46*tap(at,65,.42)+.37*tap(at+.055,179,.27)+.33*tap(at+.079,327,.22)
    x+=(t>=at)*np.exp(-u/.21)*.54*bp(334,3200)
    x+=.25*tap(at+.47,202,.17)+.12*tap(at+.64,863,.08)
   else:
    x=.41*tap(at,182,.16)+.55*tap(at+.046,405,.18)+.23*tap(at+.050,910,.12)
    x+=(t>=at)*np.exp(-u/.11)*.45*bp(418,4870)
    x+=.27*tap(at+.26,382,.12)
  elif k in (161,162):
   x=.31*hs.door_creak(dur,rng,pitch=.87 if k==161 else 1.11,intensity=.44)
   at=.81+a*.045
   if k==161:x*=e([(0,0),(.31,.19),(.69,.68),(at,1),(1.15,.28),(1.7,0),(2.5,0)]);x+=.38*tap(at,198,.16)+.18*tap(at+.15,533,.08)
   else:x*=e([(0,0),(.22,.54),(.45,.86),(.96,.72),(1.27,.10),(1.9,0),(2.5,0)]);x+=.34*tap(.29,609,.071)+.22*tap(1.15,416,.11)
  elif k==173:
   # Abstract sci-fi fairy buzz; no sound from real aircraft or operational model.
   x=.43*bp(113,553)
   for i in range(10):
    f=75+i*19.7+a*5+2.8*np.sin(math.tau*t/(8+i*.30)+i*.31)
    x+=.081*np.sin(math.tau*np.cumsum(f)/SR+i*.37)
   x*=.81+.25*np.cos(math.tau*t/10)-.092*np.cos(math.tau*t/4)
  elif k==174:
   x=.37*bp(152,1380)+.22*bp(281,731)
   for i in range(14):
    f=128+i*32+a*7+6.6*np.sin(math.tau*t/(4.1+i*.35)+i*.54)
    ph=math.tau*np.cumsum(f)/SR
    x+=.103*np.sin(ph+i*.538)+.036*np.sin(1.98*ph)
   x*=.76+.27*np.cos(math.tau*t/5)+.14*np.sin(math.tau*t/4)
  elif k==205:
   f=52+a*7+14.2*np.sin(math.tau*t/5);ph=math.tau*np.cumsum(f)/SR
   x=(.42*np.sin(ph)+.53*bp(32,498)+.41*bp(850,3670))*e([(0,0),(.39,.10),(1.20,.31),(2.41,.64),(3.43,1),(4.04,.59),(4.90,.11),(5.35,0)])
   for j in range(16):x+=.25*tap(.98+j*.213,46+j%4*17,.15)
  elif k==207:
   x=.49*bp(258,3043)+.18*bp(1500,6200)
   for j in range(38):
    at=.21+j*.51+a*.061;u=np.maximum(0,t-at)
    x+=(t>=at)*np.exp(-u/.056)*(.32*np.sin(math.tau*(622+j%6*86)*u)+.17*bp(691,4167))
   x*=.65+.31*np.cos(math.tau*t/4)+.11*np.sin(math.tau*t/10)
  elif k==214:
   x=.24*bp(50,455)
   for j in range(24):
    at=.44+j*.81
    for i in range(4):x+=.24/(1+i*.24)*tap(at+.035*i,88+i*21+a*5,.144+i*.022)
   x*=.98+.24*np.cos(math.tau*t/5)
  elif k==20:
   x=.52*truck(20.7+a*1.49+2.86*np.sin(math.tau*t/5))+.27*bp(160,920)
   x*=.81+.13*np.cos(math.tau*t/4)+.09*np.sin(math.tau*t/10)
   for j in range(19):x+=.19*tap(.29+j*.99,251+j%4*54,.095)
  elif k==46:
   f=39+a*3+6*np.cos(math.tau*t/5)
   p=math.tau*np.cumsum(f)/SR
   x=(.28*np.sin(p)+.55*bp(25,214)+.22*bp(213,1104))*(.66+.27*np.sin(math.tau*t/5)+.12*np.cos(math.tau*t/10))
   for j in range(4):x+=.15*tap(2.1+j*4.8,59+5*j,.48)
  elif k==47:
   f=22+a*5+17*np.clip(t/10.3,0,1);p=math.tau*np.cumsum(f)/SR
   x=(.31*np.sin(p)+.53*bp(27,288)+.22*bp(235,1790))*e([(0,0),(.41,.05),(4.05,.30),(8.48,.57),(12.12,1),(15.15,.65),(17,.23),(18.4,0)])
   for j in range(19):
    at=2.85+j*.70+.06*(j%3);u=np.maximum(0,t-at)
    x+=(t>=at)*np.exp(-u/(.13+.08*rng.random()))*.31*bp(162,1820)
  elif k==49:
   x=.38*bp(35,479)+.17*bp(188,1380)
   for j in range(14):
    at=.63+j*1.36;u=np.maximum(0,t-at)
    x+=(t>=at)*np.exp(-u/.29)*(.37*bp(103,1213)+.21*bp(549,3100))
    x+=.41*tap(at,61+j%4*6,.27)+.10*tap(at+.136,314,.12)
   x*=.81+.16*np.cos(math.tau*t/5)+.108*np.cos(math.tau*t/10)
  elif k==93:
   th=hs.thunder(dur,rng,distance=.23+.052*a)
   u=np.maximum(0,t-.41-a*.06)
   x=.32*th+(t>.41+a*.06)*np.exp(-u/.33)*(.65*bp(39,412)+.30*bp(260,2880))
   x*=e([(0,0),(.40,.10),(.49,1),(1.28,.76),(1.96,.51),(2.5,0)])
  elif k in (99,100):
   night=k==100
   x=(.53*hs.wind(dur,rng,intensity=.35 if night else .42)+.22*bp(112,712))*(.79+.21*np.cos(math.tau*t/5))
   for j in range(18 if night else 26):
    at=.40+j*(1.04 if night else .724)+.094*(j%4);u=np.maximum(0,t-at)
    f=2100+j%5*209 if night else 990+j%7*151
    y=(t>=at)*np.exp(-u/(.057 if night else .21))*.11*np.sin(math.tau*(f*u-(1420 if night else 314)*u*u))
    x+=y
  elif k==104:
   v=.49+.31*np.sin(math.tau*t/(5.0 if k==104 else 10.0))+.11*np.cos(math.tau*t/4)
   x=(.53*bp(41,434)+.49*bp(437,2210)+(.20 if k==104 else .08)*bp(2466,6528))*(.26+.74*v*v)
   for i in range(6):
    z=.9+i*3.1;u=np.maximum(0,t-z)
    x+=(t>=z)*np.exp(-u/.53)*.12*bp(631,4740)
  elif k==142:
   x=.48*bp(26,280)*e([(0,0),(.82,.05),(2.09,.51),(4.5,.43),(8.1,.15),(12,.01),(16,0)])
   x+=.53*(.43*bp(81,988)+.51*bp(627,4104))*e([(0,0),(1.1,0),(2.72,.21),(5.2,.55),(9.1,1),(12.2,.76),(15.1,.45),(16,0)])
   for j in range(14):x+=.18*tap(1.6+j*.21,83+j%6*19,.21)
  elif k==176:
   hz={176:42,179:104,182:274}[k]+a*(.9 if k==176 else 6.1);f=hz*(1+.024*np.sin(math.tau*t/10)+.019*np.sin(math.tau*t/4))
   p=math.tau*np.cumsum(f)/SR
   x=(.39*np.sin(p)+.13*np.sin(2*p)+.32*bp(78,866)+(.09 if k==179 else .19)*bp(1100,4470))*(.83+.18*np.cos(math.tau*t/5)+.12*np.sin(math.tau*t/4))
   for j in range(31 if k!=179 else 19):x+=(.08 if k==179 else .14)*tap(.22+j*(.611 if k!=179 else .93),197+j%7*31,.11)
  elif k in (179,182):
   hz={176:42,179:104,182:274}[k]+a*(.9 if k==176 else 6.1);f=hz*(1+.024*np.sin(math.tau*t/10)+.019*np.sin(math.tau*t/4))
   p=math.tau*np.cumsum(f)/SR
   x=(.39*np.sin(p)+.13*np.sin(2*p)+.32*bp(78,866)+(.09 if k==179 else .19)*bp(1100,4470))*(.83+.18*np.cos(math.tau*t/5)+.12*np.sin(math.tau*t/4))
   for j in range(31 if k!=179 else 19):x+=(.08 if k==179 else .14)*tap(.22+j*(.611 if k!=179 else .93),197+j%7*31,.11)
  elif k in (177,183):
   ats=[.39,.54,.72,1.12,1.35] if k==177 else [.29,.41,.81,1.19,1.52,1.80]
   x=np.zeros(n)
   for j,at in enumerate(ats):
    v=at+.017*a;u=np.maximum(0,t-v)
    x+=(t>=v)*np.exp(-u/(.104 if k==177 else .057))*(.32*bp(82,550)+.34*bp(632,4300))
    x+=.45*tap(v,(117 if k==177 else 297)+(j%4)*61,.14/(1+j*.18))
  elif k in (178,181):
   f=473+a*29+(280 if k==178 else 663)*e([(0,1),(.39,1),(.77,.81),(1.18,.41),(1.65,.64),(2.5,0)])
   p=math.tau*np.cumsum(f)/SR
   g=e([(0,0),(.21,0),(.41,1),(.91,.73),(1.28,.77),(1.53,.51),(2.2,0),(2.5,0)])
   if k==181:g*=.23+.77*np.sin(math.tau*t/.32)**4
   x=(.40*np.sin(p)+.18*np.sin(2.24*p)+.61*bp(669,5310))*g
  elif k==180:
   y=hs.impact_whoosh(dur,rng)
   u=np.maximum(0,t-.4);f=357+a*16-88*np.clip(u/.86,0,1)
   p=math.tau*np.cumsum(f)/SR
   x=.57*y+(.30*np.sin(p)+.36*bp(71,1306))*e([(0,0),(.34,0),(.72,.36),(.98,1),(1.10,.41),(1.43,.16),(2.5,0)])
  elif k==184:
   x=np.zeros(n)
   for j,(at,L) in enumerate(((.18,.71),(1.20,.86))):
    u=np.clip(t-at,0,L);g=np.sin(pi*u/L)**.78
    hz=211+a*7+18*j
    x+=g*(.52*np.sin(math.tau*hz*u)+.38*np.sin(math.tau*(hz*1.37)*u)+.15*np.sin(math.tau*(hz*2.31)*u))
  elif k==185:
   p=math.tau*np.cumsum(173+.68*t*19+a*11)/SR
   x=(.18*np.sin(p)+.48*bp(359,2130))*e([(0,0),(.26,0),(.39,.79),(.79,.47),(1.13,.64),(1.43,0),(2.5,0)])
   x+=.38*tap(.31,271,.09)+.36*tap(1.15,239,.11)
  elif k==186:
   v=.48+.29*np.sin(math.tau*t/10)+.103*np.cos(math.tau*t/4)
   x=(.54*bp(45,396)+.51*bp(470,2208)+.10*bp(2110,4460))*(.29+.77*v*v)
   for i in range(6):
    z=1.1+i*3.25;u=np.maximum(0,t-z);x+=(t>=z)*np.exp(-u/.74)*.102*bp(403,3330)
  elif k in (187,189,190):
   if k==187:
    v=.45+.37*np.sin(math.tau*t/4)+.18*np.cos(math.tau*t/10)
    x=(.67*bp(33,450)+.61*bp(570,2463)+.17*bp(1990,4866))*(.39+.75*v*v)
    for i in range(7):x+=.19*tap(.61+i*2.69,57+i*5,.49)
   elif k==189:
    v=.88+.21*np.cos(math.tau*t/5)+.12*np.sin(math.tau*t/4)
    x=(.56*bp(103,709)+.55*bp(495,3111)+.23*bp(2086,5811))*v
   else:
    v=.62+.25*np.sin(math.tau*t/5)+.19*np.cos(math.tau*t/10)
    x=(.56*bp(117,3380)+.39*bp(815,5400))*v
    for j in range(29):
     at=.41+j*.659;u=np.maximum(0,t-at)
     x+=(t>=at)*np.exp(-u/.058)*.093*np.sin(math.tau*(615+j%9*81-442*u)*u)
  elif k in (188,192):
   at=.38+.049*a;u=np.maximum(0,t-at)
   if k==188:
    x=(t>=at)*np.exp(-u/.36)*(.58*bp(115,1830)+.32*bp(671,4940))+.48*tap(at,110,.25)+.24*tap(at+.11,391,.19)
    x*=e([(0,0),(.25,.22),(.45,.97),(1.14,.58),(1.9,.33),(2.5,0)])
   else:
    x=(.51*bp(115,2260)+.47*bp(783,4350))*e([(0,0),(.25,0),(.46,.21),(.80,.61),(1.02,.98),(1.84,.68),(2.43,0),(2.5,0)])
  elif k==193:
   z0=importlib.util.spec_from_file_location("ocean_audio",root/'nguon-co-san/am-thanh/ocean_audio.py')
   ocean=importlib.util.module_from_spec(z0);z0.loader.exec_module(ocean)
   water=ocean.cue('vent_ambience',dur,SR)
   x=.43*hs.filt(water,'lowpass',486)+.57*bp(38,557)
   for j in range(19):
    at=.43+j*.95+.076*(j%3);u=np.maximum(0,t-at)
    x+=(t>=at)*np.exp(-u/.123)*.122*np.sin(math.tau*((185+j%6*37)*u+450*u*u))
   x*=.91+.15*np.cos(math.tau*t/5)
  elif k==194:
   g=e([(0,0),(.23,0),(.36,.85),(.85,1),(1.37,.81),(1.83,.29),(2.38,0),(2.5,0)])
   f=86+a*5+.52*np.sin(math.tau*t/3);p=math.tau*np.cumsum(f)/SR
   x=(.61*np.sin(p)+.30*np.sin(p*1.493)+.18*np.sin(p*2.18)+.085*bp(98,370))*g
  elif k==195:
   f=69+a*7+4.2*np.cos(math.tau*t/10);p=math.tau*np.cumsum(f)/SR
   x=(.47*np.sin(p)+.17*np.sin(3.1*p)+.27*bp(127,756))*(.87+.16*np.cos(math.tau*t/4)+.12*np.sin(math.tau*t/5)**2)
   for j in range(6):x+=.093*tap(.36+j*3.21,502+j*12,.11)
  elif k==206:
   f=58+a*8+18*np.sin(math.tau*t/5.2)-9*np.clip(t/5.2,0,1);p=math.tau*np.cumsum(f)/SR
   x=(.48*np.sin(p)+.24*np.sin(2.03*p)+.43*bp(45,885)+.27*bp(297,1670))*e([(0,0),(.54,.13),(1.6,.73),(2.35,1),(3.02,.65),(4.27,.34),(5.2,0)])
   if a==2:x=hs.filt(x,'lowpass',390)+.16*np.roll(x,int(.072*SR))
  elif k==211:
   x=(.50*bp(22,192)+.53*bp(192,941)+.29*bp(765,3490))*e([(0,0),(.75,.04),(2.01,.21),(3.85,.51),(5.49,1),(7.68,.76),(9.57,.11),(10.4,0)])
   for j in range(18):
    at=2.37+j*.389;u=np.maximum(t-at,0)
    x+=(t>=at)*np.exp(-u/.36)*.12*bp(373,2319)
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
