"""Đạo cụ: chi tiết bề mặt V2 theo chất liệu từng bộ phận; giữ bố trí/lưới gốc."""
import bpy,sys,json,os,time,resource,runpy,math
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parents[2]
mati=runpy.run_path(str(Path(__file__).with_name('vat_lieu.py')))
# Chất chủ đạo theo vật thể (kim loại, sơn phủ, cao su, vải, gỗ).
FAMILY={1:'001',2:'010',3:'004',4:'019',5:'019',6:'004',7:'019',8:'001',9:'019',10:'034',11:'002',12:'004',13:'004',14:'004',15:'019',16:'019',17:'017',18:'002',19:'002',20:'004',21:'019',22:'051',23:'019',24:'034',25:'010',26:'002',27:'017',30:'019',31:'004',33:'001',34:'001',35:'001',36:'002',37:'012',38:'057',41:'010',43:'001',44:'010',45:'017',46:'010',47:'051',48:'019',52:'004',122:'034'}
def key_for(n,fallback,k):
 text=n.lower()
 if k in (16,38) and any(v in text for v in ('emis','bong','pha','mat_den','tin_hieu')):return '057'
 checks=[(('kinh','glass'),'021'),(('da_thuoc','thuoc','leather'),'051'),(('cao_su','rub','banh_cao','lop','day_dien'),'017'),(('vải','vai','fabric'),'050'),(('wood','go','van_go'),'034'),(('chrome','crom'),'010'),(('rust','gi_','thep_va','patch'),'002'),(('steel','thep','kim_loai'),'001'),(('son','paint','cam','vang'),'004'),(('den','dark','plast','nhua'),'019')]
 return next((x for keys,x in checks if any(y in text for y in keys)),fallback)
def build(a):
 starting=time.monotonic();c=a['code'];k=int(c[-3:]); d=BASE/a['dir']; out=d/'v2';out.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(d/(c+'.blend')),load_ui=False);s=bpy.context.scene
 assert s.unit_settings.system=='METRIC'
 old={o.name:tuple((tuple(o.matrix_basis[i]) for i in range(4))) for o in s.objects}
 allmat={}
 for o in s.objects:
  if o.type not in ('MESH','CURVE','FONT') or ('nen' in o.name.lower() or 'ground' in o.name.lower()):continue
  for slot in o.material_slots:
   m=slot.material
   if not m:continue
   if m in allmat:continue
   g=key_for(m.name,FAMILY[k],k)
   if mati['decorate'](m,g):
    n=m.node_tree.nodes; by={state.name:state for state in n if state.type=='VALUE'}
    # prop-specific edge wear: small hand tools polish more than floor/stands.
    if 'V2_Do_xuoc' in by:by['V2_Do_xuoc'].outputs[0].default_value=.30 if k in (1,2,8,9,11,15,26,33,34,43,46) else .17
    if 'V2_Do_ban' in by:by['V2_Do_ban'].outputs[0].default_value=.47 if k in (8,10,13,14,18,20,26,33,34,35,41,43) else .28
    allmat[m]=g
 assert allmat,(c,list(bpy.data.materials))
 assert len(old)==len(s.objects) and all(tuple((tuple(o.matrix_basis[i]) for i in range(4)))==old[o.name] for o in s.objects)
 # Preserve origin and all old object transforms. Allow copy of preview camera and ambient lights only.
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=bool(int(os.getenv('XALO_DENOISE','0')));s.cycles.adaptive_threshold=.09
 s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='AgX'
 bpy.context.preferences.filepaths.save_version=0;s.render.filepath='//preview.png';bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(c+'.blend')),compress=True)
 b=time.monotonic();s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True);rt=time.monotonic()-b
 dg=bpy.context.evaluated_depsgraph_get();tri=0
 for o in s.objects:
  if o.hide_render or o.type not in {'MESH','CURVE','FONT'} or 'nen' in o.name.lower():continue
  q=o.evaluated_get(dg);m=q.to_mesh()
  if m:m.calc_loop_triangles();tri+=len(m.loop_triangles);q.to_mesh_clear()
 notes=[] if tri<=20000 else [f'{tri} tam giác, cần tối ưu dưới 20.000 trước khi đạt.']
 (out/'status.json').write_text(json.dumps(dict(ma=c,cap='V2',trang_thai='Chờ QA độc lập' if not notes else 'Cần tối ưu',nguon=a['source'],giay_phep='Bề mặt bổ sung tự viết trên tài sản của dự án.',phan_loai={m.name:k for m,k in allmat.items()},tam_giac=tri,bao_toan='Tên object, lưới V1, gốc và tỷ lệ giữ nguyên.',anh=[640,360],giay_render=round(rt,2),bo_nho_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),ghi_chu=notes,oidn=bool(s.cycles.use_denoising)),ensure_ascii=False,indent=2)+'\n')
 print('V2_PROP',c,tri,round(rt,2),flush=True)
if __name__=='__main__':
 req=set(sys.argv[sys.argv.index('--')+1:])
 for a in json.loads((BASE/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
  if a['group']=='DAOCU' and (not req or a['code'] in req):build(a)
