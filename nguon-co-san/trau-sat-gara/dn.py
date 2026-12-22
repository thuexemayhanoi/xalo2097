import numpy as np,OpenEXR,oidn,ctypes,cv2,sys,os
D=oidn.NewDevice(); oidn.CommitDevice(D)
L=ctypes.CDLL(os.path.join(os.path.dirname(oidn.__file__),"lib.linux.x64/libOpenImageDenoise.so.1.4.3"))
L.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
def run(imgs,hdr,clean=False):
    f=oidn.NewFilter(D,"RT"); out=np.zeros_like(imgs[next(iter(imgs))])
    for k,v in imgs.items(): oidn.SetSharedFilterImage(f,k,v,oidn.FORMAT_FLOAT3,v.shape[1],v.shape[0])
    oidn.SetSharedFilterImage(f,"output",out,oidn.FORMAT_FLOAT3,out.shape[1],out.shape[0])
    h=f if isinstance(f,int) else getattr(f,"value",f)
    L.oidnSetFilter1b(h,b"hdr",hdr); 
    if clean: L.oidnSetFilter1b(h,b"cleanAux",True)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f); e=oidn.GetDeviceError(D); oidn.ReleaseFilter(f)
    if e and e[0]: print("oidn",e)
    return out
def load(p):
    f=OpenEXR.File(p); c={}
    for part in f.parts:
        for k,ch in part.channels.items(): c[k.split(".",1)[1]]=np.ascontiguousarray(ch.pixels.astype(np.float32))
    return c
def process(p,groups):
    c=load(p); alb=np.clip(c["Denoising Albedo"]+c["Denoising Specular Albedo"],0,1).copy(); nrm=np.ascontiguousarray(np.dstack([c["Denoising Normal."+a] for a in "XYZ"]))
    alb=run({"albedo":alb},False); nrm=run({"normal":nrm},False)
    r={g:run({"color":np.minimum(c["Combined_"+g],400).copy(),"albedo":alb,"normal":nrm},True,True) for g in groups}
    r["z"]=c["Depth.Z"]; r["id"]=c["Object Index.X"]; return r
def tm(x): x=np.maximum(x,0); return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
if __name__=="__main__":
    o=[]
    for p,g in((("t/f0040.exr"),dict(lanh=1,am=1,han=1)),("t/f0135.exr",dict(lanh=1,am=1,pha=.7)),("t/f0195.exr",dict(lanh=1,am=1,pha=1))):
        r=process(p,g); print(p,{k:round(float(r[k].mean()),4) for k in g}); o.append((tm(sum(r[k]*w for k,w in g.items()))[...,::-1]*255).astype(np.uint8))
    cv2.imwrite("t.png",np.vstack(o))
