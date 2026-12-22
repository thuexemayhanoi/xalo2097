"""KX-001 high-resolution single still proof; does not overwrite the original preview or blend."""
from pathlib import Path
import bpy,sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_macro_v3 import ROOT,ASSETS
c='KX-001';d=ROOT/ASSETS[c]['dir']/'v3';st=d/'status.json';meta=json.loads((d/'cache-v3-meta.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(d/(c+'.blend')),load_ui=False)
s=bpy.context.scene
s.frame_set(meta['peak_frame']);s['V3_Cuong_do_tia']=1.;s.view_layers['Beauty'].use=True;s.view_layers['FX_RGBA'].use=False
s.cycles.use_auto_tile=True;s.cycles.tile_size=512;s.cycles.samples=7;s.cycles.adaptive_threshold=.145
s.render.threads_mode='FIXED';s.render.threads=1;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.film_transparent=False;s.render.filepath=str(d/'beauty-1280.png')
t=time.monotonic();bpy.ops.render.render(write_still=True)
j=json.loads(st.read_text());j['anh_kiem_hd']={'file':'beauty-1280.png','resolution':[1280,720],'frame':meta['peak_frame'],'render_s':round(time.monotonic()-t,3)}
st.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
print('V3_LOOK_KX_HD',j['anh_kiem_hd'],flush=True)
