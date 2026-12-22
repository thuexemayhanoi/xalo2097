"""V3 close Foley candidates, Film 01. Original synthesis plus corresponding V2 source.
No grade assigned: workbook marks eight sounds for V3, but the category rubric says N/A.
Run from any directory: python cong-cu/v3/sfx_trau_sat.py [SFX-001 ...]
"""
from pathlib import Path
import json, hashlib, math, sys, time, wave
import numpy as np
from scipy import signal
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FS = 48_000
CODES = dict(zip((1,2,3,4,6,7,8,9), (
    'Đề máy hụt', 'Nổ máy lần đầu', 'Chạy cầm chừng', 'Tăng tốc',
    'Sang số', 'Phanh gấp', 'Tắt máy', 'Còi hơi'
)))
DESIGN = {
    1: 'Hai loạt rơ-le và bánh răng đề theo sức kéo, tiếng vỏ rung ngay đầu mỗi lần, không nổ máy.',
    2: 'Hai lần đề rỗng tách biệt, lần ba bắt lửa rồi ổn định về nền gầm dầu.',
    3: 'Nhịp nổ và họa âm tuần hoàn, xung cổ xả không đồng biên, rền nhẹ ổ đỡ.',
    4: 'Hai nhịp lên ga, tiếng hút và rền gầm tăng theo tải; khép đúng chu kỳ 20 giây.',
    6: 'Gầm rơi vòng tua, hai tiếng gài khớp cơ khí, rồi vòng tua lên lại.',
    7: 'Rít lốp đi từ sáng sang trầm, ma sát ngắt nhịp trên nền sỏi, xì van nén nhẹ.',
    8: 'Vòng tua và thân tiếng rơi dần, hai tiếng khung dội và tiếng tạch cuối.',
    9: 'Hai nốt hơi theo van mở, đặc hơn khi đủ áp rồi nhả hơi khi dừng.'
}
def db(a):
    return float(20*np.log10(max(float(a),1e-12)))

def load_pcm24(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getsampwidth(),w.getnchannels(),w.getframerate())==(3,2,FS),path
        b=np.frombuffer(w.readframes(w.getnframes()),dtype=np.uint8).reshape(-1,3)
    u=b[:,0].astype(np.int32)+(b[:,1].astype(np.int32)<<8)+(b[:,2].astype(np.int32)<<16)
    return ((u ^ 0x800000)-0x800000).reshape(-1,2)/8388608.0

def save_pcm24(path, x):
    assert np.isfinite(x).all() and -1<x.min()<=x.max()<1
    b=np.rint(x*8388608).astype('<i4').view(np.uint8).reshape(-1,4)[:,:3].copy()
    with wave.open(str(path),'wb') as w:
        w.setparams((2,3,FS,0,'NONE','not compressed')); w.writeframes(b.tobytes())

def bp(x, lo, hi, loop=False, axis=0):
    # pad with adjacent period to flush filter history without a fake silence on loops.
    sos=signal.butter(3,[lo,hi],btype='bandpass',fs=FS,output='sos')
    if loop:
        n=round(.25*FS)
        return signal.sosfiltfilt(sos,np.concatenate((x[-n:],x,x[:n])),axis=axis)[n:-n]
    return signal.sosfiltfilt(sos,x,axis=axis)

def envelope(t, points):
    times=np.asarray([x[0] for x in points])
    gains=np.asarray([x[1] for x in points])
    j=np.clip(np.searchsorted(times,t)-1,0,len(times)-2)
    u=np.clip((t-times[j])/(times[j+1]-times[j]),0,1)
    u=u*u*(3-2*u)
    return gains[j]*(1-u)+gains[j+1]*u

def res(t, when, freqs, decay=.045):
    u=np.maximum(0,t-when)
    ang=2*np.pi*u
    x=sum(amp*np.sin(ang*f) for f,amp in freqs)
    return x*np.exp(-u/decay)*np.clip(u/.0015,0,1)*(t>=when)

def harmonics(ph, weights, shape=.30):
    return sum(w*np.sin(ph*h+(h-1)*shape) for h,w in weights)

def close_design(k, j, n):
    loop=k in (3,4)
    t=np.arange(n)/FS
    rng=np.random.default_rng(209700+97*k+j)
    noise1=rng.standard_normal(n)
    noise2=rng.standard_normal(n)
    mech=bp(noise1,100,1100,loop)
    hiss=bp(noise2,2400,7200,loop)
    if k==1:
        x=np.zeros(n)
        for q, at in enumerate((.105+j*.004,.792+j*.012)):
            u=t-at
            env=envelope(u,[(0,0),(.017,1),(.15,.68),(.31+q*.08,.57),(.43+q*.16,0)])
            f=(87+j*6)*(1+.33*np.exp(-np.maximum(0,u)/.047))
            ph=2*np.pi*np.cumsum(f)/FS
            x+=.22*env*harmonics(ph,[(1,.59),(2,.33),(3,.12),(5,.085),(7,.06)])
            x+=.092*env*(.38+np.maximum(0,np.cos(ph*2))**4)*mech
            x+=.14*res(t,at,[(443+j*19,1),(1710,.38),(2286,.14)],.024)
            x+=.045*res(t,at+.41+q*.145,[(520,.8),(1081,.27)],.031)
        return x
    if k==2:
        x=np.zeros(n)
        for at, stop in ((.132,.428),(.608,.925)):
            u=t-at
            g=envelope(u,[(0,0),(.035,1),(.145,.71),(stop-at,.04),(stop-at+.018,0)])
            sweep=(109+j*4)-38*np.exp(-np.maximum(0,u)/.044)
            ph=2*np.pi*np.cumsum(sweep)/FS
            x+=.095*g*harmonics(ph,[(1,.62),(2,.37),(5,.17)])+.07*g*mech
            x+=.10*res(t,at,[(396+j*16,.9),(1480,.53),(2010,.08)],.018)
        start=1.145+j*.012
        g=envelope(t,[(start,0),(start+.18,1),(1.68,.89),(2.56,.57),(7.72,.57),(8,.10)])
        f=envelope(t,[(0,13.8),(1.13,13.8),(1.48,23.9),(2.82,15.65+j*.12),(8,15.3+j*.13)])
        ph=2*np.pi*np.cumsum(f)/FS
        x+=g*(.20*harmonics(ph,[(2,.45),(3,.53),(4,.22),(5,.12),(8,.08),(12,.027)])
              +.18*np.maximum(0,np.cos(3*ph+.25))**6*mech+.038*hiss)
        x+=.16*res(t,start+.065,[(73,1),(228,.39),(488,.08)],.101)
        return x
    if loop:
        f0=(15.6+.72*j) if k==3 else (21.45+.53*j)
        # integer cycles across period, with frequency modulation driven by
        # sinusoids whose periods divide the full 20-second loop exactly.
        f0=round(f0*20)/20
        if k==3:
            f_mod=((.26,4),(.13,1.25),(.07,5))
            load=.52+.11*np.sin(t*2*np.pi/5+.9)+.05*np.sin(t*2*np.pi/2.5+1.8)
        else:
            f_mod=((6.8,10),(.50,5),(.27,2))
            load=.48+.42*np.cos(2*np.pi*t/10)+.08*np.sin(2*np.pi*t/5)
        ph=2*np.pi*f0*t
        for index,(amount,period) in enumerate(f_mod):
            ph+=amount*period*np.sin(2*np.pi*t/period+np.pi*(index*.43+.5))
        det=ph+.17*np.sin(2*np.pi*t/4)
        gas=.60+.40*np.maximum(0,np.sin(3*ph+.64))
        combustion=harmonics(ph,[(2,.40),(3,.52),(4,.20),(6,.14),(9,.078),(12,.033)])
        load=np.clip(load,.12,1)
        return load*(.29*combustion+.11*gas*mech+.036*hiss)+.035*np.sin(det*14+.19)
    if k==6:
        at=.638+j*.012
        shift=.067+j*.006
        f=envelope(t,[(0,23),(at-.11,22),(at+.15,12.1),(at+.27,13.0),(1.58,19.6),(2.44,18.7)])
        ph=2*np.pi*np.cumsum(f)/FS
        e=envelope(t,[(0,0),(.12,.54),(.56,.91),(at+.043,.14),(at+.28,.86),(2.2,.49),(2.5,0)])
        return (.135*e*harmonics(ph,[(2,.64),(3,.27),(7,.12)])+.08*e*mech
                +.29*res(t,at,[(160+j*15,1),(559,.37),(1832,.15)],.060)
                +.17*res(t,at+shift,[(192+j*17,1),(741,.57),(2670,.12)],.037))
    if k==7:
        et=envelope(t,[(0,0),(.154,0),(.213,1),(.646,.63),(.845,.86),(1.24,.46),(1.62,0)])
        f=envelope(t,[(0,1040),(1.03,590-j*26),(1.46,306),(2.5,200)])
        phi=2*np.pi*np.cumsum(f)/FS
        rr=.70+.23*np.sin(2*np.pi*(10.2+j*.8)*t)+.07*np.sin(2*np.pi*19*t+1)
        gran=np.zeros(n)
        for at in np.arange(.27,1.29,.048+j*.008):
            idx=at+rng.uniform(0,.016)
            gran+=.036*res(t,idx,[(rng.uniform(635,1080),.7),(rng.uniform(2110,3660),.41)],.021)
        valve=envelope(t,[(0,0),(.214,0),(.227,.99),(.390,0)])
        return et*(rr*(.145*harmonics(phi,[(1,.54),(2,.18),(3,.06)])+.19*mech)+.107*hiss)+gran+.10*valve*hiss
    if k==8:
        e=envelope(t,[(0,0),(.053,.96),(.819,.83),(1.39,.47),(1.77,.13),(2.2,0)])
        f=envelope(t,[(0,15.5),(1.11,14.5),(1.67,4.6),(2.02,1.6),(2.5,1)])
        ph=2*np.pi*np.cumsum(f)/FS
        at=1.23+j*.02
        return (.24*e*harmonics(ph,[(2,.43),(3,.63),(4,.29),(8,.08)])+.1*e*mech
                +.15*res(t,at,[(119,.85),(347,.36),(778,.19)],.095)
                +.10*res(t,1.77+j*.04,[(78,.9),(220,.47),(1225,.11)],.087))
    if k==9:
        on=.205+j*.009
        off=1.23+j*.143
        e=envelope(t,[(0,0),(on,0),(on+.093,.76),(on+.211,1),(off,.89),(off+.08,.38),(off+.49,0)])
        air=envelope(t,[(0,0),(on-.014,0),(on+.031,.76),(on+.13,.26),(off,.22),(off+.15,1),(off+.35,0)])
        b=146+j*8
        f=b*(.91+.09*np.clip((t-on)/.184,0,1))*(1+.015*np.sin(2*np.pi*4.9*t))
        ph=2*np.pi*np.cumsum(f)/FS
        x=.31*e*harmonics(ph,[(1,.72),(2,.30),(3,.21),(4,.087),(5,.040)])
        x+=.21*e*harmonics(ph*1.492,[(1,.64),(2,.28),(3,.16),(4,.067)])
        return x+.093*air*hiss+.064*res(t,on-.013,[(435,.64),(351,.36)],.026)
    raise ValueError(k)

def seam_safety(x, loop):
    if not loop:
        fade=np.sin(np.linspace(0,np.pi/2,round(.017*FS)))**2
        x[:len(fade)]*=fade[:,None]
        x[-len(fade):]*=fade[::-1,None]
        return x
    # The phase-selected boundary is inside a real engine cycle. Shorten
    # the sample-continuity repair to 0.125 ms per side; do not silence it.
    r=6
    a=x[-r].copy(); b=x[r-1].copy(); mid=(a+b)*.5
    s0=(x[-r]-x[-r-1])*(r-1)
    s1=(x[r]-x[r-1])*(r-1)
    # Midpoint slope is the actual local cycle trend, with the same
    # derivative on each side. The duplicated seam sample is continuous.
    smid=(x[0]-x[-1])*(r-1)
    u=np.linspace(0.,1.,r)[:,None]
    h00=2*u**3-3*u**2+1; h01=-2*u**3+3*u**2
    h10=u**3-2*u**2+u; h11=u**3-u**2
    x[-r:]=h00*a+h10*s0+h01*mid+h11*smid
    x[:r]=h00*mid+h10*smid+h01*b+h11*s1
    # Match the discrete PCM difference on both sides as well as
    # the continuous derivative of the interpolated cycle.
    step=smid/(r-1)
    x[-2]=mid-step
    x[1]=mid+step
    return x

def loop_join_levels(x, at=0):
    # Compare 10 ms flanks and the combined join to 10–100 ms flanks.
    n=round(.01*FS); f=round(.10*FS)
    if at==0:
        left=x[-f:]; right=x[:f]
    else:
        left=x[at-f:at]; right=x[at:at+f]
    energy=lambda a: float(np.mean(a*a))
    l0=energy(left[-n:]); l1=energy(left[:-n])
    r0=energy(right[:n]); r1=energy(right[n:])
    ratios=[max(.00000000001,numerator)/max(.00000000001,denominator)
            for numerator,denominator in ((l0,l1),(r0,r1),(l0+r0,l1+r1))]
    return tuple(10*math.log10(r) for r in ratios)

def pair_splice(near, far):
    # Repair the old V2 seam using a comparable engine cycle from around
    # 10 s: the same cycle of the 2x throttle design, played synchronously
    # for close and distant perspectives.
    r=round(.145*FS)
    guard=round(.050*FS)
    fade_len=r-guard
    hwin=np.hanning(2*fade_len)[0:fade_len]
    mono=near.mean(axis=1)
    a=mono[-r:-guard]
    b=mono[guard:r]
    def corr(x,y):
        return float(np.dot(x,y)/np.sqrt(np.dot(x,x)*np.dot(y,y)+1.e-20))
    center=len(mono)//2
    best=(-100,center)
    def try_donor(q):
        l=mono[q-r:q-guard]; h=mono[q+guard:q+r]
        la=db(np.linalg.norm(l)/max(np.linalg.norm(a),1.e-9))
        lb=db(np.linalg.norm(h)/max(np.linalg.norm(b),1.e-9))
        rank=corr(a*hwin,l*hwin)+corr(b*hwin[::-1],h*hwin[::-1])-.04*(abs(la)+abs(lb))
        return rank,q
    for q in range(center-round(.16*FS),center+round(.16*FS)+1,24):
        best=max(best,try_donor(q))
    seed=best[1]
    for q in range(seed-23,seed+24):
        best=max(best,try_donor(q))
    q=best[1]
    def mend(y):
        repl=y[q-r:q+r].copy()
        before=y[-r:-guard].copy()
        after=y[guard:r].copy()
        def gain(base,patch):
            return np.clip(np.linalg.norm(base)/max(np.linalg.norm(patch),1.e-10),.78,1.28)
        gains=np.linspace(gain(before,repl[:fade_len]),gain(after,repl[-fade_len:]),2*r)
        repl*=gains[:,None]
        angle=np.linspace(0,np.pi*.5,fade_len)[:,None]
        sine=np.sin(angle); cosine=np.cos(angle)
        def cross(x,z):
            # Equal-power for uncorrelated takes; normalize a correlated
            # overlap to avoid a loudness bump when cycles align.
            rho=np.clip(corr(x.ravel(),z.ravel()),-.45,1.)
            return (x*cosine+z*sine)/np.sqrt(1+2*rho*cosine*sine)
        repl[:fade_len]=cross(before,repl[:fade_len])
        repl[-fade_len:]=cross(repl[-fade_len:],after)
        y[-r:]=repl[:r]
        y[:r]=repl[r:]
        return y
    near=mend(near); far=mend(far)
    # Choose a real splice boundary in the first second, after the repair,
    # with stable energies in close and far; identical rotation in both.
    def stats(q):
        d=(*loop_join_levels(near,q),*loop_join_levels(far,q))
        h=max(np.max(np.abs(near[q]-near[q-1])),np.max(np.abs(far[q]-far[q-1])))
        # Favor both energetic flanks and a low instantaneous slope.
        return max(map(abs,d))+.25*sum(map(abs,d))+.50*h,q
    chosen=min(stats(q) for q in range(round(.25*FS),round(1.33*FS),48))[1]
    chosen=min(stats(q) for q in range(chosen-24,chosen+25))[1]
    return tuple(seam_safety(np.roll(y,-chosen,axis=0),True) for y in (near,far))

def delay(m, seconds, loop):
    shift=round(seconds*FS)
    return np.roll(m,shift) if loop else np.concatenate((np.zeros(shift),m[:-shift]))

def make_pair(k, j, x):
    n=len(x)
    loop=k in (3,4)
    add=close_design(k,j,n)
    v=np.mean(x,axis=1)
    side=(x[:,0]-x[:,1])*.5
    # Parallel spectral detail; low fundamentals below 27 Hz filtered to
    # protect headroom, not flatten the original V2 mechanical signature.
    m=bp(v,27,14600,loop)*.92 + bp(add,27,14000,loop)*.76
    edge=bp(add,1700,8200,loop)
    low=bp(m,40,890,loop)
    side=side*.63
    nL=m+side+.067*delay(edge,.009,loop)+.074*delay(low,.018,loop)
    nR=m-side+.058*delay(edge,.014,loop)+.081*delay(low,.021,loop)
    r=bp(m,49,2350 if k in (1,2,3,4,6,8) else 3100,loop)
    bright=bp(m,800,3100,loop)
    fl=.73*r+.16*delay(r,.035,loop)+.12*delay(low,.062,loop)+.042*delay(bright,.088,loop)+.068*delay(low,.151,loop)
    fr=.72*r+.18*delay(r,.042,loop)+.105*delay(low,.071,loop)+.036*delay(bright,.110,loop)+.067*delay(low,.164,loop)
    nearstack=np.column_stack((nL,nR))
    farstack=np.column_stack((fl,fr))
    if loop:
        nearstack,farstack=pair_splice(nearstack,farstack)
    else:
        nearstack=seam_safety(nearstack,False)
        farstack=seam_safety(farstack,False)
    def scale(z, margin_db):
        truepk=np.max(np.abs(signal.resample_poly(z,4,1,axis=0)))
        if not (.0001<truepk<10): raise ValueError(truepk)
        return z*(10**(margin_db/20)/truepk)
    # Measure both sample peak and conservative oversampled peak after saving.
    return scale(nearstack,-4.1),scale(farstack,-12.3)

def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):
            h.update(chunk)
    return h.hexdigest()

def specs(path, ref, expect, loop):
    x=load_pcm24(path)
    r=load_pcm24(ref)
    assert x.shape==r.shape==(expect*FS,2) and path.stat().st_size < 50_000_000
    peak=np.max(np.abs(x))
    truepeak=np.max(np.abs(signal.resample_poly(x,4,1,axis=0)))
    jump=float(np.max(np.abs(x[0]-x[-1])))
    accel=float(np.max(np.abs((x[1]-x[0])-(x[-1]-x[-2]))))
    rms=lambda a: math.sqrt(np.mean(a*a))
    finite=bool(np.isfinite(x).all())
    levels=loop_join_levels(x) if loop else None
    assert finite and db(truepeak)<=-3 and db(peak)<=-3 and (not loop or (jump<=2**-23 and accel<=2*2**-23 and max(map(abs,levels))<4)), (path,jump,accel,levels)
    xf=x.mean(axis=1)
    # RMS differences are recorded, not substitutes for independent audio QA.
    return dict(tep=path.name,nguon_v2=ref.name,sha256=sha256(path),sha256_nguon_v2=sha256(ref),
        bytes=path.stat().st_size,samples=x.shape[0],thoi_luong_giay=expect,
        dinh_dbfs=round(db(peak),3),dinh_4x_dbtp=round(db(truepeak),3),rms_dbfs=round(db(rms(x)),3),
        rong_stereo_tuong_quan=round(float(np.corrcoef(x[:,0],x[:,1])[0,1]),5),
        band_2_7khz_dbfs=round(db(rms(bp(xf,2000,7000,loop))),3),
        chenh_rms_voi_v2_dbfs=round(db(rms(x-r)),3),
        chenhlech_mau_noi_vong=round(jump,8) if loop else None,
        chenhlech_do_doc_noi_vong=round(accel,8) if loop else None,
        chenh_rms_10ms_so_voi_10den100ms_db=dict(zip(('truoc','sau','gop'),map(lambda v:round(v,3),levels))) if loop else None)

def spectro(path, near, far, title, label):
    W,H=640,360
    img=Image.new('RGB',(W,H),(15,25,33)); d=ImageDraw.Draw(img)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    normal=ImageFont.truetype(font_path,13); bold=ImageFont.truetype(font_path,17)
    d.text((15,8),title,fill=(232,239,244),font=bold)
    d.text((15,31),'Kiểm phổ gần / xa  •  thang dBFS chung  •  '+label,fill=(165,185,197),font=normal)
    pleft,pw,ph=15,610,112
    for a,top,z in ((near,68,'GẦN'),(far,226,'XA')):
        m=a.mean(axis=1)
        f,t,s=signal.stft(m,fs=FS,nperseg=4096,noverlap=3584)
        grid=np.geomspace(48,11000,ph)
        rows=np.searchsorted(f,grid).clip(0,len(f)-1)
        zz=np.clip((20*np.log10(np.abs(s[rows,::-1])+1e-8)+82)/64,0,1)[::-1,::-1]
        a0=np.asarray((14,25,35));a1=np.asarray((69,143,164));a2=np.asarray((251,175,91))
        pal=np.vstack([np.linspace(a0,a1,128),np.linspace(a1,a2,128)]).astype('uint8')
        im=Image.fromarray(pal[(zz*255).astype('uint8')]).resize((pw,ph),Image.Resampling.BILINEAR)
        img.paste(im,(pleft,top))
        d.text((pleft,top-19),z+'   48 Hz–11 kHz',fill=(199,214,227),font=normal)
        d.text((pleft,top+ph+2),'0 s',fill=(157,176,189),font=normal)
        d.text((pleft+pw-44,top+ph+2),f'{len(m)/FS:g} s',fill=(157,176,189),font=normal)
    img.save(path)

def run(a):
    start=time.monotonic()
    c=a['code']; k=int(c[-3:]); loop=k in (3,4); expected=20 if loop else 8 if k==2 else 2.5
    path=ROOT/a['dir']; out=path/'v3'; out.mkdir(parents=True,exist_ok=True)
    files=[]; difs=[]
    for j in range(1,3 if loop else 4):
        ref=path/'v2'/f'{c}-{j:02}-gan.wav'
        x=load_pcm24(ref)
        near,far=make_pair(k,j,x)
        assert expected*FS==len(near)
        j_files=[]
        for lab, z in [('gan',near),('xa',far)]:
            dest=out/f'{c}-{j:02}-{lab}.wav'
            save_pcm24(dest,z)
            j_files.append(dict(vi_tri=lab,bien_the=j,**specs(dest,path/'v2'/dest.name,expected,loop)))
        assert j_files[0]['rms_dbfs']-j_files[1]['rms_dbfs']>5
        difs.append(round(j_files[0]['rms_dbfs']-j_files[1]['rms_dbfs'],3))
        files.extend(j_files)
        if j==1: spectro(out/'preview.png',near,far,c+'  •  '+CODES[k],('vòng lặp' if loop else 'một lần'))
    status=dict(ma=c,cap='V3',trang_thai='Cần xác nhận tiêu chuẩn / chờ QA độc lập',diem_qa=None,
        ly_do='Excel dòng tài sản cần V3; trang Tiêu chuẩn dòng Tiếng động ghi V3 Không áp dụng. Bản nâng âm thanh riêng, chưa có điểm QA và không coi là V3 đã đạt.',
        nguon='Âm thanh V2 tổng hợp nguyên bản tương ứng và các lớp Foley mới do dự án tự tổng hợp; không dùng bản ghi, mẫu hoặc giọng bên ngoài.',
        giay_phep='Âm thanh tự tổng hợp, thuộc chủ dự án; không có dữ liệu bên thứ ba.',
        script='cong-cu/v3/sfx_trau_sat.py',thiet_ke=DESIGN[k],
        dinh_dang='PCM 24-bit, 48 kHz, stereo',so_bien_the=2 if loop else 3,lap_vong=loop,
        gan_xa_chenh_rms_db=difs,thoi_gian_xu_ly_giay=round(time.monotonic()-start,2),tep=files)
    (out/'status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
    print(c,len(files),'đã đo kỹ thuật; chưa chấm',flush=True)

if __name__=='__main__':
    req=set(sys.argv[1:]); choices={f'SFX-{k:03}' for k in CODES}; assert req<=choices, req-choices
    r=json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())
    for asset in r['assets']:
        if asset['code'] in (req or choices):
            run(asset)
