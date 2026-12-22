"""Tạo ảnh xem 640x360 từ ảnh gốc; kiểm kích cỡ, alpha và dữ liệu khung. Không chấm QA."""
from pathlib import Path
from PIL import Image,ImageStat
import json
ROOT=Path(__file__).resolve().parents[2]
ASSETS={a['code']:a for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']}
FILES={'VL-004':'macro_20cm.png','VL-054':'macro_20cm.png','VL-057':'macro_20cm.png','KX-001':'effet_fort.png'}
for c,src in FILES.items():
 d=ROOT/ASSETS[c]['dir']/'v3'
 if not (d/'status.json').exists() or not (d/src).exists():continue
 s=json.loads((d/'status.json').read_text());checks={}
 with Image.open(d/src) as im:
  assert im.size in ((1280,720),(640,360)) and im.convert('L').getextrema()[1]-im.convert('L').getextrema()[0]>25
  im.load()
 with Image.open(d/src) as im:
  im=im.convert('RGB').resize((640,360),Image.Resampling.LANCZOS);im.save(d/'preview.png',optimize=True)
 checks['png_kich_thuoc']={}
 for p in sorted(d.glob('*.png')):
  with Image.open(p) as im:
   checks['png_kich_thuoc'][p.name]=list(im.size);im.load()
 assert (d/(c+'.blend')).stat().st_size<50_000_000
 if c=='KX-001':
  with Image.open(d/'fx-alpha.png') as im:
   alpha=im.getchannel('A');assert alpha.getextrema()[0]==0 and alpha.getextrema()[1]>=64
   nonzero=sum(alpha.histogram()[1:]);assert 12<nonzero<im.width*im.height*.16,nonzero
   checks['so_pixel_alpha_duong']=nonzero
  cache=[json.loads(line) for line in (d/'cache-v3.jsonl').read_text().splitlines()]
  assert [fr for fr,_ in cache]==list(range(1,121))
  assert min(p[3] for _,ps in cache for p in ps)>=.005999 and sum(p[-1] for _,ps in cache for p in ps)>5
  checks['khung_cache']=len(cache)
  checks['luot_tia_sau_khi_nay']=sum(p[-1] for _,ps in cache for p in ps)
 else:
  assert s['cam_m']==.2
  if c=='VL-057' and (d/'den_cao.png').is_file() and 'kiem_nut_den' in s:
   for fn in ('den_thap.png','den_cao.png'):
    with Image.open(d/fn) as im:
     assert im.size==(640,360)
     roi=im.convert('L').crop((148,80,217,119))
     checks[fn+'_muc_xam_o_cau']=round(ImageStat.Stat(roi).mean[0],2)
   assert checks['den_cao.png_muc_xam_o_cau']-checks['den_thap.png_muc_xam_o_cau']>35
 s['doi_chieu_ky_thuat']=checks
 (d/'status.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
 print(c,checks)
