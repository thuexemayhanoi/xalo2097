#!/usr/bin/env python3
"""Reproducible original drafts; no downloaded field recordings. WAV goes outside Git."""
from pathlib import Path
import argparse, json
import numpy as np
from scipy.signal import chirp, butter, sosfilt
import soundfile as sf
from ocean_audio import cue
SR=48000

def score(name,t):
    style={"suspense": (55, [0,3,10,1], .65), "explore":(98,[0,7,14,9],.93), "heroic":(73.42,[0,4,7,12],1.27)}[name]
    base, notes, speed=style; n=np.zeros_like(t)
    for j,m in enumerate(notes):
        offset=.43*j/speed
        z=np.maximum(0,t-offset)
        f=base*2**(m/12)
        n += (.7*np.sin(2*np.pi*f*z)+.19*np.sin(2*np.pi*2.001*f*z))*(t>=offset)*np.minimum(z/.14,1)*np.exp(-z*(.8+j*.13))
    return n+.08*np.sin(2*np.pi*base*t)

def audio(name,d=4.2):
    t=np.arange(round(SR*d))/SR
    if name in ('suspense','explore','heroic'):y=score(name,t)
    elif name=='tone52_synthetic': y=np.sin(2*np.pi*52*t)*(np.maximum(0,np.sin(np.pi*t/2.05))**2)
    elif name=='bloop_synthetic':
        rnd=np.random.default_rng(91).normal(size=len(t))
        band=sosfilt(butter(2,[28,440],btype='bandpass',fs=SR,output='sos'),rnd)
        y=.41*band+.34*chirp(t,32,3.5,95,method='quadratic')*np.exp(-((t-2.4)/1.2)**2)
    else:y=cue(name,d,SR)
    y=y*np.clip(np.minimum(t/.17,(d-t)/.17),0,1)
    return np.asarray(y*.62/max(1e-8,float(np.max(np.abs(y)))),dtype=np.float32)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--defs',type=Path,required=True);args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for model in ('AT002','AT003','AT004','AT005'):
        p=args.defs/(model+'.json'); a=json.loads(p.read_text())
        y=[]
        for name in a['cues']:
            v=audio(name)
            assert len(v)==round(SR*4.2) and np.isfinite(v).all() and np.max(np.abs(v))<.63
            assert np.array_equal(v,audio(name))
            sf.write(args.out/f'{model}-{name}.wav',v,SR,subtype='PCM_16')
            y.append(v)
        v=np.concatenate(y)
        a['waveform']=[round(float(z[np.argmax(np.abs(z))]),3) for z in np.array_split(v,108)]
        a['audio_qa']={'sample_rate_hz':SR,'duration_each_s':4.2,'sample_peak_linear':round(float(np.max(np.abs(v))),3),'listen_review':'PENDING'}
        p.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
        print(f'{model}: {len(y)} WAV; deterministic PCM and finite/safe peak; not listening QA')
if __name__=='__main__':main()
