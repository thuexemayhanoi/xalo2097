import argparse, subprocess,tempfile
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('oidn',type=Path);p.add_argument('src',type=Path);p.add_argument('dst',type=Path);a=p.parse_args()
with tempfile.TemporaryDirectory() as q:
    q=Path(q)
    arr=np.array(Image.open(a.src).convert('RGB'),dtype=np.float32)/255
    h,w=arr.shape[:2]
    with open(q/'input.pfm','wb') as f:
        f.write(f'PF\n{w} {h}\n-1.0\n'.encode())
        np.ascontiguousarray(arr[::-1],dtype='<f4').tofile(f)
    subprocess.run([str(a.oidn),'-d','cpu','--ldr',str(q/'input.pfm'),'--srgb','--threads','4','-q','h','-o',str(q/'out.pfm')],check=True)
    with open(q/'out.pfm','rb') as f:
        assert f.readline().strip()==b'PF'
        assert [int(k) for k in f.readline().split()]==[w,h]
        scale=float(f.readline())
        vals=np.fromfile(f,dtype='<f4' if scale<0 else '>f4').reshape((h,w,3))[::-1]
    Image.fromarray((np.clip(vals,0,1)*255+.5).astype(np.uint8)).save(a.dst,quality=91,subsampling=0,optimize=True)
