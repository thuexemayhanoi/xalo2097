from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]
s=load_workbook(root/'Kho-tai-san-55-phim.xlsx',read_only=True)['Tài sản']
a=[r for r in list(s.values)[1:] if r[6]==1 and r[0].startswith(sys.argv[4]+'-')]
a=a[int(sys.argv[1]):int(sys.argv[2])]
im=Image.new('RGB',(960,205*((len(a)+2)//3)),(32,35,39)); d=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
for i,r in enumerate(a):
 p=root/r[14]/'preview.png'
 with Image.open(p) as ve:
  ve.load(); assert ve.size==(640,360)
  x=i%3*320;y=i//3*205;im.paste(ve.resize((320,180)),(x,y));d.text((x+6,y+184),r[0]+' · '+r[1],font=font,fill='white')
im.save(sys.argv[3],quality=90)
