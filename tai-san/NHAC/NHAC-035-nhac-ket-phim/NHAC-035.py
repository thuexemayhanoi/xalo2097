"""Kết phim V1, biến tấu nguyên bản mô-típ NHAC-001, phối thử không dùng bản thu."""
from pathlib import Path
import math,subprocess
import numpy as np

d=Path(__file__).resolve().parent
sr=48000; dur=28.5
bus=np.zeros(round(sr*dur))
phrase=[(0,38,3.0),(2.10,38,1.4),(4.14,41,1.75),(6.22,36,2.70),
        (8.28,38,2.40),(10.35,45,1.78),(12.41,43,2.0),(14.48,41,2.1),
        (16.55,45,2.8),(18.60,43,2.0),(20.69,41,1.9),(22.76,36,1.8),
        (24.83,38,3.5)]
def add(at,y):
 start=round(at*sr); n=min(len(y),len(bus)-start)
 bus[start:start+n]+=y[:n]
def instrument(at,length,midi,gain,tone):
 t=np.arange(round(length*sr))/sr; f=440*2**((midi-69)/12); p=math.tau*f*t
 if tone=='bass':
  y=(np.sin(p)+.28*np.sin(2*p+.22)+.15*np.sin(3*p))*np.exp(-t/1.35)
  env=np.minimum(np.clip(t/.041,0,1),np.clip((length-t)/.37,0,1))
 elif tone=='lead':
  y=(.85*np.sin(p)+.21*np.sin(2.016*p)+.10*np.sin(3.12*p))*np.exp(-t/.79)
  env=np.minimum(np.clip(t/.09,0,1),np.clip((length-t)/.48,0,1))
 else:
  y=(.8*np.sin(p)+.17*np.sin(1.006*p+.34)+.10*np.sin(2*p+.62))*(.91+.09*np.sin(t*math.tau*.37))
  env=np.minimum(np.clip(t/.76,0,1),np.clip((length-t)/.94,0,1))
 add(at,gain*y*env)
for j,(at,m,l) in enumerate(phrase):
 instrument(at,l,m,.22 if j<10 else .18,'bass')
 instrument(at+.16,l,m+12,.105 if j not in (3,11,12) else .17,'lead')
for start,key in [(0,38),(6.22,36),(12.41,41),(18.6,43),(24.03,38)]:
 for off,g in [(0,.057),(7,.043),(12,.024)]:instrument(start,min(6.2,dur-start),key+off,g,'pad')
for at in [0.04,2.07,4.14,6.2,8.28,10.35,12.41,14.48,16.55,20.69,24.83]:
 t=np.arange(round(.42*sr))/sr
 y=(np.sin(math.tau*55*t)+.17*np.sin(math.tau*181*t+.26))*np.exp(-t/.09)*(1-np.exp(-t/.008))
 add(at,.091*y)
bus[:sr//8]*=np.linspace(0,1,sr//8)
fade=int(.92*sr);bus[-fade:]*=np.linspace(1,0,fade)
bus*=10**(-4.3/20)/max(np.abs(bus).max(),1e-9)
output=d/'NHAC-035-v1.wav'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','pipe:0','-c:a','pcm_s24le',str(output)],input=bus.astype('<f4').tobytes(),check=True)
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(output),'-lavfi','showspectrumpic=s=640x360:legend=disabled',str(d/'preview.png')],check=True)
