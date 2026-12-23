"""Các bối cảnh chiếu phim V1 đợt 6. Tạo hình hư cấu, không có cơ chế thật."""
from pathlib import Path
from mathutils import Matrix,Vector
from math import pi,sin,cos
import bpy,random,time,resource,json,sys
ROOT=Path(__file__).resolve().parents[2]
def build(c,d):
 t0=time.monotonic();k=int(c[-3:]);d=Path(d);d.mkdir(parents=True,exist_ok=True)
 rng=random.Random(20970600+k)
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
 water=material('nuoc_trieu',(.036,.178,.225),.26,.22,weather=(.044,.250,.267))
 glaze=material('kinh_tau',(.083,.212,.234),.25,.23,weather=(.129,.351,.370))
 foam=material('nhu_trieu',(.48,.66,.609),.57,glow=.16)
 moss=material('canh_xanh',(.100,.230,.122),.88,weather=(.231,.322,.139))
 sand=material('da_bai_bun',(.242,.183,.123),.87,weather=(.108,.113,.092))
 pale=material('voi_trang',(.56,.61,.63),.68,.14)
 leaf=material('tan_xanh_sang',(.074,.414,.35),.50,glow=1.45)
 lit=material('den_da_cam',(.83,.406,.146),.42,glow=1.7)
 cloud=material('nen_bien_manh',(.14,.216,.239),.84)
 def pad(x,y,h=.2,mt=gray):return box('nen',(0,0,h/2),(x,y,h),mt,.031)
 def rib(a,b,t,m=dark):
  a,b=Vector(a),Vector(b);o=box('khung',(a+b)/2,(t,t,(b-a).length),m,min(.021,t*.06));o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
 def pmod(n,p,d,mt):
  q=box(n,p,d,mt,0)
  return q
 def sphere(n,p,sc,mt):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=p);o=use(bpy.context.object,n,mt);o.scale=sc
  for poly in o.data.polygons:poly.use_smooth=True
  return o
 def wave(n,p,wh,amp,mt,mode=0):
  p=Vector(p); W,L=wh;nX=38;nY=31; vertices=[];faces=[]
  for j in range(nY):
   y=(j/(nY-1)-.5)*L
   for i in range(nX):
    x=(i/(nX-1)-.5)*W
    d=amp*(.48*sin(x*.103+.18*y+sin(y*.121))+.24*sin(x*.16-y*.11)+.16*cos(y*.21+x*.06))
    vertices.append((p.x+x,p.y+y,p.z+d))
  for j in range(nY-1):
   for i in range(nX-1):
    q=j*nX+i;faces.append((q,q+1,q+nX+1,q+nX))
  me=bpy.data.meshes.new(c+'_'+n);me.from_pydata(vertices,[],faces);me.update()
  for pp in me.polygons:pp.use_smooth=True
  o=use(bpy.data.objects.new(me.name,me),n,mt);o.modifiers.new('bo_da_man','SUBSURF').levels=1
  if mode:
   o.shape_key_add(name='Mặt phẳng gốc')
   sh=o.shape_key_add(name='Nhịp nước điện ảnh')
   for v in sh.data:
    x,y,z=v.co;v.co.z+=amp*.45*sin(x*.102+.11*y+.46)
   for f,val in ((1,0),(27,1.0),(53,0)):
    sh.value=val;sh.keyframe_insert('value',frame=f)
  return o
 def car(x,y,h=.29,z=0):
  o=box('xe_nho',(x,y,h+.6),(1.99,4.11,1.19),rust,.11,z)
  box('kinh_moc_xe',(x,y+.24,h+1.24),(1.79,1.67,.57),black,.047,z)
 def lowhouse(n,x,y,w,l,h,mat0=gray,ambient=amber):
  box(n,(x,y,.24+h/2),(w,l,h),mat0,.071)
  box('mai_nha',(x,y,.31+h),(w*1.06,l*1.09,.24),worn,.047)
  for j in range(max(2,int(w/1.95))):
   xx=x-w*.37+j*w*.74/max(1,int(w/1.95)-1)
   for i in range(max(1,int(h/2.65))):box('o_sang',(xx,y-l*.506,.7+(1+i)*(.65 if h<2.8 else 1.65)),(.43,.12,.61),ambient,.032)
 if k==26:
  pad(139,85,.28,water);pmod('cau_cang',(0,-13,.63),(113,22,1.26),gray)
  from_glb('tau_hang.glb','tau_hang_hu_cau',(-20,13,3.31),(32,8.5,5.64),rust)
  from_glb('xa_lan.glb','xa_lan_gara',(25,12,1.85),(21,7.9,3.28),worn)
  from_glb('tau_nghien_cuu.glb','tau_khao_sat',(41,25,2.47),(16.2,6.2,4.32),pale)
  for j,x in enumerate((-46,-24,2,26,48)):
   pmod('than_can_truc',(x,-2.27,7.21),(2.2,2.26,13.44),rust)
   rib((x,-3,13.4),(x+2.8,9.3,16.3),.79,worn)
   line('cap_gara',[(x+2.8,9.3,16.3),(x+2.85,9.36,11.2),(x+2.73,9.20,7.12)],.073,dark)
   lowhouse('xuong_ngoai_troi',x,-18,13.3,8.28,4.6,steel_blue if 'steel_blue' in locals() else gray)
  for j in range(14):pmod('moc_mep_cang',(-51+j*7.65,-1.74,1.54),(.49,.50,.44),amber)
  car(13,-16,1.27)
  target=(0,2,4.60);camera=(38,-94,51);span=130;power=6.2
  source='Ba tàu GLB cùng repo, cầu cảng, cẩu phim và khu hàn bằng khối tự dựng.'
 elif k==27:
  pad(140,75,.28,sand)
  from_glb('cau_can.glb','nhiep_rai_cau',(0,.65,2.94),(89,6.8,5.19),gray)
  from_glb('duong_sat_tren_cao.glb','doan_ray_noi_bo',(-56,.65,2.97),(23.0,6.51,5.31),worn)
  for sg in (-1,1):
   y=.65+sg*1.08
   for i,j in enumerate([(-60,-26),(-25,4),(8,25),(28,62)]):
    pmod('ray_tach',((j[0]+j[1])/2,y,5.61),(j[1]-j[0],.136,.193),alloy if 'alloy' in locals() else worn)
  for x in range(-61,61,2):
   if -1<x<10 or 24<x<30:continue
   pmod('ta_vet',(x,.65,5.475),(.45,3.93,.202),wood)
  wave('bien_canh_cau',(0,19,.57),(135,35),.19,water)
  for j in range(9):sphere('da_bien',(-57+j*14.12,17+.80*sin(j),.47),(4.1,2.1,.46),sand)
  car(16,-12)
  for i,(x,l) in enumerate(((-49,23),(-15,22),(17,15),(43,25))):
   box('nhiep_do_ray_tinh',(x,.65,4.98),(l,4.06,.48),dark,.021)
   for si in (-1,1):
    for xx in (x-l*.31,x+l*.31):pmod('tru_ke_cau_ven_bien',(xx,.65+si*1.39,2.66),(.88,.91,4.87),gray)
  for j in range(7):pmod('den_ray_dau_doan',(-24+j*8.57,-1.48,5.76),(.28,.25,.13),amber)
  target=(0,8,2.63);camera=(38,-61,68);span=134;power=6.12
  source='Ray và cầu ghép mô-đun từ cau_can.glb, duong_sat_tren_cao.glb; hình khe đứt tĩnh, không mô phỏng phá hủy.'
 elif k==29:
  pad(80,60,.25,sand)
  for j in range(45):
   x=-35+(j%9)*8.42+rng.uniform(-1.14,1.14);y=-25+(j//9)*11.88+rng.uniform(-.91,.91)
   h=4.0+rng.random()*13.48
   pmod('dau_khung_thep',(x,y,h*.50),(1.7,.67,h),worn)
   if j%3==0:rib((x,y,.48),(x+2.76,y+.56,h*.79),.21,rust)
   q= pmod('than_cay_moc',(x+.18,y+.47,.21+h*.46),(.39,.32,h*.89),wood)
   t=(x+.31,y+.68,h*.94)
   for i in range(3):sphere('tan_reu', (t[0]+.72*(i-1),t[1]+.19*i,t[2]+1.67*cos(i*.6)),(1.47,.92,1.56),moss)
  for j in range(12):
   x=9.83*sin((j-1)*.48);y=-27+j*4.31
   pmod('loi_rung', (x,y,.263),(4.92,4.62,.048),gray);pmod('moc_duong_sang',(x+2.35,y,.362),(.20,.51,.10),amber)
  car(-5,-8)
  target=(0,0,4.27);camera=(28,-63,33);span=90;power=3.97
  source='Rừng thép hư cấu với các cột có cây/đất bám và lối đi luân phiên.'
 elif k==30:
  pad(41,26,.24,worn)
  from_glb('tau_cao_toc.glb','mat_san_tau_noi_bo',(0,.74,.55),(5.26,28.14,.35),gray,'flat')
  for y in (-7.1,7.11):
   pmod('san_toa',(0,y,.542),(6.08,12.78,.35),black)
   for side in (-1,1):
    x=side*2.98
    for j in range(6):
     yy=y-5.43+j*2.17
     pmod('khung_cua_so',(x,yy,2.12),(.16,1.60,1.27),glaze)
     pmod('khe_den_toa',(x*.98,yy,3.05),(.11,1.78,.13),lit)
    if side==-1:pmod('vach_tau_ngoai',(x,y,1.33),(.13,12.6,1.66),gray)
   for j in range(5):
    for x in (-1.93,-.99,.99,1.93):
     yy=y-4.51+j*2.12
     box('ghe_noi_that',(x,yy,1.04),(.62,.62,.47),worn,.056)
     box('tuong_tua',(x,yy+.22,1.49),(.65,.17,.62),wood,.040)
  box('buong_lai',(0,13.7,1.95),(5.27,2.27,2.64),gray,.18)
  box('bang_lai_sang',(0,12.52,1.43),(3.93,.45,.38),blue,.057)
  for i in range(18):
   o=pmod('vet_canh_cua_so',(-3.19,-15+i*1.68,1.91+i%3*.3),(.036,.46,.13),amber)
   for f,y in ((1,-15+i*1.68),(24,-25.70+i*1.86),(49,-33.6+i*2.21)):
    o.location.y=y;o.keyframe_insert('location',frame=f)
  s.frame_end=49;s.frame_set(1)
  for x in (-2.93,2.93):
   rr=pmod('duong_dai_cua_so',(x,0,2.81),(.135,26.91,.149),dark)
   for zz in (.94,1.89):pmod('khe_noi_giua_toa',(x,0,zz),(.15,1.71,.173),worn)
  for k0 in range(3):pmod('mep_cua_chia_toa',(0,-.18,.75+k0*.58),(1.88,.098,.19),amber if k0==1 else dark)
  box('ngoai_canh_chieu_kinh',(-3.34,4.5,1.86),(.22,26.9,.92),glaze,.041)
  target=(0,1,1.47);camera=(18,-34,19);span=41.2;power=2.6
  source='Sàn lấy mô-đun GLB nội bộ, hai toa cắt mái và phòng lái; ánh sáng ngoài cửa sổ chạy bằng khung thời gian.'
 elif k==31:
  pad(91,82,.28,cloud)
  mot=bpy.data.objects.new(c+'_goc_nghieng',None);model.objects.link(mot);mot.parent=anchor
  # Parent only this group, keep preview zero anchor independent.
  surf=box('lung_robot_mat_dat',(0,1,3.70),(59,56,7.39),worn,.24);surf.parent=mot
  for y in range(-25,29,4):
   box('lop_lung_ghep',(0,y,7.49),(53.5,3.72,.29),sand if y%3 else moss,.025).parent=mot
  for j in range(17):
   x=-22+(j%6)*8.58;y=-18+(j//6)*13.1
   q=box('chan_leu_tren_lung',(x,y,7.82),(5.9,5.1,.42),wood,.035);q.parent=mot
   for si in (-1,1):
    q=box('mai_leu_di_dong',(x+si*1.44,y,9.48),(3.14,5.14,.15),rust if j%2 else gray,.03,angle=0)
    q.rotation_euler.y=si*.47;q.parent=mot
   q=box('den_gan_leu',(x,y-2.7,8.62),(.53,.106,.38),lit,.033);q.parent=mot
  for f,t in ((1,0),(27,.095),(53,0)):mot.rotation_euler.y=t;mot.keyframe_insert('rotation_euler',frame=f)
  s.frame_end=53;s.frame_set(1)
  car(-35,-23)
  for si in (-1,1):
   for j in range(8):
    y=-22.92+6.52*j;r=2.0+.26*sin(j*.67)
    q=cyl('khop_vo_canh_lung',(si*29.4,y,3.1),r,2.06,dark,'X');q.parent=mot
    q=cyl('nap_vo_canh_lung',(si*30.57,y,3.1),r*.49,.42,rust,'X');q.parent=mot
   q=pmod('vet_tam_giap_day',(si*27.2,-26,3.84),(5.55,5.8,3.91),gray);q.parent=mot
  for x in (-23.,-15.,15.,23.):
   for y in (-20.4,26.1):
    q=pmod('den_vien_robot',(x,y,7.59),(.68,.80,.14),lit);q.parent=mot
  target=(0,1,4.95);camera=(34,-74,44);span=98;power=4.21
  source='Lưng robot tĩnh và cụm lều gắn chung nhóm hoạt cảnh nghiêng, không phải mô phỏng máy.'
 elif k==32:
  pad(46,41,.24,sand)
  box('san_phong_radio',(0,.4,.49),(21,17,.52),gray,.076)
  box('vach_phat_song',(0,8.71,3.04),(21,.33,5.14),gray,.114)
  for x in (-9.9,9.9):
   box('vach_canh',(x,5.18,2.7),(.21,6.58,4.93),worn,.064)
   for j in range(6):
    y=-4+j*.98
    pmod('tu_radio',(x*.73,y,.87),(1.56,.62,1.55),worn)
    pmod('man_tu_radio',(x*.73,y-.34,1.15),(1.13,.11,.40),blue)
  for j in range(6):lowhouse('ban_may_radio',-4.8+j*1.92,5.6,1.49,2.04,1.38,worn,amber)
  for x in (14.8,-15.0):
   for q in range(7):
    z=.72+q*2.53
    rib((x-.81,4.9,z),(x+.68,4.9,z+2.51),.082,worn)
    rib((x+.81,4.9,z),(x-.68,4.9,z+2.51),.082,worn)
   for sx in (-1,1):rib((x+sx*.79,4.9,.24),(x+sx*.54,4.94,18.1),.126,rust)
   pmod('den_anten_hoang_hon',(x,4.84,18.7),(.51,.64,.41),amber)
  light('chieu_hoang_hon_mo',(23,-20,28),44500,(1,.465,.205),20,(0,1,2))
  for y in range(4):pmod('vet_den_radio_nong',(-7.6,5.05+y*.96,1.71),(.91,.31,.095),lit)
  target=(0,3,6.75);camera=(19,-48,27);span=56.5;power=3.2
  source='Trạm phát sóng cũ là phòng máy và ăng-ten tĩnh tạo hình, không phải hệ thống phát thật.'
 elif k==33:
  pad(2500,917,.32,cloud)
  from_glb('dap_thuy_dien.glb','tuong_de_noi_bo',(-422,37,10.50),(1065,28,19.40),gray)
  from_glb('pho_can_ho.glb','cao_oc_noi_bo',(-436,169,51.0),(65,58,100),pale,'tower')
  for i in range(19):
   x=-956+i*109.8
   if i in (10,11,13):continue
   pmod('doan_de_that',(x,18,11.87),(99,41,23.52),worn if i%3 else gray)
  for j in range(68):
   x=-967+j%17*112;y=140+j//17*102;h=30+j*11%94
   pmod('mat_tien_tuong_pho',(x,y,h/2+.29),(48,48,h),pale if j%3 else gray)
   for u in range(3):
    for v in range(3):pmod('den_nha_cang',(x-16+u*16,y-24.1,12+v*h*.22),(8,.84,6),amber)
  wet=wave('nuoc_dang',(0,-151,1.6),(2300,418),.74,water,1)
  for f,z in ((1,0),(19,5.6),(47,8.7)):
   wet.location.z=z;wet.keyframe_insert('location',frame=f)
  s.frame_end=49;s.frame_set(17)
  for i,x in enumerate((-958,-737,-512,-248,-43,218,448,699,918)):
   if i in (4,6):continue
   pmod('den_mep_de',(x,-.28,22.75),(31,5.1,4.2),lit)
   pmod('via_mep_de_thieu',(x,-1.7,7.0),(35,16,13.8),worn)
  target=(0,100,24);camera=(480,-1730,831);span=2490;power=72
  source='Dãy thành phố và tấm đê dùng các khối GLB nội bộ; tuyến đê tạo hình 2 km chưa hoàn tất và nước keyframe.'
 elif k==34:
  pad(84,77,.25,water)
  from_glb('ghenh_da_ven_bien.glb','ghenh_da_goc',(0,5,1.96),(39,35,3.72),sand)
  cyl('chan_thap_hai_dang',(0,4,2.45),4.19,.88,gray)
  o=cyl('tuong_hai_dang',(0,4,12.9),2.84,20.40,pale)
  for zz in (7.75,14.06,20.09):cyl('dai_do_hai_dang',(0,4,zz),2.86,1.18,rust)
  cyl('mat_da_phong_den',(0,4,23.5),3.31,.67,worn)
  cyl('phong_den_sang',(0,4,25.0),2.47,2.5,glaze)
  cyl('den_hai_dang',(0,4,25.1),1.06,1.18,lit)
  cyl('mai_dang',(0,4,26.6),3.13,.59,rust)
  for i in range(60):
   a=i*.36;z=2.11+i*.326;pmod('bac_thang_xoan',(3.43*cos(a),4+3.43*sin(a),z),(.721,.603,.24),worn)
  tubepts=[(3.74*cos(i*.15),4+3.74*sin(i*.15),2.4+i*.131) for i in range(146)]
  line('lan_can_xoan',tubepts,.074,dark)
  for j in range(20):
   a=j*2*pi/20;r=16+rng.random()*7
   sphere('da_dao',(r*cos(a),4+r*sin(a),.80),(2.37+rng.random()*1.3,1.90+rng.random()*1.4,.62),sand)
  target=(0,4,9.8);camera=(25,-53,37);span=66;power=3.6
  source='Đảo gềnh dùng địa hình nội bộ; đèn, cầu thang xoắn, kính và tháp thiết kế riêng.'
 elif k==35:
  pad(164,125,.23,sand)
  from_glb('tau_cau.glb','tau_cau_ho',(28,30,3.6),(22,7.0,6.9),rust)
  from_glb('xa_lan.glb','xa_lan_bun',(1,25,2.01),(21,6.1,3.68),worn)
  from_glb('tau_nghien_cuu.glb','tau_nho_bun',(-31,35,2.77),(21,6.3,5.2),pale)
  q=wave('nuoc_sau_cang',(0,41,1.10),(164,36),.51,water)
  for j in range(299):
   x=-65+j%23*6.05;y=-43+j//23*4.01
   o=pmod('khoi_may_cho',(x,y,.734),(2.5,1.85,1.45),rust if j%7==0 else worn)
  car(-65,-44)
  lit_warm=material('gio_hoang_mo',(.78,.292,.132),.51,0,glow=.87)
  for j in range(9):
   x=-71+j*17.2
   cyl('cot_den_bai_may',(x,-2.67,3.24),.194,6.06,worn)
   pmod('den_xe_bun',(x,-2.91,6.18),(.53,.78,.31),lit_warm)
  light('ra_bun_hoang_hon',(66,-42,43),151000,(1,.42,.19),57,(0,0,.2))
  target=(0,-2,2.39);camera=(39,-106,51);span=165;power=6.45
  source='Cảng bùn, ba khối tàu từ repo và 300 dấu kích cỡ máy bối cảnh.'
 elif k==44:
  pad(123,98,.24,cloud)
  rng2=random.Random(2033097)
  trees=col('cay_anh_canh')
  alien=material('tan_luc_am',(.057,.303,.227),.62,glow=.62,weather=(.089,.429,.306))
  spore=material('hat_sang_ruong',(.17,.59,.369),.49,glow=2.8)
  for i in range(28):
   x=-48+(i%7)*15.13+rng2.uniform(-2.84,2.84);y=-36+(i//7)*23.33+rng2.uniform(-5,5);h=(40.0 if i==14 else 24+rng2.random()*11)
   for j in range(6):
    a=j*pi/3
    line('than_cay_phat_sang',[(x+1.24*cos(a),y+1.24*sin(a),.25),(x+.81*cos(a)+.63*sin(i*.82),y+.82*sin(a),h*.45),(x+1.12*cos(a)-.67*cos(i*.54),y+.98*sin(a),h*.77),(x+.23*cos(a),y+.22*sin(a),h)],.19,pale)
   for j in range(5):
    a=j*pi*.4
    pts=[(x,y,h*.63),(x+3.1*cos(a),y+3.14*sin(a),h*.73),(x+7.4*cos(a),y+7.4*sin(a),h*.83)]
    line('canh_cay_ngoai',pts,.33,pale)
    q=sphere('tan_phat_sang',pts[-1],(2.59+.69*sin(i+j),2.06+.49*cos(i-j),1.70+.37*cos(i*.77+j)),alien);q.rotation_euler.z=.45*sin(j+i*.47)
    off=(pts[-1][0]+.72*cos(a),pts[-1][1]+.88*sin(a),pts[-1][2]-1.22)
    q=sphere('lung_tan_am_sang',off,(2.44,1.59,.56),leaf);q.rotation_euler.z=.45*sin(j+i*.47)
   if i%4==0:
    for j in range(9):
     x1=x+rng2.uniform(-6,6);y1=y+rng2.uniform(-6,6);z=rng2.uniform(4,h)
     o=sphere('bao_tu',(x1,y1,z),(.23,.23,.24),spore)
     for f,q in ((1,0),(22,.57),(51,1.23)):
      o.location.z=z+q;o.keyframe_insert('location',frame=f)
  for j in range(6):car(-17+j*5,-25+j*.71)
  for j in range(5):
   x=-56.9+j*2.41; y=39.1-j*4.47; h=7.4+j*1.13
   pmod('mep_rung_thep_noi_029',(x,y,h*.51),(.98,.86,h),worn)
   rib((x-2.12,y,.52),(x,y,h*.86),.134,rust)
  s.frame_end=51;s.frame_set(15)
  target=(0,4,13.9);camera=(34,-124,61);span=150;power=5.6
  source='Cây trắng cao đến 40 m, tán xanh phát sáng và hạt bào tử minh họa trong bối cảnh hư cấu; cụm mép thép cùng tỷ lệ và vật liệu với CANH-029, chỉ nối cảnh trên timeline.'
 plane=box('san_xam_trung_bay',(0,0,-.105),((5600,5600,.20) if k==33 else (1600,1600,.20)),floor,coll=stage)
 for n,p,e,C,sz in [('chu',(10,-13,20),4500,(1,.77,.58),12),('phu',(-14,-4,12),2400,(.64,.78,1),10),('vien',(3,18,13),3900,(.64,.79,.98),15)]:
  light(n,tuple(a*power for a in p),e*power**2,C,sz*power,target)
 w=bpy.data.worlds.new(c+'_nen');w.use_nodes=True;s.world=w
 w.node_tree.nodes['Background'].inputs[0].default_value=(.23,.27,.31,1);w.node_tree.nodes['Background'].inputs[1].default_value=.38
 ca=bpy.data.cameras.new(c+'_camera');o=use(bpy.data.objects.new(ca.name,ca),'may_anh',coll=stage);s.camera=o
 o.location=camera;ca.type='ORTHO';ca.ortho_scale=span;ca.clip_end=7500;aim(o,target)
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
