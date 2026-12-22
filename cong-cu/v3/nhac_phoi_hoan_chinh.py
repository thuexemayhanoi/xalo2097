"""Phối nguyên bản chủ đề Trâu Sắt và nhận diện 6 giây. Chỉ giao âm thanh."""
import json, math, subprocess, wave
from pathlib import Path
import numpy as np
from scipy import signal
ROOT=Path(__file__).resolve().parents[2]
SR=48000
SEED=20970138
OUT_STEMS=('percussion','diesel','harmonic','theme')
def hz(m): return 440.0*2**((m-69)/12)
def tt(d): return np.arange(round(SR*d))/SR
def db(x):return round(20*math.log10(max(1e-9,float(np.max(np.abs(x))))),3)
def rms_db(x):return db(np.sqrt(np.mean(x*x)))
def env(t,length,a=.01,r=.15):return np.sin(np.pi/2*np.clip(t/a,0,1))**2*np.sin(np.pi/2*np.clip((length-t)/r,0,1))**2
def place(y,x,at,p=0):
    i=round(at*SR); n=min(len(y)-i,len(x))
    if n>0:
        a=(p+1)*math.pi/4
        y[i:i+n,0]+=math.cos(a)*x[:n]; y[i:i+n,1]+=math.sin(a)*x[:n]
def filt(x,high,low=None):
    kind='bandpass' if low else 'highpass'
    return signal.sosfilt(signal.butter(2,[high,low] if low else high,btype=kind,fs=SR,output='sos'),x)
def early(y,taps):
    clean=y.copy()
    for delay,ll,rr in taps:
        j=round(delay*SR)
        y[j:,0]+=ll*clean[:-j,1];y[j:,1]+=rr*clean[:-j,0]
def wav(path,qi):
    with wave.open(str(path),'wb') as w:
        w.setparams((qi.shape[1],3,SR,0,'NONE','not compressed'))
        for i in range(0,len(qi),SR*4):
            q=qi[i:i+SR*4].astype('<i4').view(np.uint8).reshape(-1,4)
            w.writeframes(q[:,:3].copy().tobytes())
    with wave.open(str(path),'rb') as w: assert w.getframerate()==SR and w.getsampwidth()==3 and w.getnframes()==len(qi)
def pcmread(p):
    with wave.open(str(p),'rb') as w: b=np.frombuffer(w.readframes(w.getnframes()),dtype=np.uint8).astype(np.int32).reshape(-1,3)
    u=b[:,0]|b[:,1]<<8|b[:,2]<<16
    return ((u^0x800000)-0x800000).reshape(-1,2)
def create(code,path):
    ident=(code=='NHAC-034')
    dur=6 if ident else 40
    n=dur*SR
    random=np.random.default_rng(SEED+int(code[-3:]))
    layers={s:np.zeros((n,2),np.float64) for s in OUT_STEMS}
    perc,bass,bed,key=[layers[s] for s in OUT_STEMS]
    def thud(at,vol=.19,p=0,hit='steel'):
        length=.68 if hit=='steel' else .29;t=tt(length)
        if hit=='steel':
            phase=2*np.pi*(52*t+2.3*(1-np.exp(-23*t)))
            x=(.50*np.sin(phase)+.15*np.sin(2.31*phase+.5))*np.exp(-t/.162)
            for i,f in enumerate([263,449,710,1132,1943]):
                x+=.045*(1.-i*.13)*np.sin(2*np.pi*f*t+.13*i)*np.exp(-t/(.096/(i+1)))
            x+=.15*filt(random.standard_normal(len(t)),720,6100)*np.exp(-64*t)
        else:
            x=(.36*np.sin(2*np.pi*154*t)+.13*np.sin(2*np.pi*271*t))*np.exp(-t/.055)+.09*filt(random.standard_normal(len(t)),920,4900)*np.exp(-t/.023)
        place(perc,x*env(t,length,.003,.052)*vol,at,p)
    def piston(at,m,d,g=.15, rough=.5):
        t=tt(d);w=2*np.pi*hz(m)
        ph=w*t+(.31*rough)*np.sin(2*np.pi*1.05*t)
        sub=.68*np.sin(ph)+.19*np.sin(2.001*ph)+.12*np.sin(3.0*ph+.35)+.05*np.sin(4.01*ph+.30)
        r=.14*filt(random.standard_normal(len(t)),90,510)*rough*(.55+.45*np.sin(2*np.pi*2.84*t)**2)
        place(bass,(sub+r)*env(t,d,.07,.23)*g,at)
    def bowed(at,m,d,g,p,bright):
        t=tt(d);f=hz(m);ph=2*np.pi*t*f+.07*np.sin(2*np.pi*.84*t)
        base=.46*np.sin(ph)+(.14+.12*bright)*np.sin(2.005*ph+.49)+.115*np.sin(3.00*ph+.52)+.07*np.sin(4.016*ph+.18)
        chiff=filt(random.standard_normal(len(t)),1250,5300)*.024*np.exp(-16*t)
        y=(base+chiff)*(.79+.21*np.exp(-t/.64))*env(t,d,.028,.34)
        place(key,y*g,at,p)
    def glass(at,m,d,g,p):
        t=tt(d);f=hz(m)
        x=(.54*np.sin(2*np.pi*f*t)+.19*np.sin(2*np.pi*f*2.0008*t+.05)+.11*np.sin(2*np.pi*f*3.003*t+.28)+.042*np.sin(2*np.pi*f*6.011*t))
        x*=env(t,d,.41,.41)*(.93+.07*np.sin(2*np.pi*.48*t))
        place(bed,x*g,at,p)
    if ident:
        # Nhận diện ngắn: hai nhịp gõ, một câu giai điệu, viết riêng cho sáu giây.
        for at,v,mode,pan in [(0,.43,'steel',0),(.63,.17,'lock',-.24),(1.26,.31,'steel',0),(3.94,.28,'steel',0)]:
            thud(at,v,pan,mode)
        piston(.04,26,1.95,.32,.55);piston(2.13,24,1.11,.21,.45);piston(3.92,26,1.56,.31,.47)
        for at,m,d,g,p,b in [(0.13,50,1.28,.39,-.08,.68),(.78,50,.83,.20,.11,.48),(1.42,53,1.18,.39,-.13,.53),(2.75,48,1.14,.23,.08,.38),(3.97,50,1.74,.43,0,.51),(4.01,62,1.40,.21,.27,.8)]:
            bowed(at,m,d,g,p,b)
        for m,v,p in [(38,.17,-.42),(45,.11,.48),(57,.069,.1)]:glass(.54,m,4.79,v,p)
        cuts=[0,3.9,6]
        phrases=['0: va thép và tín hiệu','1,26: câu đáp mô-típ','3,9: đỉnh của dấu hiệu và đuôi âm','6: kết sạch']
    else:
        nsteps=[0,8,16,24,32]
        for i,at in enumerate(nsteps):
            force=[.67,.87,.96,1,.74][i]
            root=[26,26,24,29,26][i]
            for dt,lvl,pan,mode in [(0,.32,0,'steel'),(1.74,.115,-.30,'lock'),(2.18,.16,0,'steel'),(3.52,.075,.22,'lock'),(4.03,.26,0,'steel'),(5.40,.075,-.19,'lock'),(6.19,.15,0,'steel')]:
                thud(at+dt,lvl*force,pan,mode)
            for dt,delta,d,g in [(0,0,1.39,.285),(1.72,0,.54,.14),(2.23,7,1.30,.22),(4.00,0,1.37,.25),(6.03,3,1.28,.17)]:
                piston(at+dt,root+delta,d,g*force,.39+.085*i)
            chords=[(38,45,53),(38,45,50),(36,43,51),(41,48,55),(38,45,50)]
            for k,m in enumerate(chords[i]):
                glass(at+.35,m,6.75,.12*force*(.91**k),[-.58,.56,.13][k])
            # Chủ đề D D F C; biến thể cao dành cho đỉnh đoạn.
            motifs=[(50,50,53,48),(50,50,53,48),(48,48,51,46),(53,53,57,55),(50,50,53,50)]
            for k,(dt,d,g) in enumerate([(0.25,1.71,.31),(1.65,.87,.19),(2.50,1.48,.36),(4.11,1.98,.30)]):
                m=motifs[i][k];bowed(at+dt,m,d,g*force,[0,-.17,.11,-.08][k],.36+.07*i)
                if i in (1,3) and k in (0,2):bowed(at+dt+.039,m+12,d*.86,g*.35*force,.28,.65)
            if i==3:
                bowed(at+5.65,62,1.55,.34,.24,.82)
                thud(at+5.91,.15,.39,'lock');thud(at+6.65,.13,-.40,'lock')
            if i==4:
                bowed(at+5.12,50,2.03,.33,.02,.48);bowed(at+5.15,57,1.78,.11,.23,.55)
        cuts=[0,8,16,24,32,40]
        phrases=['0: tín hiệu máy đầu tiên','8: chủ đề rõ','16: lớp tối nhường lời thoại','24: mở rộng cao trào','32: trở lại chủ đề và kết','40: kết sạch']
    # Phản xạ ngắn gợi gara, bass giữ mono; mỗi stem đã được trừ DC/siêu trầm.
    early(perc,[(.017,.11,.07),(.039,.073,.10),(.082,.039,.042)])
    early(key,[(.023,.132,.104),(.048,.084,.093),(.089,.061,.053),(.142,.031,.037)])
    early(bed,[(.053,.10,.09),(.113,.055,.068)])
    for layer in layers.values():
        layer[:]=signal.sosfilt(signal.butter(2,26,fs=SR,btype='highpass',output='sos'),layer,axis=0)
        # Marked edit boundaries have a small gain valley, not a discontinuous gate.
        if not ident:
            k=round(.15*SR)
            taper=1-.78*np.cos(np.linspace(-np.pi/2,np.pi/2,2*k))**2
            for cut in cuts[1:-1]:layer[round(cut*SR)-k:round(cut*SR)+k]*=taper[:,None]
        a=round(.025*SR);b=round((.40 if ident else .75)*SR)
        layer[:a]*=(np.sin(np.linspace(0,np.pi/2,a))**2)[:,None]
        layer[-b:]*=(np.sin(np.linspace(np.pi/2,0,b))**2)[:,None]
    mix=sum(layers.values())
    # Apply one mastering gain before 24-bit summation, so bouncing stems recreates the master.
    tr=float(np.max(np.abs(signal.resample_poly(mix,4,1,axis=0))))
    g=10**(-3.82/20)/tr
    d=path/'v3';d.mkdir(exist_ok=True)
    rows=[]; qtotal=np.zeros_like(mix,dtype='int32')
    def out(name,v):
        path=d/name;wav(path,v)
        rr=pcmread(path);assert np.array_equal(rr,v)
        rr=rr.astype(np.float64)/8388607.
        meta=dict(tep=name,giay=round(len(rr)/SR,5),dbfs_peak=db(rr),dbtp_4x=db(signal.resample_poly(rr,4,1,axis=0)),dbfs_rms=rms_db(rr),bytes=path.stat().st_size)
        assert meta['dbfs_peak']<=-3.0 and meta['dbtp_4x']<=-3.0
        assert path.stat().st_size<50_000_000
        rows.append(meta);return path
    for stem,z in layers.items():
        q=np.round(z*g*8388607).astype(np.int32);qtotal+=q
        out(f'{code}-{stem}.wav',q)
    master=out(f'{code}-mix.wav',qtotal)
    assert np.array_equal(sum(pcmread(d/f'{code}-{k}.wav') for k in OUT_STEMS),pcmread(master))
    if not ident:
        k=5*SR; j=int(.44*SR); tag=qtotal[:k].copy();tag[-j:]=np.round(tag[-j:]*((np.cos(np.linspace(0,np.pi/2,j))**2)[:,None])).astype(np.int32)
        out(f'{code}-dau-hieu-5s.wav',tag)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(master),'-lavfi','showspectrumpic=s=640x360:legend=disabled',str(d/'preview.png')],check=True)
    notes={'ma':code,'cap':'V3','trang_thai':'Chờ QA độc lập','nguon':'Bản phối viết và tạo âm thủ tục riêng cho Xá Lộ 2097, giữ tế bào giai điệu Trâu Sắt từ V2, không mẫu âm ngoài. Có tái dùng ý tưởng nhạc tổng hợp từ am-thanh/hmusic.py, không chép nhạc có sẵn.','giay_phep':'Bản gốc của dự án, không phụ thuộc mẫu âm bên thứ ba.','seed':SEED+int(code[-3:]),'dinh_dang':'WAV PCM24 48 kHz stereo','thang_gioi_han':'Đỉnh mẫu và đỉnh ước nội suy 4× đều ≤ -3 dB; bốn lớp cộng chính xác đến mẫu PCM24 cho bản tổng.','nhip_bpm':60,'motif':'D3 D3 F3 C3 (chuyển quãng phù hợp với bản nhận diện)','so_stem':4,'diem_cat_giay':cuts,'huong_dan_cat':phrases,'dau_hieu_ngan_giay':6 if ident else 5,'file':rows}
    if ident: notes['motif']='D3 D3 F3 C3, đối quãng D4 ở kết'
    (d/'status.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2)+'\n')
    print('V3_MUSIC',code,len(rows),[(z['tep'],z['dbfs_peak'],z['dbtp_4x']) for z in rows],flush=True)
if __name__=='__main__':
    for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
        if a['code'] in ('NHAC-001','NHAC-034'):create(a['code'],ROOT/a['dir'])
