"""keys (EXR light groups) -> denoise -> depth reprojection to every frame -> per-frame light mix, smoke, sparks, bloom, grade -> video"""
import numpy as np,json,cv2,sys,os,ctypes,subprocess
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(2)
st=json.load(open("state.json")); F,S1,S2=st["F"],st["S1"],st["S2"]; W,H=1280,536; SH=[(1,S1),(S1+1,S2),(S2+1,F)]
CAM=[None]+[np.array(c["m"]) for c in st["cam"]]; LENS=[None]+[c["lens"] for c in st["cam"]]; TR=[None]+[np.array(m) for m in st["truck"]]; WP=np.array([-1.46,-2.62,.86])
A=sys.argv; ap=lambda k,d:A[A.index(k)+1] if k in A else d
KEYD=ap("--exr","exr"); keys=sorted(int(f[1:5]) for f in os.listdir(KEYD) if f.endswith(".exr"))
G=lambda f:("lanh","am","han") if f<=S1 else ("lanh","am","pha")
os.makedirs("dn",exist_ok=True)
def getkey(k):
    p=f"dn/k{k:04d}.npz"
    if not os.path.exists(p):
        import dn; r=dn.process(f"{KEYD}/f{k:04d}.exr",G(k)); np.savez(p,**{a:b.astype(np.float16 if a!="z" else np.float32) for a,b in r.items()})
    r=np.load(p); return {a:r[a].astype(np.float32) for a in r.files}
cache={}
def key(k):
    if k not in cache:
        for q in [q for q in cache if q<k-14]: cache.pop(q)
        cache[k]=getkey(k)
    return cache[k]
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
restcam=json.load(open("rest.json")) if os.path.exists("rest.json") else None
def proj(P,cam,lens):
    M=np.linalg.inv(cam); q=P@M[:3,:3].T.astype(np.float32)+M[:3,3].astype(np.float32); z=np.maximum(-q[...,2],1e-3); s=lens/36*W; return q[...,0]/z*s+W/2-.5,-q[...,1]/z*s+H/2-.5
def world(z,cam,lens):
    s=36/lens/W; d=np.dstack([(gx+.5-W/2)*s,-(gy+.5-H/2)*s,-np.ones_like(gx)]); z=np.minimum(z,60)[...,None]; return (d*z)@cam[:3,:3].T.astype(np.float32)+cam[:3,3].astype(np.float32)
def warpto(k,f):
    """backward map from key k (rest pose) to frame f (real camera + shaking truck)"""
    K=key(k); P=world(K["z"],np.array(restcam[k-1]),LENS[k]); t=K["id"]==1
    if f>=88: P[t]=P[t]@TR[f][:3,:3].T.astype(np.float32)+TR[f][:3,3].astype(np.float32)
    u,v=proj(P,CAM[f],LENS[f]); fx=(u-gx).astype(np.float32); fy=(v-gy).astype(np.float32); mx,my=gx-fx,gy-fy
    for _ in range(3): a=cv2.remap(fx,mx,my,1,borderMode=cv2.BORDER_REPLICATE); b=cv2.remap(fy,mx,my,1,borderMode=cv2.BORDER_REPLICATE); mx,my=gx-a,gy-b
    e=np.abs(cv2.remap(fx,mx,my,0,borderMode=1)+mx-gx)+np.abs(cv2.remap(fy,mx,my,0,borderMode=1)+my-gy); bad=((e>1.2)|(mx<0)|(my<0)|(mx>W-1)|(my>H-1)).astype(np.float32); return K,mx,my,cv2.GaussianBlur(bad,(0,0),1.2)
def plate(f):
    a,b=[s for s in SH if s[0]<=f<=s[1]][0]; ks=[k for k in keys if a<=k<=b]; lo=max([k for k in ks if k<=f],default=ks[0]); hi=min([k for k in ks if k>=f],default=ks[-1]); u=0 if hi==lo else (f-lo)/(hi-lo); R={}; WS=0
    for k,w in ((lo,1-u),(hi,u)) if hi!=lo else ((lo,1.0),):
        if w<=0: continue
        K,mx,my,bad=warpto(k,f); ww=(w*(1-.985*bad))[...,None]
        for g in G(f): R[g]=R.get(g,0)+ww*cv2.remap(K[g],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0)
        R["z"]=R.get("z",0)+ww[...,0]*cv2.remap(np.minimum(K["z"],60),mx,my,1,borderMode=1); WS=WS+ww
    for g in G(f): R[g]/=WS
    R["z"]/=WS[...,0]; return R
fogl=ctypes.CDLL("./fog.so"); fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
def fog(f,z,weld,head):
    w,h=W//4,H//4; d=cv2.erode(cv2.resize(z,(w,h),interpolation=cv2.INTER_AREA),None).astype(np.float32); d=np.ascontiguousarray(d); o=np.zeros((h,w,4),np.float32); cam=np.ascontiguousarray(CAM[f][:3].astype(np.float32)); wp=WP.astype(np.float32) if weld>0 else None
    puff=0 if f<130 else min(1.0,(f-130)/26)
    fogl.fog(fp(cam),ctypes.c_float(LENS[f]),w,h,fp(d),ctypes.c_float(f/24),fp(wp) if wp is not None else None,int(head>0),ctypes.c_float(puff),fp(o),56,f)
    o=cv2.GaussianBlur(o,(0,0),1.1); return cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
# ---- sparks: ballistic, bounce on concrete, 6 sub-steps a frame
rng=np.random.default_rng(8); SP=[]
SUB=6; dt=1/24/SUB
def simulate():
    P=np.zeros((0,3));V=np.zeros((0,3));L=np.zeros(0);L0=np.zeros(0); hist={}
    for f in range(1,S1+1):
        path=[P.copy()]; n0=len(P)
        for s in range(SUB):
            if st["weld"][f]>.3:
                m=rng.poisson(11 if rng.random()>.1 else 34); th=rng.uniform(0,2*np.pi,m); sp=np.abs(rng.normal(2.6,1.5,m)); up=rng.uniform(-.35,.9,m); d=np.stack([np.cos(th)*np.sqrt(1-np.minimum(up**2,.99)),np.sin(th)*np.sqrt(1-np.minimum(up**2,.99)),up],1)+np.array([-.35,-.45,.05]); P=np.vstack([P,WP+rng.normal(0,.012,(m,3))]); V=np.vstack([V,d*sp[:,None]]); l=rng.exponential(.38,m)+.10; L=np.r_[L,l]; L0=np.r_[L0,l]
                path=[np.vstack([q,P[len(q):]]) for q in path]
            V[:,2]-=9.81*dt; V*=1-.9*dt; P=P+V*dt; hit=P[:,2]<.012; P[hit,2]=.012; V[hit,2]*=-rng.uniform(.25,.55,hit.sum()); V[hit,:2]*=rng.uniform(.5,.85,(hit.sum(),1)); inside=(np.abs(P[:,0])<1.12)&(P[:,1]>-3.05)&(P[:,2]>.5)&(P[:,2]<2.6); V[inside,0]*=-.4; P[inside,0]=np.sign(P[inside,0])*1.13; L=L-dt; path.append(P.copy())
        hist[f]=(np.stack(path,1),L/np.maximum(L0,1e-3)); a=L>0; P,V,L,L0=P[a],V[a],L[a],L0[a]
    return hist
HIST=simulate()
def sparks(f,z):
    lay=np.zeros((H,W,3),np.float32)
    if f not in HIST: return lay
    path,life=HIST[f]
    if not len(path): return lay
    im=np.zeros((H,W),np.uint8); M=np.linalg.inv(CAM[f]); core=np.zeros((H,W,3),np.float32)
    for q in np.argsort(life):
        if life[q]<=0: continue
        pp=path[q]; c=pp@M[:3,:3].T+M[:3,3]; zz=-c[:,2]; s=LENS[f]/36*W; u=c[:,0]/zz*s+W/2; v=-c[:,1]/zz*s+H/2; i,j=int(u[-1]),int(v[-1])
        if not(0<=i<W and 0<=j<H) or zz[-1]>z[j,i]+.10: continue
        x=life[q]; col=(4.6*x**.6*np.array([1,.36+.30*x*x,.07+.24*x**3])).tolist(); cv2.polylines(core,[np.round(np.stack([u,v],1)*16).astype(np.int32)],False,col,1 if zz[-1]>3.2 else 2,cv2.LINE_AA,4)
    return core
# ---- dust motes drifting in the light
DU=rng.uniform([-4.5,-8,0.1],[5,1,3.6],(1500,3)); DV=rng.normal(0,.05,(1500,3)); DS=rng.uniform(.4,1,1500)
def dust(f,z,foglum):
    lay=np.zeros((H,W),np.float32); P=DU+DV*f/24+np.stack([.03*np.sin(f*.05+DU[:,1]*5),0*DU[:,0],.02*np.cos(f*.04+DU[:,0]*7)],1); M=np.linalg.inv(CAM[f]); c=P@M[:3,:3].T+M[:3,3]; zz=-c[:,2]; s=LENS[f]/36*W
    for q in np.where(zz>.5)[0]:
        u=c[q,0]/zz[q]*s+W/2; v=-c[q,1]/zz[q]*s+H/2; i,j=int(u),int(v)
        if 0<=i<W and 0<=j<H and zz[q]<z[j,i]: cv2.circle(lay,(int(u*16),int(v*16)),int(16*min(2.6,1.5/zz[q]+.35)),float(DS[q]*min(1.2,foglum[j,i]*2.2)/(1+.10*zz[q])),-1,cv2.LINE_AA,4)
    return lay
def flare(im,f,head,z):
    if head<=0: return im
    M=np.linalg.inv(CAM[f]); add=np.zeros((H//4,W//4,3),np.float32); X,Y=np.meshgrid(np.arange(W//4)*4+2,np.arange(H//4)*4+2)
    for sx in(-1,1):
        p=np.array([sx*.80,-2.86,1.10]); p=TR[f][:3,:3]@p+TR[f][:3,3]; c=M[:3,:3]@p+M[:3,3]; zz=-c[2]; s=LENS[f]/36*W; u=c[0]/zz*s+W/2; v=-c[1]/zz*s+H/2; r=np.hypot(X-u,Y-v); R0=.14/zz*s
        cs=max(0,(CAM[f][:3,3]-p)@np.array([0,-1,-.02])/np.linalg.norm(CAM[f][:3,3]-p))**3
        st_=np.exp(-np.abs(Y-v)/(R0*.10+1.5))*np.exp(-np.abs(X-u)/(W*.17)); add+=cs*head*((.34 if f<=S2 else .50)*np.exp(-r/(R0*1.4))[...,None]*np.array([1,.78,.52])+(.03 if f<=S2 else .11)*np.exp(-r/(R0*5))[...,None]*np.array([1,.74,.48])+(.10 if f<=S2 else .24)*st_[...,None]*np.array([1,.84,.66])).astype(np.float32)
    return im+cv2.resize(add,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
def tone(x): x=np.maximum(x,0)*1.0; return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
OW,OH=1920,804; yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32); VIG=1-.42*np.clip(((xx-OW/2)/(OW/2))**2*.62+((yy-OH/2)/(OH/2))**2*.42,0,1)**1.25
def frame(f):
    R=plate(f); wv=st["weld"][f]; hv=st["head"][f]; hb=max(0,hv)
    amb=.98 if f<=S1 else 1.10
    im=R["lanh"]*amb+R["am"]*2.0
    if f<=S1: im+=R["han"]*wv*1.45
    else: q=np.minimum(R["pha"],22); m=q.max(2,keepdims=True); far=np.clip((m-1.2)/6,0,1)*(world(R['z'],CAM[f],LENS[f])[...,2:3]>.07); q=q/(1+.55*np.maximum(m-.5,0)*(1-far)); im+=q*np.array([1,1.10,1.38],np.float32)*hb*(.42 if f<=S2 else .85)
    fg=fog(f,R["z"],wv if f<=S1 else 0,hb if f>S1 else 0); T=fg[...,3:4]
    im=im*T+fg[...,0:1]*np.array([.26,.44,.90],np.float32)*(1.05 if f<=S1 else .62)+fg[...,1:2]*np.array([.50,.72,1.0],np.float32)*wv*1.45+fg[...,2:3]*np.array([1,.76,.48],np.float32)*hb*(.30 if f<=S2 else .80)
    fl=fg[...,0]*1.2+fg[...,1]*wv*2.6+fg[...,2]*hb*.9; im+=dust(f,R["z"],fl)[...,None]*np.array([.8,.85,1],np.float32)*.5
    if f<=S1:
        im+=sparks(f,R["z"]); 
        if wv>0: # arc core glow, partly hidden by the bumper corner
            M=np.linalg.inv(CAM[f]); c=M[:3,:3]@WP+M[:3,3]; s=LENS[f]/36*W; u=-c[0]/c[2]*s+W/2; v=c[1]/c[2]*s+H/2; r=np.hypot(gx-u,gy-v); im+=(wv*(20*np.exp(-(r/3.0)**2)+.9*np.exp(-r/14)+.11*np.exp(-r/70)))[...,None]*np.array([.68,.86,1.12],np.float32)
    im=flare(im,f,hb if f>S1 else 0,R["z"])
    im=im.astype(np.float32); q=cv2.resize(np.minimum(im,14),(W//4,H//4),interpolation=cv2.INTER_AREA); br=np.maximum(q-.75,0); bl=cv2.GaussianBlur(br,(0,0),2.2)*.16+cv2.GaussianBlur(br,(0,0),7)*.075+cv2.GaussianBlur(br,(0,0),22)*.04; im+=cv2.resize(bl,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
    im=tone(im*1.05).astype(np.float32); im=cv2.resize(np.sqrt(im),(OW,OH),interpolation=cv2.INTER_LANCZOS4).clip(0,1)**2; im=im*(.80+.20*np.clip(im/.10,0,1))
    lum=im@np.array([.2126,.7152,.0722],np.float32); im=lum[...,None]+(im-lum[...,None])*1.16
    sh=(1-np.clip(lum*2.6,0,1))[...,None]; hi=np.clip(lum*1.5-.35,0,1)[...,None]; im=im+sh*np.array([-.004,.0015,.0075],np.float32)+hi*np.array([.012,.002,-.016],np.float32)
    im=np.clip(im*VIG[...,None],0,1)**(1/2.2); bl=cv2.GaussianBlur(im,(0,0),1.1); im=im+(im-bl)*.30
    r2=np.random.default_rng(f); g=cv2.GaussianBlur(r2.standard_normal((OH,OW),dtype=np.float32),(0,0),.75); im=im+(g*.021*(1-.55*np.clip(lum,0,1)))[...,None]
    if f>=237: im=im*(1-(f-236)/5.0)
    if f<=5: im=im*min(1,(f)/5)
    return (np.clip(im,0,1)[...,::-1]*255+.5).astype(np.uint8)
if __name__=="__main__":
    if "--still" in A:
        L=[int(x) for x in ap("--still","1").split(",")]; o=[cv2.resize(frame(f),(1280,536),interpolation=cv2.INTER_AREA) for f in L]; cv2.imwrite(ap("--png","s.png"),np.vstack(o))
    else:
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{OW}x{OH}","-r","24","-i","-","-c:v","libx264","-preset","medium","-crf","15","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","hinh.mp4"],stdin=subprocess.PIPE)
        for f in range(1,F+1): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); p.wait()
