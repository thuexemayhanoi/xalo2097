"""Các bối cảnh chiếu phim V1 đợt 5. Tạo hình hư cấu, không có cơ chế thật."""
from pathlib import Path
from mathutils import Matrix,Vector
from math import pi,sin,cos
import bpy,random,time,resource,json,sys
ROOT=Path(__file__).resolve().parents[2]
def build(c,d):
 t0=time.monotonic();k=int(c[-3:]);d=Path(d);d.mkdir(parents=True,exist_ok=True)
 rng=random.Random(20970500+k)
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
 sand=material('cat_cam',(.50,.317,.145),.85,weather=(.323,.176,.068))
 red=material('cat_da',( .32,.164,.082),.89,weather=(.436,.255,.143))
 salt=material('muoi_kho',(.662,.653,.574),.79,weather=(.485,.442,.367))
 roadmat=material('duong_gia',(.19,.154,.117),.83,weather=(.31,.25,.175))
 steel_blue=material('vo_thung_bac',(.218,.274,.281),.76,.51,weather=(.425,.247,.126))
 fabric=material('bat_cam',(.335,.19,.106),.87,weather=(.584,.328,.16))
 light_y=material('den_hu_cau',(.88,.461,.177),.44,glow=2.1)
 def pad(w,l,mat0=sand):box('nen_dia_hinh',(0,0,.126),(w,l,.252),mat0,.05)
 def column(name,x,y,z,t,mt):return box(name,(x,y,z/2+.245),(t,t,z),mt,.03)
 def rock_base(n,x,y,z,size,mt):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,z));o=use(bpy.context.object,n,mt);o.scale=size
  for p in o.data.polygons:p.use_smooth=True
  return o
 def dunes(n,size,nx,ny,amp,mt):
  W,L=size;p=[];f=[]
  for j in range(ny):
   y=-L/2+L*j/(ny-1)
   for i in range(nx):
    x=-W/2+W*i/(nx-1)
    edge=max(0.,sin(pi*i/(nx-1)))**.42*max(0.,sin(pi*j/(ny-1)))**.46
    hole=max(.010,min(1.,(((x-16)/17.5)**2+((y+10)/12.25)**2)*.66)); z=.244+amp*edge*hole*max(.11,.39+.22*cos((x-.62*y)*.125)+.20*sin(y*.09+.26*cos(x*.14))+.16*cos((x+y)*.065))
    p.append((x,y,z))
  for j in range(ny-1):
   for i in range(nx-1):
    q=j*nx+i;f.append((q,q+1,q+nx+1,q+nx))
  m=bpy.data.meshes.new(c+'_'+n);m.from_pydata(p,[],f);m.update()
  for a in m.polygons:a.use_smooth=True
  o=use(bpy.data.objects.new(m.name,m),n,mt)
  q=o.modifiers.new('bo_dai_cat','SUBSURF');q.levels=1;q.render_levels=1;return o
 def car(x,y,z=.25,angle=0):
  box('xe_nhan_biet',(x,y,z+.56),(2.01,3.95,1.11),rust,.12,angle)
  box('xe_kinh',(x,y+.28,z+1.18),(1.73,1.83,.57),black,.091,angle)
 def ringroad(n,a,b,z,w,mt):
  pts=[];f=[];N=88
  for i in range(N):
   q=2*pi*i/N;x=a*cos(q);y=b*sin(q);nx=cos(q)/a;ny=sin(q)/b;norm=(nx*nx+ny*ny)**.5
   for sign in (-1,1):pts.append((x+sign*nx/norm*w/2,y+sign*ny/norm*w/2,z))
  for i in range(N):j=(i+1)%N;f.append((i*2,j*2,j*2+1,i*2+1))
  m=bpy.data.meshes.new(c+'_'+n);m.from_pydata(pts,[],f);m.update();o=use(bpy.data.objects.new(m.name,m),n,mt)
  o.modifiers.new('do_day_duong','SOLIDIFY').thickness=.10
  return o
 def shack(x,y,w,l,h,n='nha_dat',mt=red):
  box(n,(x,y,h/2+.25),(w,l,h),mt,.07)
  box('mai_nha_dat',(x,y,h+.40),(w*1.05,l*1.061,.30),sand,.055)
  box('cua_nho',(x,y-l*.514,h*.40+.25),(.79,.096,h*.65),black,.034)
  for i in (-1,1):box('o_vang',(x+i*w*.31,y-l*.518,h*.64),(.55,.079,.40),light_y,.034)
 if k==20:
  pad(100,79)
  ringroad('vong_khep_kin',34,23,.37,8.9,roadmat)
  ringroad('via_vong',34,23,.385,1.00,salt)
  for j in range(14):
   q=2*pi*j/14;x=34*cos(q);y=23*sin(q);a=q+pi/2
   box('cong_thu_phi',(x,y,3.41),(5.14,1.65,.42),steel_blue,.061,a)
   for si in (-1,1):
    dx=si*cos(a+pi/2)*2.25;dy=si*sin(a+pi/2)*2.25
    column('tru_cong_lap',x+dx,y+dy,3.4,.37,worn)
   box('den_dau_cong',(x,y-.20,3.61),(.86,.20,.16),light_y,.027,a)
   box('nha_phu_tro',(x+4.3*cos(q),y+4.3*sin(q),1.31),(2.04,1.60,2.13),rust,.083,a)
   box('vach_hop_phi',(x+2.91*cos(q),y+2.91*sin(q),1.10),(.57,.39,.42),light_y,.061,a)
   ang=q+.18
   ox=34*cos(ang);oy=23*sin(ang)
   box('moc_duong',(ox,oy,.44),(.78,.28,.057),salt,.015,q)
  car(-9.5,-20.6,.45,pi/2)
  target=(0,1,.96);camera=(28,-62,61);span=91;power=5.2
  source='Đường cong hình học khép kín và 14 khối cổng giống nhau, thiết kế đồ họa gốc.'
 elif k==21:
  pad(94,87)
  lengths=[(y,range(-w,w+1)) for y,w in [(-5,1),(-4,1),(-3,1),(-2,1),(-1,1),(0,1),(1,1),(2,4),(3,3),(4,2),(5,1),(6,0)]]
  for row,xs in lengths:
   for x0 in xs:
    x=x0*7.05;y=row*5.15
    for z in range(1+(abs(x0+row)%3)):
     tone=(steel_blue if (x0+row+z)%2 else rust)
     ob=box('container_tach',(x,y,1.33+z*2.54),(6.65,4.63,2.48),tone,.058)
     for j in range(6):box('go_song_ben',(x-2.74+j*1.05,y-2.335,1.31+z*2.54),(.082,.055,2.19),worn,0)
     box('ma_so_goc',(x+2.5,y-2.381,1.95+z*2.54),(.74,.057,.23),light_y,.03)
  car(17,-22)
  target=(0,2.0,1.1);camera=(13,-36,97);span=108;power=5.0
  source='Mô-đun container riêng ghép trên lưới mũi tên, một mẫu dựng nguyên bản.'
 elif k==22:
  pad(45,40)
  for idx in range(12):
   x=-13.64+(idx%4)*8.94;y=-11.01+(idx//4)*10.51
   box('quay_sap',(x,y,.67),(4.2,2.4,.83),steel_blue,.07)
   for u in (-1,1):
    for v in (-1,1):column('cot_bat',x+u*2.05,y+v*1.31,2.69,.102,gray)
   for v in (-1,1):
    ob=box('mai_bat_sap',(x,y+v*.80,3.01),(4.63,1.773,.074),fabric if idx%3 else steel_blue,.018)
    ob.rotation_euler.x=v*.19
   for j in range(7):
    q=box('sat_vun_kien',(x+rng.uniform(-1.74,1.8),y+rng.uniform(-.91,1.1),1.16),(rng.uniform(.19,.58),rng.uniform(.21,.59),rng.uniform(.18,.54)),worn,.033,angle=rng.uniform(-.4,.5))
   box('bang_ghep',(x,y-1.31,2.13),(2.42,.085,.45),rust,.041)
   label('ten_sap','SẠP SẮT '+str(idx+1),(x,y-1.362,2.16),.183,amber)
   if idx%3==0:
    for w in (-1,1):cyl('phuy_canh_sap',(x+w*1.18,y+.91,.69),.36,.81,steel_blue)
   else:
    for j in range(3):box('gia_phu_tung',(x+.62*j-.61,y-1.03,1.29),(.37,.42,.13),rust,.044,angle=.18*j)
  car(0,-17.3)
  target=(0,0,1.3);camera=(20,-46,24);span=42;power=2.8
  source='Mười hai sạp riêng với phụ tùng trưng bày, mái bạt và bảng ghép chữ Việt; không dùng thương hiệu thực.'
 elif k==23:
  pad(80,69)
  from_glb('pho_nha_thap.glb','nha_tu_mau',(-25,10.4,1.68),(5.5,4.8,2.85),red)
  for j in range(12):
   x=-25+(j%6)*9.08;y=12+(j//6)*9.32
   shack(x,y,4.80,4.16,2.83+.22*(j%4))
  cyl('gieng_gach',(-.4,5.2,.84),1.73,1.19,gray)
  cyl('mieng_gieng',(-.4,5.2,1.45),1.51,.09,black)
  for j in range(100):
   x=rng.uniform(-32,32);y=rng.uniform(-26,1.3)
   pts=[(x,y,.276)]
   a=rng.uniform(-pi,pi)
   for t in range(1,5):a+=rng.uniform(-.37,.36);pts.append((x+t*.52*cos(a),y+t*.52*sin(a),.278))
   line('vet_ruong_nut',pts,.025,dark)
  car(-13,-5)
  target=(0,-1,.79);camera=(31,-59,42);span=81;power=3.7
  source='Lấy một nhà thấp nội bộ và dãy 12 nhà mới cùng giếng, đất rạn thủ tục.'
 elif k==24:
  pad(93,71)
  from_glb('dia_hinh_sa_mac.glb','khoi_cat_goc',(-24,13,1.47),(43,31,2.6),red,'major')
  dunes('doi_cat_thu_tuc',(90,69),32,27,7.2,sand)
  for j in range(8):
   x=13+8*cos(j*pi/4);y=-10+5.2*sin(j*pi/4)
   rock_base('mui_muoi',x,y,.433,(6.53,3.11,.32),salt)
  for j in range(42):
   x=rng.uniform(5,30);y=rng.uniform(-17,-4)
   line('tinh_the_ran',[(x,y,.592),(x+.63,y-.74,.6),(x+1.3,y-.46,.60)],.042,dark)
  box('mat_muoi_lo', (16,-10,.262),(13.0,8.4,.046),salt,.100)
  car(16,-20,.46)
  target=(0,0,1.72);camera=(23,-76,37);span=91;power=4.7
  source='Địa hình nội bộ được bổ sung các đồi thủ tục, vùng thấp và bề mặt muối trắng mới.'
 else:
  pad(108,79)
  ringroad('duong_dua_cat',35,22,.39,10.7,roadmat)
  for j in range(16):
   a=j*pi/8;x=35*cos(a);y=22*sin(a)
   rock_base('cat_phu_lan',x,y,.405,(1.84,1.38,.094),sand)
   line('ray_truong_dua',[(42*cos(a+.021*i),26.4*sin(a+.021*i),.46) for i in range(6)],.16,steel_blue)
  for i in range(9):
   x=-25+i*6.3
   for j in range(5):
    if i in (3,4) and j>=2:continue
    ob=box('khan_dai_gay',(x,28+.86*j,.722+.48*j),(5.5,.91,.91+.46*j),gray,.067)
    if i==5:ob.rotation_euler.z=.09*j
   if i not in (3,4,5):box('mai_dai_tai',(x,32.4,6.45),(6.12,4.14,.19),rust,.018)
  car(-24,-16,.43,.35);car(27,14,.42,.68)
  for i in range(8):
   a=.22+i*.086
   rock_base('manh_cat_day_len_duong',35*cos(a),22*sin(a),.416,(1.70+i*.11,2.26,.16),sand)
  target=(0,1,1.41);camera=(31,-72,46);span=110;power=4.9
  source='Đường đua và khán đài nguyên bản; các bậc thiếu chỉ minh họa trạng thái bỏ hoang.'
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
