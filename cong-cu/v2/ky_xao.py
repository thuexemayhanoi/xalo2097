"""Kỹ xảo V2 riêng lẻ: hai preset, cảnh RGBA độc lập và dữ liệu chuyển động. Không render clip."""
import bpy,math,sys,json,os,time,resource
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SPEC={1:('Tia hàn','hat',.68,1.0),2:('Khói xả','cum_khoi',.67,1.16),3:('Khói nhẹ','vung_suong',.60,1.13),5:('Bụi xưởng','bui',.65,1.10)}
def make(a):
 t=time.monotonic();code=a['code'];k=int(code[-3:]);name,what,lo,hi=SPEC[k];d=ROOT/a['dir'];v=d/'v2';v.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(d/(code+'.blend')),load_ui=False);s=bpy.context.scene
 assert s.unit_settings.system=='METRIC'
 def coll(n):
  c=bpy.data.collections.new(code+'_v2_'+n);s.collection.children.link(c);return c
 effect,stage,lights=map(coll,['HieuUng','MatSanVaVatChuan','DenTuongTac'])
 fx=[]
 for o in list(s.objects):
  if o.type in ['CAMERA','EMPTY']:continue
  if o.type=='LIGHT':target=lights
  elif what in o.name or 'vung_suong' in o.name:target=effect;fx.append(o)
  else:target=stage
  for p in tuple(o.users_collection):p.objects.unlink(o)
  target.objects.link(o)
 assert fx,(code,list(s.objects))
 s['V2_Muc_hieu_ung']=lo;s.id_properties_ui('V2_Muc_hieu_ung').update(min=.18,max=1.45,description=f'Preset nhẹ {lo}, mạnh {hi}.')
 s['V2_Preset_Nhe']=lo;s['V2_Preset_Ro']=hi
 def driven(inp,from_s,scale=1):
  dr=inp.driver_add('default_value').driver;var=dr.variables.new();var.name='muc';var.type='SINGLE_PROP';var.targets[0].id_type='SCENE';var.targets[0].id=from_s;var.targets[0].data_path='["V2_Muc_hieu_ung"]'
  dr.expression=f'{scale}*muc'
 mat_seen=set()
 for o in fx:
  for sl in o.material_slots:
   m=sl.material
   if m is None or m in mat_seen or not m.node_tree:continue
   mat_seen.add(m);n=m.node_tree.nodes;ln=m.node_tree.links
   for node in list(n):
    if node.type=='PRINCIPLED_VOLUME':
     q=n.new('ShaderNodeMath');q.operation='MULTIPLY';q.label='V2 · Mật độ theo preset'
     if node.inputs['Density'].is_linked:ln.new(node.inputs['Density'].links[0].from_socket,q.inputs[0])
     else:q.inputs[0].default_value=node.inputs['Density'].default_value
     driven(q.inputs[1],s)
     ln.new(q.outputs[0],node.inputs['Density'])
    elif node.type=='BSDF_PRINCIPLED':
     v0=node.inputs['Emission Strength'].default_value
     if v0:driven(node.inputs['Emission Strength'],s,v0)
 # Kéo nhịp từ bản 2s thành đúng 5s: kỹ xảo sử dụng độc lập, không ghép shot.
 s.render.fps=24;s.frame_start=1;s.frame_end=120
 for obj in fx+[o for o in lights.objects]:
  for source in (obj,getattr(obj,'data',None)):
   f=getattr(source,'animation_data',None)
   if not f or not f.action:continue
   for fc in f.action.fcurves:
    if len(fc.keyframe_points)<2:continue
    for q in fc.keyframe_points:
     q.co.x=1+(q.co.x-1)*119/23
     q.handle_left.x=1+(q.handle_left.x-1)*119/23;q.handle_right.x=1+(q.handle_right.x-1)*119/23
    fc.update()
 base=s.view_layers[0];base.name='Beauty'
 transparent=s.view_layers.new('FX_RGBA')
 def layer(lc,col,hide):
  if lc.collection==col:lc.exclude=hide;return
  for c in lc.children:layer(c,col,hide)
 layer(transparent.layer_collection,stage,True); transparent.use=False
 s.render.film_transparent=True;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=bool(int(os.getenv('XALO_DENOISE','0')))
 s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 s.view_settings.view_transform='AgX'
 # Cache JSON độc lập: x, y, z và scale mỗi 4 frame cho 2 preset.
 sample=[]
 for fr in range(1,121,4):
  s.frame_set(fr)
  sample.append([fr,[[round(float(y),6) for y in tuple(o.location)+tuple(o.scale)] for o in fx]])
 (v/'cache-v2.json').write_text(json.dumps(dict(fps=24,span_frames=120,objects=[o.name for o in fx],presets={'nhe':lo,'ro':hi},space='local m',samples=sample),ensure_ascii=False,separators=(',',':'))+'\n')
 def still(tep,st,alpha=False):
  s['V2_Muc_hieu_ung']=st;s.frame_set(51);base.use=not alpha;transparent.use=alpha
  s.render.filepath=str(v/tep);b=time.monotonic();bpy.ops.render.render(write_still=True);return round(time.monotonic()-b,2)
 rt=[still('preview.png',lo),still('preset-ro.png',hi),still('fx-alpha.png',hi,True)]
 base.use=True;transparent.use=False;s['V2_Muc_hieu_ung']=lo;s.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(v/(code+'.blend')),compress=True)
 (v/'status.json').write_text(json.dumps(dict(ma=code,cap='V2',trang_thai='Chờ QA độc lập',nguon=a['source'],giay_phep='Kỹ xảo tổng hợp từ nguyên mẫu của dự án.',ten=name,render_giay=rt,tong_giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),preset=[lo,hi],layer='Beauty + FX_RGBA',cache='cache-v2.json; nửa nhịp lấy mẫu mỗi 4 khung, rig Blender chứa toàn bộ đường cong.',ghi_chu='Chỉ dựng asset và ảnh tĩnh. Chưa render clip 5 giây, chưa ghép cảnh phim.'),ensure_ascii=False,indent=2)+'\n')
 print('V2_FX',code,rt,flush=True)
if __name__=='__main__':
 req=set(sys.argv[sys.argv.index('--')+1:])
 for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
  if a['group']=='KX' and (not req or a['code'] in req):make(a)
