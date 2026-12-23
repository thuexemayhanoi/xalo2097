"""Ghép ba chân dung (cha.png, me.png, khai.png trong thư mục đối số 1) thành ảnh gia đình ngả nâu DAOCU-122-gia-dinh.jpg. Phông xưởng vẽ bằng mã, seed 122."""
import sys, os
from PIL import Image, ImageFilter, ImageDraw, ImageChops
import numpy as np, random
S=os.path.join(sys.argv[1], ''); W,H=1280,896; rnd=random.Random(122); rs=np.random.default_rng(122)
# phông: tường xưởng gạch, cửa sổ sáng, kệ đồ, nhòe theo tiêu cự
nen=Image.new('RGB',(W,H),(118,92,66)); d=ImageDraw.Draw(nen)
for j in range(26):
    for i in range(-1,16):
        x=i*92+(46 if j%2 else 0); q=rnd.uniform(.82,1.12); d.rectangle((x+3,j*36+3,x+89,j*36+33),fill=tuple(int(c*q) for c in (150,104,72)))
d.rectangle((820,60,1160,470),fill=(70,56,42)); 
for a in range(3):
    for b in range(3): d.rectangle((834+a*110,74+b*132,930+a*110,192+b*132),fill=(236,220,184))
d.rectangle((60,150,420,172),fill=(72,52,36)); d.rectangle((60,330,420,352),fill=(72,52,36))
for x,w,h,c in ((80,60,84,(96,70,48)),(150,44,60,(176,140,92)),(204,80,100,(84,66,52)),(300,40,74,(190,120,66)),(350,56,52,(112,92,70))): d.rectangle((x,150-h,x+w,150),fill=c)
for x,w,h,c in ((90,90,70,(120,84,54)),(196,50,110,(92,78,60)),(262,70,64,(170,128,80)),(344,60,90,(80,60,46))): d.rectangle((x,330-h,x+w,330),fill=c)
nen=nen.filter(ImageFilter.GaussianBlur(9)); im=nen.convert('RGBA')
def dat(ten,cao,cx,dinh,lat=False,toi=1.0):
    x=Image.open(S+ten+'.png').convert('RGBA'); bb=x.getbbox(); x=x.crop(bb); k=cao/x.height; x=x.resize((int(x.width*k),int(cao)),Image.LANCZOS)
    if lat: x=x.transpose(Image.FLIP_LEFT_RIGHT)
    b=Image.new('RGBA',(W,H)); b.paste(x,(int(cx-x.width/2),dinh),x); a=b.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.42)); im.paste((38,26,18),(10,8),a)
    if toi!=1: r,g,bl,al=b.split(); b=Image.merge('RGBA',(*(c.point(lambda v:int(v*toi)) for c in (r,g,bl)),al))
    im.alpha_composite(b)
dat('khai',900,640,64,toi=.95); dat('cha',860,330,150); dat('me',840,948,180)
a=np.asarray(im.convert('RGB').filter(ImageFilter.GaussianBlur(.9))).astype(float)/255; l=(a@np.array([.32,.56,.12]))[...,None]; l=np.clip((l-.05)*1.18,0,1)**.86
tone=np.array([.20,.125,.075])*(1-l)+np.array([.97,.86,.67])*l; a=tone*.72+a*np.array([1.03,.93,.76])*.28; y,x=np.mgrid[0:H,0:W]; v=((x/W-.5)/.62)**2+((y/H-.5)/.62)**2; a*=(1-.38*np.clip(v,0,1)**1.4)[...,None]
o=rs.normal(size=(12,16)); o=np.asarray(Image.fromarray(o.astype('f')).resize((W,H),Image.BICUBIC)); a*=(1+.035*o)[...,None]; a+=rs.normal(0,.016,(H,W,1)); a=np.clip(a,0,1)
p=Image.fromarray((a*255).astype('uint8')); m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
d.line([(0,250),(180,238),(420,262)],fill=120,width=2); d.line([(1060,896),(1090,760),(1130,690)],fill=130,width=2)
for _ in range(46): q=rnd.uniform(0,W),rnd.uniform(0,H); t=rnd.uniform(1,3.2); d.ellipse((q[0]-t,q[1]-t,q[0]+t,q[1]+t),fill=rnd.randint(50,130))
d.polygon([(W,0),(W-74,0),(W,58)],fill=170); m=m.filter(ImageFilter.GaussianBlur(1.1)); p.paste((226,205,166),(0,0),m); p.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'DAOCU-122-gia-dinh.jpg'), quality=88)
