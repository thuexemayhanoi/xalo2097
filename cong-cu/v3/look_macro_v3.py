"""Original V3 20 cm material inspection. Upgrade V2 material datablocks, not V2 files."""
from pathlib import Path
import bpy, bmesh, sys, json, math, os, time, resource
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
ASSETS={a['code']:a for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']}
PROFILES={
 'VL-004':('Sơn cam bạc màu: mảng bạc phấn, mép tróc hở lớp lót, gỉ có nguyên nhân và vết cọ theo chiều làm việc.',(('V3_Oxi_hoa',.34),('V3_Do_sau_vet_xuoc',.00014),('V3_Mep_troc',.62))),
 'VL-054':('Da dính dầu: lỗ nhỏ có quy mô theo mét, vùng dầu đứt mảng bắt đèn, bụi mờ ở ngoài vùng dầu.',(('V3_Vi_lo_da',.00015),('V3_Dau',.47),('V3_Bui',.28))),
 'VL-057':('Mặt đèn vàng ấm: vân dập quang học và xước tóc nhỏ trên lớp trong, nhiệt độ ánh vàng có thể chỉnh.',(('V3_Cuong_do_den',2.25),('V3_Van_kinh',.00018),('V3_Do_tray',.16),('V3_Kelvin',2570.))),
}
def sha(p):
 import hashlib
 h=hashlib.sha256()
 with p.open('rb') as f:
  for q in iter(lambda:f.read(1024**2),b''):h.update(q)
 return h.hexdigest()
def decorate(m,code):
 n=m.node_tree.nodes;l=m.node_tree.links
 b=next(q for q in n if q.type=='BSDF_PRINCIPLED')
 def node(t,x,y,name):
  q=n.new(t);q.location=(x,y);q.label='V3 | '+name;return q
 def wire(inp,a):
  if isinstance(a,(float,int,tuple,list)):inp.default_value=a
  else:l.new(a,inp)
 def old(inp): return inp.links[0].from_socket if inp.is_linked else (inp.default_value if isinstance(inp.default_value,(float,int)) else tuple(inp.default_value))
 def math(op,a,c=0):
  q=node('ShaderNodeMath',-220-((len(n)%10)*147),-1840-((len(n)%8)*110),op)
  q.operation=op;wire(q.inputs[0],a);wire(q.inputs[1],c);return q.outputs[0]
 def rem(a,lo,hi,z=0.,w=1.):
  q=node('ShaderNodeMapRange',-680,-2000,'Mặt nạ thay đổi theo vật thể')
  for k,v in [('Value',a),('From Min',lo),('From Max',hi),('To Min',z),('To Max',w)]:wire(q.inputs[k],v)
  return q.outputs[0]
 def mix(a,c,d):
  q=node('ShaderNodeMixRGB',-370,-1790,'Trộn lớp')
  for i,v in enumerate((a,c,d)):wire(q.inputs[i],v)
  return q.outputs[0]
 def vec(a,f):
  q=node('ShaderNodeVectorMath',-1380,-1840,'Hướng vân')
  q.operation='MULTIPLY';wire(q.inputs[0],a);q.inputs[1].default_value=f;return q.outputs[0]
 tc=node('ShaderNodeTexCoord',-1770,-1840,'Đơn vị cục bộ theo mét').outputs['Object']
 xyz=node('ShaderNodeSeparateXYZ',-1560,-1950,'Tọa độ mẫu');l.new(tc,xyz.inputs[0])
 def noise(amp,f=(1.,1.,1.),detail=2.):
  q=node('ShaderNodeTexNoise',-1100,-1840,'Hạt theo mét')
  wire(q.inputs['Vector'],vec(tc,f) if f!=(1.,1.,1.) else tc);q.inputs['Scale'].default_value=amp;q.inputs['Detail'].default_value=detail
  return q.outputs['Fac']
 def control(name,val,i):
  q=node('ShaderNodeValue',-1770,-1175-i*150,name);q.name=name;q.outputs[0].default_value=val
  return q.outputs[0]
 dirty=m.name.endswith('_ban')
 cfg=dict(PROFILES[code][1])
 if code=='VL-004':
  cfg['V3_Mep_troc']=.94 if dirty else .22
  if not dirty:cfg['V3_Oxi_hoa']=.19
 if code=='VL-054' and not dirty:cfg['V3_Dau']=.16;cfg['V3_Bui']=.09
 if code=='VL-057' and dirty:cfg['V3_Do_tray']=.48
 ctrl={s:control(s,v,i) for i,(s,v) in enumerate(cfg.items())}
 C=b.inputs['Base Color'];R=b.inputs['Roughness'];N=b.inputs['Normal'];M=b.inputs['Metallic']
 if code=='VL-004':
  px,py=xyz.outputs['X'],xyz.outputs['Y']
  patch=noise(118,(1.4,.8,1.0),2.4);grain=noise(1750,detail=1.1)
  edge=rem(math('ABSOLUTE',px),.022,.036,0.,1.)
  irregular=math('ADD',edge,rem(patch,.26,.76,-.32,.31))
  chip_core=rem(irregular,.59,.758)
  chip_ring=math('SUBTRACT',rem(irregular,.47,.64),chip_core)
  chip=math('MULTIPLY',chip_core,ctrl['V3_Mep_troc'])
  oxide=math('MULTIPLY',chip_ring,ctrl['V3_Mep_troc'])
  scratch=[]
  for yy,slope,cx in ((.009,.22,.004),(-.007,-.09,.014)):
   line=math('ADD',math('ADD',yy,math('MULTIPLY',px,slope)),rem(noise(152),.2,.8,-.00088,.00088))
   scratch_width=rem(math('ABSOLUTE',math('SUBTRACT',py,line)),.00006,.00042,1.,0.)
   smear=rem(math('ABSOLUTE',math('SUBTRACT',px,cx)),.010,.027,1.,0.)
   scratch.append(math('MULTIPLY',scratch_width,smear))
  sc=math('MULTIPLY',math('MAXIMUM',*scratch),rem(ctrl['V3_Mep_troc'],.0,1.,.28,1.0))
  bare=math('MINIMUM',math('ADD',math('MULTIPLY',chip,1.15),math('MULTIPLY',sc,.81)),1.0)
  ros=math('MULTIPLY',rem(noise(210),.34,.71),ctrl['V3_Oxi_hoa'])
  paint=mix(ros,mix(.73,old(C),(.26,.065,.015,1)),(.335,.116,.042,1))
  primer=mix(oxide,paint,(.126,.045,.026,1))
  brushed=noise(1260,(.63,4.6,3.8),1.0)
  steel=mix(rem(brushed,.23,.71),(.13,.142,.157,1),(.27,.292,.309,1))
  wire(C,mix(bare,primer,steel))
  wire(R,math('ADD',.34,math('ADD',math('MULTIPLY',oxide,.25),math('MULTIPLY',bare,.15))))
  wire(M,math('ADD',.045,math('MULTIPLY',bare,.9)))
  bump_height=math('SUBTRACT',math('MULTIPLY',grain,.14),math('ADD',math('MULTIPLY',chip,.8),math('MULTIPLY',sc,.63)))
  distance=ctrl['V3_Do_sau_vet_xuoc'];strength=.69
  wire(b.inputs['Coat Weight'],math('MULTIPLY',math('SUBTRACT',1.,bare),.18));b.inputs['Coat Roughness'].default_value=.32
 elif code=='VL-054':
  pores=node('ShaderNodeTexVoronoi',-1100,-2250,'Vi lỗ phân bố không đều 0,4 đến 0,9 mm')
  pores.distance='EUCLIDEAN';pores.feature='F1';pores.inputs['Scale'].default_value=1460.;wire(pores.inputs['Vector'],tc)
  pit=rem(pores.outputs['Distance'],.045,.24,1.,0.)
  wrinkle=rem(noise(420,(2.8,.52,.5),2.4),.3,.76)
  patch=rem(noise(57,(1,2.6,.54),3.),.50,.74)
  film=math('MULTIPLY',patch,ctrl['V3_Dau'])
  dust=math('MULTIPLY',math('MULTIPLY',rem(noise(570),.62,.79),math('SUBTRACT',1.,patch)),ctrl['V3_Bui'])
  skin=mix(film,old(C),(.145,.067,.034,1));skin=mix(dust,skin,(.37,.242,.149,1))
  wire(C,skin);wire(M,0.);wire(R,math('SUBTRACT',math('ADD',old(R),math('MULTIPLY',dust,.18)),math('MULTIPLY',film,.43)))
  wire(b.inputs['Coat Weight'],math('MULTIPLY',film,.60));b.inputs['Coat Roughness'].default_value=.25
  b.inputs['Subsurface Weight'].default_value=.15;b.inputs['Subsurface Scale'].default_value=.0015
  bump_height=math('SUBTRACT',math('MULTIPLY',wrinkle,.20),math('MULTIPLY',pit,.62));distance=ctrl['V3_Vi_lo_da'];strength=.56
 else:
  radial=node('ShaderNodeMath',-1300,-1840,'Vân đúc cong đồng tâm');radial.operation='SQRT'
  x=xyz.outputs['X'];y=xyz.outputs['Y']
  wire(radial.inputs[0],math('ADD',math('MULTIPLY',x,x),math('MULTIPLY',y,y)))
  theta=math('MULTIPLY',radial.outputs[0],2990.);rings=math('ADD',.5,math('MULTIPLY',math('SINE',theta),.5))
  scuff=math('MULTIPLY',rem(noise(670,(.18,2.1,.55),1.),.57,.73),ctrl['V3_Do_tray'])
  ribs=rem(noise(430,(2.4,.23,.30),1.0),.30,.71)
  lamp=math('MULTIPLY',ctrl['V3_Cuong_do_den'],math('MULTIPLY',rem(rings,0.,1.,.50,1.),rem(ribs,0.,1.,.72,1.)))
  wire(C,mix(scuff,(.235,.119,.045,1),(.39,.30,.16,1)));wire(R,math('ADD',.135,math('MULTIPLY',scuff,.73)));wire(M,.06)
  temp=node('ShaderNodeBlackbody',-530,-2280,'Nhiệt độ màu đèn');wire(temp.inputs['Temperature'],ctrl['V3_Kelvin'])
  wire(b.inputs['Emission Color'],temp.outputs['Color']);wire(b.inputs['Emission Strength'],lamp)
  b.inputs['Coat Weight'].default_value=.62;b.inputs['Coat Roughness'].default_value=.145;b.inputs['IOR'].default_value=1.48
  bump_height=math('ADD',math('MULTIPLY',rings,.79),math('MULTIPLY',scuff,.22));distance=ctrl['V3_Van_kinh'];strength=.56
 bump=node('ShaderNodeBump',-120,-1640,'Rãnh và vi bề mặt')
 wire(bump.inputs['Distance'],distance);bump.inputs['Strength'].default_value=strength;wire(bump.inputs['Height'],bump_height)
 if N.is_linked and code!='VL-004':wire(bump.inputs['Normal'],old(N))
 wire(N,bump.outputs[0])
 m['V3_don_vi']='Tọa độ cục bộ theo mét khi scale bằng 1; chỉnh các Value mang tiền tố V3_.'
 return list(ctrl)
def block(col,name,xyz,dims,material,bevel=0):
 me=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=dims,verts=bm.verts);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);col.objects.link(o);o.location=xyz;me.materials.append(material)
 if bevel:
  m=o.modifiers.new('Vát cạnh','BEVEL');m.width=bevel;m.segments=4
  o.modifiers.new('Chuẩn pháp tuyến','WEIGHTED_NORMAL')
 return o
def configure(s,w=None,h=None):
 w=w or int(os.getenv("XALO_LOOK_WIDTH","640"));h=h or int(os.getenv("XALO_LOOK_HEIGHT","360"))
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv("XALO_LOOK_SAMPLES","16"));s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.12
 s.render.threads_mode='FIXED';s.render.threads=int(os.getenv("XALO_LOOK_THREADS","2"));s.cycles.use_auto_tile=True;s.cycles.tile_size=512;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
def inspect(code):
 t=time.monotonic();a=ASSETS[code];root=ROOT/a['dir'];src=root/'v2'/(code+'.blend');out=root/'v3';out.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False);base=bpy.context.scene
 before={o.name:tuple(v for row in o.matrix_basis for v in row) for o in base.objects}
 mats=sorted([m for m in bpy.data.materials if m.name in (code+'_vat_lieu',code+'_ban')],key=lambda m:'vat_lieu' not in m.name);assert len(mats)==2
 controls={m.name:decorate(m,code) for m in mats}
 assert before=={o.name:tuple(v for row in o.matrix_basis for v in row) for o in base.objects}
 s=bpy.data.scenes.new(code+'_V3_KiemCanh20cm');s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.;col=s.collection
 n=bpy.data.materials.new(code+'_V3_nen_xam');n.use_nodes=True;p=n.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.106,.106,.106,1);p.inputs['Roughness'].default_value=.79
 block(col,code+'_nen',(0,0,-.004),(.54,.34,.006),n)
 for j,m in enumerate(mats):
  x=(j-.5)*.087
  block(col,code+f'_plane_{j}',(x,-.018,.005),(.069,.040,.008),m,.0018)
  # UV sphere vertices generated at their actual meter scale, no object-scale distortion.
  me=bpy.data.meshes.new(code+f'_sphere_{j}');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=40,radius=.022);bm.to_mesh(me);bm.free()
  for f in me.polygons:f.use_smooth=True
  o=bpy.data.objects.new(me.name,me);col.objects.link(o);o.location=(x,.028,.023);me.materials.append(m)
 def light(name,xyz,w,c,sz,target):
  data=bpy.data.lights.new(code+name,'AREA');data.energy=w;data.color=c;data.size=sz
  o=bpy.data.objects.new(data.name,data);col.objects.link(o);o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 light('_key',(-.061,-.062,.113),1.1,(1,.93,.84),.08,(.012,0,.008))
 light('_rim',(.11,.06,.072),.57,(.78,.87,1),.055,(.00,.012,.011))
 light('_front',(.00,-.14,.072),.29,(.94,.97,1),.09,(.00,.00,.01))
 s.world=bpy.data.worlds.new(code+'_V3_xam');s.world.use_nodes=True;w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.31,.32,.34,1);w.inputs[1].default_value=.16
 data=bpy.data.cameras.new(code+'_V3_20cm_lens');cam=bpy.data.objects.new(data.name,data);col.objects.link(cam);s.camera=cam
 # Reference point is exactly 20 cm from optical center; no cropping or digital zoom.
 target=Vector((0,.003,.022));cam.location=target+Vector((.0,-.045,math.sqrt(.2**2-.045**2)))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=37.;data.clip_start=.01;data.clip_end=2.
 assert abs((cam.location-target).length-.20)<1e-6
 configure(s);bpy.context.window.scene=s
 s.render.filepath='//macro_20cm.png'
 s['Khoang_cach_tam_kiem_m']=.20;s['Phieu_kiem']='Sạch trái, bản bẩn phải. Cầu đường kính 44 mm; phiến 69x40 mm.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
 start=time.monotonic();s.render.filepath=str(out/'macro_20cm.png');bpy.ops.render.render(write_still=True)
 rt=round(time.monotonic()-start,3)
 result={'ma':code,'cap':'V3','trang_thai':'Chờ QA độc lập','ten':a['name'],'mo_ta':PROFILES[code][0],
  'nguon':a['source'],'giay_phep':'Mạng shader, mẫu cảnh và ảnh cái này tự dựng cho chủ dự án, không thư viện ảnh ngoài.',
  'nguon_v2':str(src.relative_to(ROOT)),'sha256_nguon_v2':sha(src),'phien_ban':bpy.app.version_string,
  'cam_m':round((cam.location-target).length,6),'macro_png':'macro_20cm.png','preview_png':'preview.png',
  'render_px':[s.render.resolution_x,s.render.resolution_y],'render_s':rt,'tong_s':round(time.monotonic()-t,3),
  'ram_dinh_mib':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),'cycles_cpu':True,'oidn':True,
  'bo_tham_so':controls,'doi_tuong_goc_giu_nguyen':len(before),'revision':'Lộ thép xước theo lớp: ba lượt chỉnh' if code=='VL-004' else 'Macro đã cân đèn'}
 (out/'status.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('V3_LOOK',code,rt,flush=True)
if __name__=='__main__':
 for c in (sys.argv[sys.argv.index('--')+1:] or PROFILES):inspect(c)
