"""Đạo cụ 3D V1 Xá Lộ 2097; chỉ tạo hình hư cấu, không có cơ cấu hoạt động."""
from pathlib import Path
import bpy, math, time, random, json, resource, sys, re
from mathutils import Vector
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'nguon-co-san/trau-sat-gara/scene.py'
def build(code,where):
 t=time.monotonic();k=int(code[-3:]);dest=Path(where);dest.mkdir(parents=True,exist_ok=True)
 rng=random.Random(2097000+k)
 base=ROOT/'tai-san/MAY/MAY-001-trau-sat-dang-goc-xe-tai-doi-1998/MAY-001.blend'
 if k==4:
  bpy.ops.wm.open_mainfile(filepath=str(base))
  sc=bpy.context.scene
  for o in list(sc.objects):
   if o.type in ('CAMERA','LIGHT') or o.name=='box':bpy.data.objects.remove(o,do_unlink=True)
   elif o.name.startswith('MAY-001_'):o.name=code+'_'+o.name[8:]
  for m in bpy.data.materials:
   if m.name.startswith('MAY-001_'):m.name=code+'_'+m.name[8:]
 else:
  bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
 sc.unit_settings.system='METRIC'
 model=bpy.data.collections.new(code+'_model');sc.collection.children.link(model)
 stage=bpy.data.collections.new(code+'_preview');sc.collection.children.link(stage)
 def relink(o,c):
  for old in tuple(o.users_collection):old.objects.unlink(o)
  c.objects.link(o);return o
 def root(n):
  o=bpy.data.objects.new(code+'_'+n,None);model.objects.link(o);o.empty_display_size=.22;return o
 anchor=root('asset_root')
 if k==4:
  for o in list(sc.objects):
   if o is anchor or o in model.objects[:]:continue
   if o.parent is None:o.parent=anchor
   relink(o,model)
 def bind(o,p):
  bpy.context.view_layer.update()
  m=o.matrix_world.copy();o.parent=p;o.matrix_world=m
 def obj(n,m,parent=None):
  o=bpy.context.object;o.name=code+'_'+n;relink(o,model)
  if parent is not False:bind(o,parent or anchor)
  if m:o.data.materials.append(m)
  return o
 def mat(n,col,rough=.48,metal=.0,glow=0):
  m=bpy.data.materials.new(code+'_'+n);m.diffuse_color=(*col,1);m.use_nodes=True
  p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
  p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=glow
  return m
 def weather(m,shade,low=.54,high=.69,scale=5.5):
  bs=m.node_tree.nodes['Principled BSDF'];N=m.node_tree.nodes;L=m.node_tree.links
  tx=N.new('ShaderNodeTexCoord');a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=3
  L.new(tx.outputs['Generated'],a.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=low;r.color_ramp.elements[0].color=bs.inputs['Base Color'].default_value;r.color_ramp.elements[1].position=high;r.color_ramp.elements[1].color=(*shade,1)
  L.new(a.outputs['Fac'],r.inputs[0]);L.new(r.outputs[0],bs.inputs['Base Color']);return m
 def box(n,p,s,m,b=.04,rot=(0,0,0),link=None):
  bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=obj(n,m,link);o.dimensions=s
  o.rotation_euler=rot
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if b:
   q=o.modifiers.new('bo canh','BEVEL');q.width=b;q.segments=2;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 def tube(n,pts,r,m,link=None,closed=False):
  cu=bpy.data.curves.new(code+'_'+n,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=(0 if k==4 else 2);cu.use_fill_caps=True
  poly=cu.splines.new('POLY');poly.points.add(len(pts)-1)
  for a,v in zip(poly.points,pts):a.co=(*v,1)
  poly.use_cyclic_u=closed;o=bpy.data.objects.new(cu.name,cu);model.objects.link(o);o.data.materials.append(m);bind(o,link or anchor);return o
 def cyl(n,p,r,depth,m,axis='z',verts=24,link=None):
  bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=p,rotation=(0,pi/2,0) if axis=='x' else ((pi/2,0,0) if axis=='y' else (0,0,0)))
  o=obj(n,m,link)
  for f in o.data.polygons:
   if len(f.vertices)==4:f.use_smooth=True
  b=o.modifiers.new('goc mep','BEVEL');b.width=min(.028,r*.18,depth*.16);b.segments=2;o.modifiers.new('normal','WEIGHTED_NORMAL');return o
 def panel(n,shape,width,zbot,m,bevel=.035,link=None):
  # Side elevation lies in YZ; mesh is capped and chamfered.
  area=sum(y*shape[(i+1)%len(shape)][1]-z*shape[(i+1)%len(shape)][0] for i,(y,z) in enumerate(shape))
  if area<0:shape=tuple(reversed(shape))
  v=[(x,y,z+zbot) for x in (-width/2,width/2) for y,z in shape];a=len(shape)
  f=[tuple(reversed(range(a))),tuple(range(a,a*2))]+[(i,(i+1)%a,(i+1)%a+a,i+a) for i in range(a)]
  n=code+'_'+n; me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();me.materials.append(m)
  o=bpy.data.objects.new(n,me);model.objects.link(o);bind(o,link or anchor)
  if bevel:q=o.modifiers.new('bo canh','BEVEL');q.width=bevel;q.segments=3;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 dark=mat('graphite',(.037,.045,.050),.55,.60);rubber=mat('lop',(.022,.024,.024),.83)
 alloy=weather(mat('thep',(.28,.31,.32),.47,.70),(.095,.074,.052),.53,.83,14)
 white=mat('vo_trang_lanh',(.61,.69,.72),.32,.47);ice=mat('bang_mo',(.57,.73,.84),.43,.18)
 blackglass=mat('kinh_den',(.040,.079,.096),.18,.27)
 blue=mat('den_xanh',(.036,.48,.81),.39,.27,4.2);amber=mat('den_am',(.91,.44,.084),.40,.14,2.6)
 orange=weather(mat('cam_xuong',(.49,.159,.043),.53,.47),(.17,.073,.035),.46,.73,8)
 ochre=weather(mat('vang_cu',(.62,.38,.058),.49,.48),(.20,.108,.035),.53,.82,9)
 busgreen=weather(mat('xanh_xe_cu',(.125,.238,.231),.53,.43),(.09,.13,.105),.43,.76,6)
 ivory=weather(mat('son_trang_cu',(.48,.47,.385),.44,.36),(.25,.19,.125),.51,.82,7)
 burg=weather(mat('do_cu',(.37,.134,.095),.57,.37),(.145,.085,.053),.4,.71,5)
 kettle=mat('inox_bep',(.38,.43,.45),.49,.65)
 foot=mat('san_day',(.114,.119,.123),.76)
 def wheel(p,r,w,parent=None,accent=alloy):
  x,y,z=p;si=1 if x>0 else -1
  o=cyl('lop_banh',p,r,w,rubber,'x',28,parent)
  cyl('mam',(x+si*(w*.51),y,z),r*.58,.06,accent,'x',20,parent)
  cyl('loi_mam',(x+si*(w*.57),y,z),r*.27,.075,dark,'x',16,parent);return o
 def bbox(o):
  bpy.context.view_layer.update();v=[o.matrix_world@Vector(a) for a in o.bound_box]
  return ([min(p[j] for p in v) for j in range(3)],[max(p[j] for p in v) for j in range(3)])
 def glb(name):
  old=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'nguon-co-san/glb'/name))
  obs=list(set(sc.objects)-old);bpy.context.view_layer.update()
  data=[(o,o.matrix_world.copy(),bbox(o)) for o in obs if o.type=='MESH']
  return obs,data
 def retain(keep,allobs,mats):
  for o,m,b in keep:
   o.parent=None; o.matrix_world=m;relink(o,model);bind(o,anchor)
   if o.data.users>1:o.data=o.data.copy()
   o.data.materials.clear();o.data.materials.append(mats(o,b));o.name=code+'_'+o.name
  ids={i[0] for i in keep}
  for o in allobs:
   if o not in ids:bpy.data.objects.remove(o,do_unlink=True)
 targets={4:(0,.05,1.1),18:(0,.2,2.03),21:(0,0,.67),22:(0,0,1.32),24:(0,-.25,.53),48:(0,-.5,1.12),54:(0,0,1.75),78:(0,0,1.14)}
 spans={4:8.3,18:11.15,21:5.6,22:9.8,24:4.9,48:7.7,54:73,78:4.24}
 source='Hình học và vật liệu thủ tục tự tạo cho dự án.'
 if k==4:
  source='Mở bản V1 MAY-001 đã Đạt, giữ nguyên cabin và hai đèn vàng; bổ sung tạo hình mùa đông trong bản mới.'
  ww=bpy.data.objects.get(code+'_banh')
  for si in (-1,1):
   for yy in (-1.9,1.75):
    for j in range(12):
     th=j*pi/6; pts=[]
     for i in range(10):
      a=i*2*pi/10;x=si*(.99+.227*cos(a));r=.551+.024*sin(a)
      pts.append((x,yy+r*cos(th+.093*sin(a)),.553+r*sin(th+.093*sin(a))))
     tube('mat_xich_bac',pts,.022,alloy,ww or anchor,True)
    for x in (si*.78,si*1.215):
     tube('vong_xich',[(x,yy+.55*cos(a*pi/18),.553+.55*sin(a*pi/18)) for a in range(36)],.019,alloy,ww or anchor,True)
   for i in range(3):
    z=1.08+i*.16; x=si*1.24
    tube('ong_nhiet',[(x,-.26,z),(x,.05,z),(x,.13,z+.07),(x,2.84,z+.07),(x,2.99,z),(x,3.20,z)],.036,alloy)
   box('hop_suoi',(si*1.03,.05,1.64),(.45,.68,.62),orange,.052)
   for j in range(5):box('khe_hop_suoi',(si*1.275,-.18+j*.086,1.67),(.035,.034,.32),dark,.009)
   for j in range(13):
    x=si*(1.14+rng.uniform(-.025,.032));y=rng.uniform(.4,3.14);z=rng.uniform(1.61,1.76)
    box('bang_mep',(x,y,z),(.08+rng.uniform(0,.11),rng.uniform(.05,.22),rng.uniform(.022,.12)),ice,.022,rot=(.17*rng.random(),0,.32*rng.random()))
  for j in range(9):
   x=rng.uniform(-.76,.77); y=rng.uniform(-2.22,-1.51)
   box('mep_tuyet',(x,y,2.68),(rng.uniform(.11,.34),rng.uniform(.10,.27),.027),ice,.014)
 elif k in (18,22):
  objects,data=glb('xe_san_phang.glb')
  wheelbase=[(o,m,b) for o,m,b in data if b[1][2]<=1.5 and (b[1][1]-b[0][1]>4 or b[1][0]-b[0][0]<.65)]
  retain(wheelbase,objects,lambda o,b:rubber if b[1][0]-b[0][0]<.65 else dark)
  for si in (-1,1):
   for y in (-2.9,2.0,3.2):
    cyl('tam_mam',(si*1.331,y,.55),.27,.084,alloy,'x',20)
  source='Chassis / bánh: nguon-co-san/glb/xe_san_phang.glb của cùng repo; thân mới tự dựng, không sao chép logo.'
  if k==18:
   panel('cabin',[(-4,.10),(-4,1.02),(-3.61,1.89),(-2.24,1.89),(-2.05,.94),(-2.05,.08)],2.31,1.00,orange,.10)
   box('kinh_truoc',(0,-3.80,2.43),(1.92,.07,.52),blackglass,.045,rot=(-.42,0,0))
   for si in (-1,1):
    box('kinh_hong',(si*1.168,-3.06,2.46),(.049,.95,.51),blackglass,.037)
    box('henh_den',(si*.77,-4.045,1.38),(.31,.045,.18),amber,.025)
   box('vien_bumper',(0,-4.11,1.08),(2.38,.25,.20),dark,.043)
   box('mui_thung_bep',(0,.98,3.09),(2.49,5.09,.27),ivory,.11)
   box('vach_trai',(-1.10,1.04,2.14),(.19,5.02,1.87),ivory,.045)
   for yy in (-1.39,3.46):box('vach_cuoi',(0,yy,2.17),(2.39,.19,1.87),ivory,.051)
   box('vach_duoi',(1.12,.97,1.50),(.20,4.90,.70),orange,.052)
   box('quay_ban',(1.22,.85,1.88),(.74,4.65,.12),kettle,.026)
   box('mai_lat',(1.63,.88,2.76),(1.01,4.22,.12),orange,.052,rot=(0,.14,0))
   for y in (-.91,2.58):
    tube('tay_chong_mai',[(1.12,y,2.15),(2.04,y,2.72)],.027,alloy)
   box('den_bep',(1.12,.91,2.92),(.056,3.47,.07),amber,.017)
   for j in range(4):
    y=-.75+j*.62
    cyl('noi_treo',(1.04,y,2.40),.145,.078,kettle,'x',20)
    tube('moc_noi',[(1.04,y,2.50),(1.04,y,2.66),(1.12,y,2.77)],.018,dark)
   for j in range(3):
    y=1.39+j*.46;cyl('noi_bep',(1.35,y,2.02),.16,.24,kettle);cyl('nap_noi',(1.35,y,2.15),.165,.032,kettle)
   cyl('ong_khoi',(-.64,2.56,3.58),.16,1.01,dark);cyl('chup_ong',(-.64,2.56,4.12),.24,.11,alloy)
  else:
   panel('vo_chinh',[(-4,.05),(-4,.86),(-3.72,1.73),(-3.19,2.16),(3.61,2.16),(4.04,1.81),(4.08,.08)],2.43,1,white,.105)
   box('gan_mai',(0,.5,3.18),(2.21,6.44,.13),alloy,.055)
   box('panel_cam_bien',(0,-4.015,2.07),(1.85,.08,.23),dark,.049)
   for si in (-1,1):
    cyl('mat_cam_bien',(si*.72,-4.072,2.08),.101,.066,blue,'y')
    for q in range(5):box('ranh_hop',(si*1.23,-2.44+q*1.25,2.02),(.027,.047,1.04),dark,.01)
    box('ray_xanh',(si*1.25,.18,1.55),(.035,5.38,.068),blue,.016)
   box('thanh_cap',(0,-4.05,1.25),(2.37,.15,.26),dark,.044)
 elif k==21:
  obs,data=glb('dong_xe_con.glb')
  body=sorted([i for i in data if i[2][1][1]-i[2][0][1]>4 and i[2][1][1]-i[2][0][1]<4.6],key=lambda i:(i[2][0][1]))[0]
  o,m,b=body;mid=[(b[0][j]+b[1][j])/2 for j in range(3)]
  mm=m.copy();mm.translation-=Vector((mid[0],mid[1],0))
  for j in range(3):mm[2][j]*=.25
  mm.translation.z=.32+mm.translation.z*.25
  retain([(o,mm,b)],obs,lambda o1,b1:dark)
  panel('bas_vo',[(-2.24,.16),(-2.23,.44),(-1.71,.63),(-.76,.73),(1.28,.72),(2.17,.54),(2.23,.15)],1.94,.30,white,.12)
  panel('capot_voute',[(-2.22,.11),(-1.75,.30),(-1.17,.39),(1.20,.32),(2.17,.16),(2.19,.05)],1.81,.77,white,.086)
  panel('canopy_kinh',[(-1.48,.03),(-.75,.49),(.76,.49),(1.49,.04),(1.34,-.01),(-1.41,-.01)],1.66,1.02,blackglass,.074)
  panel('mai_peinte',[(-.85,.04),(-.73,.12),(.72,.12),(.89,.07),(.85,0),(-.92,0)],1.47,1.449,white,.055)
  for si in (-1,1):
   box('nhip_khung_kinh',(si*.826,.03,1.27),(.025,.064,.45),dark,.008,rot=(.10,0,0))
  for si in (-1,1):
   for y in (-1.36,1.39):wheel((si*.841,y,.355),.355,.26)
   box('guong_cam_bien',(si*.987,-.75,1.26),(.15,.23,.09),dark,.044)
   box('sig_hong',(si*.969,-1.97,.78),(.043,.34,.074),blue,.019)
  box('duong_led_truoc',(0,-2.235,.78),(1.61,.065,.07),blue,.024)
  box('duong_led_sau',(0,2.245,.73),(1.37,.055,.079),dark,.026)
  source='Tách một thân và mui từ nguon-co-san/glb/dong_xe_con.glb; giữ khối thân làm gầm; dựng kính, vỏ, bánh và dấu hiệu thị giác.'
 elif k==24:
  panel('vo_thap',[(-1.66,.10),(-1.64,.52),(-1.16,.82),(.49,.82),(1.36,.47),(1.56,.21),(1.55,.10)],1.46,.29,white,.085)
  for si in (-1,1):
   for y in (-.94,1.01):wheel((si*.712,y,.28),.28,.26,accent=dark)
   pts=[(si*.57,-1.48,.33),(si*.61,-1.94,.29),(si*.90,-2.14,.25),(si*.71,-2.41,.25),(si*.46,-2.41,.25)]
   tube('cang_gia_khoa_banh',pts,.08,alloy)
   box('dau_cang',(si*.49,-2.43,.25),(.21,.22,.20),dark,.043)
  box('cam_bien',(0,-1.668,.79),(.91,.065,.14),dark,.031)
  lamp=box('den_tuan_tra',(0,-1.713,.787),(.72,.041,.057),blue,.022)
  # Only a gentle material pulse on the cinematic prop, not a mechanical simulation.
  p=blue.node_tree.nodes['Principled BSDF']
  for frame,gain in [(1,1.2),(8,4.4),(14,1.2),(21,4.4),(30,1.2)]:
   p.inputs['Emission Strength'].default_value=gain;p.inputs['Emission Strength'].keyframe_insert('default_value',frame=frame)
  sc.frame_start=1;sc.frame_end=30;sc.render.fps=24;sc.frame_set(8)
 elif k==48:
  panel('than_xe_nang',[(-1.6,.0),(-1.62,.71),(-1.15,.83),(1.22,.83),(1.62,.61),(1.62,.08)],1.76,.37,ochre,.09)
  for si in (-1,1):
   wheel((si*.77,-.94,.49),.49,.41);wheel((si*.72,1.1,.39),.39,.32)
   tube('cot_khung_bao_ho',[(si*.68,.94,1.17),(si*.68,.94,2.63),(si*.68,-.62,2.63),(si*.68,-.62,1.14)],.068,dark)
   box('tru_hinh_cang',(si*.61,-1.53,1.25),(.21,.23,2.04),alloy,.036)
   tube('cang_cua_trang_tri',[(si*.58,-1.64,.44),(si*.56,-2.19,.36),(si*.81,-2.80,.31),(si*.76,-3.41,.29),(si*.37,-3.67,.29)],.122,ochre)
   cyl('khop_do_hoa',(si*.62,-1.84,.42),.21,.16,dark,'x')
   box('son_me_dau_cang',(si*.39,-3.54,.31),(.19,.39,.11),alloy,.027,rot=(0,0,-si*.89))
  box('mai_bao_ho',(0,.18,2.64),(1.54,1.66,.13),ochre,.045)
  box('ghe',(0,.63,1.48),(.59,.66,.19),rubber,.06)
  box('tua',(0,.97,1.73),(.57,.17,.52),rubber,.065,rot=(-.08,0,0))
  cyl('den_vang_noc',(0,.74,2.78),.128,.17,amber)
 elif k==54:
  # 18 static hotel-bus modules. Instances share meshes; no vehicle control.
  palette=(busgreen,burg,ivory)
  def bus(i,x,y,turn,template=None):
   r=root(f'xe_buyt_{i+1:02d}')
   r.parent=anchor
   if template is not None:
    for src in template.children:
     o=src.copy();o.data=src.data;model.objects.link(o);o.name=src.name.rsplit('_xe',1)[0]+f'_toa{i+1:02d}';o.parent=r;o.matrix_parent_inverse=src.matrix_parent_inverse.copy();o.matrix_basis=src.matrix_basis.copy()
   else:
    m=palette[i%3]
    pan=panel('than_buyt',[(-4.02,.10),(-4.02,1.82),(-3.75,2.27),(3.89,2.27),(4.02,1.87),(4.02,.12)],2.6,.63,m,.095,r)
    pan.modifiers[0].segments=1
    box('son_doc',(0,0,2.86),(2.52,7.71,.15),ivory,0,link=r)
    box('kinh_truoc',(0,-4.057,2.20),(2.23,.07,1.07),blackglass,0,link=r)
    box('lot_noc',(0,.2,2.972),(1.10,1.18,.07),dark,0,link=r)
    for si in (-1,1):
     box('ligne_vitre',(si*1.303,.03,2.18),(.026,7.08,.74),dark,0,link=r)
     for j in range(6):
      yy=-2.93+j*1.03;box('o_cua_am',(si*1.326,yy,2.18),(.037,.85,.58),amber if (i+j)%4!=0 else blackglass,0,link=r)
     for yy in (-2.46,2.41):
      bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.49,depth=.36,location=(si*1.16,yy,.49),rotation=(0,pi/2,0))
      o=obj('lop_buyt_nhe',rubber,r)
      for f in o.data.polygons:
       if len(f.vertices)==4:f.use_smooth=True
      bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=.25,depth=.041,location=(si*1.353,yy,.49),rotation=(0,pi/2,0))
      obj('mam_buyt_nhe',alloy,r)
    box('tam_bien',(0,-4.065,1.18),(1.28,.075,.24),dark,0,link=r)
   r.location=(x,y,0);r.rotation_euler.z=turn;return r
  points=[];templates=[]
  for j in range(3):
   for i in range(6):
    pos=(-10.3+j*10.3,(-24.75+i*9.9) if j%2==0 else (24.75-i*9.9))
    points.append(pos);u=j*6+i
    r=bus(u,*pos,0 if j%2==0 else pi,None if u<3 else templates[u%3])
    if u<3:
     # Restore untransformed template for children before cloning; parent offsets remain local.
     templates.append(r)
  for i in range(17):
   a,b=Vector((*points[i],.95)),Vector((*points[i+1],.95)); axis=b-a
   # Short floor-level visible connecting walkway with warm stripes.
   if abs(axis.x)<1:
    box('noi_toa',tuple((a+b)*.5),(1.81,2.15,.76),dark,.065)
    for z in (1.04,1.21):box('den_noi',((a.x+b.x)/2+.92,(a.y+b.y)/2,z),(.045,1.76,.033),amber,.014)
   else:
    box('duong_noi_hai_day',tuple((a+b)*.5),(7.9,2.20,.84),dark,.049)
    box('vien_sang_duong_noi',((a.x+b.x)/2,(a.y+b.y)/2+1.11,1.39),(7.62,.045,.051),amber,.019)
  source='Quán trọ hư cấu 18 xe buýt; ba mẫu nguyên bản, các toa còn lại dùng chung mesh. Không có cấu tạo hoặc động cơ hoạt động.'
 elif k==78:
  # Expressive armature for an unarmed, faceless 3D background character.
  parts={}
  def shape_box(b,n,p,s,m,rel=.04):
   parts.setdefault(b,[]).append(box(n,p,s,m,rel))
  def joint(b,p,r):
   bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=p);o=obj('khop_'+b,dark);parts.setdefault(b,[]).append(o);return o
  armorm=mat('giap_trang_cat',(.49,.55,.58),.48,.58)
  shape_box('hips','hong',(0,0,1.02),(.52,.28,.24),armorm,.038)
  shape_box('spine','nguc',(0,.006,1.52),(.68,.35,.49),armorm,.059)
  shape_box('spine','tam_nguc',(0,-.185,1.57),(.53,.08,.27),alloy,.045)
  shape_box('spine','ke_doc_cua_vo',(0,-.239,1.56),(.096,.032,.15),white,.032)
  shape_box('spine','bung',(0,.011,1.22),(.35,.24,.20),dark,.052)
  shape_box('head','mu_tron',(0,0,2.015),(.38,.33,.37),armorm,.073)
  shape_box('head','khe_xanh_khong_mat',(0,-.187,2.03),(.31,.046,.045),blue,.020)
  joint('spine',(0,0,1.82),.11)
  for side_plate in (-1,1):
   shape_box('spine','ray_khe_nguc',(side_plate*.205,-.234,1.56),(.025,.027,.177),dark,.006)
   shape_box('head','nep_hop_so',(side_plate*.18,.007,2.023),(.063,.22,.165),alloy,.035)
  for side in (-1,1):
   s='L' if side>0 else 'R';sx=side
   joint('upper_arm.'+s,(sx*.397,0,1.64),.131)
   shape_box('upper_arm.'+s,'giap_vai',(sx*.415,.009,1.65),(.26,.29,.27),armorm,.036)
   shape_box('upper_arm.'+s,'bap_tay',(sx*.475,0,1.45),(.20,.22,.28),armorm,.035)
   joint('forearm.'+s,(sx*.535,-.006,1.307),.087)
   shape_box('forearm.'+s,'canh_tay',(sx*.56,-.03,1.16),(.20,.231,.265),armorm,.030)
   shape_box('hand.'+s,'ban_tay_gon',(sx*.578,-.05,.991),(.145,.146,.153),dark,.035)
   shape_box('thigh.'+s,'dui',(sx*.18,.008,.817),(.27,.25,.34),armorm,.044)
   joint('shin.'+s,(sx*.192,-.022,.60),.115)
   shape_box('shin.'+s,'ong_chan',(sx*.203,0,.385),(.235,.24,.40),armorm,.034)
   shape_box('foot.'+s,'ban_chan',(sx*.207,-.058,.096),(.26,.42,.19),alloy,.049)
  da=bpy.data.armatures.new(code+'_skeleton');rig=bpy.data.objects.new(code+'_rig',da);model.objects.link(rig);bind(rig,anchor)
  bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
  eb=da.edit_bones
  def bone(n,h,t,p=None):
   b=eb.new(n);b.head=h;b.tail=t
   if p:b.parent=eb[p];b.use_connect=False
  bone('hips',(0,0,1.01),(0,0,1.16));bone('spine',(0,0,1.16),(0,0,1.83),'hips');bone('head',(0,0,1.83),(0,0,2.16),'spine')
  for x,s in [(-1,'R'),(1,'L')]:
   bone('upper_arm.'+s,(x*.405,0,1.64),(x*.537,-.007,1.308),'spine')
   bone('forearm.'+s,(x*.537,-.007,1.308),(x*.572,-.043,1.061),'upper_arm.'+s)
   bone('hand.'+s,(x*.572,-.043,1.061),(x*.584,-.057,.914),'forearm.'+s)
   bone('thigh.'+s,(x*.171,0,1.03),(x*.190,-.015,.595),'hips')
   bone('shin.'+s,(x*.190,-.015,.595),(x*.207,0,.139),'thigh.'+s)
   bone('foot.'+s,(x*.207,0,.139),(x*.208,-.208,.064),'shin.'+s)
  bpy.ops.object.mode_set(mode='OBJECT')
  for b,allparts in parts.items():
   for o in allparts:
    M=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=b;o.matrix_world=M
  rig.show_in_front=False;da.display_type='OCTAHEDRAL'
  sc.frame_start=1;sc.frame_end=32;sc.render.fps=24
  poses=[(1,0,0,0),(9,.34,.15,.48),(17,0,0,0),(25,-.34,-.15,0),(32,0,0,0)]
  for f,walk,look,raise_arm in poses:
   for name, angles in [('head',(0,math.radians(12)*look*4,0)),('upper_arm.L',(walk+.7*raise_arm,0,.24*raise_arm)),
                         ('upper_arm.R',(-walk,0,0)),('forearm.L',(.50*raise_arm,0,0)),('thigh.L',(-walk,0,0)),
                         ('thigh.R',(walk,0,0)),('shin.L',(.24*max(0,walk),0,0)),('shin.R',(.24*max(0,-walk),0,0))]:
    p=rig.pose.bones[name];p.rotation_mode='XYZ';p.rotation_euler=angles;p.keyframe_insert('rotation_euler',frame=f)
  sc.frame_set(1);source='Robot 3D nguyên bản, rig cứng 15 xương; chỉ dùng để biểu diễn đi/nhìn/giơ tay, không có vũ khí hay chức năng điều khiển.'
 bpy.context.view_layer.update()
 geo=[o for o in model.objects if o.type in {'MESH','CURVE','FONT'} and not o.hide_render]
 vv=[o.matrix_world@Vector(a) for o in geo for a in o.bound_box];B0=Vector(tuple(min(p[i] for p in vv) for i in range(3))); B1=Vector(tuple(max(p[i] for p in vv) for i in range(3)))
 if k==4:anchor.location.z-=B0.z
 if k==4:
  # Bake only the derived winter copy. Keep the accepted MAY-001 file untouched.
  DG=bpy.context.evaluated_depsgraph_get()
  for o in geo:
   if not o.name.startswith(code):continue
   if o.type in ('CURVE','FONT'):
    if o.type=='CURVE':
     o.data.bevel_resolution=0
    bpy.context.view_layer.update()
    ev=o.evaluated_get(DG)
    me=bpy.data.meshes.new_from_object(ev,depsgraph=DG)
    local=o.matrix_world.copy(); par=o.parent; nm=o.name
    new=bpy.data.objects.new(nm+'_winter',me);model.objects.link(new);new.parent=par;new.matrix_world=local
    bpy.data.objects.remove(o,do_unlink=True);new.name=nm
   else:new=o
   # Detail reduction on this derivative only: retain large planar control panels.
   ev=new.evaluated_get(DG);me=ev.to_mesh();me.calc_loop_triangles();nt=len(me.loop_triangles);ev.to_mesh_clear()
   if nt>34 and new.name!=code+'_cabin' and not any(z.material and 'kinh' in z.material.name for z in new.material_slots):
    dec=new.modifiers.new('gioi han luoi V1','DECIMATE');dec.ratio=.40 if nt>120 else .60
 p_floor=box('san_thu',(0,0,-.055),(220,220,.11),foot,0,link=False);relink(p_floor,stage)
 target=targets[k]
 def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 adjust=8 if k==54 else 1
 for i,(co,en,col,size) in enumerate([((4,-5,7),2410,(1,.84,.69),5),((-4,-1,4.8),1550,(.64,.78,1),4.0),((2,5,6),2670,(.73,.86,1),4.2)]):
  ld=bpy.data.lights.new(code+'_studio_'+str(i),'AREA');ld.energy=en*adjust**2;ld.size=size*adjust;ld.color=col
  l=bpy.data.objects.new(ld.name,ld);stage.objects.link(l);l.location=Vector(co)*adjust;look(l,target)
 world=bpy.data.worlds.new(code+'_world');world.use_nodes=True;sc.world=world
 p=world.node_tree.nodes['Background'];p.inputs[0].default_value=(.27,.30,.33,1);p.inputs[1].default_value=.39
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);sc.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=spans[k];cam.data.clip_end=450
 poses={54:(53,-64,62),78:(3.3,-6.2,2.85),24:(4.0,-5.2,2.9)}
 cam.location=poses.get(k,(6.6,-9.6,4.85));look(cam,target)
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=28;sc.cycles.use_denoising=False
 sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0
 sc['description']=source
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/(code+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps({'giay':round(time.monotonic()-t,2),'ram_dinh_mib':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),'blender':bpy.app.version_string,'nguon':source,'kich_thuoc_m':[round(B1[j]-B0[j],2) for j in range(3)]},ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
