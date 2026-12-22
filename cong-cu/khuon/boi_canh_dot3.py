"""Các bối cảnh chiếu phim V1 đợt 3. Tạo hình hư cấu, không có cơ chế thật."""
from pathlib import Path
from mathutils import Matrix,Vector
from math import pi,sin,cos
import bpy,random,time,resource,json,sys
ROOT=Path(__file__).resolve().parents[2]
def build(c,d):
 t0=time.monotonic();k=int(c[-3:]);d=Path(d);d.mkdir(parents=True,exist_ok=True)
 rng=random.Random(20970300+k)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 def col(n):
  x=bpy.data.collections.new(c+'_'+n);s.collection.children.link(x);return x
 model=col('kien_truc');stage=col('anh_sang_va_mau')
 anchor=bpy.data.objects.new(c+'_goc',None);model.objects.link(anchor)
 def use(o,n,m=None,coll=None):
  o.name=c+'_'+n
  for a in tuple(o.users_collection):a.objects.unlink(o)
  (coll or model).objects.link(o)
  if not coll:o.parent=anchor
  if m:o.data.materials.append(m)
  return o
 def material(n,color,r=.63,metal=0,glow=0,weather=None):
  m=bpy.data.materials.new(c+'_'+n);m.diffuse_color=(*color,1);m.use_nodes=True
  N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1)
  p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=r;p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=glow
  if weather:
   a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=5.3;a.inputs['Detail'].default_value=3.6
   q=N.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.36;q.color_ramp.elements[0].color=(*color,1)
   q.color_ramp.elements[1].position=.73;q.color_ramp.elements[1].color=(*weather,1)
   L.new(a.outputs['Fac'],q.inputs[0]);L.new(q.outputs[0],p.inputs['Base Color'])
  return m
 def box(n,p,dim,m,bevel=0,angle=0,coll=None):
  bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=use(bpy.context.object,n,m,coll);o.dimensions=dim;o.rotation_euler.z=angle
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if bevel:
   a=o.modifiers.new('bo_mep','BEVEL');a.width=bevel;a.segments=2;o.modifiers.new('giu_mat','WEIGHTED_NORMAL')
  return o
 def cyl(n,p,r,depth,m,axis='Z',coll=None):
  rot=(pi/2,0,0) if axis=='Y' else ((0,pi/2,0) if axis=='X' else (0,0,0))
  bpy.ops.mesh.primitive_cylinder_add(vertices=22,radius=r,depth=depth,rotation=rot,location=p)
  return use(bpy.context.object,n,m,coll)
 def line(n,p,r,m,coll=None):
  cu=bpy.data.curves.new(c+'_'+n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=0
  v=cu.splines.new('POLY');v.points.add(len(p)-1)
  for f,z in zip(v.points,p):f.co=(*z,1)
  return use(bpy.data.objects.new(n,cu),n,m,coll)
 def label(n,txt,p,size,m):
  cu=bpy.data.curves.new(c+'_'+n,'FONT');cu.body=txt;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.0006;cu.resolution_u=4
  o=use(bpy.data.objects.new(n,cu),n,m);o.location=p;o.rotation_euler.x=pi/2;return o
 def bbox(o):
  return [o.matrix_world@Vector(x) for x in o.bound_box]
 def cubify(o,p,dim,mat,n,angle=0):
  bpy.context.view_layer.update();raw=bbox(o)
  lo=Vector(tuple(min(q[i] for q in raw) for i in range(3))); hi=Vector(tuple(max(q[i] for q in raw) for i in range(3)));span=hi-lo;m=o.matrix_world.copy()
  o.parent=None;use(o,n)
  o.matrix_world=Matrix.Translation(Vector(p))@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal(tuple(dim[i]/max(.025,span[i]) for i in range(3))+(1,))@Matrix.Translation(-(lo+hi)*.5)@m
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(mat)
  return o
 def from_glb(f,name,p,size,m,how='major',angle=0):
  before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'nguon-co-san/glb'/f));bpy.context.view_layer.update()
  group=list(set(s.objects)-before)
  sig=[]
  for q in group:
   if q.type=='MESH':
    bv=bbox(q);dia=tuple(max(a[i] for a in bv)-min(a[i] for a in bv) for i in range(3))
    sig.append((q,dia))
  assert sig
  if how=='flat':q=max(sig,key=lambda x:(x[1][0]*x[1][1])/(.15+x[1][2]))[0]
  elif how=='tower':q=max(sig,key=lambda x:x[1][2])[0]
  else:q=max(sig,key=lambda x:x[1][0]*x[1][1]*x[1][2])[0]
  live=cubify(q,p,size,m,name,angle)
  for ob in group:
   if ob!=q:bpy.data.objects.remove(ob,do_unlink=True)
  return live
 def from_garage(items,slots):
  path=ROOT/'tai-san/CANH/CANH-001-gara-ngoai-o/CANH-001.blend'
  with bpy.data.libraries.load(str(path),link=False) as (before,after):
   assert all(n in before.objects for n in items);after.objects=items
  for old,slot in zip(after.objects,slots):
   model.objects.link(old);bpy.context.view_layer.update()
   cubify(old,slot[0],slot[1],slot[2],slot[3])
 def duplicate(o,n,p,ang=0):
  q=o.copy();model.objects.link(q);q.name=c+'_'+n;q.location=p;q.rotation_euler.z=ang;return q
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 def light(n,p,e,c0,sz,p0):
  m=bpy.data.lights.new(c+'_'+n,'AREA');m.energy=e;m.color=c0;m.size=sz;o=use(bpy.data.objects.new(n,m),n,coll=stage);o.location=p;aim(o,p0)
 gray=material('be_tong',(.214,.221,.226),.81,weather=(.12,.127,.131))
 dark=material('thep_xam',(.048,.057,.061),.56,.55)
 worn=material('thep_cu',(.239,.263,.261),.57,.63,weather=(.077,.092,.094))
 rust=material('son_hoen',(.367,.159,.075),.71,.44,weather=(.099,.075,.059))
 amber=material('den_am',(.81,.466,.201),.38,.13,1.25)
 blue=material('sang_xanh',(.036,.335,.57),.33,.15,1.20)
 black=material('mat_den',(.018,.024,.031),.46,.39)
 wood=material('go_xuong',(.291,.226,.158),.84,weather=(.150,.114,.077))
 floor=material('nen_san',(.142,.151,.153),.81)
 source='Mô hình, vật liệu và bảng chữ nguyên bản cho Thành Phố Số 9.'
 if k==3:
  box('san_ham',(0,0,.11),(19,21,.22),gray,.04)
  box('vach_sau',(0,10.4,1.71),(19,.22,3.42),gray,.07)
  box('vach_tay',(-9.38,1.47,1.71),(.22,17.9,3.42),gray,.067)
  box('vach_dong_cat_lop',(9.38,6.5,1.71),(.22,7.8,3.42),gray,.067)
  # Only the nearest ceiling panels are omitted in the preview cutaway.
  box('tran_ham_cuoi',(0,8.98,3.42),(19,2.81,.22),gray,.045)
  for y in (-7,-2,3,8):
   for x in (-9.16,9.16):box('cot_thap',(x,y,1.72),(.48,.61,3.27),worn,.029)
  for x in (-6.7,-2.95,2.95,6.7):
   line('ong_gio_tran',[(x,-8.94,2.91),(x,-3,2.91),(x,4,2.91),(x,9.78,2.91)],.172,worn)
   for y in (-6.8,-1.2,4.5,8.8):
    box('den_bao_thap',(x-.26,y,2.93),(.22,1.05,.09),amber,.024)
  linen=material('ga_nem',(.378,.369,.288),.91,weather=(.236,.221,.169))
  pillow=material('goi_vai',(.490,.473,.390),.83,weather=(.332,.307,.254))
  for x in (-7.3,-3.72,3.72,7.3):
   for jj in range(5):
    y=-6.9+jj*2.18
    for xx in (-.59,.59):
     for yy in (-.95,.95):box('chan_giuong_tang',(x+xx,y+yy,1.11),(.084,.089,1.81),worn,.016)
    for tier,z in enumerate((.56,1.48)):
     box('cho_nam_40',(x,y,z),(1.16,1.93,.115),dark,.022)
     box('nem_de_dem',(x,y,z+.112),(1.02,1.78,.13),linen,.053)
     box('goi_vai_ham',(x,y+.626,z+.221),(.77,.39,.142),pillow,.063)
     box('gan_chan',(x+.57,y,z+.231),(.055,1.83,.082),rust,.014)
    for zz in (.50,.82,1.14,1.47):box('bac_len',(x-.38,y-.961,zz),(.42,.067,.072),worn,.012)
  from_garage(['CANH-001_ban','CANH-001_ke','CANH-001_ke.001','CANH-001_den'],[
   ((0,7.74,1.06),(3.88,1.11,.18),wood,'ban_nguoi_noi_bo'),
   ((-1.75,9.08,1.16),(1.37,1.12,.11),worn,'ke_gara_noi_bo_A'),
   ((-1.75,9.08,1.52),(1.37,1.12,.11),worn,'ke_gara_noi_bo_B'),
   ((.03,7.85,2.77),(1.22,.27,.16),amber,'den_gara_noi_bo'),
  ])
  for x in (-1.62,1.62):box('chan_ban_noi_bo',(x,7.74,.61),(.14,.90,.87),worn,.025)
  for i in range(8):box('hop_tho',(-1.55+i*.44,7.75,1.21),(.37,.49,.13),rust if i%3==0 else dark,.019)
  label('chu_ham','HẦM GARA 09',(0,10.277,2.69),.59,amber)
  light('lo_vang_ham',(1.12,6.5,2.93),144,(1,.70,.41),3.3,(0,4.7,.9))
  camera=(19,-23,13.4);target=(0,.75,.92);span=33;power=1.4
  source='Dùng lại bàn, hai kệ và đèn từ CANH-001 đã Đạt (cùng repo); xếp lại 40 chỗ nằm, ống gió, dầm và trần thấp. Tạo hình cắt lớp cho ảnh V1.'
 elif k==5:
  box('san_dieuhanh',(0,0,.15),(24,19,.30),gray,.09)
  box('vach_man',(0,9.30,3.10),(24,.31,6.2),dark,.078)
  box('vach_canh_hanh_lang',(-11.85,2.45,2.80),(.31,14.8,5.60),gray,.071)
  for si in (-1,1):
   x=si*9.8
   for j in range(4):
    y=.65+j*1.98
    box('tu_may_chu',(x,y,1.93),(1.44,1.47,3.55),dark,.056)
    for h in range(7):
     box('mang_tu',(x,y-.756,.60+h*.399),(1.24,.067,.264),worn,.019)
     box('den_tu',(x+.44,y-.804,.60+h*.399),(.094,.021,.053),blue if h%2 else amber,.008)
  from_glb('pho_cao_tang.glb','khung_phong_may_noi_bo',(9.00,7.28,3.54),(4.38,3.0,3.8),gray,'tower')
  for row in range(2):
   z=3.43+row*1.61
   for j in range(7):
    x=(j-3)*2.60
    box('man_hinh_lon',(x,9.049,z),(2.48,.16,1.48),black,.049)
    for h in range(4):
     a=x-.85;b=x+.86
     line('net_ban_do',[(a,8.947,z-.41+h*.27),(a+.32,8.947,z-.32+h*.22),(a+.79,8.947,z-.35+h*.25),(b,8.947,z-.35+h*.24)],.022,blue if (h+j)%4 else amber)
  for row in (0,1):
   for j in range(5):
    x=(j-2)*3.24;y=2.73-row*3.72
    box('ban_dieu_hanh',(x,y,1.05),(2.54,1.13,.21),dark,.075)
    for si in(-1,1):box('chan_ban',(x+si*.95,y,.49),(.19,.76,.78),worn,.027)
    box('man_ban',(x,y+.27,1.55),(1.65,.11,.67),blue,.037)
    box('gio_do',(x,y+.27,1.29),(.17,.095,.38),dark,.025)
    box('ghe_trong',(x,y-1.27,.74),(.60,.67,.15),dark,.034)
    box('lung_ghe_trong',(x,y-1.52,1.11),(.56,.14,.68),rust,.050)
    cyl('cot_ghe',(x,y-1.28,.45),.091,.55,worn)
    box('ung_de_ghe',(x,y-1.28,.21),(.56,.45,.085),dark,.026)
  label('chu_sanh','ĐIỀU HÀNH  /  SỐ 9  /  2097',(0,9.075,6.02),.57,amber)
  light('rem_man_hinh',(0,6.25,4.4),1450,(.33,.59,1),8,(0,1,.6))
  camera=(19.8,-25,14.5);target=(0,1.0,1.82);span=33;power=1.6
  source='Tạo hình phòng điều hành hư cấu. Dùng một vỏ module từ pho_cao_tang.glb nội bộ, hệ màn hình chỉ là hình minh họa tạo trong repo.'
 else:raise ValueError('Mã cảnh này chưa giao V1: '+c)
 plane=box('san_xam_trung_bay',(0,0,-.105),(1600,1600,.20),floor,coll=stage)
 for n,p,e,C,sz in [('chu',(10,-13,20),4500,(1,.77,.58),12),('phu',(-14,-4,12),2400,(.64,.78,1),10),('vien',(3,18,13),3900,(.64,.79,.98),15)]:
  light(n,tuple(a*power for a in p),e*power**2,C,sz*power,target)
 w=bpy.data.worlds.new(c+'_nen');w.use_nodes=True;s.world=w
 w.node_tree.nodes['Background'].inputs[0].default_value=(.23,.27,.31,1);w.node_tree.nodes['Background'].inputs[1].default_value=.38
 ca=bpy.data.cameras.new(c+'_camera');o=use(bpy.data.objects.new(ca.name,ca),'may_anh',coll=stage);s.camera=o
 o.location=camera;ca.type='ORTHO';ca.ortho_scale=span;ca.clip_end=3500;aim(o,target)
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=30;s.cycles.use_denoising=False
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=3
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png';s['nguon_v1']=source
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(d/(c+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (d/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t0,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,nguon=source),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
