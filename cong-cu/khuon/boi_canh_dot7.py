"""Các bối cảnh chiếu phim V1 đợt 7. Tạo hình hư cấu, không có cơ chế thật."""
from pathlib import Path
from mathutils import Matrix,Vector
from math import pi,sin,cos
import bpy,random,time,resource,json,sys
ROOT=Path(__file__).resolve().parents[2]
def build(c,d):
 t0=time.monotonic();k=int(c[-3:]);d=Path(d);d.mkdir(parents=True,exist_ok=True)
 rng=random.Random(20970700+k)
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
 ash=material('cat_tro',(.234,.255,.27),.89,weather=(.136,.135,.148))
 tide=material('trieu_xam',(.046,.137,.152),.33,.32,weather=(.125,.224,.232))
 lace=material('bot_trieu',(.51,.66,.627),.64,glow=.1)
 kiln=material('da_nui_lua',(.094,.118,.153),.91,weather=(.164,.187,.199))
 glass=material('khoi_kinh_xam',(.095,.25,.33),.30,.55)
 def phase_mesh(n,rows,cols,point,mt):
  V=[point(i/(cols-1),j/(rows-1)) for j in range(rows) for i in range(cols)]
  F=[(j*cols+i,j*cols+i+1,(j+1)*cols+i+1,(j+1)*cols+i) for j in range(rows-1) for i in range(cols-1)]
  m=bpy.data.meshes.new(c+'_'+n);m.from_pydata(V,[],F);m.update()
  for p in m.polygons:p.use_smooth=True
  return use(bpy.data.objects.new(m.name,m),n,mt)
 def beam(p,q,w,mt):
  p,q=Vector(p),Vector(q);b=box('khung_tho',(p+q)/2,(w,w,(q-p).length),mt,min(.025,w*.1));b.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler();return b
 def orb(n,p,d,mt):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=p)
  o=use(bpy.context.object,n,mt);o.scale=d
  for f in o.data.polygons:f.use_smooth=True
  return o
 if k==36:
  def shore(x):return 8.5+2.6*sin(.089*x)+.8*cos(.233*x)
  def drag(x):return -7+4.06*sin(.061*x-.44)
  def sand(u,v):
   x=(u-.5)*118.;y=-42+v*(shore(x)+.37+42.)
   z=.37-.23*v+.5*sin(v*pi)**1.7+.072*cos(x*.36+y*.303)
   z-=.32/(1+((y-drag(x))/.67)**4)
   return (x,y,z)
  phase_mesh('mat_cat_dau_ve',67,97,sand,ash)
  sea=phase_mesh('song_nho',42,65,lambda u,v:((u-.5)*118.,shore((u-.5)*118.)+v*28,.17+.083*sin(v*106+3*u)*v+.086*sin(v*39+12*u)*v),tide)
  for j in range(4):
   line('lien_bot_mong',[(x,shore(x)+.76+2.76*j+.432*sin(x*.26+j*.64),.242+.047*j) for x in range(-59,60)],.086+j*.012,lace)
  for si in (-1,1):
   line('vet_keo_khoang',[(x,drag(x)+si*.66,.77+.08*sin(x*.36+drag(x)*.303)) for x in range(-42,27)],.068+.012*(si>0),dark)
  for i,(x,y,z) in enumerate(((-43,5.9,1.7),(-29,6.3,1.09),(29,4.2,1.72),(44,6.2,1.45))):
   if i==0:from_glb('ghenh_da_ven_bien.glb','ghenh_phi_thieu', (x,y,z),(12.89,5.17,3.4),kiln,'major',.7)
   else:orb('da_bao_xam',(x,y,1.47-i*.14),(5.5-i*.62,3.1-i*.42,1.44-i*.14),kiln)
  box('be_cat_bai',(0,-12,.035),(119,62,.07),ash)
  target=(0,-1,.3);camera=(34,-75,45);span=111;power=5.7
  source='Đã đổi góc, bố cục và chất liệu GLB ghềnh đá của dự án; thêm mặt cát lõm, sóng vẽ và vệt kéo khoang nguyên bản.'
 elif k==37:
  box('nen_da_xam',(0,0,.16),(94,64,.32),ash,.065)
  d0=from_glb('gian_giao.glb','khung_gian_giao_phim',(-4.68,7,2.15),(3.1,5.36,3.4),worn,'tower',.08)
  for x in (-4.36,3.93):
   for y0 in (3.8,10.9):
    beam((x,y0,1.53),(x,y0,8.66),.17,worn)
   for z in (2.43,4.48,6.53,8.58):
    beam((x,3.8,z),(x,10.9,z),.17,worn)
    if z<8.:beam((x,4,z),(x,10.75,z+2.04),.141,rust)
  for z in (4.48,8.58):
   box('loi_di_gian_giao_phim',(0,10.90,z),(8.68,1.15,.22),gray,.043)
  for i in range(6):
   box('lan_can_trang_tri',(-4.0+i*1.56,11.32,8.95),(.098,.104,.72),worn,.026)
  box('san_dien_anh',(0,8,1.01),(15.8,15.2,1.55),gray,.07)
  for x in (-6.2,6.2):
   for y in (2.39,14.1):
    beam((x,y,1),(x,y,8.2),.272,worn)
    beam((x,y,2),(x,-.15 if y<5 else 15.0,7.49),.21,rust)
   line('duong_lan_can',[(x,-1.67,2.32),(x,4.2,2.32),(x,13,2.32)],.082,ochre if 'ochre' in locals() else rust)
  for j in range(8):
   angle=j*pi/4; x=23*cos(angle);y=14*sin(angle)-2
   box('than_chim_en_dang_dau',(x,y,1.1),(2.06,5.08,1.51),rust if j%3==1 else worn,.16,angle)
   box('mui_kinh_doi_xe',(x,y,2.02),(1.84,1.79,.66),glass,.089,angle)
  label('bien_hu_cau','2097',(-7.8,1.08,3.6),1.1,amber)
  target=(0,4,2.61);camera=(38,-61,38);span=96;power=4.9
  source='Giàn giáo GLB nội bộ tái bố cục với bệ trưng bày và xe hậu cần hư cấu. Chỉ bối cảnh trang trí, không mô tả bộ phận phóng.'
 elif k==38:
  box('be_mo_mien_mat_trang',(0,0,.24),(156,76,.48),ash)
  from_glb('dia_hinh_nui_da.glb','nui_da_xam',(-27,11,6.2),(50,43,12.35),kiln,'major',0)
  from_glb('nui_ngam.glb','gom_khoi_da_phia_hang',(25,23,7.23),(62,39,13.81),kiln,'major',.14)
  for i in range(16):
   th=i*pi/15
   p=(37+12.3*cos(th),-4.18+.7*sin(th),2.53+11.5*sin(th))
   orb('vat_da_cua_hang',p,(2.4,4.0,2.45),kiln)
  void=material('khoang_toi_hang',(.012,.021,.034),.91)
  vb=[(24.84,-3.47,.478),(49.16,-3.47,.478)]
  vb.extend((37+12.17*cos(j*pi/24),-3.47,2.17+12.20*sin(j*pi/24)) for j in range(25))
  vm=bpy.data.meshes.new(c+'_khoang_toi_cua_hang');vm.from_pydata(vb,[],[tuple(range(len(vb)))]);vm.update()
  use(bpy.data.objects.new(vm.name,vm),'khoang_toi_cua_hang',void)
  # Store the exact route length separately; the visible vignette is only a camera-scale extract.
  route=line('lo_trinh_tham_chieu', [(-450000,0,0),(450000,0,0)],.03,dark,stage)
  route.hide_render=True;route.hide_viewport=True;route['chieu_dai_m']=900000.0
  long=box('loi_vao_hang',(29,-17,.304),(9.27,39,.22),dark,.05,.23)
  for j in range(10):
   y=-32+j*3.61;x=25+.175*(32+y)
   for xx in (x-3.85,x+3.85):
    cyl('tru_den_loi_hang',(xx,y,.93),.058,1.35,worn)
    box('den_loi_hang',(xx,y,1.62),(.23,.24,.11),amber,.024)
  target=(15,0,3.4);camera=(39,-91,56);span=145;power=7.
  source='Hai lưới đá GLB nội bộ tái tạo thành địa hình và cửa hang dung nham. Tuyến 900 km để tham chiếu, preview lấy đoạn cuối với đèn đường.'
 elif k==39:
  box('de_boi_canh_quy_dao',(0,0,.075),(90,90,.15),black)
  ocean=material('bien_quy_dao',(.044,.132,.265),.55,.12,weather=(.021,.10,.246))
  mx=ocean.node_tree; shader=mx.nodes['Principled BSDF']
  noise=mx.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.9;noise.inputs['Detail'].default_value=4
  ramp=mx.nodes.new('ShaderNodeValToRGB')
  for ix,(pos,color) in enumerate(((.49,(.030,.126,.28,1)),(.538,(.205,.263,.141,1)))):
   ramp.color_ramp.elements[ix].position=pos;ramp.color_ramp.elements[ix].color=color
  cl=ramp.color_ramp.elements.new(.68);cl.color=(.83,.875,.889,1)
  mx.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);mx.links.new(ramp.outputs['Color'],shader.inputs['Base Color']);mx.links.new(ramp.outputs['Color'],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=.12
  orb('dia_cau_chinh',(0,16,25.6),(24,24,24),ocean)
  orb('mat_troi',(26,36,36),(2.9,2.9,2.9),material('mat_troi',(.9,.64,.23),.64,glow=3.2))
  for j in range(166):
   x=rng.uniform(-56,56);y=37+rng.uniform(1,7);z=rng.uniform(2,54)
   q=orb('bui_sao',(x,y,z),(.04+(.03 if j%9==0 else 0),.055,.055),amber if j%9==0 else material('sao',(.41,.51,.61),.51,glow=1.4)) if j<8 else box('bui_sao_thua',(x,y,z),(.105,.105,.105),blue)
  l=bpy.data.lights.new(c+'_nang_thang','SUN');l.energy=1.75;l.color=(1,.88,.72);l.angle=.016
  u=use(bpy.data.objects.new(l.name,l),l.name,coll=stage);u.rotation_euler=(Vector((0,15,24))-Vector((26,36,36))).to_track_quat('-Z','Y').to_euler()
  target=(0,14,25);camera=(9,-71,36);span=95;power=.5
  source='Quả địa cầu, mặt trời và bụi sao tạo bằng shader thủ tục, không ảnh ngoài; nguồn nắng hướng cố định.'
 elif k==40:
  box('san_lop_xuong',(0,0,.094),(33.2,39,.188),gray,.05)
  box('tuong_hat_sang',(0,18.95,4.2),(33.1,.33,8.1),gray,.032)
  box('tuong_day',(16.30,6.1,3.64),(.31,24.7,7.1),gray,.042)
  box('bang_den',(0,18.68,4.76),(11.2,.144,3.8),black,.112)
  label('chu_bang','XƯỞNG HỌC NGHỀ',(0,18.56,5.64),.55,amber)
  for y in (14.71,11.98):
   for j in range(5):
    x=-11.4+j*5.73
    if y<13:box('ban_tho_mau',(x,y,.97),(3.5,1.45,.161),wood,.09)
    for sx in (-1,1):box('chan_ban',(x+sx*1.32,y,.49),(.09,1.28,.81),worn,.025)
  from_garage(['CANH-001_ban','CANH-001_ke','CANH-001_den'],[
   ((0,14.71,1.06),(3.5,1.45,.18),wood,'ban_goc_lop'),((4.89,18.25,2.26),(3.2,1.0,.13),worn,'ke_goc_lop'),((0,14.71,4.8),(2.34,.41,.19),amber,'den_goc_lop')
  ])
  seat=box('cho_ngoi_001',(-14.32,-16.29,.43),(.87,.63,.122),wood,.036)
  back=box('lung_ghe_001',(-14.32,-16.52,.76),(.87,.12,.57),worn,.046)
  leg=box('chan_ghe_001',(-14.32,-16.29,.22),(.68,.48,.42),dark,.043)
  for j in range(10):
   for i in range(20):
    if i==0 and j==0:continue
    x=-14.32+i*1.46+(.64 if i>=10 else 0);y=-16.29+j*2.82
    duplicate(seat,'cho_ngoi_%03d'%(1+j*20+i),(x,y,.43))
    duplicate(back,'lung_ghe_%03d'%(1+j*20+i),(x,y-.23,.76))
    duplicate(leg,'chan_ghe_%03d'%(1+j*20+i),(x,y,.22))
  for i in range(7):
   x=-13.2+i*4.4
   box('den_treo_xuong',(x,13.5,6.95),(2.31,.28,.14),amber,.046)
  target=(0,.68,2.16);camera=(22,-49,32);span=47;power=4.2
  source='Tái bố cục bàn, kệ và đèn V1 CANH-001 đã Đạt (canh1.blend nội bộ lỗi header trên Blender 4.3), bố trí 200 ghế thực có ID, bảng đen và dãy bàn thợ trong cảnh.'
 elif k==41:
  box('dong_bang_4000m',(0,0,1.1),(4000,2360,2.2),ash)
  from_glb('dia_hinh_sa_mac.glb','doi_cat_xa_noi_bo',(-490,975,24),(1490,617,44),kiln,'major',.14)
  coord=[(-2000+ix*40,-1180+iy*23.6,2.23) for iy in range(100) for ix in range(100)]
  md=bpy.data.meshes.new(c+'_luoi_10000_o');md.from_pydata(coord,[],[]);md.update()
  grid=use(bpy.data.objects.new(md.name,md),'o_hien_thi_dong_bang',dark)
  grid['so_o']=10000;grid['moi_o_den_pha']=100;grid['tong_den_thiet_ke']=1000000;grid['proxy']='Preview shows representative light cells, not one million instantiated vehicle props.'
  for j in range(25):
   for i in range(36):
    x=-1880+i*107.+rng.uniform(-8,8);y=-1110+j*88+rng.uniform(-11,11)
    if abs(x-.27*y-115)<36:continue
    box('diem_den_preview',(x,y,3.7),(9+2*cos(i),5.2,5.8),amber if i%7 else blue)
  line('duong_nhin_vao_khe', [(-490,-1180,3.0),(-160,-280,4.8),(130,210,4.8),(360,1180,4.8)],.75,gray)
  target=(0,0,19);camera=(1050,-2200,1200);span=4390;power=73
  source='Địa hình 4 km: lưới chia 10.000 ô × 100 đèn, preview đại diện từng nhóm. Dùng địa hình cát nội bộ, không mô tả chiến thuật, vị trí hay vũ khí.'
 elif k==42:
  box('nen_thanh_pho_trang',(0,0,.41),(140,121,.82),kiln,.081)
  box('duong_xom_mo',(0,0,.9),(8.12,114,.18),dark,.041)
  for si in (-1,1):
   for j in range(7):
    y=-49+j*15.9
    x=si*(24.1+6.4*sin(.43*j))
    r=8.4+2.4*cos(j+si)
    N=34; M=13;h=6.2+1.3*sin(j)
    zz=[]
    for g in range(M):
     phi=.01+g*(pi*.5-.01)/(M-1)
     for kk in range(N):
      ang=kk*2*pi/N;zz.append((x+r*sin(phi)*cos(ang),y+.88*r*sin(phi)*sin(ang),1.3+h*cos(phi)))
    face=[(g*N+i,g*N+(i+1)%N,(g+1)*N+(i+1)%N,(g+1)*N+i) for g in range(M-1) for i in range(N)]
    shell=bpy.data.meshes.new(c+'_vom_ghep_vo_mo');shell.from_pydata(zz,[],face);shell.update()
    for q in shell.polygons:q.use_smooth=True
    shape=use(bpy.data.objects.new(shell.name,shell),'vom_ghep_vo_mo',glass)
    for ang in (0,pi/3,2*pi/3):
     line('gan_vom_tho',[(x+r*cos(ang)*cos(jj*pi/24),y+.88*r*sin(ang)*cos(jj*pi/24),1.3+(6.25+1.25*sin(j))*sin(jj*pi/24)) for jj in range(25)],.078,worn)
    box('de_vo_mo',(x,y,1.19),(1.52*r,1.12*r,.84),worn,.079)
    box('cua_sang_xom',(x,y-r*.752,2.3),(.89,.33,1.69),amber,.084)
    xx=si*4.32;cyl('cot_den_mo',(xx,y,1.93),.09,2.35,worn)
    box('den_duong_mo',(xx,y,3.14),(.44,.51,.27),amber,.052)
  orb('trai_dat_tren_troi',(-28,40,28),(9.1,9.1,9.1),material('dia_cau_sang',(.09,.20,.42),.68,glow=.46,weather=(.10,.32,.255)))
  target=(0,4,7.8);camera=(13,-126,38);span=157;power=4.8
  source='Vòm hình khối ghép kiểu khu mỏ hư cấu, bố cục đường và đèn tự tạo, địa cầu trên nền trời không ảnh ngoài.'
 plane=box('san_xam_trung_bay',(0,0,-.105),(4600,4600,.2) if k==41 else (1600,1600,.20),floor,coll=stage)
 for n,p,e,C,sz in [('chu',(10,-13,20),4500,(1,.77,.58),12),('phu',(-14,-4,12),2400,(.64,.78,1),10),('vien',(3,18,13),3900,(.64,.79,.98),15)]:
  light(n,tuple(a*power for a in p),e*power**2,C,sz*power,target)
 w=bpy.data.worlds.new(c+'_nen');w.use_nodes=True;s.world=w
 w.node_tree.nodes['Background'].inputs[0].default_value=(.23,.27,.31,1);w.node_tree.nodes['Background'].inputs[1].default_value=.38
 ca=bpy.data.cameras.new(c+'_camera');o=use(bpy.data.objects.new(ca.name,ca),'may_anh',coll=stage);s.camera=o
 o.location=camera;ca.type='ORTHO';ca.ortho_scale=span;ca.clip_end=14000;aim(o,target)
 if k in (39,42):
  plane.hide_render=True
  w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.016,.033,1)
  w.node_tree.nodes['Background'].inputs[1].default_value=.19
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
