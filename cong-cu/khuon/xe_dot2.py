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
 if k in (3,4,5,6):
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
 if k in (3,4,5,6):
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
 targets={75: (0, 0, 9.4), 83: (0, 0, 6.2),7: (0, 0, 5), 8: (0, 0, 19.6), 41: (0, 0, 1.07), 42: (0, 0, 1.12), 43: (0, 0, 0.98), 44: (0, 0, 1.02), 45: (0, 0, 1.13), 72: (0, 0, 1.5), 73: (0, 0, 0.76), 74: (0, 0, 2.46),63: (0, 2.0, 5.0), 64: (0, 82, 1.8), 65: (0, -2.9, 1.4), 66: (0, 1, 4.25), 67: (0, 0.02, 1.33), 68: (0, 42, 1.8), 69: (0, 0.3, 52.9), 70: (0, 0, 1.98), 71: (0, 0, 2.14),33: (0, -0.61, 1.6), 34: (0, 0, 1.02), 35: (0, -5, 13.6), 36: (0, -0.75, 1.2), 37: (0, 0.15, 1.17), 38: (0, 0.16, 1.28), 39: (0, 0.42, 1.49), 40: (0, -0.13, 0.81), 46: (0, -0.48, 1.82), 47: (0, -0.6, 1.42),61: (0, 0, 1.2), 62: (0, 0, 0.83), 82: (0, 0, 1.45),6: (0, 0.54, 1.83), 26: (0, 0, 0.23), 28: (0, 0, 0.59), 29: (0, 0, 0.91), 30: (0, 0, 0.8), 31: (0, 0, 0.56), 32: (0, 0, 0.59), 58: (0, 0, 1.59), 59: (0, 0, 29.0), 60: (0, 0, 1.44),5:(0,.39,1.42),52:(0,0,1.31),53:(0,0,1.53),55:(0,.14,1.12),56:(0,0,1.69),57:(0,-1.5,2.30),80:(0,0,194),81:(0,0,14.4),19:(0,.09,1.43),20:(0,.05,1.47),23:(0,.10,1.57),25:(0,-.13,.43),27:(0,0,.46),49:(0,0,.86),50:(0,0,.71),51:(0,-.06,1.12),77:(0,0,1.36),79:(0,-.03,.57),**{v:(0,.08,1.40) for v in range(9,18)},3:(0,0,4.52),4:(0,.05,1.1),18:(0,.2,2.03),21:(0,0,.67),22:(0,0,1.32),24:(0,-.25,.53),48:(0,-.5,1.12),54:(0,0,1.75),78:(0,0,1.14)}
 spans={75: 95, 83: 135,7: 20, 8: 78, 41: 4.5, 42: 5.1, 43: 4.5, 44: 4.5, 45: 4.8, 72: 7.8, 73: 5.6, 74: 10.8,63: 38.6, 64: 183, 65: 15.52, 66: 19.1, 67: 4.7, 68: 105, 69: 180, 70: 7.13, 71: 7.54,33: 9.44, 34: 5.15, 35: 55.1, 36: 8.15, 37: 7.55, 38: 25, 39: 7.84, 40: 2.6, 46: 10.6, 47: 8.7,61: 4.21, 62: 8.1, 82: 4.35,6: 10, 26: 3.0, 28: 5.8, 29: 8.1, 30: 5.9, 31: 5.32, 32: 6.6, 58: 10.45, 59: 87, 60: 4.7,5:9.85,52:4.75,53:14.8,55:4.68,56:6.23,57:39.5,80:767,81:60.6,19:11.9,20:11.6,23:12.5,25:2.85,27:6.3,49:3.75,50:4.38,51:4.9,77:15.9,79:2.28,**{9:11.9,10:11.5,11:11.8,12:13.2,13:10.9,14:8.6,15:11.6,16:12.7,17:11.7},3:17.8,4:8.3,18:11.15,21:5.6,22:9.8,24:4.9,48:7.7,54:73,78:4.24}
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
 elif k==3:
  # Fictional reversible screen animation. It describes no physical mechanism.
  from mathutils import Euler
  source='Giữ đúng cabin, đèn, bánh và khối gốc MAY-001; diễn hoạt biến hình bằng keyframe nghệ thuật, không có thiết kế cơ khí thực.'
  bpy.context.view_layer.update()
  obs=[o for o in model.objects if o.type in ('MESH','CURVE','FONT')]
  # Remove only Blender staging items; keep every visible original truck mesh.
  marks={}
  for o in obs:
   a,b=bbox(o);q=(Vector(a)+Vector(b))*.5
   pname=o.parent.name if o.parent else ''
   if pname==code+'_banh':
    role=('goi_' if q.y<0 else 'vai_')+('L' if q.x>0 else 'R')
   elif (q.y>.12 and q.z>1.31):role='lung'
   elif q.y<-.68 and (q.z>1.01 or pname==code+'_than'):role='nguc'
   else:role='khung_sau'
   marks.setdefault(role,[]).append(o)
  assert {'goi_L','goi_R','vai_L','vai_R','lung','nguc','khung_sau'}<=set(marks)
  assert all(o in marks['nguc'] for o in obs if o.name.startswith((code+'_cabin',code+'_mat_den')))
  # Align the same ground reference only on the derivative.
  z0=min((bbox(o)[0][2] for o in obs))
  poses0={'nguc':(0,-1.85,1.79),'lung':(0,1.45,1.76),'khung_sau':(0,.11,.74)}
  poses1={'nguc':(0,-.68,6.40),'lung':(0,.97,6.14),'khung_sau':(0,.93,4.55)}
  rots={'nguc':(-.03,0,0),'lung':(pi/2,0,0),'khung_sau':(pi*.47,0,0)}
  for s0,si in [('L',1),('R',-1)]:
   poses0['goi_'+s0]=(si*.96,-1.90,.51);poses1['goi_'+s0]=(si*.91,-.22,2.63)
   poses0['vai_'+s0]=(si*.94,1.75,.51);poses1['vai_'+s0]=(si*2.54,.34,6.61)
   rots['goi_'+s0]=(0,0,si*pi*.46);rots['vai_'+s0]=(0,si*.13,0)
  original_state={}
  for name,items in marks.items():
   pe=root('khop_'+name);pe.location=Vector(poses0[name]);pe.location.z-=z0
   for o in items:
    M=o.matrix_world.copy();M.translation.z-=z0;o.parent=None;o.matrix_world=M;bind(o,pe)
    original_state[o.name]=[round(c,5) for row in M for c in row]
   start=Vector(pe.location);end=Vector(poses1[name]);r=Euler(rots[name])
   dis=Vector(start);lift=Vector(end)
   if name=='lung':dis.y+=.45;dis.z+=.68;lift.y+=.50;lift.z+=.29
   if name=='khung_sau':dis.y+=.29;dis.z+=.89;lift.y+=.44;lift.z+=.20
   if name.startswith(('vai_','goi_')):
    si=1 if name.endswith('L') else -1
    dis.x+=si*.46;dis.z+=.31
    lift.x+=si*.23
   if name=='nguc':dis.z+=.68;dis.y-=.40;lift.y-=.57
   pe['V1_chuc_nang']='Mốc diễn hoạt; không phải thiết kế robot chế tạo.'
   for fr,v,a in [(1,start,Euler((0,0,0))),(12,dis,Euler((0,0,0))),(31,lift,r),(47,end,r),(61,end,r),(77,lift,r),(94,dis,Euler((0,0,0))),(105,start,Euler((0,0,0)))]:
    pe.location=v;pe.rotation_euler=a;pe.keyframe_insert('location',frame=fr);pe.keyframe_insert('rotation_euler',frame=fr)
  for o in obs:
   name=o.name.removeprefix(code+'_')
   # Protect original identifying geometry. Remove small over-modeled details only from tire copies.
   if o.type=='MESH' and o.parent.name.startswith(code+'_khop_') and o.parent.name.split('_khop_')[1].startswith(('goi_','vai_')):
    if len(o.data.polygons)>180:
     d=o.modifiers.new('Giam luoi ban dien hoat','DECIMATE');d.ratio=.63
  black=mat('noi_khop_tram',(.053,.052,.046),.56,.60)
  brow=weather(mat('thep_cam_cu',(.28,.079,.027),.52,.59),(.14,.066,.046),.49,.78,8)
  def piece(n,at,hidden_at):
   r=root('mo_rong_'+n);r.location=at
   def finalize():
    for fr,factor,v in [(1,.001,hidden_at),(14,.001,hidden_at),(27,.46,at),(47,1,at),(61,1,at),(81,.46,at),(94,.001,hidden_at),(105,.001,hidden_at)]:
     r.location=v;r.scale=(factor,)*3;r.keyframe_insert('location',frame=fr);r.keyframe_insert('scale',frame=fr)
   return r,finalize
  torso,on=piece('than',(0,0,5.13),(0,.32,.96))
  box('giuong_chau',(0,0,4.39),(2.49,1.18,.62),dark,.12,link=torso)
  box('soi_lung',(0,.02,5.27),(1.94,1.15,1.88),alloy,.14,link=torso)
  box('mang_bung',(0,-.44,5.08),(1.54,.31,1.22),brow,.086,link=torso)
  for j in range(4):box('khe_bung',(0,-.632,4.66+j*.247),(1.44,.10,.13),dark,.021,link=torso)
  on()
  head,on=piece('dau',(0,-.18,8.40),(0,-1.07,1.18))
  cyl('co_tron',(0,-.11,7.86),.35,.49,black,'z',20,head)
  box('mu_dau',(0,-.11,8.45),(1.02,.90,1.07),alloy,.116,link=head)
  box('mat_ngan',(0,-.55,8.35),(.81,.22,.50),dark,.062,link=head)
  box('kinh_hien_thi',(0,-.685,8.52),(.676,.048,.125),amber,.033,link=head)
  for s0 in (-1,1):box('op_mang',(s0*.48,-.10,8.43),(.21,.76,.79),brow,.066,link=head)
  on()
  for side in (-1,1):
   sx=float(side);sideword='R' if side<0 else 'L'
   legs,on=piece('chan_'+sideword,(sx*.89,0,2.05),(sx*.43,1.08,.69))
   box('dui_tam',(sx*.89,0,3.73),(1.16,1.08,1.29),brow,.119,link=legs)
   box('cap_dui',(sx*.89,-.46,3.75),(.87,.39,.98),alloy,.074,link=legs)
   cyl('khop_goi_tach',(sx*.89,0,2.80),.30,.70,dark,'x',20,legs)
   box('ong_chan',(sx*.93,.13,1.55),(1.21,1.12,1.91),alloy,.13,link=legs)
   box('giuong_ong_chan',(sx*.98,-.44,1.62),(.84,.31,1.31),brow,.086,link=legs)
   box('de_chan',(sx*.94,-.40,.35),(1.35,1.74,.69),dark,.13,link=legs)
   box('mui_chan',(sx*.94,-.97,.27),(1.27,.78,.48),alloy,.10,link=legs)
   for j in range(3):box('gai_chan',(sx*.94,-1.296+j*.25,.105),(1.28,.12,.16),rubber,.025,link=legs)
   on()
   arm,on=piece('tay_'+sideword,(sx*2.41,.01,6.03),(sx*.71,1.06,.84))
   box('vai_op',(sx*1.96,.06,6.80),(1.12,1.49,1.22),brow,.14,link=arm)
   box('tay_tren',(sx*2.32,.003,5.99),(.82,.91,1.33),alloy,.10,link=arm)
   cyl('cui_cho_tach',(sx*2.40,.00,5.29),.32,.58,black,'x',20,arm)
   box('tay_duoi',(sx*2.54,-.16,4.64),(.85,.96,1.37),brow,.095,link=arm)
   box('ban_tay',(sx*2.64,-.15,3.93),(.71,.57,.48),dark,.088,link=arm)
   for j in range(4):box('ngon_tach_tao_hinh',(sx*2.65+(j-1.5)*.146,-.24,3.63),(.112,.34,.35),alloy,.027,link=arm)
   on()
  # Keep cabin, glasses and lamps unchanged; simplify bolts, tires and non-identity panels in the derivative only.
  bpy.context.view_layer.update()
  decs=[]
  def tri_count(o):
   dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();q=len(m.loop_triangles);e.to_mesh_clear();return q
  for o in model.objects:
   if o.type not in {'MESH','CURVE','FONT'}:continue
   nm=o.name.removeprefix(code+'_')
   if nm.startswith(('cabin','mat_den','chao_den','vien_den')) or any(x.material and 'kinh' in x.material.name for x in o.material_slots):continue
   if o.type in ('CURVE','FONT'):
    if o.type=='CURVE':o.data.bevel_resolution=0
    else:o.data.resolution_u=3
    continue
   for d in o.modifiers:
    if d.type=='BEVEL':d.segments=1
   bpy.context.view_layer.update()
   n=tri_count(o)
   if n>44:
    x=o.modifiers.new('Gioi han 20k ban V1','DECIMATE');x.ratio=.51 if n>90 else .63
    decs.append(x)
  for k0 in range(3):
   bpy.context.view_layer.update()
   tris=sum(tri_count(o) for o in model.objects if o.type in {'MESH','CURVE','FONT'})
   if tris<=19600:break
   for d in decs:d.ratio*=.82
  sc.frame_start=1;sc.frame_end=105;sc.render.fps=24
  sc.timeline_markers.new('DANG_XE',frame=1);sc.timeline_markers.new('DANG_ROBOT',frame=47);sc.timeline_markers.new('GAP_VE_XE',frame=105)
  sc.frame_set(51)
  sc['kieu_chuyen_dong']='Keyframe phong cách điện ảnh, không mô phỏng tải trọng hoặc cấu tạo thật.'
  previous=dest/'pose-metrics.json';previous.write_text(json.dumps({'source_geometry_count':len(obs),'start_end_matrix_preservation_targets':original_state},ensure_ascii=False)+'\n')
 elif 9<=k<=17:
  # Picture vehicles: clustered static film props, no functional systems.
  conf={9:(2.50,8.18,.53,2.94,burg),10:(2.52,8.12,.53,2.64,busgreen),11:(2.49,7.85,.54,2.79,burg),
        12:(2.47,9.50,.52,3.15,busgreen),13:(2.38,7.42,.48,2.62,ivory),14:(1.98,5.45,.47,2.18,ochre),
        15:(2.42,7.86,.54,2.69,orange),16:(2.62,8.75,.56,2.73,ochre),17:(2.55,8.24,.55,2.81,orange)}
  width,length,r,top,paint=conf[k]; front=-length*.50; rear=length*.50
  qz=r*1.87;wx=width*.475
  yfront=front+length*(.26 if k in (9,17) else .185)
  yrear=rear-length*.19
  use_long=k in (9,12,16,17);axles=[yfront,yrear] if not use_long else [yfront,yrear-1.12,yrear+.14]
  def norm_donor(n,how):
   os1,data=glb(n)
   def matches(o,M,bb):
    x,y,z=(bb[1][i]-bb[0][i] for i in range(3))
    if how=='rails':return y>3.85 and z<.90 and x<3.1
    return y>2.28 and z>.04 and z<2.35 and bb[0][2]>1.18
   picked=sorted([x for x in data if matches(*x)],key=lambda x:-((x[2][1][0]-x[2][0][0])*(x[2][1][1]-x[2][0][1])))[:(2 if how=='rails' else 1)]
   if not picked: picked=sorted(data,key=lambda x:-(x[2][1][1]-x[2][0][1]))[:1]
   assert picked
   retain(picked,os1,lambda o,b:dark if how=='rails' else paint)
   active=[q[0] for q in picked];bounds=[bbox(o) for o in active]
   mn=Vector(tuple(min(v[0][i] for v in bounds) for i in range(3)));mx=Vector(tuple(max(v[1][i] for v in bounds) for i in range(3)));dim=mx-mn
   nominal=Vector((width*.61,length*.78,.22) if how=='rails' else (width*.91,length*.50,.54))
   cp=Vector((0,.02,qz) if how=='rails' else (0,1.11,1.65))
   T=[nominal[i]/max(dim[i],.03) for i in range(3)]
   from mathutils import Matrix
   F=Matrix.Translation(cp)@Matrix.Diagonal((*T,1))@Matrix.Translation(-(mn+mx)*.5)
   for o in active:o.matrix_world=F@o.matrix_world
  if k==9:
   norm_donor('xe_san_phang.glb','rails')
   source='Đầu kéo hư cấu; dùng khối sườn từ xe_san_phang.glb nội bộ, cabin mũi dài và dấu chim én tự vẽ.'
  if k==17:
   norm_donor('xe_ben.glb','bed')
   source='Xe ben hư cấu; tái dùng khối ben từ xe_ben.glb nội bộ; cabin, dây buộc trang trí và bánh lệch màu tự tạo.'
  for side in (-1,1):
   x=side*width*.32
   box('dam_doc',(x,0,qz),(width*.12,length*.87,.23),dark,.021)
   for y in (front+.63,-.50,.78,rear-.70):box('gia_ngang',(0,y,qz-.035),(width*.73,.13,.145),alloy,.016)
  for i,y in enumerate(axles):
   cyl('truc_banh_tach',(0,y,r),.076,width*.91,dark,'x',14)
   for side in (-1,1):
    accent=ochre if k==17 and i==len(axles)-1 and side==1 else alloy
    wheel((side*wx,y,r),r,.255 if k==14 else .34,accent=accent)
    o=box('chan_bun',(side*width*.49,y+.44,r*1.26),(.20,.083,.27),rubber,.015);o.rotation_euler.x=.12
  def maincab(nose=False):
   mid=front+(1.68 if nose else 1.19)
   frontcab=front+(1.30 if nose else .09)
   back=front+(3.18 if nose else 2.42)
   z1=qz-.06
   shape=[(frontcab,z1),(back,z1),(back,top-.09),(back-.23,top+.095),(frontcab+.39,top+.095),(frontcab+.13,top-.10)]
   panel('khoi_cabin',shape,width*.88,0,paint,.064)
   for si in (-1,1):
    box('kinh_truoc',(si*width*.207,frontcab+.134,top-.52),(width*.377,.052,.59),blackglass,.039,rot=(.20,0,0))
    box('o_kinh_ben',(si*width*.444,mid+.23,top-.48),(.044,.79,.52),blackglass,.039)
    box('tay_nam',(si*width*.448,mid+.49,top-1.04),(.034,.25,.076),alloy,.024)
    box('bac_len',(si*width*.46,mid+.33,qz-.13),(.21,.92,.13),alloy,.019)
    tube('guong',[(si*width*.43,frontcab+.23,top-.73),(si*width*.61,frontcab+.32,top-.71),(si*width*.60,frontcab+.32,top-.39)],.030,dark)
    box('guong_ngoai',(si*width*.60,frontcab+.35,top-.42),(.16,.065,.25),dark,.021)
   lamp_y=front+.068 if nose else frontcab-.044;lamp_z=top-.99 if nose else qz+.33
   if nose:
    box('mui_dai',(0,front+.73,qz+.45),(width*.73,1.51,.76),paint,.08)
    box('mat_luoi',(0,front+.035,qz+.55),(width*.54,.10,.57),dark,.032)
    for i in range(8):box('thanh_mat_luoi',(0,front-.026,qz+.31+i*.065),(width*.49,.032,.026),alloy,.003)
   else:
    box('mat_luoi',(0,frontcab-.025,qz+.31),(width*.39,.051,.31),dark,.026)
    for i in range(5):box('suon_mat_luoi',(0,frontcab-.057,qz+.20+i*.049),(width*.34,.024,.013),alloy,.003)
   box('can_xe',(0,front+.08,qz+.064),(width*1.01,.23,.22),dark,.047)
   for si in (-1,1):cyl('den_pha_gia',(si*width*.32,lamp_y-.057,lamp_z),.145 if k!=14 else .109,.11,amber,'y',20)
   return back
  if k==12:
   panel('vo_xe_buyt',[(front,qz-.08),(rear,qz-.08),(rear,top-.09),(rear-.2,top+.07),(front+.37,top+.07),(front+.06,top-.22)],width*.96,0,paint,.088)
   for j in range(7):
    y=front+.83+j*(length-.95)/7
    for si in (-1,1):
     box('o_kinh_buyt',(si*width*.485,y,top-.50),(.07,.97,.61),blackglass,.048)
     box('tam_che',(si*width*.51,y+.14,top-.56),(.047,.38,.42),alloy,.016)
   for si in (-1,1):box('kinh_lai',(si*width*.23,front+.006,top-.47),(width*.40,.043,.62),blackglass,.039)
   for si in (-1,1):
    tube('ray_hanh_ly',[(si*width*.38,front+1.5,top+.17),(si*width*.38,rear-.74,top+.17)],.041,dark)
    cyl('den_buyt',(si*width*.34,front-.028,qz+.24),.149,.10,amber,'y',20)
   for j in range(8):tube('thanh_gia',[(-width*.39,front+1.5+j*.88,top+.16),(width*.39,front+1.5+j*.88,top+.16)],.031,alloy)
  else:
   back=maincab(nose=k in (9,17))
   mid=(back+rear)/2;body=rear-back
   if k==9:
    box('san_dau_keo',(0,mid,qz+.075),(width*.97,body,.13),dark,.026)
    cyl('dia_trang_tri',(0,mid+.24,qz+.19),.67,.17,alloy,'z',24)
    for si in (-1,1):
     tube('ong_chrome',[(si*width*.47,back-.35,qz+.18),(si*width*.48,back-.25,top+.27),(si*width*.47,back-.35,top+.34)],.054,alloy)
     # Original two-stroke swallow mark, no external logo.
     x=si*width*.454;y=back-1.07;z=top-.98
     tube('chim_en_net_tren',[(x,y-.37,z+.13),(x,y-.19,z+.08),(x,y-.02,z-.034),(x,y+.12,z+.013),(x,y+.34,z+.14)],.023,ivory)
     tube('chim_en_net_duoi',[(x,y-.29,z-.12),(x,y-.08,z-.023),(x,y+.069,z-.049),(x,y+.24,z-.14)],.016,ivory)
   elif k==10:
    cy=cyl('bon_nuoc',(0,mid,qz+1.02),width*.422,body*.91,paint,'y',40);cy.scale.z=.91
    for y in (back+.62,mid,rear-.51):tube('dai_chan_bon',[(width*.43*cos(j*pi/24),y,qz+1.02+width*.43*sin(j*pi/24)) for j in range(48)],.032,alloy,closed=True)
    for si in (-1,1):tube('thang_sau',[(si*.22,rear+.05,qz+.11),(si*.22,rear+.05,qz+1.99)],.036,alloy)
    for j in range(6):tube('bac_sau',[(-.22,rear+.05,qz+.28+j*.29),(.22,rear+.05,qz+.28+j*.29)],.020,alloy)
    tube('voi_dong_tao_hinh',[(.68,rear-.08,qz+.79),(.68,rear+.22,qz+.79),(.68,rear+.22,qz+.56)],.058,ochre)
   elif k==11:
    box('than_cuu_hoa',(0,mid,qz+.77),(width*.96,body-.11,1.46),burg,.065)
    for si in (-1,1):
     for dy in (-.92,.77):box('cua_khoang',(si*width*.487,mid+dy,qz+.73),(.036,1.26,.87),alloy,.026)
    a=back-.49;b=rear-.18
    for z in (qz+1.59,qz+1.79):
     for si in (-1,1):tube('thanh_thang_gap',[(si*.27,a,z),(si*.27,b,z)],.042,alloy)
     for j in range(15):tube('bac_thang',[(-.27,a+(b-a)*j/14,z),(.27,a+(b-a)*j/14,z)],.020,alloy)
    cyl('cuon_voi_trang_tri',(.57,mid,qz+1.56),.31,.24,rubber,'y',24)
   elif k in (13,15):
    bodypaint=ivory if k==13 else paint
    box('san_thung',(0,mid,qz+.17),(width*.96,body-.10,.18),dark,.037)
    box('noc_thung',(0,mid,qz+1.83),(width*.98,body-.10,.14),bodypaint,.043)
    for ss0 in (-1,1):box('hong_thung',(ss0*width*.45,mid,qz+1.01),(.145,body-.13,1.69),bodypaint,.036)
    box('vach_truoc_thung',(0,back+.07,qz+1.01),(width*.90,.12,1.69),bodypaint,.035)
    for ss0 in (-1,1):
     hh=root('moc_canh_sau');hh.location=(ss0*width*.45,rear-.057,qz+.98)
     box('canh_sau_tach_khoi',(ss0*width*.223,rear-.063,qz+.98),(width*.455,.102,1.61),bodypaint,.035,link=hh)
     hh.rotation_euler.z=ss0*(-.98 if k==13 else -.54)
    if k==13:
     box('giuong_gap_goi',(-.43,rear-.72,qz+.70),(.53,.81,.125),ivory,.032)
     box('chan_giuong_gap',(-.44,rear-.71,qz+.39),(.40,.55,.41),alloy,.025)
    else:
     for yy in (back+.63,mid,rear-.74):
      box('may_phat_phong_can_tinh',(-.39,yy,qz+.75),(.54,.62,1.01),dark,.046)
      for j in range(4): box('o_hien_thi_tinh',(-.103,yy,qz+.51+j*.146),(.025,.38,.074),alloy,.008)
     box('tu_ngan_trang_tri',(.53,rear-.83,qz+.51),(.74,.73,.55),dark,.037)
    for si in (-1,1):
     box('vien_duoi',(si*width*.49,mid,qz+.33),(.047,body*.86,.117),alloy,.013)
     if k==13:
      box('cuaso_yte',(si*width*.485,mid-.48,qz+1.36),(.05,.79,.58),blackglass,.036)
      for zz,yy,w,h in [(1.30,.72,.55,.135),(1.30,.72,.135,.54)]:
       box('dau_cong_phan_loai',(si*width*.492,mid+yy,qz+zz),(.033,w,h),busgreen,.009)
      box('giuong_gap_mau',(si*.41,rear-.53,qz+.72),(.56,.82,.13),ivory,.023)
     else:
      for j in range(5):box('khe_loa',(si*width*.489,mid-.69+j*.11,qz+1.23),(.024,.054,.42),dark,.006)
    if k==15:
     for x,y,h in ((-.65,mid+.10,.91),(.41,rear-.53,.59)):
      tube('angten_gap_tinh',[(x,y,qz+1.91),(x,y+.06,qz+2.11),(x+.18,y+.31,qz+1.91+h)],.027,alloy)
     box('hop_phu_radio_tinh',(0,rear-.81,qz+1.94),(.53,.48,.23),dark,.032)
   elif k==14:
    box('san_ban_tai',(0,mid,qz+.16),(width*.96,body,.19),paint,.029)
    for si in (-1,1):box('thanh_thung_thap',(si*width*.45,mid,qz+.49),(.14,body*.96,.57),paint,.033)
    box('nap_duoi',(0,rear-.04,qz+.47),(width*.86,.13,.58),paint,.037)
    tube('thanh_den_noi',[(-.69,back-.55,top+.17),(.69,back-.55,top+.17)],.043,dark)
    for i in range(4):cyl('den_tren_noc',(-.48+i*.32,back-.63,top+.23),.087,.15,amber,'y',18)
    tube('angten_ngan',[(.59,back+.12,top-.11),(.66,back+.30,top+.68)],.023,alloy)
   elif k==16:
    box('sau_xe_cau',(0,mid,qz+.19),(width*.98,body,.28),dark,.039)
    cyl('de_cau_tinh',(0,mid+.21,qz+.385),.62,.26,alloy,'z',24)
    box('vo_cau_ha',(0,mid+.05,qz+1.14),(1.11,1.24,1.02),paint,.072)
    box('can_cau_gap',(0,mid-.61,qz+1.57),(.63,body*.84,.43),paint,.053,rot=(.08,0,0))
    box('can_thu_mau',(0,mid-.67-body*.31,qz+1.52),(.47,body*.40,.32),alloy,.036,rot=(.080,0,0))
    tube('moc_mau_gap_tinh',[(0,back-.58,qz+1.46),(0,back-.61,qz+1.22),(0,back-.48,qz+1.11),(0,back-.31,qz+1.16),(0,back-.31,qz+1.28)],.057,alloy)
    for y in (back+.61,rear-.46):
     for si in (-1,1):
      box('chan_chong_gap',(si*width*.40,y,qz+.076),(.55,.27,.27),alloy,.034)
      box('ban_chan_gap',(si*width*.54,y,qz-.17),(.39,.30,.11),dark,.022)
   else:
    # Reused dump core; give it distinct sides, tie line and asymmetrical wheels.
    for si in (-1,1):
     box('mat_ben_cu',(si*width*.453,mid,qz+.79),(.16,body,.76),paint,.045)
     for j in range(4):box('gan_ben',(si*width*.505,back+.39+j*body*.21,qz+.77),(.099,.14,.73),dark,.021)
    for yy in (back+.04,rear-.05):box('vang_thung',(0,yy,qz+.79),(width*.82,.16,.76),paint,.047)
    for x in (-.48,.44):
     tube('day_buoc_trang_tri',[(x,front+.15,qz+.68),(x,front+.21,qz+.94),(x,front+1.39,qz+.89)],.033,dark)
 elif k in (19,20,23,25,27,49,50,51,77,79):
  # Film-only models. Antennas, drones, stage machinery, and cockpit gestures are sculpted props; nothing is operational.
  def ring_light(name,x,y,z,r,axis='z',m=None):
   C=[(x+r*cos(j*pi/16),y+r*sin(j*pi/16),z) if axis=='z' else (x+r*cos(j*pi/16),y,z+r*sin(j*pi/16)) for j in range(32)]
   return tube(name,C,.034 if r<1 else .053,m or alloy,closed=True)
  def callout(text,p,size,m):
   cu=bpy.data.curves.new(code+'_bang','FONT');cu.body=text;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.0012
   o=bpy.data.objects.new(cu.name,cu);model.objects.link(o);o.data.materials.append(m);o.location=p;o.rotation_euler.x=pi/2;bind(o,anchor);return o
  if k in (19,20,23):
   span=8.7 if k==23 else 7.8; front=-span/2; rear=span/2; w=2.43; h=2.86
   if k in (19,20):
    oo,dd=glb('xe_san_phang.glb')
    ds=[v for v in dd if v[2][1][1]-v[2][0][1]>4 and v[2][1][2]<1.7]
    if not ds:ds=sorted(dd,key=lambda p:-(p[2][1][1]-p[2][0][1]))[:1]
    retain(ds[:2],oo,lambda o,b:dark)
    source='Chassis nguyên bản dùng khối sườn từ xe_san_phang.glb nội bộ; tạo hình không vận hành.'
   for x in (-.72,.72):box('dam_chinh',(x,0,.93),(.22,span*.90,.25),dark,.027)
   for y in (front+1.46,rear-1.24):
    for si in (-1,1):wheel((si*1.11,y,.515),.515,.33)
   if k==23:
    panel('vo_buyt_lien_mach',[(front,.86),(rear,.86),(rear,h-.04),(rear-.18,h+.16),(front+.37,h+.18),(front+.04,h-.22)],w,0,white,.10)
    for si in (-1,1):
     for j in range(6):
      y=front+1.65+j*1.12
      box('kinh_toi_hong',(si*1.224,y,h-.43),(.058,1.055,.60),blackglass,.044)
     for j in range(2):box('cua_truot_tach',(si*1.231,front+2.76+j*.54,1.73),(.087,.49,1.78),busgreen,.035)
     cyl('den_buyt_doc',(si*.87,front-.015,1.11),.127,.094,blue,'y',18)
    box('kinh_truoc_rong',(0,front+.083,h-.53),(2.01,.104,.75),blackglass,.076,rot=(.17,0,0))
    box('nen_mang_tuyen',(0,front+.169,h-.055),(1.49,.078,.23),dark,.019)
    if not bpy.data.materials.get(code+'_manhinh'):textmat=mat('manhinh',(.062,.38,.55),.39,.09,1.4)
    callout('09  GA LÕI',(0,front+.122,h-.055),.133,textmat)
   else:
    paint=ochre if k==19 else busgreen
    panel('vai_cabin',[(front,.98),(front+2.29,.98),(front+2.25,2.62),(front+1.91,2.76),(front+.29,2.72),(front+.024,2.35)],2.12,0,paint,.078)
    for si in (-1,1):
     box('kinh_lai',(si*.51,front+.059,2.25),(.89,.050,.60),blackglass,.044,rot=(.12,0,0))
     box('kinh_hong',(si*1.079,front+.66,2.24),(.065,.69,.56),blackglass,.043)
     cyl('den_lai',(si*.79,front-.018,1.24),.132,.081,amber,'y',18)
    box('can',(0,front+.07,1.02),(2.33,.2,.19),dark,.038)
    start=front+2.35;dur=rear-start;mid=(start+rear)*.50
    box('san_phang',(0,mid,1.10),(w,dur,.15),dark,.034)
    if k==19:
     box('noc_kho_xuong',(0,mid,2.74),(w,dur-.10,.14),paint,.034)
     box('vormat',(0,start+.05,1.91),(w,.14,1.61),paint,.034)
     box('vach_xuong',(-1.139,mid,1.96),(.12,dur,1.67),paint,.039)
     box('mat_ban_gap',(1.43,mid,1.45),(.74,dur-.15,.13),alloy,.038)
     for y in (start+.27,rear-.23):tube('chan_ban_gap',[(1.22,y,1.43),(1.73,y,.79)],.049,dark)
     for i in range(8):
      yy=start+.40+i*(dur-.62)/7
      box('khay_do',(-.82,yy,2.03),(.39,.29,.13),alloy,.029)
      tube('dung_cu_treo_mau',[(-.93,yy,2.51),(-.91,yy+.059,2.24)],.027,alloy)
    else:
     for j in range(5):
      y=start+.44+j*.61
      for si in (-1,1):
       box('khoi_pin_gia',(si*.66,y,1.48),(.83,.49,.58),blackglass,.042)
       box('gan_giu',(si*.66,y,1.78),(.89,.072,.068),alloy,.014)
     box('hop_may_phat_mau',(0,rear-.66,1.58),(1.59,1.07,.88),paint,.081)
     for j in range(7):box('khe_goi',(.3+j*.103,rear-.117,1.62),(.065,.037,.34),dark,.010)
     for j in range(4):ring_light('day_cuon_decor',-.53,rear-.18+j*.034,2.05,.23,'y',rubber)
  elif k in (25,27):
   small=(k==25); scale=.61 if small else 1.12
   z=.53 if small else .43; shell=orange if small else white
   o=cyl('than_vo_khong_van_hanh',(0,0,z),scale,.53 if small else .34,shell,'z',32);o.scale.x=1.13 if small else 1.46
   cyl('mat_kinh_lon',(0,-scale*.91,z+.035),scale*.51,.13,blackglass,'y',28)
   if small:
    iris=box('mang_mat',(0,-.65,z+.015),(.24,.041,.151),blue,.031)
    for fr,h in [(1,1),(10,.32),(15,1),(30,.43),(36,1)]:
     iris.scale.z=h;iris.keyframe_insert('scale',frame=fr)
    for ss0 in (-1,1):
     tube('tay_kep_roi',[(ss0*.49,.04,z),(ss0*.76,-.18,z+.12),(ss0*.87,-.36,z-.075)],.063,alloy)
     for d in (0,.11):tube('kep_trang_tri',[(ss0*.88,-.36,z-.07),(ss0*(.95+d),-.51,z-.074),(ss0*(.93+d),-.57,z-.04)],.033,shell)
     box('gia_chong_mau',(ss0*.35,.08,.043),(.24,.23,.086),dark,.022)
   else:
    for sx in (-1,1):
     for sy in (-1,1):
      x=sx*1.68;y=sy*1.02
      tube('can_khoi_roi',[(sx*.72,sy*.32,.43),(x,y,.49)],.11,white)
      ring_light('bao_vong_canh',x,y,.53,.52,'z',alloy)
      for theta in (0,pi/2):
       box('canh_ro_to_mo_hinh',(x,y,.54),(.78,.097,.023),dark,.027,rot=(0,0,theta))
    box('cam_vo_quan_sat_tinh',(0,-.66,.23),(.53,.55,.36),white,.11)
    cyl('ma_mau_cam',(0,-.914,.22),.133,.052,blue,'y',24)
    for ss0 in (-1,1):tube('chan_tinh',[(ss0*.50,0,.35),(ss0*.50,0,.08),(ss0*.50,-.49,.051)],.049,dark)
  elif k==49:
   box('gia_loc_khi_tinh',(0,0,.095),(2.06,1.38,.19),dark,.057)
   for row in range(3):
    for col in range(4):
     x=(col-1.5)*.46;z=.37+row*.47
     box('ket_nuoc_tinh',(x,.10,z),(.44,.69,.44),alloy,.027)
     for j in range(5):box('nan_ket_nuoc',(x,-.261,z-.136+j*.068),(.36,.026,.026),dark,.002)
   for ss0 in (-1,1):tube('ong_cao_su_trang_tri',[(ss0*.88,.31,.27),(ss0*1.04,.41,.57),(ss0*1.051,.41,1.26),(ss0*.79,.40,1.63)],.070,rubber)
   ring_light('quai_quat_ket',0,-.307,1.27,.24,'y',busgreen)
  elif k==50:
   for x,y in ((0,-1.11),(-.59,.68),(.59,.68)):wheel((x,y,.26),.26,.13)
   box('khung_ba_gac',(0,.17,.53),(1.21,2.20,.137),alloy,.029)
   wood=weather(mat('go_van_xe',(.28,.148,.066),.79),(.13,.075,.039),.45,.75,7)
   box('san_go',(0,.58,.68),(1.28,1.43,.14),wood,.031)
   for ss0 in(-1,1):box('ven_go',(ss0*.61,.58,.88),(.12,1.45,.44),wood,.029)
   for sy in (-.107,1.26):box('ven_ngang',(0,sy,.88),(1.23,.11,.44),wood,.035)
   tube('co_tay_lai',[(0,-1.07,.37),(0,-.93,.74),(0,-.81,1.43)],.045,alloy)
   tube('tay_ngang',[(-.41,-.77,1.40),(0,-.81,1.43),(.41,-.77,1.40)],.033,dark)
   cyl('den_dau_mau',(0,-1.02,1.16),.13,.31,amber,'z',20)
  elif k==51:
   oo,dd=glb('robot_lan.glb');cand=sorted(dd,key=lambda t:-(t[2][1][2]-t[2][0][2]))[:1];retain(cand,oo,lambda o,b:alloy)
   donor=cand[0][0];bb=bbox(donor);mid=(Vector(bb[0])+Vector(bb[1]))*.5
   from mathutils import Matrix
   donor.matrix_world=Matrix.Translation(Vector((0,.09,1.16)))@Matrix.Scale(1.12/max(Vector(bb[1])-Vector(bb[0])),4)@Matrix.Translation(-mid)@donor.matrix_world
   box('de_hien',(0,0,.30),(2.15,1.30,.58),dark,.104)
   body=cyl('lo_nung_tao_hinh',(0,0,1.18),.71,1.38,orange,'z',32)
   box('mieng_lo_tinh',(0,-.72,1.05),(.91,.19,.55),dark,.083)
   ring_light('vien_am',0,-.832,1.07,.27,'y',amber)
   for side in (-1,1):
    tube('can_don_vat_lieu_tinh',[(side*.62,0,1.68),(side*1.17,-.20,1.79),(side*1.39,-.68,1.10)],.131,alloy)
    cyl('nam_cham_trang_tri',(side*1.39,-.68,1.03),.29,.18,alloy,'z',24)
   source='Tái dùng một khối từ robot_lan.glb nội bộ, tạo bổ sung dáng lò và hai tay gom sắt hư cấu.'
  elif k==77:
   satin=weather(mat('vo_trang_gom',(.51,.58,.61),.38,.42),(.30,.39,.42),.53,.82,6.4)
   cyanmat=mat('xanh_vien_dia',(.024,.29,.48),.34,.13,1.58)
   for j,(radius,z0,th) in enumerate([(5.94,.90,.18),(5.14,1.10,.44),(4.25,1.43,.58),(2.75,1.92,.68),(1.69,2.39,.64)]):
    cyl('vo_dia_anh',(0,0,z0),radius,th,satin,'z',64)
   ring_light('vien_sang_ngoai',0,0,1.03,5.75,'z',cyanmat)
   for j in range(11):
    th=j*2*pi/11;box('o_trang_tri',(4.37*cos(th),4.37*sin(th),1.77),(.19,.81,.09),alloy,.025,rot=(0,0,th))
   cyl('vo_mat_den',(0,-4.82,1.28),.56,.23,dark,'y',32)
   cyl('mat_den_toa',(0,-4.964,1.28),.39,.065,cyanmat,'y',28)
   for fr,ang,z0 in ((1,0.,0.),(17,.135,.32),(35,-.106,.25),(52,0.,0.)):
    anchor.rotation_euler.y=ang;anchor.location.z=z0
    anchor.keyframe_insert('rotation_euler',frame=fr);anchor.keyframe_insert('location',frame=fr)
   sc.frame_start=1;sc.frame_end=52;sc.frame_set(1)
   source='Đĩa bay hoàn toàn hư cấu, chỉ hình ảnh 3D và đèn trang trí. Không có thiết kế, mô phỏng vận hành, vũ khí hay điều khiển thật.'
  else:
   rain=weather(mat('ao_mua_bac',(.23,.38,.42),.67,.04),(.075,.16,.18),.42,.76,9)
   for ss0 in (-1,1):
    box('ung_ap_mua',(ss0*.139,-.034,.076),(.225,.306,.152),dark,.057)
    box('ong_chan_nho',(ss0*.127,0,.27),(.151,.16,.37),white,.041)
    tube('tay_ao_mua',[(ss0*.176,0,.71),(ss0*.269,.012,.57),(ss0*.297,-.039,.41)],.089,rain)
   panel('than_ao_mua',[(-.173,.35),(.179,.35),(.142,.733),(.11,.805),(-.141,.805)],.396,0,rain,.041)
   box('day_ao_mua',(0,-.168,.57),(.022,.021,.403),dark,.004)
   box('dau_vo_trang',(0,-.018,.923),(.269,.287,.296),white,.057)
   box('mat_xanh',(0,-.173,.944),(.221,.046,.072),blue,.025)
   hood=root('mu_ao_an_mo')
   hood.location=(0,.097,.871)
   tube('vien_mu_roi',[(-.16,.07,.919),(-.184,-.12,.938),(-.147,-.222,1.055),(0,-.25,1.08),(.147,-.222,1.055),(.184,-.12,.938),(.16,.07,.919)],.046,rain,hood)
   box('than_mu_sau_roi',(0,.055,1.009),(.381,.226,.281),rain,.091,link=hood)
   for t,z0 in ((1,0),(18,.89),(36,.89),(46,0)):
    hood.rotation_euler.x=z0;hood.keyframe_insert('rotation_euler',frame=t)
   sc.frame_start=1;sc.frame_end=46;sc.frame_set(18)
 elif k in (80,81):
  # Display sculptures for fictional cinema; no mechanism, functional design, or simulation.
  def collection_variants(prefix,base_items,factors):
   for label,factor in factors:
    cc=bpy.data.collections.new(code+'_'+label)
    sc.collection.children.link(cc)
    pivot=bpy.data.objects.new(code+'_moc_'+label,None);cc.objects.link(pivot);pivot.scale=(factor,)*3
    for o in base_items:
     q=o.copy();q.data=o.data;cc.objects.link(q);q.parent=pivot;q.matrix_parent_inverse.identity();q.matrix_basis=o.matrix_world.copy();q.name=code+'_'+label+'_'+o.name[8:]
    cc.hide_render=True;cc.hide_viewport=True;cc['chu_giai']='Mẫu hư cấu, bật riêng trong Outliner.'
  if k==80:
   snow=weather(mat('men_trang_xanh',(.435,.51,.55),.44,.26),(.265,.355,.411),.45,.83,5.2)
   seam=mat('doan_xanh_lam',(.040,.300,.47),.33,.13,1.3)
   basegray=mat('de_trung_bay',(.18,.21,.23),.58,.27)
   # External silhouette and color studies at the art bible scale, not structural dimensions.
   v=[];F=[];S=13;L=41
   for iz in range(L):
    u=iz/(L-1);r=(21.2*(1-u)**.57+5.25)*(1+.045*sin(13*u))
    if iz==L-1:r=2.1
    for j in range(S):
     th=2*pi*j/S+u*1.92
     v.append((r*cos(th)+4*sin(u*2.5),r*sin(th),u*400))
   for iz in range(L-1):
    for j in range(S):F.append((S*iz+j,S*iz+(j+1)%S,S*(iz+1)+(j+1)%S,S*(iz+1)+j))
   F.extend([tuple(reversed(range(S))),tuple(range(S*(L-1),S*L))])
   me=bpy.data.meshes.new(code+'_hinh_xoan');me.from_pydata(v,[],F);me.update();me.materials.append(snow)
   o=bpy.data.objects.new(me.name,me);model.objects.link(o);o.parent=anchor
   for i in range(4):
    points=[]
    for iz in range(2,L-1):
     j=(i*3+2)%S;a=Vector(v[iz*S+j]);b=Vector(v[iz*S+(j+1)%S]);p=(a+b)*.5;p.x*=1.006;p.y*=1.006
     points.append(p)
    tube('net_men_xanh',points,.40,seam)
   cyl('de_trung_bay_hu_cau',(0,0,6.0),32,12,basegray,'z',40)
   for z0 in (35,93,164,238,314,365):
    u=z0/400.;r=(21.2*(1-u)**.57+5.25)*(1+.045*sin(13*u))
    ring=[(4*sin(u*2.5)+r*1.044*cos(j*pi/24),r*1.044*sin(j*pi/24),z0) for j in range(48)]
    tube('dai_sang_tinh',ring,.29,seam,closed=True)
   collection_variants('de_film',[o for o in list(model.objects) if o.type in ('MESH','CURVE')],[('bang',1.0),('duoi_nuoc',1.0)])
   for label,color in (('bang',(.42,.65,.78)),('duoi_nuoc',(.14,.30,.40))):
    cc=bpy.data.collections[code+'_'+label]; tint=mat('mau_'+label,color,.57,.27)
    for q in list(cc.objects):
     if q.type=='MESH' and ('hinh_xoan' in q.name or 'de_trung_bay' in q.name):
      q.material_slots[0].link='OBJECT';q.material_slots[0].material=tint
   for p0 in ((46,8,4),(-46,25,4),(55,28,4)):
    a=box('mau_nha_so_sanh',p0,(9,12,8),alloy,.09,link=False);relink(a,stage)
   source='Đạo cụ điêu khắc viễn tưởng. Một trụ xoắn trắng với đường sáng trang trí, mẫu màu trên cạn, băng và dưới nước. Tuyệt đối không có cơ chế, tác động hoặc mô phỏng thật.'
  else:
   metal=weather(mat('kim_loai_dong_nat',(.205,.218,.208),.57,.75),(.133,.069,.040),.41,.82,6.2)
   guard=weather(mat('ma_thep_hoen',(.254,.118,.053),.58,.54),(.106,.062,.038),.45,.78,8)
   core=mat('loi_trang_nguc',(.50,.72,.86),.37,.08,2.15)
   M=1.0
   for side in (-1,1):
    x=side*3.14
    box('ban_chan_lap_rap',(x,-1.45,1.14),(4.25,6.3,2.28),dark,.22)
    box('ong_chan',(x,.45,5.05),(3.02,3.57,7.57),metal,.36,rot=(side*.06,-side*.085,0))
    cyl('mat_goi',(x,-1.35,8.87),1.03,1.02,guard,'y',28)
    box('dui_thep',(x*.86,.18,11.67),(3.67,3.58,5.89),guard,.39,rot=(side*.064,side*.095,0))
   box('bung_dam',(0,.40,15.3),(9.4,5.01,4.4),dark,.43)
   box('nguc_day',(0,.38,19.65),(11.9,6.19,5.71),metal,.47)
   box('bao_loi',(0,-2.82,19.38),(4.3,.70,3.70),dark,.49)
   cyl('loi_trang_nguc',(0,-3.28,19.40),1.56,.54,core,'y',36)
   cyl('vien_loi_mau',(0,-3.53,19.40),.91,.07,core,'y',28)
   for side in (-1,1):
    x=side*6.7
    box('vai_xe_ep',(x,.54,21.37),(4.26,5.12,4.59),guard,.42,rot=(.19,side*.18,0))
    box('thanh_canh_tay',(x*1.2,.25,17.4),(2.98,3.42,5.86),metal,.33,rot=(.13,-side*.14,.05))
    box('sau_khuyu',(x*1.35,-.19,13.50),(3.24,4.0,4.18),guard,.33,rot=(.065,side*.085,0))
    box('ban_tay_dam',(x*1.36,-.81,10.99),(3.03,3.51,1.92),dark,.31)
    for j in range(3):box('ngon_dam_tinh',(x*1.36+(j-1)*.71,-1.12,9.93),(.58,1.66,1.01),metal,.23)
   box('dau_vo_xe',(0,-.22,27.05),(5.12,3.95,5.61),guard,.46)
   box('kinh_toi_dau',(0,-2.13,27.39),(3.78,.235,1.4),blackglass,.20)
   for i in range(31):
    s0=1 if i%2==0 else -1; z=2.25+rng.uniform(0,22.3);x=s0*rng.uniform(2.55,4.67)
    if z<13.2:x=s0*rng.uniform(2.45,4.22)
    b=box('dam_sat_phe',(x,rng.uniform(-2.21,-1.52),z),(rng.uniform(.23,.49),rng.uniform(.15,.39),rng.uniform(.44,1.91)),metal if i%3 else guard,.032,rot=(rng.uniform(-.48,.48),rng.uniform(-.58,.58),rng.uniform(-.53,.53)))
   for side in (-1,1):
    for j in range(3):
     x=side*(2.1+j*.38)
     box('manh_capo',(x,-3.15,22.0-j*.71),(1.27,.27,1.08),guard,.18,rot=(0,side*.08,side*.14))
   # Reuse exterior scrap meshes from an accepted internal vehicle as panels, not a functioning vehicle.
   from mathutils import Matrix
   oo,dd=glb('xe_ben.glb')
   chunks=sorted(dd,key=lambda q:(q[2][1][1]-q[2][0][1]),reverse=True)[:3]
   retain(chunks,oo,lambda ob,bb:guard if ob==chunks[1][0] else metal)
   for j,(ob,old,bb) in enumerate(chunks):
    mid=(Vector(bb[0])+Vector(bb[1]))*.5;dim=Vector(bb[1])-Vector(bb[0])
    c0=((-5.74,-2.14,23.3),(7.04,-1.91,21.3),(-3.91,-2.62,4.8))[j]
    scale=2.82/max(dim)
    ob.matrix_world=Matrix.Translation(Vector(c0))@Matrix.Rotation((.45,-.51,.85)[j],4,'Y')@Matrix.Scale(scale,4)@Matrix.Translation(-mid)@ob.matrix_world
   for si in (-1,1):
    cyl('lop_phe_suon',(si*4.71,-3.08,19.73),.89,.47,rubber,'y',24)
    cyl('mam_phe',(si*4.71,-3.36,19.73),.49,.19,alloy,'y',20)
   for j in range(5):
    z0=19.10+j*.32;box('manh_que_phe',(3.32,-3.12,z0),(2.72,.161,.153),guard,.017,rot=(0,-.18,.055))
   collection_variants('kich_co',[o for o in list(model.objects) if o.type in ('MESH','CURVE')],[('co_18m',.60),('co_45m',1.50)])
   marker=box('xe_goc_so_sanh',(8.4,-4.7,.66),(2.16,4.40,1.32),alloy,.12,link=False);relink(marker,stage)
   source='Tạo hình quái vật sắt vụn hư cấu bằng mô-đun thép, ba mảnh lưới bên ngoài xe_ben.glb nội bộ và lõi trắng. Ba cỡ dùng chung lưới, không mô phỏng vận hành hoặc chiến đấu.'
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
 elif k==5:
  source='Mở bản MAY-001 đã Đạt, giữ cabin và đèn, bổ sung các cụm giáp hư cấu không chức năng.'
  for si in (-1,1):
   for j in range(3):
    z=1.42+.20*j; y=.24+.83*j; x=si*(1.18+.045*j)
    hold=root('ban_le_giap');hold.location=(x,y-.38,z);bind(hold,anchor)
    box('tam_giap_phu',(x+si*.065,y,z-.14),(.13,.79,.45),orange if j%2 else alloy,.036,rot=(.06,si*.14,0),link=hold)
    box('tam_trong',(x-si*.045,y,z-.15),(.089,.70,.38),dark,.027,link=hold)
    for yy in (y-.33,y+.33):cyl('ban_le_hinh',(x+si*.11,yy,z+.08),.060,.11,alloy,'y',12,hold)
    hold.rotation_euler.y=0;hold.keyframe_insert('rotation_euler',frame=1);hold.rotation_euler.y=si*.19;hold.keyframe_insert('rotation_euler',frame=21);hold.rotation_euler.y=0;hold.keyframe_insert('rotation_euler',frame=41)
   for y in (.05,1.05,2.07,3.03):box('gia_do',(si*1.31,y,1.13),(.15,.12,.56),alloy,.022)
   box('nep_bao_suon',(si*1.34,1.54,.98),(.15,3.25,.15),orange,.042)
   box('hop_dich_vu',(si*1.11,2.65,1.73),(.32,.60,.82),dark,.031)
   cyl('den_hop',(si*1.29,2.65,1.83),.056,.051,amber,'x',14)
  box('lum_thep_sau',(0,3.2,.91),(2.32,.36,.30),alloy,.051)
  box('mai_chan_nuoc',(0,-1.54,2.71),(1.85,.33,.12),orange,.042)
  sc.frame_end=41;sc.frame_set(1)
 elif k==55:
  source='Kế thừa nguyên hình tuyến tay hàn trong script trau-sat-gara/scene.py. Tạo ray và đầu trầy trong bản V1, chỉ chuyển động minh họa.'
  for x in (-.46,.46):box('ray',(x,0,.072),(.14,3.42,.144),alloy,.03)
  for j in range(7):box('chan_ray',(0,-1.45+.48*j,.045),(1.46,.21,.09),dark,.018)
  car=root('ban_truot');bind(car,anchor)
  for f,y in ((1,.37),(21,-.68),(41,.37)):
   car.location.y=y;car.keyframe_insert('location',frame=f)
  sc.frame_end=41;sc.frame_set(1)
  box('de_chay',(0,.12,.23),(1.40,.86,.25),alloy,.06,link=car)
  # Exact sampled route of the same-repo garage arm in the new local position.
  a0=Vector((-3,-2.45,0));sh=Vector((-.28,.04,.32))
  js=[Vector(a)-a0+sh for a in [(-3,-2.45,.07),(-3,-2.45,.62),(-3.42,-2.12,1.62),(-2.36,-2.44,1.70),(-1.82,-2.56,1.28),(-1.495,-2.59,.91)]]
  for i,(aa,bb) in enumerate(zip(js,js[1:])):
   ob=cyl('than_tay',(aa+bb)/2,(.26,.135,.116,.080,.044)[i],(bb-aa).length,ochre if i<3 else alloy,'z',20,car)
   ob.rotation_euler=(bb-aa).to_track_quat('Z','Y').to_euler()
  for i,pt in enumerate(js[:-1]):cyl('khop_son_cu',pt,(.21,.15,.12,.095,.064)[i],.21,dark,'x',20,car)
  tube('day_trang_tri',[(v.x,v.y+.2,v.z+.14) for v in js[1:]],.025,rubber,car)
  cyl('mat_dau_han',js[-1],.05,.075,amber,'z',16,car)
 elif k==56:
  source='Lò sưởi bối cảnh nguyên bản, vỏ và công tắc trang trí; không mô tả công năng nồi hơi.'
  box('san_lo',(0,.10,.15),(3.66,2.51,.30),dark,.07);box('vo_lo',(0,.12,1.62),(2.73,1.69,2.66),ochre,.16)
  for j in range(3):
   z=.69+.83*j
   box('cua_tang',(0,-.80,z),(2.36,.115,.63),alloy,.09)
   box('mat_luoi_tang',(0,-.88,z),(1.42,.085,.31),dark,.06)
   for k0 in range(10):box('net_chan',( -.62+.139*k0,-.939,z),(.024,.025,.25),orange if j==0 else alloy,.008)
  for si in (-1,1):
   cyl('dong_ho_do',(si*.77,-.83,2.84),.22,.11,dark,'y',24)
   cyl('mat_dong_ho',(si*.77,-.90,2.84),.17,.039,amber if si<0 else blue,'y',20)
   box('cong_tac_lon',(si*1.02,-.966,1.52),(.20,.16,.29),white,.05)
   tube('ong_ngoai_hu_cau',[(si*1.25,.52,2.44),(si*1.63,.52,2.64),(si*1.63,.52,3.42),(si*1.26,.52,3.62)],.11,alloy)
 elif k==6:
  source='Bản V1 cabin Trâu Sắt 1998 và cặp đèn vàng được giữ từ MAY-001; thêm chòi quan sát, boong, lọc bụi và mái bạt, chỉ tạo hình hư cấu.'
  canvas=mat('bat_cat',(.42,.30,.171),.91)
  for si in (-1,1):
   for y in (.43,1.43,2.45):
    box('cot_mai',(si*1.00,y,2.14),(.11,.13,1.81),alloy,.018)
    tube('nep_boong',[(si*1.27,.34,1.11),(si*1.27,2.84,1.11),(si*1.07,3.22,1.19)],.038,worn if 'worn' in locals() else alloy)
   o=box('tam_bat',(si*.52,1.53,3.04),(1.11,2.49,.05),canvas,.012,rot=(0,si*.17,0))
   for j in range(9):box('luoi_loc_cat',(si*1.06,.36+j*.075,1.79),(.064,.035,.62),dark,.007)
   fold=root('ban_le_boong');fold.location=(si*1.06,1.92,1.50);bind(fold,anchor)
   box('boong_gap',(si*1.092,1.93,1.74),(.095,1.72,.48),orange,.031,link=fold)
   for f,q in ((1,0),(21,si*.45),(41,0)):
    fold.rotation_euler.y=q;fold.keyframe_insert('rotation_euler',frame=f)
  box('chan_thap',(0,2.48,2.75),(1.09,.84,.19),alloy,.04)
  for x in (-.45,.45):
   for y in (2.12,2.80):box('tru_thap',(x,y,3.17),(.095,.091,.76),alloy,.012)
  for x in (-.44,.44):tube('lan_can',[(x,2.12,3.26),(x,2.78,3.26)],.024,alloy)
  box('mai_thap',(0,2.47,3.63),(1.17,.94,.11),canvas,.029)
  sc.frame_end=41;sc.frame_set(1)
 elif k==26:
  source='Mô hình bay hư cấu chỉ dựng silhouette; không có điều khiển, động cơ hoạt động hoặc thiết bị. Một bộ dữ liệu lưới nhẹ cho cảnh nhân bầy.'
  body=panel('than_mau',[(-.77,.30),(-.42,.48),(.58,.40),(.76,.28),(.31,.18),(-.65,.17)],.69,0,ochre,0)
  for si in (-1,1):
   o=box('canh_cung',(si*.53,.17,.29),(.74,.44,.072),dark,0,rot=(0,si*-.19,si*.24))
   cyl('dong_sang_mo_hinh',(si*.64,-.19,.28),.076,.06,amber,'y',10)
   box('chan_de',(si*.24,.10,.085),(.067,.33,.17),dark,0)
  box('loi_cam',(0,-.739,.30),(.28,.065,.055),amber,.005)
  for si in (-1,1):
   box('khe_anh_tinh',(si*.216,-.61,.53),(.10,.28,.044),dark,0,rot=(0,.05*si,0))
   o=box('vet_nhan_dang',(si*.40,.23,.41),(.16,.37,.021),white,0,rot=(0,.12*si,.2*si))
  box('oc_hinh_giua',(0,.14,.515),(.27,.33,.075),alloy,0)
  body['phien_ban_xa']='Chung một lưới; chỉ silhouette và đèn đồ họa.'
 elif k in (28,29,30,31,32,58):
  W,L,R,base={
   28:(1.10,4.55,.32,alloy),29:(1.36,6.60,.58,burg),30:(1.14,4.30,.51,ochre),
   31:(.87,4.0,.43,busgreen),32:(1.19,4.89,.34,white),58:(1.37,8.35,.57,orange),
   62:(1.21,6.18,.39,ochre)}[k]
  z=R
  box('day_xe',(0,0,z+.067),(W*(1.16 if k in (30,31) else 1.73),L*(.65 if k==31 else .90),.19),dark,.046)
  wheel_ys=(-L*.314,L*.312) if k not in (29,58) else (-L*.31,L*.17,L*.32)
  for j,y in enumerate(wheel_ys):
   r=R if k!=29 or j>0 else .426
   if k==31 and j==0:
    wheel((0,y,r),r,.29);continue
   for si in (-1,1):
    if k==62 and j==1 and si>0:wheel((si*W*.95,y,.8*R),.8*R,.31)
    else:wheel((si*W*.95,y,r),r,.31 if k in (28,30,31,32) else .46,accent=alloy)
  if k in (28,30,31,32):
   panel('than_dua',[(-L*.16,.06),(-L*.15,.25),(L*.10,.34),(L*.40,.225),(L*.48,.08)] if k==31 else [(-L*.50,.050),(-L*.36,.19),(-L*.15,.25),(L*.10,.34),(L*.40,.225),(L*.48,.08)],W*(.86 if k==31 else 1.09 if k==30 else 1.64),z+.121,base,.057)
   if k in (28,30):
    box('ghe_thap',(0,.15,z+.53 if k==30 else z+.46),(.53,.64,.42 if k==30 else .31),dark,.068)
    for si in (-1,1):
     tube('khung_ong_luoi',[(si*.63,-L*.33,z+.48),(si*.53,-.10,z+.96),(si*.53,.71,z+1.02),(si*.69,L*.40,z+.41)],.050,alloy)
     tube('giam_xoc_trang_tri',[(si*.81,-L*.34,z+.29),(si*.59,-L*.20,z+.53)],.060,dark)
    if k==30:
     for si in (-1,1):
      tube('ong_chong_lat_cao',[(si*.73,-.82,z+.69),(si*.48,-.28,z+1.48),(si*.49,.73,z+1.34),(si*.87,1.60,z+.54)],.062,dark)
      tube('ong_tam_giac',[(si*.73,-1.2,z+.42),(si*.50,-.3,z+1.44),(si*.77,.63,z+.51),(si*.87,1.58,z+.54)],.043,ochre)
      for yy in (-1.38,1.46):tube('giam_xoc_dai',[(si*.97,yy,z+.20),(si*.56,yy*.81,z+.76)],.079,alloy)
     tube('noi_gong_cung',[(-.51,-.30,z+1.48),(-.34,-.27,z+1.59),(.31,-.27,z+1.59),(.50,-.30,z+1.48)],.04,alloy)
   elif k==31:
    box('yen_trong',(0,.48,z+.45),(.42,.94,.23),rubber,.057)
    for si in (-1,1):tube('can_cam_tinh',[(0,-.92,z+.66),(si*.31,-1.04,z+.82),(si*.42,-1.07,z+.82)],.038,alloy)
    box('goi_xang_hinh',(0,-.43,z+.58),(.47,.63,.41),busgreen,.14)
    for si in (-1,1):tube('khung_moto',[(si*.27,1.31,z+.33),(si*.31,.18,z+.52),(si*.25,-.68,z+.58),(si*.19,-1.31,z+.34)],.062,alloy)
    tube('day_duoi_tach',[(-.27,1.31,z+.33),(-.26,1.56,z+.56),(0,1.79,z+.64),(.26,1.56,z+.56),(.27,1.31,z+.33)],.046,dark)
    for si in (-1,1):tube('cang_truoc',[(si*.20,-L*.314,z),(si*.16,-1.02,z+.44),(si*.10,-.93,z+.64)],.040,alloy)
    tube('chac_ba',[(-.12,-.93,z+.65),(.12,-.93,z+.65)],.045,dark)
   else:
    box('sieu_thep_kin',(0,.17,z+.47),(W*1.49,2.6,.36),white,.09)
    box('mat_den_gio',(0,-1.28,z+.40),(.59,.15,.17),blackglass,.04)
    panel('mai_lien_than',[(-1.37,.12),(-.80,.34),(.49,.36),(1.11,.19),(1.44,.107)],W*1.17,z+.53,blackglass,.073)
    for si in (-1,1):
     box('luc_den_trang',(si*.65,-1.53,z+.423),(.37,.10,.061),blue,.022)
     tube('nep_gio_suon',[(si*.87,-.84,z+.47),(si*.97,.41,z+.45),(si*.91,1.05,z+.41)],.039,alloy)
  else:
   box('ma_truoc',(0,-L*.372,z+.46),(W*1.76,L*.21,.64),base,.091)
   box('cabin',(0,-L*.185,z+.84),(W*1.77,L*.25,1.06),base,.083)
   box('kinh_cabin',(0,-L*.317,z+1.11),(W*1.44,.070,.44),blackglass,.047)
   for x in (-.67,.67):box('den_tron',(x,-L*.492,z+.42),(.17,.09,.19),amber,.056)
   if k==29:
    box('luoi_dau_keo',(0,-L*.482,z+.42),(1.08,.121,.34),dark,.031)
    for i in range(9):box('nan_luoi_dau',(i*.11-.44,-L*.497,z+.42),(.032,.029,.291),alloy,.008)
    for si in (-1,1):
     tube('nep_thung_tach',[(si*.86,-L*.44,z+.28),(si*1.03,-.4,z+.32),(si*.86,1.05,z+.33)],.067,alloy)
    panel('mui_dau_keo',[(-L*.44,.12),(-L*.33,.41),(-L*.15,.34),(L*.08,.19),(L*.32,.12)],W*1.68,z+.005,burg,.067)
    for si in (-1,1):cyl('ong_xa_dung',(si*.96,-.28,z+1.23),.106,1.51,alloy,'z',16)
   elif k==58:
    cyl('bon_hinh_ngoai',(0,L*.124,z+1.11),1.12,L*.625,orange,'y',32)
    for j in range(7):
     y=-.96+j*.69
     tube('soc_den',[((1.124+.025*cos(i))*cos(i*pi/14),y+.18*sin(i*pi/14),z+1.11+1.13*sin(i*pi/14)) for i in range(28)],.071,dark,closed=True)
    for si in (-1,1):box('nep_giap_bon',(si*1.14,.51,z+.62),(.14,L*.57,.31),alloy,.039)
    for si in (-1,1):
     for j in range(5):
      o=box('tam_giap_hinh_thoi',(si*1.108,-1.0+j*.81,z+1.11),(.059,.46,.36),dark,.033,rot=(.60,0,0))
     tube('vien_bon',[(si*1.10,-1.38,z+.92),(si*1.12,2.92,z+.92)],.040,steel_blue if 'steel_blue' in locals() else alloy)
   else:
    box('thung_sau',(0,L*.272,z+.44),(W*1.76,L*.42,.55),ochre,.056)
    box('cua_roi',(1.30,-L*.33,.125),(.108,.91,.216),base,.014,rot=(1.24,0,.32))
    box('ket_tach_roi',(-.27,-L*.501,.31),(.81,.18,.48),alloy,.021,rot=(.20,.13,0))
   for s1 in (-1,1):box('bumper',(s1*.42,-L*.466,z+.13),(.83,.20,.18),dark,.029)
  if k in (28,29,30,31,32):
   nose=cyl('den_so',(0,-1.17,z+.56) if k==31 else (0,-L*.46,z+.23),.135,.061,amber,'y',20)
   if k==31:box('gia_den',(0,-1.03,z+.56),(.10,.26,.08),dark,.012)
   n=bpy.data.curves.new(code+'_so_son','FONT');n.body=str(k-27);n.align_x='CENTER';n.size=.34;n.extrude=.002;n.materials.append(dark)
   obj1=bpy.data.objects.new(n.name,n);model.objects.link(obj1);obj1.parent=anchor;obj1.location=(0,-.43,z+.80) if k==31 else (0,-L*.24,z+.444);obj1.rotation_euler=(.07,0,0)
  source='Mô hình ngoài nguyên bản, tách bánh, thân và đạo cụ; chỉ dùng để dàn cảnh.'
 elif k==59:
  source='Tạo hình cẩu cổng 60 m, chân hình có bánh. Dùng khối hình học từ can_truc_thap.glb nội bộ; chuyển động minh họa, không dùng mô phỏng nâng tải.'
  ob,dt=glb('can_truc_thap.glb');part=max(dt,key=lambda r:(r[2][1][2]-r[2][0][2]))
  retain([part],ob,lambda o,b:ochre)
  o=part[0];o.parent=None;o.rotation_euler=(0,0,0);o.location=(0,-1.74,49.0);o.dimensions=(8.6,3.8,6.07);bind(o,anchor)
  for si in (-1,1):
   for y in (-10.4,10.4):
    box('be_banh',(si*11.3,y,3.2),(5.05,6.5,2.8),ochre,.20)
    for x in (si*10.23,si*12.43):
     for yy in (y-1.85,y+1.85):wheel((x,yy,1.89),1.89,1.10,accent=alloy)
    box('cot_cong',(si*11.3,y,28.0),(2.73,2.63,48.54),ochre,.15)
    for j in range(5):
     zc=7+j*8.40
     tube('luoi_tam_chan',[(si*11.3,y-.70,zc),(si*11.3,y+.83,zc+5.71)],.20,alloy)
   box('vai_gong',(si*11.26,0,53.1),(4.67,24.4,3.3),alloy,.11)
   for a in range(7):
    yy=-10+a*3.15
    tube('giang_chan',[(si*11.3,yy,55.1),(si*11.3,yy+3.1,49.7)],.191,ochre)
  box('dam_ngang',(0,0,57.1),(25.8,4.6,5.8),ochre,.24)
  box('cabin_cau',(-6.3,-2.8,52.3),(2.8,1.4,2.53),white,.21)
  box('kinh_cabin_cau',(-6.3,-3.5,52.6),(2.39,.17,1.09),blackglass,.064)
  cable=root('cau_diem');cable.location=(.58,0,53.4);bind(cable,anchor)
  tube('day_trang_tri',[(.58,0,53.3),(.58,0,28),(.55,0,21)],.14,alloy,cable)
  box('dau_can_tinh',(.55,0,20.8),(.96,1.17,1.82),orange,.13,link=cable)
  for f,x in ((1,0),(21,3.7),(41,0)):cable.location.x=x;cable.keyframe_insert('location',frame=f)
  sc.frame_end=41;sc.frame_set(1)
 elif k==60:
  ht=3.0 if k==82 else 2.76 if k==60 else 2.35
  skin=dark if k==82 else ochre if k==61 else alloy
  glow=mat('den_toi',(.48,.038,.031),.47,.27,1.67) if k==82 else amber
  th=box('than',(0,0,ht*.56),(1.20,.72,ht*.45),skin,.096)
  if k==82:
   b=box('dau_thep',(0,-.09,2.68),(.88,.64,.64),dark,.10)
   for si in (-1,1):box('den_mat_toi',(si*.212,-.431,2.75),(.16,.061,.11),glow,.023)
   for sx in (-1,1):
    for j in range(3):box('ky_hieu_thoi',(sx*(.096+j*.07),-.384,1.54+j*.044),(.060,.017,.064),alloy,.012,rot=(0,j*.28,0))
  else:
   box('dau_hinh',(0,-.107,ht*.89),(.81,.56,.49),rust if 'rust' in locals() else orange,.073)
   cyl('mat_den_xe',(0,-.407,ht*.90),.207,.071,glow,'y',24)
  for si in (-1,1):
   jy=.05
   for i in range(3 if k==61 else 1):
    x=si*(.45+i*.04);y=-.65+i*.65 if k==61 else jy
    o=root('khop_chan');o.location=(x,y,ht*.48);bind(o,anchor)
    tube('ong_chan',[(x,y,ht*.50),(x+si*.17,y+.11,ht*.22),(x+si*.25,y,ht*.06)],.13 if k!=61 else .089,skin,o)
    box('de_chan',(x+si*.24,y-.092,.086),(.36,.47,.17),dark,.047,link=o)
    if k==61:
     for f,a0 in ((1,0),(19,si*.19*(i%2*2-1)),(36,0)):o.rotation_euler.x=a0;o.keyframe_insert('rotation_euler',frame=f)
   if k!=61:
    arm=root('khop_tay');arm.location=(si*.75,0,1.78);bind(arm,anchor)
    tube('tam_tay',[(si*.76,0,1.84),(si*.93,-.11,1.31),(si*.92,-.33,.94)],.14,skin,arm)
    if k==60:
     if si==-1:
      box('xeng_dau_tay',(-1.0,-.38,.79),(.47,.14,.57),alloy,.069,link=arm)
     else:
      cyl('mat_cua_tron',(1.0,-.39,1.02),.29,.15,alloy,'y',26,arm)
      cyl('kinh_may_giat',(1.0,-.468,1.02),.22,.11,blackglass,'y',26,arm)
    for f,a0 in ((1,0),(21,si*.19),(41,0)):arm.rotation_euler.x=a0;arm.keyframe_insert('rotation_euler',frame=f)
  if k==61:
   for si in (-1,1):
    for j in (-1,1):wheel((si*.69,j*.49,.51),.38,.27)
  if k==60:
   box('tam_than_xep',(0,-.392,1.58),(.86,.126,.61),orange,.064)
   for j in range(5):box('khe_than_gia',(0,-.470,1.43+j*.085),(.51,.04,.033),dark,.011)
   for si in (-1,1):
    box('hop_ngoai_vai',(si*.612,-.033,1.66),(.25,.36,.47),alloy,.039)
    line_c= tube('day_lo_ngoai',[(si*.52,-.19,1.88),(si*.67,-.25,1.54),(si*.58,-.32,1.36)],.043,dark)
   cyl('vien_den_dau',(0,-.431,ht*.90),.248,.088,dark,'y',24)
   cyl('mat_den_sau_vien',(0,-.486,ht*.90),.193,.043,glow,'y',24)
  sc.frame_end=41;sc.frame_set(1)
  source='Thiết kế ngoài nguyên bản cho robot công nghiệp trong phim. Tay, chân và vật liệu tách lớp; không vũ khí hoặc chức năng thực.'
 elif k==62:
  W,L,R,base={
   28:(1.10,4.55,.32,alloy),29:(1.36,6.60,.58,burg),30:(1.14,4.30,.51,ochre),
   31:(.87,4.0,.43,busgreen),32:(1.19,4.89,.34,white),58:(1.37,8.35,.57,orange),
   62:(1.21,6.18,.39,ochre)}[k]
  z=R
  box('day_xe',(0,0,z+.067),(W*1.73,L*.90,.19),dark,.046)
  wheel_ys=(-L*.314,L*.312) if k not in (29,58) else (-L*.31,L*.17,L*.32)
  for j,y in enumerate(wheel_ys):
   r=R if k!=29 or j>0 else .426
   if k==31 and j==0:
    wheel((0,y,r),r,.29);continue
   for si in (-1,1):
    if k==62 and j==1 and si>0:wheel((si*W*.95,y,.8*R),.8*R,.31)
    else:wheel((si*W*.95,y,r),r,.31 if k in (28,30,31,32) else .46,accent=alloy)
  if k in (28,30,31,32):
   panel('than_dua',[(-L*.50,.050),(-L*.36,.19),(-L*.15,.25),(L*.10,.34),(L*.40,.225),(L*.48,.08)],W*1.64,z+.121,base,.057)
   if k in (28,30):
    box('ghe_thap',(0,.15,z+.46),(.53,.64,.31),dark,.068)
    for si in (-1,1):
     tube('khung_ong_luoi',[(si*.63,-L*.33,z+.48),(si*.53,-.10,z+.96),(si*.53,.71,z+1.02),(si*.69,L*.40,z+.41)],.050,alloy)
     tube('giam_xoc_trang_tri',[(si*.81,-L*.34,z+.29),(si*.59,-L*.20,z+.53)],.060,dark)
   elif k==31:
    box('yen_trong',(0,.48,z+.45),(.42,.94,.23),rubber,.057)
    for si in (-1,1):tube('can_cam_tinh',[(0,-.92,z+.66),(si*.31,-1.04,z+.82),(si*.42,-1.07,z+.82)],.038,alloy)
   else:
    box('sieu_thep_kin',(0,.17,z+.47),(W*1.49,2.6,.36),white,.09)
    box('mat_den_gio',(0,-1.28,z+.40),(.59,.15,.17),blackglass,.04)
  else:
   box('ma_truoc',(0,-L*.372,z+.46),(W*1.76,L*.21,.64),base,.091)
   box('cabin',(0,-L*.185,z+.84),(W*1.77,L*.25,1.06),base,.083)
   box('kinh_cabin',(0,-L*.317,z+1.11),(W*1.44,.070,.44),blackglass,.047)
   for x in (-.67,.67):box('den_tron',(x,-L*.492,z+.42),(.17,.09,.19),amber,.056)
   if k==29:
    panel('mui_dau_keo',[(-L*.44,.12),(-L*.33,.41),(-L*.15,.34),(L*.08,.19),(L*.32,.12)],W*1.68,z+.005,burg,.067)
    for si in (-1,1):cyl('ong_xa_dung',(si*.96,-.28,z+1.23),.106,1.51,alloy,'z',16)
   elif k==58:
    cyl('bon_hinh_ngoai',(0,L*.124,z+1.11),1.12,L*.625,orange,'y',32)
    for j in range(7):
     y=-.96+j*.69
     tube('soc_den',[((1.124+.025*cos(i))*cos(i*pi/14),y+.18*sin(i*pi/14),z+1.11+1.13*sin(i*pi/14)) for i in range(28)],.071,dark,closed=True)
    for si in (-1,1):box('nep_giap_bon',(si*1.14,.51,z+.62),(.14,L*.57,.31),alloy,.039)
   else:
    box('thung_sau',(0,L*.272,z+.44),(W*1.76,L*.42,.55),ochre,.056)
    o=box('cua_roi',(1.54,-L*.20,.25),(.079,1.07,.52),base,.034,rot=(.63,.19,.29))
    box('tay_cua_roi',(1.64,-L*.20,.294),(.058,.143,.032),dark,.010)
    for si in (-1,1):box('thanh_go_xuong_thung',(si*.88,L*.26,z+.76),(.13,L*.42,.16),alloy,.031)
    box('bem_sau_tu_roi',(0,L*.48,z+.19),(W*1.48,.11,.15),alloy,.037)
    box('ket_tach_roi',(-.27,-L*.501,.31),(.81,.18,.48),alloy,.021,rot=(.20,.13,0))
   for s1 in (-1,1):box('bumper',(s1*.42,-L*.466,z+.13),(.83,.20,.18),dark,.029)
  if k in (28,29,30,31,32):
   nose=cyl('den_so',(0,-L*.46,z+.23),.135,.061,amber,'y',20)
   n=bpy.data.curves.new(code+'_so_son','FONT');n.body=str(k-27);n.align_x='CENTER';n.size=.34;n.extrude=.002;n.materials.append(dark)
   obj1=bpy.data.objects.new(n.name,n);model.objects.link(obj1);obj1.parent=anchor;obj1.location=(0,-L*.24,z+.444);obj1.rotation_euler=(.07,0,0)
  source='Mô hình ngoài nguyên bản, tách bánh, thân và đạo cụ; chỉ dùng để dàn cảnh.'
 elif k in (61,82):
  ht=3.0 if k==82 else 2.76 if k==60 else 2.35
  skin=dark if k==82 else ochre if k==61 else alloy
  glow=mat('den_toi',(.48,.038,.031),.47,.27,1.67) if k==82 else amber
  th=box('than',(0,0,ht*.56),(1.20,.72,ht*.45),skin,.096)
  if k==82:
   b=box('dau_thep',(0,-.09,2.68),(.88,.64,.64),dark,.10)
   for si in (-1,1):box('den_mat_toi',(si*.212,-.431,2.75),(.16,.061,.11),glow,.023)
   for sx in (-1,1):
    for j in range(3):box('ky_hieu_thoi',(sx*(.096+j*.07),-.384,1.54+j*.044),(.060,.017,.064),alloy,.012,rot=(0,j*.28,0))
  elif k==61:
   box('cabin_kin_may_cay',(0,.19,2.185),(.78,.61,.61),ochre,.076)
   box('kinh_truoc_cabin',(0,-.124,2.205),(.632,.065,.33),blackglass,.041)
   box('mui_tran_cabin',(0,.16,2.51),(.88,.73,.076),orange,.025)
   for si in (-1,1):cyl('den_mui_cay',(si*.36,-.792,1.52),.091,.062,amber,'y',16)
  else:
   box('dau_hinh',(0,-.107,ht*.89),(.81,.56,.49),rust if 'rust' in locals() else orange,.073)
   cyl('mat_den_xe',(0,-.407,ht*.90),.207,.071,glow,'y',24)
  for si in (-1,1):
   jy=.05
   for i in range(3 if k==61 else 1):
    x=si*(.45+i*.04);y=-.65+i*.65 if k==61 else jy
    o=root('khop_chan');o.location=(x,y,ht*.48);bind(o,anchor)
    tube('ong_chan',[(x,y,ht*.50),(x+si*.17,y+.11,ht*.22),(x+si*.25,y,ht*.06)],.13 if k!=61 else .089,skin,o)
    box('de_chan',(x+si*.24,y-.092,.086),(.36,.47,.17),dark,.047,link=o)
    if k==61:
     for f,a0 in ((1,0),(19,si*.19*(i%2*2-1)),(36,0)):o.rotation_euler.x=a0;o.keyframe_insert('rotation_euler',frame=f)
   if k!=61:
    arm=root('khop_tay');arm.location=(si*.75,0,1.78);bind(arm,anchor)
    tube('tam_tay',[(si*.76,0,1.84),(si*.93,-.11,1.31),(si*.92,-.33,.94)],.14,skin,arm)
    if k==60:
     if si==-1:
      box('xeng_dau_tay',(-1.0,-.38,.79),(.47,.14,.57),alloy,.069,link=arm)
     else:
      cyl('mat_cua_tron',(1.0,-.39,1.02),.29,.15,alloy,'y',26,arm)
      cyl('kinh_may_giat',(1.0,-.468,1.02),.22,.11,blackglass,'y',26,arm)
    for f,a0 in ((1,0),(21,si*.19),(41,0)):arm.rotation_euler.x=a0;arm.keyframe_insert('rotation_euler',frame=f)
  if k==61:
   # Art-only metamorphosis. Both silhouette forms use the same editable parent.
   legs=[o for o in model.objects if o.name.startswith(code+'_khop_chan')]
   for o in legs:
    base0=o.location.copy()
    for frame,fac in ((1,.025),(12,.16),(23,.93),(31,1.),(41,1.)):
     o.scale=(fac,fac,fac);o.keyframe_insert('scale',frame=frame)
    o.location=base0
   for si in (-1,1):
    for j in (-1,1):
     ax=root('rota_banh');ax.location=(si*.69,j*.49,.38);bind(ax,anchor)
     wheel(tuple(ax.location),.38,.27,ax)
     for frame,fac in ((1,1.),(12,.93),(24,.15),(31,.025),(41,.025)):
      ax.scale=(fac,fac,fac);ax.keyframe_insert('scale',frame=frame)
   box('mui_may_cay',(0,-.42,1.39),(.97,.76,.57),ochre,.076)
   box('luoi_thong_mui',(0,-.816,1.39),(.67,.052,.36),dark,.037)
   for x in (-.30,-.17,0,.17,.30):box('gan_mui',(x,-.848,1.39),(.028,.015,.301),alloy,.008)
   for si in (-1,1):tube('khung_cho_ky_thuat',[(si*.67,-.45,.87),(si*.68,-.52,1.23),(si*.64,.46,1.67),(si*.60,.71,1.37)],.037,alloy)
   sc['hai_dang_hinh_anh']='Khung 1 có 4 bánh; khung 31 mở 6 chân. Chỉ là chuyển đổi mô hình phim.'
  if k==82:
   box('tam_vai_ngang',(0,.09,2.17),(1.59,.62,.34),dark,.097)
   for si in (-1,1):
    box('op_vai_hoi',(si*.726,.088,2.11),(.42,.51,.35),alloy,.064,rot=(0,si*.12,0))
    box('vien_den_suon',(si*.60,-.416,1.89),(.145,.058,.42),dark,.03,rot=(0,si*.13,0))
    for j in range(6):box('khe_tu_den',(si*.537,-.45,1.73+.054*j),(.078,.024,.021),glow,.009)
   box('khoi_trung_tam',(0,-.374,1.79),(.80,.15,.48),dark,.079)
   for j in range(6):box('ran_nhe_tinh',(0,-.467,1.58+j*.053),(.64,.023,.019),alloy,.006)
  if k==82:
   for si in (-1,1):
    o=panel('op_song',[(.10,.09),(-.025,.20),(-.285,.14),(-.26,.035)],.20,1.48,alloy,.014)
    o.location.x=si*.58
    tube('duong_noi_vo',[(si*.61,.11,2.07),(si*.63,-.28,1.64),(si*.503,-.365,1.26)],.035,dark)
   for j in range(4):box('gan_van_dau',(j*.112-.161,-.429,2.45),(.058,.028,.07),alloy,.009)
  sc.frame_end=41;sc.frame_set(1)
  source='Thiết kế ngoài nguyên bản cho robot công nghiệp trong phim. Tay, chân và vật liệu tách lớp; không vũ khí hoặc chức năng thực.'
 elif k in (33,34,35,36,37,38,39,40,46,47):
  bronze=weather(mat('son_cong_trinh',(.45,.27,.066),.58,.48),(.16,.088,.037),.44,.73,9)
  moss=weather(mat('reu',(.125,.186,.096),.83,.07),(.052,.081,.033),.32,.67,7.6)
  faded=weather(mat('son_vang_phai',(.598,.469,.201),.72,.34),(.185,.151,.081),.51,.81,10)
  bright=weather(mat('son_vang_cho',(.65,.397,.091),.50,.43),(.276,.137,.039),.58,.82,13)
  rusty=weather(mat('mat_vo_ky',(.261,.133,.091),.63,.50),(.102,.074,.056),.47,.73,8)
  linen=mat('vo_coc',(.458,.392,.283),.67,.13)
  darkwater=mat('bun_bam',(.106,.087,.066),.74,.03)
  if k in (33,46,47):
   R=.57 if k!=46 else .61
   W=1.01 if k==33 else 1.30
   L=3.60 if k==33 else 4.41
   coat=weather(mat("va_cam_gi",(.44,.142,.053),.65,.43),(.149,.064,.022),.42,.76,10) if k==33 else busgreen if k==46 else bright
   for sx in (-1,1):
    p=panel('khung_xich',[(-L*.49,.17),(-L*.39,.78),(L*.39,.78),(L*.49,.17),(L*.41,.0),(-L*.37,.0)],.47,0,rubber,.048)
    p.location.x=sx*W
    for j in range(7):
     yy=-L*.37+j*L*.74/6
     cyl('banh_xich',(sx*(W+.24),yy,.39),.31,.105,alloy,'x',20)
    for j in range(13):
     yy=-L*.38+j*L*.76/12
     box('mat_xich',(sx*W,yy,.74),(.51,.16,.083),alloy,.022)
   box('ban_quay',(0,.18,.92),(2.13,3.26,.38),dark,.077)
   box('thung_doi_trong',(0,1.41,1.44),(2.08,1.08,.97),coat,.108)
   if k==46:
    for j in range(3):box('tam_doi_dat',(0,1.90,1.20+j*.16),(1.654,.091,.081),alloy,.026)
    for j in range(4):box('thanh_nan_doc_cabin',(-1.063,-.486+j*.319,2.21),(.050,.075,.865),dark,.020)
    box('khoi_dai_tuong_trung',(0,1.40,1.990),(1.849,.96,.19),alloy,.065)
   if k==47:
    box('mui_ủi',(0,-1.19,1.52),(1.63,1.53,.81),coat,.106)
    box('cua_kinh_ủi',(0,-1.86,1.66),(1.3,.084,.58),blackglass,.037)
    for z in (1.28,1.52):
     tube('tay_luoi',[(-.87,-1.28,z),(-.88,-2.11,z-.20),(-1.06,-2.88,z-.32)],.079,alloy)
     tube('tay_luoi',[(.87,-1.28,z),(.88,-2.11,z-.20),(1.06,-2.88,z-.32)],.079,alloy)
    p=box('luoi_ui_rong',(0,-3.08,.52),(3.67,.29,.99),alloy,.082,rot=(-.19,0,0))
    for sx in (-1,1):box('chan_mep_luoi',(sx*1.65,-3.045,.63),(.38,.27,.77),coat,.059)
   else:
    cabx=-.57;box('day_cabin',(cabx,.17,1.24),(.97,1.45,.26),coat,.103)
    for sx in (-1,1):
     for yy in (-.51,.70):box('tru_cabin_mo',(cabx+sx*.42,yy,2.02),(.11,.117,1.51),alloy,.019)
    box('mui_cabin',(cabx,.09,2.83),(1.01,1.46,.19),coat,.07)
    if k==33:box('kinh_cabin_mo',(cabx,-.526,2.15),(.73,.070,.86),blackglass,.028)
    else:box('ghe_film',(cabx,.06,1.66),(.46,.50,.39),rubber,.074)
    A=root('khop_can_may');A.location=(.67,.1,1.66);bind(A,anchor)
    def seg(a,b,r,m,n):
     a=Vector(a);b=Vector(b);q=cyl(n,(a+b)/2,r,(b-a).length,m,'z',18,A);q.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return q
    j0=(.66,.08,1.66);j1=(.63,-1.43,4.10 if k==46 else 3.42);j2=(.66,-3.30,3.64 if k==46 else 2.83);j3=(.69,-4.13,1.12)
    for a,b in zip((j0,j1,j2),(j1,j2,j3)):
     seg(a,b,.16 if k==33 else .20,coat,'can_nang_ngoai');seg((a[0]+.12,a[1],a[2]-.11),(b[0]+.09,b[1],b[2]-.13),.071,alloy,'ong_ngoai_tao_hinh')
    for q in (j0,j1,j2):cyl('khop_quay',q,.23,.30,dark,'x',18,A)
    center=(.68,-4.35,.64)
    box('gau_chinh',center,(1.22 if k==33 else 1.55,.91,.47),alloy,.088,rot=(.21,0,0),link=A)
    for sx in (-1,1):
     p=box('ma_gau',(.69+sx*(.55 if k==33 else .69),-4.25,.80),(.15,.82,.37),alloy,.043,rot=(.17,0,0),link=A)
    for a in range(5):
     box('khoi_gau',(.10+.28*a,-4.78,.41),(.19,.42,.13),coat,.026,rot=(.12,0,0),link=A)
    if k==33:
     for j in range(7):
      r=.23+.01*j;pts=[(.65+r*cos(t*pi/10),-1.48+r*sin(t*pi/10),j1[2]+.108+.021*j) for t in range(20)]
      tube('to_co_canh',pts,.016,foot,A,True)
     for j in range(3):box('trung_to',(.52+.115*j,-1.56+.054*cos(j),j1[2]+.314),(.104,.101,.079),ivory,.018,link=A)
     for i in range(9):box('vo_xuoc_cabin',(-.065,-.32+i*.151,1.46),(.023,.098,.045),alloy,.004)
    for f,a in ((1,0),(22,.086),(41,0)):A.rotation_euler.x=a;A.keyframe_insert('rotation_euler',frame=f)
    sc.frame_end=41;sc.frame_set(1)
  elif k==34:
   box('than_xe_lu',(0,.18,.93),(2.13,3.62,.69),bronze,.12)
   for j,y in enumerate((-1.23,1.34)):
    cyl('trong_lan_reu',(0,y,.63),.63,2.26,moss,'x',38)
    for sx in (-1,1):
     cyl('nap_trong',(sx*1.16,y,.63),.51,.095,alloy,'x',26)
    for i in range(8):
     a=i*pi/4
     tube('lop_nuoc_reu',[(xx,y+.621*cos(a+.092*sin(xx*3)),.635+.621*sin(a+.092*sin(xx*3))) for xx in (-1.03,-.65,-.09,.36,.79,1.08)],.036,moss)
   for sx in (-1,1):box('lan_can',(sx*.82,.41,1.63),(.10,.72,.81),alloy,.028)
   box('ghe_xe_lu',(0,.39,1.58),(.48,.47,.50),rubber,.084)
   box('mui_cam_mo',(0,-.65,1.49),(1.42,1.05,.47),bronze,.13)
  elif k==35:
   source='Mô hình cẩu cảng hư cấu 30 m, mượn khối tháp nội bộ can_truc_thap.glb, cáp biểu diễn tĩnh.'
   ob,dt=glb('can_truc_thap.glb');part=max(dt,key=lambda r:(r[2][1][2]-r[2][0][2]))
   retain([part],ob,lambda o,b:bronze)
   o=part[0];o.parent=None;o.rotation_euler=(0,0,0);o.location=(0,0,12.9);o.dimensions=(4.1,3.94,24.7);bind(o,anchor)
   box('be_bun',(0,0,.74),(8.23,9.42,1.48),darkwater,.13)
   for sx in (-1,1):
    for sy in (-1,1):box('mong_han',(sx*2.1,sy*1.86,2.40),(1.75,1.61,2.56),rusty,.12)
    for q in range(7):tube('giang_khung',[(sx*2.17,-1.59,3.85+q*2.9),(sx*2.17,1.67,5.43+q*2.9)],.17,alloy)
   box('dinh_truc',(0,0,28.2),(4.25,4.7,2.92),bronze,.14)
   box('mat_kinh_dinh_cau',(0,-2.408,28.53),(2.99,.102,1.01),blackglass,.11)
   for sx in (-1,1):tube('phan_cau_nguoc',[(sx*1.20,.65,28.43),(sx*1.36,10.42,26.12),(sx*.85,13.72,25.98)],.208,alloy)
   for i in range(5):tube('giang_cau_nguoc',[(-1.22,1.3+i*2.18,28.08-i*.39),(1.24,2.65+i*2.18,27.64-i*.37)],.127,bronze)
   for i in range(9):
    y=-1.15-i*2.05;z=28.4-i*.35
    tube('giu_can_cang',[(-1.03,y,z),(1.08,y-.32,z-.45),(0,y-.79,z+.66)],.163,alloy)
   for sx in (-1,1):tube('can_truc_doc',[(sx*1.1,-.33,28.7),(sx*.67,-17.9,25.3)],.236,bronze)
   tube('cap_chung',[(.37,-15.8,25.9),(.67,-15.65,21.17),(.54,-15.53,15.52),(0,-15.40,9.21)],.12,dark)
   box('dau_cap',(0,-15.40,8.96),(.61,.62,.57),alloy,.09)
  elif k in (36,37,39):
   base= faded if k==36 else rusty if k==37 else ochre
   for j,y in enumerate((-1.66,1.28,2.10) if k==39 else (-1.61,1.52)):
    for sx in (-1,1):wheel((sx*1.03,y,.55 if k!=36 or j==0 else .44),.55 if k!=36 or j==0 else .44,.44,accent=alloy)
   box('san_xe_gia',(0,.33,.71),(2.16,5.29,.35),dark,.061)
   box('cabin_gia',(0,-.97,1.42),(1.95,1.57,1.19),base,.095)
   box('kinh_cabin',(0,-1.79,1.62),(1.53,.065,.50),blackglass,.056)
   box('mui_truoc',(0,-2.12,1.07),(1.73,.65,.49),base,.069)
   for sx in (-1,1):cyl('den_tinh',(sx*.63,-2.475,1.06),.115,.064,amber,'y',18)
   if k==36:
    box('bung_may_gat',(0,1.03,1.38),(2.3,2.34,1.33),faded,.106)
    box('mang_gat',(0,-3.15,.61),(3.92,.91,.29),faded,.044)
    for j in range(14):box('rang_gat_bop',(-1.83+j*.282,-3.65,.495),(.054,.53,.098),alloy,.019)
    for sx in (-1,1):cyl('truc_quay_guong',(sx*1.76,-3.22,.95),.35,.10,alloy,'x',20)
    for i,a in enumerate([-.8,.11,.94,2.06,2.97,4.21]):
     pts=[(x,-3.22+.38*cos(a+.12*sin(x)),.95+.38*sin(a)) for x in (-1.74,-.36,.39,1.74) if not (i==3 and x==1.74)]
     tube('guong_gay',pts,.045,dark)
   elif k==37:
    box('san_keo',(0,1.28,.96),(2.09,3.23,.276),rusty,.039)
    for sx in (-1,1):
     tube('hinh_ray_ho_tro',[(sx*.93,-.19,1.30),(sx*.88,1.46,1.33),(sx*.92,2.9,.83)],.060,alloy)
    p=root('xoay_den_cuu_ho');p.location=(0,-.78,2.10);bind(p,anchor)
    box('chan_de_den',(0,-.78,2.08),(.67,.35,.10),alloy,.046)
    for sx in (-1,1):cyl('den_bao_xoay',(sx*.08,-.78,2.19),.096,.16,amber,'z',18,p)
    for f,q in ((1,0),(24,1.35),(47,2.75),(70,4.35),(96,6.28)):p.rotation_euler.z=q;p.keyframe_insert('rotation_euler',frame=f)
    sc.frame_end=96;sc.frame_set(1)
   else:
    o=root('bon_quay_cham');o.location=(0,1.20,1.56);bind(o,anchor)
    for bb in (-.08,2.30):box('chan_do_bon',(0,bb,.92),(1.28,.37,.49),alloy,.052)
    q=cyl('bon_tron',(0,1.21,1.57),.84,2.76,ochre,'y',32,o);q.rotation_euler.x=.5*pi-.22
    for q0 in (.51,1.88):
     tube('dai_bon',[((.849)*cos(j*pi/16),q0,1.57+.85*sin(j*pi/16)) for j in range(32)],.037,alloy,o,True)
    line0=tube('mong_dan_bon',[(0,2.49,1.51),(.12,2.86,1.29),(.13,3.01,1.10)],.10,alloy)
    for f,q in ((1,0),(31,.46),(61,.95),(91,1.43)):o.rotation_euler.y=q;o.keyframe_insert('rotation_euler',frame=f)
    sc.frame_end=91;sc.frame_set(1)
    donor,shapes=glb('xe_ben.glb')
    sample=min(shapes,key=lambda o:(o[2][0][1]+o[2][1][1])/2)
    retain([sample],donor,lambda o,b:ochre)
    o=sample[0];o.parent=None;o.rotation_euler=(0,0,0);o.location=(0,-1.07,2.05);o.dimensions=(1.71,1.36,.24);bind(o,anchor)
    source='Giữ mô-típ cabin xe_ben.glb nội bộ để thiết kế cabin; thân trộn, gờ bồn và chuyển động nhìn thấy là hình nguyên bản.'
  elif k==38:
   source='Tàu kéo cũ: dùng GLB tau_keo nội bộ, chỉnh ở tỷ lệ thô cho dáng nằm nghiêng trên bùn.'
   ob,dt=glb('tau_keo.glb');retain(dt,ob,lambda o,b:rusty if b[0][2]<1.0 else ivory)
   tilt=root('nghieng_tren_bun');bind(tilt,anchor)
   for o,m,b in dt:
    if o.name in model.objects:bind(o,tilt)
   tilt.rotation_euler.y=.205
   bpy.context.view_layer.update()
   X=[v for o,m,b in dt if o.name in model.objects for v in (o.matrix_world@Vector(p) for p in o.bound_box)]
   tilt.location.z-=min(v.z for v in X)
   bpy.context.view_layer.update()
   xx=max(abs(v.x) for v in X);yy=max(abs(v.y) for v in X);target=(0,0,max(v.z for v in X)*.37)
   spans[k]=max(2.75*xx,2.53*yy)
   mud=weather(mat('da_bun_tinh',(.133,.083,.046),.711,.04),(.058,.042,.023),.39,.64,12)
   box('bun_mang',(0,.02,.052),(xx*2.33,yy*2.16,.106),mud,.075,rot=(0,0,.08))
   for j in range(12):
    ang=j*pi/6
    box('ven_bun',(xx*cos(ang)*.97,yy*sin(ang)*.93,.10),(xx*.16,yy*.16,.081),darkwater,.031,rot=(0,0,j*.58))
   vv=[b for o,m,b in dt if o.name in model.objects and b[0][2]>1.0 and b[1][2]>2.1]
   xlo,yfront,zz=0,-yy*.31,max(v.z for v in X)*.60
   if vv:
    iv=max(vv,key=lambda q:(q[1][0]-q[0][0])*(q[1][1]-q[0][1]))
    yfront=iv[0][1]-.046;zz=iv[0][2]+(iv[1][2]-iv[0][2])*.65
    zz+=tilt.location.z
   for j in range(3):box('kinh_lai_tau_keo',((j-1)*xx*.255,yfront,zz),(.208*xx,.096,.166*xx),blackglass,.061,link=tilt)
   for si in (-1,1):
    for j in range(3):
     y=-yy*.48+j*.44*yy;bump=cyl('vo_banh_chan_mat',(si*xx*.94,y,.74*xx),.18*xx,.095*xx,rubber,'x',22,tilt)
  elif k==40:
   box('de_robot_gia',(0,0,.235),(.86,.62,.47),ivory,.105)
   box('than_robot_gia',(0,.011,.78),(.64,.42,.79),ivory,.112)
   for sx in (-1,1):
    cyl('hop_khop_xuong',(sx*.318,-.01,1.01),.088,.08,alloy,'x',18)
    tube('tay_khay',[(sx*.30,-.03,1.00),(sx*.41,-.27,.95),(sx*.33,-.54,.92)],.064,alloy)
   box('khay_dich_vu',(0,-.58,.96),(.80,.48,.076),alloy,.084)
   cyl('coc_cu',(.06,-.59,1.086),.095,.18,linen,'z',22)
   cyl('mat_coc',(.06,-.59,1.178),.072,.011,dark,'z',20)
   box('dau_robot',(0,-.074,1.40),(.48,.38,.44),ivory,.109)
   box('o_tinh_trang',(0,-.27,1.40),(.33,.064,.090),blackglass,.032)
   cyl('den_robot_gia',(-.10,-.311,1.40),.034,.023,amber,'y',16)
 elif k in (63,64,66,67,68,70,71):
  cor=weather(mat('son_muoi',(.46,.232,.104),.55,.44),(.124,.082,.063),.44,.72,10)
  zinc=weather(mat('bac_muoi',(.49,.53,.54),.43,.61),(.16,.18,.20),.47,.80,14)
  leaf=weather(mat('xanh_reu',(.13,.267,.104),.64,.11),(.056,.101,.056),.49,.80,11)
  green=mat('den_la',(.10,.68,.18),.40,.14,1.8)
  red=weather(mat('do_xuong',(.46,.102,.061),.61,.44),(.17,.060,.037),.48,.74,12)
  source='Tạo hình hư cấu nguyên bản của dự án; chỉ dàn cảnh, không có cơ chế thực.'
  def donor1(f,p,dim,mat0,tag):
   orig,parts=glb(f);cand=max(parts,key=lambda z:(z[2][1][0]-z[2][0][0])*(z[2][1][1]-z[2][0][1])*(z[2][1][2]-z[2][0][2]))
   o,M,B=cand;srcmesh=o.data
   world=[M@q.co for q in srcmesh.vertices]
   lo,hi=[[f(x[j] for x in world) for j in range(3)] for f in (min,max)]
   vertices=[tuple(p[j]+(q[j]-(lo[j]+hi[j])*.5)*dim[j]/max(.002,hi[j]-lo[j]) for j in range(3)) for q in world]
   topo=[tuple(f.vertices) for f in srcmesh.polygons]
   for q in orig:bpy.data.objects.remove(q,do_unlink=True)
   mesh=bpy.data.meshes.new(code+'_'+tag);mesh.from_pydata(vertices,[],topo);mesh.update();mesh.materials.append(mat0)
   z=bpy.data.objects.new(mesh.name,mesh);model.objects.link(z);bind(z,anchor);return z

  if k==63:
   source='Thân tàu hư cấu không vũ khí. Giữ hai khối hình học từ tau_hang.glb và chien_ham.glb nội bộ, bổ sung 30 thùng hàn tạo hình.'
   donor1('tau_hang.glb',(0,1,2.98),(6.65,26.20,5.9),cor,'thanh_tau_goc')
   panel('vo_lon_ghen_mui',[(-18.7,3.33),(-15.9,1.40),(-10.3,.13),(11.4,.03),(14.9,1.6),(15.3,4.95),(-13.62,5.18),(-17.0,4.66)],7.03,0,cor,.14)
   box('san_thung_trang_tri',(0,1,5.21),(6.88,26.18,.43),alloy,.04)
   donor1('chien_ham.glb',(0,-13.7,3.62),(4.63,8.23,2.46),alloy,'mui_thep_hu_cau')
   for j in range(30):
    row=j//6; col=j%6; x=((col%3)-1)*2.07; y=-8.9+row*5.0+(col//3)*2.37
    z=6.31+.22*(row%2)+(col//3)*.51
    box('container_han',(x,y,z),(1.92,2.32,2.03),[cor,alloy,busgreen,burt if 'burt' in locals() else burg][(j+j//7)%4],.084)
    for i in range(5):box('gan_container',(x-0.76+i*.36,y-1.176,z+.014),(.068,.058,1.73),alloy,.009)
   for si in (-1,1):
    tube('vien_man_tau',[(si*3.24,-12.2,4.53),(si*3.57,-5.6,4.77),(si*3.51,9.51,4.77),(si*2.67,14.0,4.4)],.124,alloy)
   box('ca_bin_tau',(0,12.42,9.78),(4.23,3.84,2.86),ivory,.114)
   box('san_ca_bin',(0,12.42,7.43),(4.42,3.91,4.01),olive if 'olive' in locals() else dark,.069)
   box('kinh_tau',(0,7.21,10.90),(3.83,.17,1.11),blackglass,.067)
   for x in (-1.12,1.12):cyl('lo_ong_tho_trang_tri',(x,11.11,13.1),.57,2.73,dark)
  elif k in (64,68):
   cnt=15 if k==64 else 8
   step=11.05 if k==64 else 10.7
   coat=cor if k==64 else zinc
   source=('Dùng khối đầu tàu nội bộ tau_hoa_cu.glb và dựng riêng từng toa.' if k==64 else 'Khối toa từ tau_cao_toc.glb nội bộ, khuôn toa chia lưới theo dáng cũ.')
   f='tau_hoa_cu.glb' if k==64 else 'tau_cao_toc.glb'
   donor1(f,(0,-3.17,1.79),(2.69,7.30,2.46) if k!=64 else (2.63,7.31,2.66),coat,'dau_may_nguon')
   if k==64:
    cyl('than_dau_tron',(0,-4.18,2.12),1.40,7.90,cor,'y',32)
    cyl('tam_dau_tau',(0,-8.26,2.09),1.17,.22,dark,'y',30)
    cyl('den_tau',(0,-8.48,2.57),.261,.13,amber,'y',22)
    cyl('ong_khoi_tinh',(0,-5.48,3.75),.47,1.17,alloy,'z',24)
   else:
    panel('mui_tau_nhon',[(-9.40,.19),(-7.82,.66),(-6.72,1.55),(-5.37,1.69),(-3.77,1.44),(-3.16,.22)],2.79,1.01,coat,.12)
    box('kinh_lai_xien',(0,-6.20,2.48),(2.33,.144,.46),blackglass,.058,rot=(.29,0,0))
    for si in (-1,1):box('kinh_doc_than_tau',(si*1.354,-3.81,2.30),(.060,1.94,.374),blackglass,.034)
    for x in (-.66,.66):box('den_truoc_tau',(x,-9.31,1.35),(.36,.10,.122),amber,.027)
   if cnt:
    box('cab_tau',(0,-.65,2.44),(3.02,3.92,2.47),coat,.09)
    box('mai_cabin_tau',(0,-.55,3.78),(3.12,4.16,.29),cor if k==64 else zinc,.036)
   for j in range(cnt):
    y=6.5+step*j;m=burt if 'burt' in locals() and j==14 else (burg if k==64 and j==14 else coat)
    box('toa_hang',(0,y,1.84),(3.16,step*.93,2.36),m,.074 if k==64 else .13)
    box('mui_toa_sach',(0,y,3.07),(3.09,step*.938,.27),dark if k==64 else zinc,.042)
    if k==64:
     for si in (-1,1):
      for q in range(6):box('gan_toa_hang',(si*1.593,y-3.71+q*1.49,1.80),(.086,.091,1.98),alloy if j==14 else dark,.022)
    if k==68:
     for si in (-1,1):
      for q in range(8):box('kinh_tau_xanh',(si*1.598,y-4.13+q*1.16,2.21),(.115,.75,.47),blackglass,.027)
    for d in (-step*.30,step*.32):
     for sx in (-1,1):wheel((sx*.92,y+d,.53),.53,.25,accent=alloy)
   for j,y in enumerate((-6.55,-4.14,-1.96,1.07)):
    for sx in (-1,1):wheel((sx*.99,y,.52),.52,.25,accent=alloy)
   for j in range(max(1,cnt)):
    yy=.99+step*j;box('khop_tau_tinh',(0,yy,.61),(.46,.66,.18),alloy,.029)
   if cnt>7:
    q0=(6.5+step*(cnt-1)+step*.50)
    targets[k]=(0,(q0-9.4)*.47,1.8);spans[k]=q0+22.8
  elif k==66:
   source='Trạm khoan sân khấu bốn chân, không mô phỏng khoan. Dùng khối thân từ tau_cau.glb, chân chỉ chuyển dáng bằng Blender.'
   donor1('tau_cau.glb',(0,.7,3.36),(8.58,10.72,1.47),cor,'san_gian_noi_bo')
   box('tam_san_sang',(0,.65,4.15),(8.68,10.81,.247),alloy,.053)
   for x in (-3.96,3.96):
    for j in range(8):
     z=-3.92+j*1.28;box('den_bien_san',(x,z,4.30),(.286,.564,.094),amber,.026)
    tube('vien_san_chieu_xuong',[(x,-4.3,4.44),(x,.0,4.44),(x,5.09,4.44)],.077,cor)
   for sx in (-1,1):
    for sy in (-1,1):
     c=root('khop_chan');c.location=(sx*4.0,sy*4.62,3.22);bind(c,anchor)
     cyl('ong_long_tinh',(sx*4.0,sy*4.62,2.36),.63,3.83,alloy,'z',21,c)
     cyl('ong_keo_tinh',(sx*4.0,sy*4.62,.79),.46,1.25,dark,'z',21,c)
     box('de_cham_bun',(sx*4.0,sy*4.62,.205),(1.75,1.58,.41),cor,.13,link=c)
     for f,g in ((1,0),(18,sx*sy*.049),(42,-sx*sy*.049),(61,0)):c.rotation_euler.x=g;c.keyframe_insert('rotation_euler',frame=f)
     box('den_san',(sx*4.37,sy*4.91,4.34),(.28,.37,.24),amber,.051)
   for j,z in enumerate((4.67,6.1,7.5,8.9)):
    box('ma_khung',(0,2.8,z),(2.5-.28*j,2.14,.25),cor,.084)
    for sx in (-1,1):
     for sy in (-1,1):tube('xien_khung',[(sx*(1.12-.13*j),2.8+sy*.95,z),(sx*(1.03-.13*j),2.8+sy*.89,z+1.47)],.09,alloy)
   sc.frame_end=61;sc.frame_set(1)
  else:
   H={67:2.72,70:4.28,71:4.75}[k]
   W={67:1.05,70:2.18,71:1.22}[k]
   outer=leaf if k==67 else red if k==70 else weather(mat('xanh_nguoi_may',(.057,.218,.321),.53,.51),(.040,.116,.174),.50,.82,5.8)
   blackx=dark
   box('than_robot',(0,0,H*.58),(W,H*.247,H*.43),outer,H*.020)
   box('hop_dau',(0,-H*.034,H*.90),(W*.70,H*.164,H*.20),outer,H*.014)
   if k==70:
    for j in range(2):box('giap_tam_do',(0,-H*.133,H*(.51+.13*j)),(W*.71,H*.070,H*.096),red,H*.022)
    cyl('mat_don',(0,-H*.121,H*.916),W*.16,H*.034,amber,'y',22)
   else:
    for si in (-1,1):box('mat_kep',(si*W*.151,-H*.121,H*.917),(W*.16,H*.032,H*.028),green if k==67 else mat('sang_xanh_nho_phan_mat',(.115,.58,.71),.36,.06,1.2),H*.009)
   for sx in (-1,1):
    x=sx*W*.324
    box('loi_de_chan',(x,-H*.028,H*.044),(W*.31,H*.213,H*.088),alloy,H*.008)
    tube('chan_robot',[(x,0,H*.083),(x+sx*W*.066,.04*H,H*.267),(x,0,H*.449)],W*.10,outer)
    arm=root('khop_tay');arm.location=(sx*W*.57,0,H*.68);bind(arm,anchor)
    box('bao_vai',(sx*W*.563,0,H*.703),(W*.34,H*.187,H*.16),outer,H*.015,link=arm)
    tube('tay_robot',[(sx*W*.65,0,H*.71),(sx*W*.75,.006*H,H*.493),(sx*W*.748,-.04*H,H*.365)],W*.09,alloy,arm)
    box('dau_tay_hat_nay' if k==67 else 'mat_keo_tinh',(sx*W*.746,-.044*H,H*.345),(W*.23,H*.098,H*.093),leaf if k==67 else dark,H*.011,link=arm)
    for f,q in ((1,0),(24,sx*.064),(49,0)):arm.rotation_euler.x=q;arm.keyframe_insert('rotation_euler',frame=f)
   if k==67:
    for i in range(14):
     x=W*(rng.random()-.5)*.88; z=H*(.45+.31*rng.random())
     box('reu_mang_truoc',(x,-H*.122,z),(W*(.065+.12*rng.random()),H*.024,H*(.031+.045*rng.random())),leaf if i%3 else cor,H*.016,rot=(0,.41*sin(i),.23*cos(i)))
    for sx in (-1,1):
     for j in range(4):
      box('hat_dinh_canh_phim',(sx*(W*.72+.04*cos(j)),-H*.094,H*(.335+.016*j)),(.075,.10,.041),ochre,.018)
   if k==71:
    for x in (-W*.30,W*.3):
     box('mieng_son_xanh_nguc',(x,-H*.119,H*.59),(W*.13,H*.046,H*.25),blackx,H*.011,rot=(0,.09 if x>0 else -.09,0))
    for j in range(3):box('khe_mieng_tao_hinh',(0,-H*.126,H*.852+.028*j),(W*.331,.081,.02),blackx,.009)
   if k==67:
    for i in range(25):
     x=(rng.random()*2-1)*W*.38;y=H*.133+rng.random()*H*.039;z=H*(.48+.35*rng.random())
     sz=(W*(.08+rng.random()*.12),H*.038,H*.031)
     box('reu_vo_co',(x,y,z),sz,leaf,H*.007,rot=(rng.random()*.3,0,rng.random()*.6))
   sc.frame_end=49;sc.frame_set(1)
 if k==7:
  # Original cabin reused as the hero prop. The ring stacks are painted scenery only.
  with bpy.data.libraries.load(str(base),link=False) as (d,l):
   l.objects=[n for n in d.objects if n.startswith('MAY-001_') and any(v in n for v in ('cabin','kinh','pha'))]
  cabin=[o for o in l.objects if o and o.type=='MESH']
  assert any(o.name.endswith('_cabin') for o in cabin)
  for ob in cabin:
   sc.collection.objects.link(ob)
  bpy.context.view_layer.update()
  for ob in cabin:
   m=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=m;ob.location+=Vector((0,.62,7.95));relink(ob,model);bind(ob,anchor)
   ob.name=code+ob.name[7:]
  groups=[]
  for ix,(z,rad,col) in enumerate(((1.38,3.22,alloy),(4.32,2.8,ochre),(7.14,2.3,busgreen))):
   ch=root('tang_san_khau_%02d'%(ix+1));ch.location=(0,0,z);groups.append(ch)
   cyl('dia_bo_cuc',(0,0,z-.51),rad,.42,col,'z',48,ch)
   cyl('dia_day_doc',(0,0,z+.6),rad*.89,.25,dark,'z',48,ch)
   tiles=(16,14,10)[ix]
   for j in range(tiles):
    a=2*pi*j/tiles; p=(rad*.81*cos(a),rad*.81*sin(a),z+.03)
    o=box('khoi_son_khep',(p[0],p[1],p[2]),(.58,.67,1.68),col,.126,rot=(0,0,a),link=ch)
    box('decal_den_am',(p[0]*1.04,p[1]*1.04,z-.52),(.26,.33,.09),amber,.035,rot=(0,0,a),link=ch)
   for j in range(6):
    a=2*pi*j/6;box('thanh_canh_canh',(rad*.68*cos(a),rad*.68*sin(a),z+.98),(.21,.34,2.35),alloy,.067,rot=(0,0,a),link=ch)
  box('de_khung_giu_cabin',(0,.35,8.12),(3.34,2.5,.62),alloy,.16)
  for si in (-1,1):
   box('be_vo_xe',(si*1.73,0,8.53),(.48,2.48,.3),alloy,.076)
   tube('duong_vien_rong',[(si*1.83,.87,8.46),(si*1.55,.87,9.14),(si*1.32,.28,9.85)],.045,ochre)
  box('de_dat_canh',(0,0,.24),(5.85,5.37,.48),dark,.097)
  source='Cabin/đèn V1 MAY-001 giữ tỷ lệ và vật liệu, ghép với ba tầng hình khối sân khấu có thể tháo rời trong Blender; không có cơ cấu thật.'
 if k==8:
  r3=next((ROOT/'tai-san/MAY').glob('MAY-003-*'))/'MAY-003.blend'
  with bpy.data.libraries.load(str(r3),link=False) as (d,l):l.collections=['MAY-003_model']
  old=l.collections[0];sc.collection.children.link(old);sc.frame_set(51);bpy.context.view_layer.update()
  mats=[o for o in list(old.all_objects) if o.type in ('MESH','CURVE','FONT')]
  mw=[(o,o.matrix_world.copy()) for o in mats];DG=bpy.context.evaluated_depsgraph_get()
  v=[o.evaluated_get(DG).matrix_world@Vector(q) for o in mats for q in o.evaluated_get(DG).bound_box]
  zlo=min(a.z for a in v);zhi=max(a.z for a in v)
  f=39.83/(zhi-zlo);scale=__import__('mathutils').Matrix.Scale(f,4)
  for o,m in mw:
   o.animation_data_clear();o.parent=None;relink(o,model)
   o.matrix_world=scale@m;o.location.z-=zlo*f;o.name=code+o.name[7:];bind(o,anchor)
   if o.type=='CURVE':o.data.bevel_resolution=0
   if o.type=='MESH' and len(o.data.polygons)>170:
    dec=o.modifiers.new('luoi V1', 'DECIMATE');dec.ratio=.55
  for o in list(old.objects):bpy.data.objects.remove(o,do_unlink=True)
  bpy.data.collections.remove(old)
  from mathutils.bvhtree import BVHTree
  bpy.context.view_layer.update();DG=bpy.context.evaluated_depsgraph_get();pts=[];faces=[]
  for o in mats:
   e=o.evaluated_get(DG);me=e.to_mesh();n=len(pts)
   pts.extend(e.matrix_world@q.co for q in me.vertices)
   faces.extend(tuple(n+v for v in f.vertices) for f in me.polygons)
   e.to_mesh_clear()
  tree=BVHTree.FromPolygons(pts,faces)
  for sx in (-1,1):
   for j in range(5):
    x=sx*(4.0+j*.65);z=28.5-.27*j
    hit,normal,_,_=tree.ray_cast(Vector((x,-85,z)),Vector((0,1,0)),155.)
    if hit is not None:
     hit.y-=.025
     box('mieng_son_phim_lien_giap',hit,(.49,.139,.338),ochre,.027,rot=(0,.26*sx,0))
  source='Phái sinh mô hình V1 MAY-003 của chính dự án, lấy đúng tư thế robot ở khung 51, giữ cabin 1998 và đèn ấm; đặt tỷ lệ gần 40 m và bổ sung mảng nhận diện, chỉ là đạo cụ hình ảnh hư cấu.'
 if k in (41,42,43,44,45):
  # Five stationary character sculptures for the workshop scene. No mechanism simulation.
  core={41:(1.44,.43,ochre),42:(1.58,.44,ivory),43:(1.42,.48,busgreen),44:(1.53,.46,orange),45:(1.64,.39,white)}
  z,r,coat=core[k]
  box('eo_phim',(0,0,.95),(.59,.45,.23),dark,.07)
  for si in (-1,1):
   x=.24*si
   box('de_chan',(x,-.105,.097),(.31,.55,.194),dark,.067)
   box('op_chan',(x,.064,.445),(.24,.28,.62),coat,.047,rot=(.03,si*.13,0))
   cyl('mat_goi',(x,-.111,.61),.12,.106,alloy,'y',24)
   box('ve_mep_chan',(x,-.218,.132),(.27,.20,.12),coat,.033)
  if k==41:
   cyl('thung_phuy',(0,0,z),r,.83,coat,'z',48)
   for hz in (1.112,1.41,1.69,1.808):cyl('gom_thung',(0,0,hz),r*1.047,.058,alloy,'z',48)
   box('mat_may_hoc_viec',(0,-.335,1.925),(.46,.43,.27),alloy,.066)
   for x in (-.113,.113):cyl('mat_do',(x,-.551,1.93),.055,.02,amber,'y',24)
  elif k==42:
   box('than_tu_lanh',(0,.045,z),(.81,.645,1.052),coat,.115)
   box('mang_do_nghe',(0,-.29,1.53),(.68,.06,.711),dark,.08)
   for x,ang in ((-.165,.29),(.035,-.21),(.185,.08)):
    box('tay_cam_mau',(x,-.34,1.52),(.075,.038,.294),ochre,.022,rot=(0,ang,0))
   door=root('cua_nguc_pose');door.location=(-.383,-.285,1.52)
   box('cua_tu_quay',(0,-.318,1.52),(.757,.084,.72),coat,.075,link=door)
   box('tay_nam',(0.264,-.38,1.53),(.062,.068,.245),alloy,.026,link=door)
   sc.frame_end=36
   door.rotation_euler.z=0;door.keyframe_insert(data_path='rotation_euler',frame=1)
   door.rotation_euler.z=-pi*.48;door.keyframe_insert(data_path='rotation_euler',frame=24)
   sc.frame_set(24)
   box('dai_mat',(0,-.295,1.956),(.51,.065,.16),dark,.045)
   for x in (-.12,.12): box('mat_tu',(x,-.331,1.96),(.092,.034,.04),amber,.013)
  elif k==43:
   box('than_may_giat',(0,0,z),(.86,.69,.839),coat,.085)
   cyl('vien_mat_tron',(0,-.366,z),.315,.135,alloy,'y',56)
   cyl('kinh_tron',(0,-.441,z),.249,.032,blackglass,'y',56)
   cyl('con_nguoi_trong_kinh',(0,-.46,z),.102,.014,blue,'y',40)
   for j in range(5):box('nut_nho',(j*.092-.185,-.355,1.765),(.052,.028,.038),dark,.018)
  elif k==44:
   box('than_xe_nang',(0,.02,z),(.81,.72,.9),coat,.12)
   box('mui_vom',(0,-.328,z+.18),(.60,.072,.245),dark,.05)
   for x in (-.16,.16):box('den_ghe_lai',(x,-.369,z+.18),(.145,.039,.065),amber,.029)
   for si in (-1,1):wheel((si*.361,.105,1.25),.23,.124,accent=ochre)
  else:
   box('giap_trang_vom',(0,.025,z),(.76,.59,.89),coat,.141)
   box('mat_nau_khoi',(0,-.219,2.14),(.58,.466,.338),white,.133)
   box('kich_dau',(0,-.448,2.139),(.456,.115,.154),blackglass,.064)
   for x in (-.095,.095):cyl('mat_tren_kinh',(x,-.516,2.139),.038,.018,blue,'y',28)
   patch=root('mieng_va_pose')
   for x,zz,a,m in [(.26,1.41,-.13,burg),(-.25,1.79,.21,ivory),(.21,1.74,.24,busgreen)]:
    box('mieng_va_mau',(x,-.28,zz),(.14,.027,.092),m,.02,rot=(0,a,0),link=patch)
   sc.frame_end=28
   patch.hide_render=True;patch.hide_viewport=True
   for q in [patch,*patch.children]:
    for b in ('hide_render','hide_viewport'):
     setattr(q,b,True);q.keyframe_insert(b,frame=1)
     setattr(q,b,False);q.keyframe_insert(b,frame=24)
   sc.frame_set(24)
  for si in (-1,1):
   off=.48+.04*(k==44)
   cyl('khop_vai',(si*off,0,z+.22),.153,.163,dark,'x',28)
   long=(.68 if si==1 else .34) if k==41 else (.33 if k==45 else .44)
   box('canh_tay',(si*(off+.116),-.032,z+.21-long/2),(.18,.222,long),coat,.05,rot=(0,si*.16,0))
   cyl('co_tay',(si*(off+.16),-.046,z+.183-long),.095,.12,alloy,'z',24)
   if k==44:
    for dy in (-.083,.083):box('cang_tay_phim',(si*(off+.185),-.225+dy,z+.157-long),(.102,.278,.055),alloy,.023)
   else:
    for j in (-1,1):box('ban_tay_phim',(si*(off+.149)+.056*j,-.079,z+.111-long),(.049,.117,.144),alloy,.021,rot=(0,.13*j,0))
 if k==72:
  raw,data=glb('tau_lan.glb')
  def vol(b):return math.prod(max(.002,x-y) for x,y in zip(b[1],b[0]))
  shell=max(data,key=lambda g:vol(g[2]));orig=shell[2]
  keep=[shell];retain(keep,raw,lambda o,b:orange)
  o,m,b=shell;side=[hi-lo for lo,hi in zip(*orig)]
  v=Vector(tuple((lo+hi)*.5 for lo,hi in zip(*orig)))
  o.location-=v;bpy.context.view_layer.update()
  pivot=root('khoi_vo_cu');bind(o,pivot)
  pivot.scale=tuple(a/max(b,.1) for a,b in zip((3.50,3.75,2.88),side))
  pivot.location.z=1.67
  for x in (-.95,.95):
   box('be_cham_dat',(x,0,.104),(.58,3.25,.208),dark,.079)
   tube('soc_son_am',[(x,-1.84,.78),(x,-1.89,1.18),(x,-1.84,1.92)],.035,ochre)
  cyl('vien_cua_tron',(0,-1.83,1.5),.82,.29,alloy,'y',56)
  cyl('cua_chay_xem',(0,-2.01,1.5),.71,.13,orange,'y',56)
  cyl('kinh_cua',(0,-2.09,1.616),.19,.044,blackglass,'y',40)
  rag=mat('vai_du_cu',(.38,.362,.296),.93)
  mm=bpy.data.meshes.new(code+'_du_san_khau');V=[];F=[]
  for i in range(15):
   x=-.54+i*.171
   for j in range(4):V.append((x,1.25+j*.43,2.69-.068*j+.21*sin(i*.77+j*.21)+(.15 if j==0 else 0)))
   if i>0:
    for j in range(3):
     if i in (4,5,6,10,11) and j==2:continue
     F.append(((i-1)*4+j,i*4+j,i*4+j+1,(i-1)*4+j+1))
  mm.from_pydata(V,[],F);mm.materials.append(rag);oo=bpy.data.objects.new(mm.name,mm);model.objects.link(oo);bind(oo,anchor)
  for i in range(5):tube('day_vai_buong',[(.52*i-.85,.91,2.57),(.52*i-.93,1.11,2.89),(.52*i-.79,1.29,2.83)],.015,dark)
  source='Lấy hình vỏ cơ bản từ glb/tau_lan.glb của dự án, sơn lại, làm cửa tròn và bạt rách cho khoang phim không hoạt động.'
 if k==73:
  box('san_xe_trang',(0,0,.55),(1.67,2.48,.27),white,.115)
  box('khoi_cho_ghe_sau',(0,.56,.81),(1.38,1.13,.34),ivory,.078)
  for si in (-1,1):
   for y in (-.79,.85):
    cyl('banh_hinh_luoi',(si*.87,y,.349),.344,.32,dark,'x',36)
    for rim in (.72,1.045):
     tube('vien_banh_luoi',[(si*rim,y+.339*cos(pi*j/24),.349+.339*sin(pi*j/24)) for j in range(48)],.018,alloy,closed=True)
    for j in range(14):
     a=j*pi/7
     tube('thanh_luoi_banh',[(si*.725,y+.344*cos(a-.13),.349+.344*sin(a-.13)),(si*.88,y+.347*cos(a),.349+.347*sin(a)),(si*1.045,y+.344*cos(a+.17),.349+.344*sin(a+.17))],.017,alloy)
   box('ghe_dem',(si*.385,.05,.765),(.52,.56,.145),dark,.062)
   box('lung_ghe',(si*.385,.302,1.03),(.52,.13,.56),ivory,.08,rot=(-.12,0,0))
   box('den_pha_rover',(si*.57,-1.237,.563),(.24,.072,.133),white,.048)
   box('om_cam_rover',(si*.762,-1.237,.575),(.079,.072,.096),amber,.027)
   tube('khung_uon',( (si*.785,-.92,.73),(si*.785,-.75,1.366),(si*.785,-.56,1.471),(si*.785,.63,1.471),(si*.785,.92,1.30),(si*.785,.98,.69) ),.052,alloy)
  box('tam_bang_mat',(0,-.79,.86),(1.31,.45,.216),blackglass,.071,rot=(.17,0,0))
 if k==74:
  basalt=weather(mat('men_da_ngoai_tinh',(.105,.137,.143),.29,.75),(.117,.165,.149),.42,.86,7.3)
  for i in range(5):
   a=2*pi*i/5;rad=1.8+(i%2)*.42
   co=(rad*cos(a),rad*sin(a),1.68+i*.67)
   o=box('lop_vo_lan',(co[0],co[1],co[2]),(.58,2.31+i*.11,3.47-i*.24),basalt,.195,rot=(.13*i,.19*(i%2),a))
   tube('noi_tang_lien_khoi',[(co[0],co[1],max(.15,co[2]-1.51)),(.92*cos(a),.92*sin(a),1.05),(.48*cos(a),.48*sin(a),2.65)],.262,basalt)
  box('be_muoi_khoi',(0,0,.23),(3.0,3.36,.46),basalt,.163,rot=(0,0,.22))
  box('long_khoi_chon',(0,0,2.16),(1.29,1.34,3.97),basalt,.188,rot=(0,-.15,-.36))
  sparks=mat('tia_con_thuc',(.05,.44,.32),.36,.27,2.8)
  for i in range(51):
   phase=i*.61;g=1.25+i*.055;rr=1.8+.42*(i%2);p=(rr*cos(phase),rr*sin(phase),g)
   box('dau_cu_khac',p,(.086,.028,.029),sparks if i==41 else dark,.009,rot=(0,0,phase))
 if k==75:
  pre,data=glb('tram_vu_tru.glb')
  mesh_names=('Mesh_14','Mesh_29','Mesh_42','Mesh_12')
  keep=[v for v in data if v[0].name in mesh_names];assert len(keep)==4
  retain(keep,pre,lambda o,b:white)
  original={o.name.split(code+'_',1)[1]:(o,b) for o,m,b in keep}
  for n,(o,b) in original.items():o.location=Vector(tuple(o.location[i]-(b[0][i]+b[1][i])*.5 for i in range(3)))
  body=root('tam_tram')
  def instance(n,loc,d=(1,1,1),rz=0,ry=0,parent=None,mat0=white):
   base0=original[n][0];o=base0.copy();o.data=base0.data.copy();o.name=code+'_modul_'+n
   model.objects.link(o);o.parent=None;o.location=loc;o.rotation_euler=(0,ry,rz);o.scale=d
   o.data.materials.clear();o.data.materials.append(mat0);bind(o,parent or body);return o
  z=13.12
  instance('Mesh_29',(0,0,z),(1.18,1.18,1.7))
  linkstep=17.8
  for j in range(6):
   a=pi*j/3+.24
   pivot=root('khoi_thao_roi_'+str(j));pivot.location=(linkstep*cos(a),linkstep*sin(a),z+3*sin(j*pi/3));bind(pivot,body)
   x,y,zz=pivot.location
   instance('Mesh_42',(x*.58,y*.58,z+2*sin(j*pi/3)),(.89,.78,.74),a,0,pivot,alloy)
   instance('Mesh_14',(x,y,zz),(1.06,1.06,1.24),a,pi/2,pivot,white if j%2==0 else alloy)
   b=mat('tam_ngoc_xanh'+str(j),(.064,.21,.362),.35,.70)
   for dx in (-1,1):
    xx=x+dx*-sin(a)*6.15; yy=y+dx*cos(a)*6.15
    instance('Mesh_12',(xx,yy,zz+.77),(.52,.60,1),a+pi/2,.12*cos(j),pivot,b)
    for zt in (-1,+1):
     tube('vien_tam_xanh',[(xx,yy,zz+.77),(xx-2.84*cos(a),yy-2.84*sin(a),zz+.77+.22*zt)],.041,ochre,pivot)
   p0=pivot.location.copy()
   pivot.location=p0;pivot.keyframe_insert('location',frame=1)
   dst=Vector((cos(a)*(.95+j*.39),sin(a)*(.95+j*.39),.85*cos(a)))
   pivot.location=p0+dst;pivot.keyframe_insert('location',frame=32)
  for o,_ in original.values():bpy.data.objects.remove(o,do_unlink=True)
  cyl('vong_quan_sat',(0,0,z+2.8),4.04,1.064,ochre,'z',64,body)
  for j in range(15):
   a=2*pi*j/15
   box('den_cua_so',(4.01*cos(a),4.01*sin(a),z+2.9),(.084,.266,.227),amber,.04,rot=(0,0,a),link=body)
  box('de_mo_hinh',(0,0,.103),(4.1,4.1,.206),dark,.08)
  cyl('tru_tiem_canh',(0,0,z/2),.62,z,alloy)
  sc.frame_end=32;sc.frame_set(1)
  source='Bốn chi tiết hình khối từ glb/tram_vu_tru.glb của dự án, xây lại bố cục lục giác và biến thể mô-đun có pose tách rời trong Blender. Chỉ mô hình trình bày.'
 if k==83:
  # Salvaged silhouettes only, with no weapon-like appendages, mechanisms or code.
  soot=weather(mat('vo_bui_mo',(.194,.196,.18),.73,.53),(.095,.10,.088),.4,.78,14)
  dust=weather(mat('mang_va_mo',(.30,.288,.228),.72,.54),(.128,.115,.109),.39,.85,11)
  for version in range(2):
   layer=root('bien_the_mo_'+str(version+1))
   expose=(version==0)
   hull=[(-45,3.7),(-41,1.8),(-34,0),(30,0),(42,3.8),(45,5.2),(43,6.6),(31,9.4),(-19,9.8),(-31,8.1),(-41,6.2)]
   panel('than_mo_sua',hull,15.8 if expose else 14.0,0,soot,.2,layer)
   for si in (-1,1):
    for j in range(8):
     x=si*(7.89 if expose else 7.)
     y=-32+j*8.2
     box('tam_vo_dan', (x,y,4.97+1.08*sin(j*.73+si)),(.36,5.01,4.31),dust if (j+si+version)%3 else alloy,.26,rot=(.03*sin(j),0,.02*sin(j+si)),link=layer)
     for dz in (0,1.17):
      box('khe_kinh_do',(x+si*.29,y+1.38,5.82+dz),(.063,1.02,.21),amber,.054,link=layer)
    for j in range(5 if expose else 4):
     x=si*(4.52+1.17*sin(j+version));y=-25.8+j*12.6
     box('danh_dau_manh_mo',(x,y,9.96),(4.55,8.33,1.01),alloy,.38,rot=(0,si*.075,0),link=layer)
    tube('vien_canh_son_mo',[(si*6.71,-41.8,5.82),(si*8.34,-18.2,7.53),(si*8.34,24,8.10),(si*7.45,38,6.15)],.114,ochre,layer)
   for j in range(3 if expose else 5):
    x=(j-(1 if expose else 2))*(3.6 if expose else 2.45)
    box('cam_hung_khoang_tho_mo',(x,-5.6+1.1*j,10.46),(2.75,13.9,2.43),dust,.48,rot=(.037*j,0,.02*j),link=layer)
   if not expose:
    layer.hide_render=True;layer.hide_viewport=True
    for o in layer.children_recursive:
     o.hide_render=True;o.hide_viewport=True
  source='Hai bộ hình tĩnh nguyên bản 90 m, gợi thân ghép từ thiết bị mỏ vụn của phim. Không mô hình hóa vũ khí, hệ thống thật hoặc cơ chế vận hành.'
 bpy.context.view_layer.update()
 geo=[o for o in model.objects if o.type in {'MESH','CURVE','FONT'} and not o.hide_render]
 vv=[o.matrix_world@Vector(a) for o in geo for a in o.bound_box];B0=Vector(tuple(min(p[i] for p in vv) for i in range(3))); B1=Vector(tuple(max(p[i] for p in vv) for i in range(3)))
 if k in (4,5,6):anchor.location.z-=B0.z
 if k in (4,5,6):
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
 if k in (55,56,26,28,29,30,31,32,58,59,60,61,62,82,75,83,7,8,41,42,43,44,45,72,73,74,33,34,35,36,37,38,39,40,46,47,63,64,65,66,67,68,69,70,71):
  al=root('can_day')
  # Keep a zero origin. Adjust only content inside the derivative's hierarchy.
  for ob in list(anchor.children):
   if ob is not al:bind(ob,al)
  bind(al,anchor)
  bpy.context.view_layer.update();DG=bpy.context.evaluated_depsgraph_get()
  pts=[]
  for ob in geo:
   ev=ob.evaluated_get(DG);me=ev.to_mesh()
   pts.extend(ev.matrix_world@v.co for v in me.vertices)
   ev.to_mesh_clear()
  al.location.z=-min(v.z for v in pts)
  bpy.context.view_layer.update()
  pts=[v+Vector((0,0,al.location.z)) for v in pts]
  B0=Vector(tuple(min(v[j] for v in pts) for j in range(3)));B1=Vector(tuple(max(v[j] for v in pts) for j in range(3)))
 p_floor=box('san_thu',(0,0,-.055),((4500 if k==80 else 1200 if k==81 else 940 if k in (64,68) else 220),(4500 if k==80 else 1200 if k==81 else 940 if k in (64,68) else 220),.11),foot,0,link=False);relink(p_floor,stage)
 target=targets[k]
 def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 adjust=(65 if k==80 else 5.5) if k in (80,81) else 13.0 if k in (64,68) else 18 if k==69 else 4.9 if k==63 else 4.6 if k==35 else 3.1 if k==38 else 6.2 if k==8 else 2.2 if k==7 else 7.3 if k in (75,83) else 10 if k==59 else 6 if k==57 else 2.3 if k==53 else 8 if k==54 else (1.65 if k in (3,77) else 1)
 for i,(co,en,col,size) in enumerate([((4,-5,7),2410,(1,.84,.69),5),((-4,-1,4.8),1550,(.64,.78,1),4.0),((2,5,6),2670,(.73,.86,1),4.2)]):
  ld=bpy.data.lights.new(code+'_studio_'+str(i),'AREA');ld.energy=en*adjust**2;ld.size=size*adjust;ld.color=col
  l=bpy.data.objects.new(ld.name,ld);stage.objects.link(l);l.location=Vector(co)*adjust;look(l,target)
 world=bpy.data.worlds.new(code+'_world');world.use_nodes=True;sc.world=world
 p=world.node_tree.nodes['Background'];p.inputs[0].default_value=(.27,.30,.33,1);p.inputs[1].default_value=.39
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);sc.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=spans[k];cam.data.clip_end=5200 if k==80 else 450
 poses={63:(18,-43,24),64:(191,-51,81),66:(15,-22,14),68:(122,-37,58),69:(119,-126,103),70:(4,-9.3,4.2),71:(4,-9.3,4.2),5:(5.3,-9.52,5.0),52:(3.25,-7.28,3.62),53:(9.88,-14,9),55:(3.37,-7.92,4.45),56:(4.0,-6.8,3.8),57:(23,-33,22),80:(310,-724,250),81:(38,-76,33),25:(3.2,-5.2,2.1),27:(5.6,-8.4,5.8),49:(3.2,-6.2,3.21),50:(4.6,-6.2,3.5),51:(3.5,-6.7,4),77:(8.8,-15.2,9.3),79:(2.1,-4.2,2.1),3:(9.2,-18.1,10.9),54:(53,-64,62),78:(3.3,-6.2,2.85),24:(4.0,-5.2,2.9)}
 cam.location=poses.get(k,(49,-74,48) if k in (75,83) else (23,-59,37) if k==8 else (7,-21,12) if k==7 else  (34,-41,24) if k==35 else (27,-34,15) if k==38 else (43,-74,53) if k==59 else (6.6,-9.6,4.85));look(cam,target)
 if k in (55,56,26,28,29,30,31,32,58,59,60,61,62,82,75,83,7,8,41,42,43,44,45,72,73,74,33,34,35,36,37,38,39,40,46,47,63,64,65,66,67,68,69,70,71):
  bpy.context.view_layer.update();P=cam.matrix_world.inverted()
  projected=[P@v for v in pts];L=min(v.x for v in projected);R=max(v.x for v in projected);B=min(v.y for v in projected);T=max(v.y for v in projected)
  cam.location+=cam.matrix_world.to_3x3()@Vector(((L+R)*.5,(B+T)*.5,0))
  cam.data.ortho_scale=max((R-L)/.84,(T-B)/(.81*360/640))
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=28;sc.cycles.use_denoising=False
 sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.filepath='//preview.png'
 if k==61:sc.frame_set(31)
 bpy.context.preferences.filepaths.save_version=0
 sc['description']=source
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/(code+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps({'giay':round(time.monotonic()-t,2),'ram_dinh_mib':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),'blender':bpy.app.version_string,'nguon':source,'kich_thuoc_m':[round(B1[j]-B0[j],2) for j in range(3)]},ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
