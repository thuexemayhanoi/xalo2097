import glob,os
from PIL import Image,ImageDraw,ImageFont
fs=sorted(glob.glob("anh/*.jpg")); W,H=400,225; cols=5; rows=-(-len(fs)//cols); S=Image.new("RGB",(W*cols,(H+34)*rows),(24,24,24)); d=ImageDraw.Draw(S); ft=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
for i,f in enumerate(fs): x,y=(i%cols)*W,(i//cols)*(H+34); S.paste(Image.open(f).resize((W,H)),(x,y)); d.text((x+8,y+H+4),os.path.basename(f)[:-4],font=ft,fill=(255,255,255))
S.save("bang-xem-thu.jpg",quality=85)
