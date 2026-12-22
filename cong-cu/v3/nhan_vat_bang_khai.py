"""Create labeled review boards from stills only; requires Pillow."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageOps
r=Path(__file__).resolve().parents[2]
d=next((r/'tai-san/NGUOI').glob('NGUOI-001-*'))/'v3'
fnt=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
title=ImageFont.truetype(str(fnt),38) if fnt.exists() else ImageFont.load_default(size=38)
small=ImageFont.truetype(str(fnt),23) if fnt.exists() else ImageFont.load_default(size=23)
def sheet(out, files, names, cols, rows, label):
 w=640;h=360;margin=18
 im=Image.new('RGB',(cols*w+(cols+1)*margin,rows*(h+38)+(rows+1)*margin+76),'#1B242C')
 draw=ImageDraw.Draw(im)
 draw.text((margin,24),label,font=title,fill='#FBF2E2')
 for i,(p,name) in enumerate(zip(files,names)):
  x=margin+(i%cols)*(w+margin);y=margin+76+(i//cols)*(h+margin+38)
  pic=ImageOps.contain(Image.open(d/p).convert('RGB'),(w,h))
  im.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2));draw.text((x+5,y+h+8),name,font=small,fill='#FBF2E2')
 im.save(d/out,optimize=True,quality=91 if im.width>1500 else 90)
sheet('bang-xoay-8-goc.jpg',[f'goc-{n*45:03}.png' for n in range(8)],[f'{n*45:03}°' for n in range(8)],4,2,'NGUOI-001 | Khải V3 • 8 góc tĩnh')
sheet('bang-bieu-cam.jpg',['binh-tinh.png','quyet-tam.png','chu-y-cau-noi.png'],['Bình tĩnh','Quyết tâm','Đang nói'],3,1,'NGUOI-001 | Khải V3 • biểu cảm tĩnh')
