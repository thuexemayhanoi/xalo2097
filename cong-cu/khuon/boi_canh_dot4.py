"""Các bối cảnh chiếu phim V1 đợt 4. Tạo hình hư cấu, không có cơ chế thật."""
from pathlib import Path
from mathutils import Matrix,Vector
from math import pi,sin,cos
import bpy,random,time,resource,json,sys
ROOT=Path(__file__).resolve().parents[2]
def build(c,d):
 t0=time.monotonic();k=int(c[-3:]);d=Path(d);d.mkdir(parents=True,exist_ok=True)
 rng=random.Random(20970400+k)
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
 snow=material('tuyet',(.655,.756,.835),.86,weather=(.39,.53,.63))
 dirty=material('tuyet_nen',(.31,.448,.54),.89,weather=(.49,.55,.56))
 ice=material('bang_xanh',(.17,.351,.49),.29,.16,weather=(.36,.58,.69))
 glass=material('bang_trong',(.29,.55,.68),.19,.12,weather=(.15,.39,.49))
 glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.43
 rough=material('da_mui',(.153,.192,.225),.84,weather=(.27,.32,.356))
 pale=material('trang_loc',(.65,.734,.776),.57,.29)
 lamps=material('sang_kem',(.92,.595,.301),.33,.1,2.4)
 def terrain(n,x,y,w,l,h,mat=snow):
  vs=[(x,y,.012)]
  for i in range(10):
   a=i*pi/5;rad=rng.uniform(.79,1.09);vs.append((x+w*cos(a)*rad,y+l*sin(a)*rad,.012))
  for i in range(10):
   a=i*pi/5;vs.append((x+.52*w*cos(a),y+.62*l*sin(a),h*(.40+.15*cos(a*3)+.14*sin(a*2))))
  vs.append((x+w*.10,y-l*.11,h))
  faces=[]
  for j in range(10):
   a=1+j;b=1+(j+1)%10;u=a+10;v=b+10
   faces.extend([(0,b,a),(a,b,v,u),(u,v,21)])
  me=bpy.data.meshes.new(c+'_'+n);me.from_pydata(vs,[],faces);me.update()
  for f in me.polygons:f.use_smooth=True
  o=use(bpy.data.objects.new(me.name,me),n,mat)
  mod=o.modifiers.new('noi khoi dia hinh','SUBSURF');mod.levels=1;mod.render_levels=2
  return o
 def rib(a,b,t,m=dark):
  a,b=Vector(a),Vector(b); o=box('diem_gian',(a+b)/2,(t,t,(b-a).length),m,min(.023,t*.1));o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
 def industrial(n,x,y,w,l,h,cols=4,top=pale):
  box(n,(x,y,h*.5),(w,l,h),top,.08)
  box('mai_xuong',(x,y,h+.18),(w*1.05,l*1.08,.36),rough,.04)
  for i in range(cols):
   xx=x-w*.39+(i+.5)*w*.79/cols
   for j in range(max(1,int(h/2.5))):
    z=(j+.5)*h/max(1,int(h/2.5))
    box('o_den',(xx,y-l*.505,z),(.59*w/cols,.12,min(.84,h*.30)),lamps if (i+j)%3!=0 else black,.036)
 def marker(x,y,z=.16,ang=0):
  a=box('moc_ty_le_xe',(x,y,z+.53),(2.12,4.1,1.03),rust,.18,ang)
  box('mui_moc_ty_le',(x,y+.27,z+1.32),(1.84,1.70,.66),dark,.13,ang)
  for sx in (-1,1):cyl('banh_moc',(x+sx*1.1,y-.41,z+.37),.37,.29,black,'X')
 def icecracks(x,y,r,z):
  for j in range(8):
   a=j*pi/4+.25*rng.random();p=[(x,y,z)]
   for q in range(1,7):
    w=(q*.161)*r; a+=rng.uniform(-.17,.19);p.append((x+w*cos(a),y+w*sin(a),z+.012*sin(q)))
   line('duong_bang_ran',p,.041 if r<9 else .073,dark)
   if j%2==0:
    a+=.64;p=p[2:4];end=p[-1];line('nhanh_bang',p+[(end[0]+r*.17*cos(a),end[1]+r*.19*sin(a),z+.018)],.029,dark)
 backdrop=lambda name,W,L:box(name,(0,0,.145),(W,L,.29),snow,.046)
 if k==10:
  backdrop('nen_tang_bang',84,59)
  from_glb('xa_lo_tren_cao.glb','mat_xa_lo',(0,0,.38),(13.2,59,.18),ice,'flat')
  for y in range(-28,30,3):box('duong_phan_lan',(0,y,.48),(.12,1.58,.05),dirty,.006)
  for y in (-22,-10,2,14,24):
   x=6.5 if y%3 else -6.5
   rib((x,y,.22),(x+(3.6 if y==-10 else .50),y+.88,(.86 if y==-10 else 5.1)),.22,worn)
   box('den_duong',(x+.45,y+.81,4.94 if y!=-10 else .91),(.45,.61,.16),amber,.036)
  for x,y in ((-4,-11),(2,-3),(-2,16),(5,23)):marker(x,y,.48,.08*(y%4))
  for j in range(12):terrain('bo_tuyet',(-1)**j*(7+rng.random()*13),rng.uniform(-26,28),rng.uniform(2,6),rng.uniform(2,7),rng.uniform(.3,2.8))
  for j in range(7):terrain('highway_silhouette',-26+j*8,22+rng.uniform(0,5),7,11,rng.uniform(4,12),rough)
  camera=(35,-54,30);target=(0,0,.9);span=66;power=4
  source='Tái dùng mặt xa lộ từ xa_lo_tren_cao.glb; xe mẫu, cột đèn và tuyết tạo riêng.'
 elif k==12:
  backdrop('nen_dong_bang',124,88)
  from_glb('bien_bang.glb','pham_vi_bang',(3,-2,.34),(103,68,.23),ice,'flat')
  for i in range(21):
   x=rng.uniform(-53,53);y=rng.uniform(-40,36)
   terrain('dao_tuyet',x,y,rng.uniform(2,10),rng.uniform(2,6),rng.uniform(.11,1.07),snow)
  for j in range(5):
   x=16+j*5.7;y=25+j*.86
   industrial('nha_kinh_xa',x,y,4.75,6.2,2.95,3,glass)
   for u in (-1,0,1):rib((x+u*1.6,y-3.22,.30),(x+u*1.6,y-3.22,2.96),.13,worn)
  marker(-22,-12,.54,.16)
  for j in range(8):terrain('phia_xa_mo',-51+j*14,37+rng.random()*2,12,17,rng.uniform(2,10),dirty)
  camera=(24,-85,27);target=(0,0,1.4);span=112;power=5
  source='Tái dùng bề mặt của bien_bang.glb, thêm nhà kính, đảo tuyết và xe làm mốc kích cỡ.'
 elif k==14:
  backdrop('nen_ho',85,66)
  from_glb('dap_thuy_dien.glb','vo_dap',(0,19,6.0),(67,9,11.6),rough)
  box('ho_kinh',(0,-7,.42),(58,37,.51),glass,.165)
  for j in range(5):icecracks(-22+j*10.7,-12+rng.uniform(-2,6),4.2+rng.random()*4,.685)
  box('than_dap_phia_ho',(0,17.7,4.15),(65.8,5.5,8.12),gray,.26)
  for j in range(9):
   x=-28+j*7
   box('tru_dap',(x,14.1,4.35),(1.15,1.0,8.07),gray,.11)
   box('den_dap',(x,13.54,8.5),(.73,.11,.54),lamps,.06)
  for j in range(9):terrain('dai_bo',(-1)**j*(31+rng.random()*5),-21+(j//2)*7.8,5,7,2+rng.random()*3)
  marker(22,5,.68)
  camera=(31,-61,38);target=(0,0,3.32);span=76;power=4.4
  source='Tái dùng khối đập nội bộ dap_thuy_dien.glb; hồ băng và đường rạn là bề mặt hư cấu.'
 elif k==15:
  box('san_xuong',(0,0,.135),(56,45,.27),gray,.06)
  from_glb('tau_trong_u_kho.glb','vo_tau_dang_do',(1,3.8,1.54),(9.0,23,2.58),worn)
  vs=[];faces=[]
  stations=[(-18,.45,-.18),(-15,2.44,.28),(-10,4.70,.53),(-5,5.89,.62),(1,6.34,.68),(7,6.35,.62),(13,4.97,.46),(18,3.1,.30)]
  for y,w,h in stations:
   for u in (-1,-.86,-.6,0,.6,.86,1):
    vs.append((1+u*w,y,1.15+abs(u)**2.2*4.58+h))
  for i in range(len(stations)-1):
   for j in range(6):a0=i*7+j;faces.append((a0,a0+1,a0+8,a0+7))
  me=bpy.data.meshes.new(c+'_song_vo_tau');me.from_pydata(vs,[],faces);me.update()
  for f in me.polygons:f.use_smooth=True
  shell0=use(bpy.data.objects.new(me.name,me),'song_vo_tau',rust)
  solid=shell0.modifiers.new('vo thep re','SOLIDIFY');solid.thickness=.22
  for y,w,h in stations[1:-1]:
   line('suon_tau_hien',[(1+u*w*.94,y-.016,1.15+abs(u)**2.2*4.58+h+.17) for u in (-1,-.83,-.63,-.40,-.18,0,.18,.40,.63,.83,1)],.096,steel if 'steel' in locals() else worn)
  from_glb('gian_giao.glb','gian_giao_chinh',(-8,4,6.17),(3.6,20,11.9),rust)
  for x in (-24,23):
   box('tuong_xuong',(x,2,6.8),(.38,38,13.2),rough,.16)
   for y in range(-16,22,5):
    box('cot_khung',(x*.96,y,6.5),(.54,.72,12.7),worn,.06)
    box('cua_kinh_con_lai',(x*.986,y,8.85),(.13,2.42,.93),glass,.035)
  industrial('vach_xuong_phia_sau',-1,18.4,46,4.3,10.4,8)
  for y in (-4,4,12,18):
   rib((-24,y,12.2),(23,y,13.6),.57,rust)
  for y in (-10,-2,6,14):
   for x in (-11,12):box('den_mai',(x,y,11.85),(1.15,2.55,.21),lamps,.06)
  marker(-11,-8,.30,.08);marker(12,-7,.3,-.03)
  camera=(23,-46,27);target=(0,.5,4.3);span=56;power=3.6
  source='Tái dùng thân tàu và giàn giáo nội bộ. Xưởng cũ, cửa kính và khung mẫu tự dựng, cắt mái cho ảnh V1.'
 elif k==16:
  backdrop('nen_thi_tran',101,81)
  from_glb('pho_nha_thap.glb','nha_mau_01',(-13,-13,2.1),(4,5.7,3.8),dirty)
  for j in range(60):
   a=i=(j%15)*pi*2/15;rr=12+(j//15)*8.4
   x=rr*cos(a+.026*(j//15));y=.75*rr*sin(a+.026*(j//15))
   industrial('nha_thi_tran',x,y,2.4+.15*(j%3),3.17,2.4+.24*(j%5),2,dirty if j%3==0 else snow)
   if j%15==3:rib((x,y,.38),(x*.83,y*.83,.65),.145,rust)
  for i,zz in enumerate((1.23,3.02,4.79)):cyl('lo_trung_tam',(0,0,zz),3.3-i*.4,1.68,rust)
  for x in (-2,0,2):box('cua_lo',(x,-3.32,1.08),(1.28,.16,.74),amber,.11)
  cyl('ong_xuong',(0,.20,6.23),.73,3.10,worn)
  for a in (0,.95,2.08,3.22,4.15,5.26):line('tuyen_ong_noi',[(3*cos(a),3*sin(a),1.31),(6*cos(a),6*sin(a),1.31),(11*cos(a),11*sin(a),.63),(16*cos(a),16*sin(a),.63)],.19,rust)
  marker(-6,-8,.285)
  camera=(34,-66,39);target=(0,0,2.23);span=92;power=4.6
  source='Lấy một khối nhà từ pho_nha_thap.glb và đặt 60 nhà tự dựng quanh lò bối cảnh cùng đường ống minh họa.'
 elif k==17:
  backdrop('nen_xuong_leu',55,45)
  from_glb('gian_giao.glb','gian_cau_tinh',(-13,3,5.92),(4.3,10.1,11.3),worn)
  cloth=material('bat_son',( .284,.352,.344),.96,weather=(.145,.193,.236))
  # Separate canopy and hem, leaving the warm interior visible.
  for q in range(6):
   y=-2.5+2*q
   through=[(-7,y,4.1),(-4.2,y,6.85),(0,y,7.30),(4.2,y,6.85),(7,y,4.1)]
   for a,b in zip(through,through[1:]):rib(a,b,.14,cloth)
   for x in (-7,7):rib((x,y,.30),(x,y,4.10),.16,worn)
   for si in (-1,1):
    o=box('phien_bat',(si*3.52,y+.92,5.74),(7.39,1.94,.107),cloth,.036)
    o.rotation_euler.y=si*.406
  for y in (-.2,4.4,8.5):
   box('ban_nguoi',(-4.8,y,.89),(1.55,2.16,1.14),rust,.11)
   box('den_cong_truong',(-4.9,y,3.80),(.30,.81,.26),lamps,.056)
  rib((-13,4,9.93),(-2,2,10.1),.36,worn)
  line('day_cau_treo',[(-2,2,10.1),(-2,2,7.5)],.034,dark)
  marker(1.1,-7,.31);marker(10,-5,.31)
  industrial('bau_xuong_duoi_leu',12,13,12,5,4,6,gray)
  camera=(18,-40,19);target=(0,2,3.1);span=49;power=3.55
  source='Tái dùng giàn giáo từ gian_giao.glb; bố trí lại bàn nguội, đèn và mô-típ gara theo scene.py nội bộ.'
 elif k==18:
  backdrop('nen_pho_bang',128,88)
  from_glb('pho_cao_tang.glb','cao_oc_loi',(-20,16,15.47),(17,13,30),rough,'tower')
  for j in range(7):
   for i in range(3):
    x=(j-3)*13.2;y=-11+i*18.4; h=8.0+((j*7+i*8)%15)*1.75
    if j==3:continue
    industrial('nha_duoi_bang',x,y,8.2,8.9,h,4,dirty if i==0 else rough)
  for j in range(12):
   x=-56+j*10.1; y=33+rng.random()*6
   terrain('vach_bang_phia_sau',x,y,14,20,45+rng.random()*17,glass)
  for j in range(13):
   x=-52+j*8.5; o=terrain('mui_bang_tha',x,35,8,6,13,glass)
   o.rotation_euler.x=pi;o.location.y=70;o.location.z=52
  roof=box('tran_bang_200m',(0,14,200.4),(125,88,.75),glass,.25);roof.hide_render=True
  for j in range(8):box('den_dai_lo',(1.8,-40+j*8,.30),(.33,2.07,.05),amber,.03)
  marker(-1.85,-17,.30)
  camera=(42,-87,37);target=(0,7,18);span=111;power=5.1
  source='Dùng một khối cao tầng từ pho_cao_tang.glb, dãy phố và vòm băng tự bố trí. Trần đủ cao 200 m nằm ngoài khung, ảnh V1 lấy cắt cảnh qua vách.'
 else:
  backdrop('san_hang_khoang',95,94)
  for j,x in enumerate(range(-52,53,11)):
   terrain('vach_hang',x,38+rng.random()*4,15,14,33+rng.random()*9,ice)
  cap=box('tran_hang_200m',(0,13,200.2),(93,78,.4),glass,.17);cap.hide_render=True
  cols=col('khoang_mau_phien_ban'); proto=[]
  shell=cyl('khoang_trang_xanh',(0,0,1.32),.68,2.50,pale);proto.append(shell)
  win=box('mat_kinh_quang',(0,-.67,1.40),(.96,.10,1.45),blue,.13);proto.append(win)
  ghost=box('dang_sinh_vat_toi',(0,-.737,1.18),(.42,.045,.93),dark,.097,angle=.18);proto.append(ghost)
  glow=box('chan_khoang',(0,0,.16),(1.41,1.40,.29),lamps,.09);proto.append(glow)
  # use one off-scene collection for every shell instance.
  s.collection.children.unlink(cols)
  for ob in proto:
   for qq in tuple(ob.users_collection):qq.objects.unlink(ob)
   cols.objects.link(ob);ob.parent=None
  for j in range(37):
   for i in range(31):
    if i in (12,13,14,15):continue
    q=bpy.data.objects.new(c+'_khoang_lap',None);model.objects.link(q);q.parent=anchor
    q.location=((i-15)*2.31,-33+j*1.98,.29);q.instance_type='COLLECTION';q.instance_collection=cols
  for v in (-1,1):
   for y in range(-29,32,7):box('chan_den_loi_di',(v*5.0,y,.54),(.33,.52,.45),amber,.07)
  marker(3,-11,.34)
  for x in (-8.3,8.3):
   for j in range(4):
    y=-29+4*j
    o=cyl('mau_gan',(x,y,2.48),1.10,4.35,pale)
    box('mat_kinh_khoang_gan',(x,y-1.06,2.39),(1.63,.14,2.43),blue,.19)
    box('bong_ben_trong',(x,y-1.15,2.25),(.63,.048,1.30),dark,.17)
    cyl('de_den_gan',(x,y, .42),1.22,.24,lamps)
  camera=(22,-61,20);target=(-1,0,3.4);span=79;power=4.6
  source='Khoang mẫu vật nguyên bản: 999 khoang dùng chung lưới, cắt khung từ cửa vào. Trần cách nền 200 m không nằm trong ảnh thử.'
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
