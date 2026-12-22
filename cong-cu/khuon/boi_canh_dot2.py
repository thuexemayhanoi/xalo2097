"""Ba cảnh V1 Xá Lộ 2097, có không gian quay, tỷ lệ mét, có thể tái dùng."""
from pathlib import Path
import bpy,json, sys,time,resource,math,random
from mathutils import Vector,Matrix
from math import pi,cos,sin
ROOT=Path(__file__).resolve().parents[2]
def build(code,where):
 start=time.monotonic();k=int(code[-3:]);out=Path(where);out.mkdir(parents=True,exist_ok=True)
 rnd=random.Random(2097000+k)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC'
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 def coll(n):
  c=bpy.data.collections.new(code+'_'+n);s.collection.children.link(c);return c
 arch=coll('scene');lights=coll('light');preview=coll('preview')
 root=bpy.data.objects.new(code+'_root',None);arch.objects.link(root)
 def m(n,c,r=.62,met=.0,glow=0):
  a=bpy.data.materials.new(code+'_'+n);a.diffuse_color=(*c,1);a.use_nodes=True
  p=a.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met
  if glow:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=glow
  return a
 def worn(n,a,b,r=.62,met=0,scale=4):
  mat=m(n,a,r,met);N=mat.node_tree.nodes;L=mat.node_tree.links;q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=3.2;tx=N.new('ShaderNodeTexCoord');L.new(tx.outputs['Generated'],q.inputs['Vector'])
  pal=N.new('ShaderNodeValToRGB');pal.color_ramp.elements[0].position=.36;pal.color_ramp.elements[1].position=.71;pal.color_ramp.elements[0].color=(*a,1);pal.color_ramp.elements[1].color=(*b,1)
  L.new(q.outputs['Fac'],pal.inputs[0]);L.new(pal.outputs[0],N['Principled BSDF'].inputs[0]);return mat
 steel=m('sat_den',(.058,.070,.077),.48,.66);asph=worn('nhua_duong',(.095,.105,.11),(.155,.160,.166),.89,0,14)
 base=worn('be_tong',(.259,.276,.276),(.18,.192,.185),.80,0,7)
 pale=m('son_duong',(.64,.61,.49),.62);cream=m('letter',(.92,.77,.49),.56);blue=m('blue',(.073,.23,.33),.62,.08)
 amber=m('den_vang',(.95,.49,.11),.40,.12,3.3);scrap=worn('sat_cu',(.37,.20,.083),(.16,.10,.055),.68,.39,8)
 def mesh(n,v,f,mat,c=arch,par=True):
  nm=code+'_'+n;me=bpy.data.meshes.new(nm);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(nm,me)
  c.objects.link(ob);me.materials.append(mat)
  if par:ob.parent=root
  return ob
 def box(n,p,d,mat,bevel=0,ang=0):
  dx,dy,dz=(z*.5 for z in d)
  v=[(-dx,-dy,-dz),(-dx,dy,-dz),(dx,dy,-dz),(dx,-dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]
  fs=[(0,1,2,3),(4,5,6,7),(0,3,5,4),(3,2,6,5),(2,1,7,6),(1,0,4,7)]
  o=mesh(n,v,fs,mat);o.location=p;o.rotation_euler.z=ang
  if bevel:q=o.modifiers.new('Chamfer','BEVEL');q.width=bevel;q.segments=1;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 def line(n,pts,r,mat):
  c=bpy.data.curves.new(code+'_'+n,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=0;c.use_fill_caps=True
  q=c.splines.new('POLY');q.points.add(len(pts)-1)
  for a,p in zip(q.points,pts):a.co=(*p,1)
  o=bpy.data.objects.new(c.name,c);arch.objects.link(o);o.parent=root;o.data.materials.append(mat);return o
 def text(n,phrase,p,scale,mat,rot=(0,0,0)):
  c=bpy.data.curves.new(code+'_'+n,'FONT');c.body=phrase;c.align_x='CENTER';c.align_y='CENTER';c.size=scale;c.resolution_u=4
  o=bpy.data.objects.new(c.name,c);arch.objects.link(o);o.parent=root;o.location=p;o.rotation_euler=rot;o.data.materials.append(mat);return o
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 def light(n,typ,p,e,col,span,target=None):
  d=bpy.data.lights.new(code+'_'+n,typ);d.energy=e;d.color=col
  if typ=='AREA':d.size=span
  if typ=='POINT':d.shadow_soft_size=span
  o=bpy.data.objects.new(d.name,d);lights.objects.link(o);o.location=p
  if target:aim(o,target)
  return o
 def glbmesh(filename,pick):
  working=set(s.objects)
  bpy.ops.import_scene.gltf(filepath=str(ROOT/'nguon-co-san/glb'/filename))
  imported=list(set(s.objects)-working)
  assert len(imported)>0
  opts=[o for o in imported if o.type=='MESH' and pick(o)]
  assert opts,filename
  q=sorted(opts,key=lambda o:o.name)[0]; W=q.matrix_world.copy();mine=q.data.copy()
  for o in imported:bpy.data.objects.remove(o,do_unlink=True)
  return mine,W.to_scale()
 src='Hình học và vật liệu thủ tục nguyên bản của dự án.'
 if k==2:
  box('san_kho',(0,.1,-.07),(36,41,.14),asph)
  box('san_thi_nghiem',(0,.10,.01),(22.3,22.9,.04),base)
  colors=[worn('do_thung',(.34,.135,.102),(.15,.073,.05),.62,.40),worn('xanh_thung',(.10,.22,.29),(.052,.115,.12),.58,.44),worn('vang_thung',(.44,.34,.143),(.21,.16,.083),.70,.38)]
  def container(i,x,y,direction):
   # Objects align to the base asset axis; lid corrugation and lock bars are clearly separate.
   co=cos(direction);si=sin(direction)
   def move(xx,yy,z):return(x+xx*co-yy*si,y+xx*si+yy*co,z)
   def part(n,p,d,m,b=0):return box('cont'+str(i)+'_'+n,move(*p),d,m,b,direction)
   part('than',(0,0,1.38),(2.44,6.10,2.70),colors[i],.077)
   for side in (-1,1):
    for j in range(16):part('song_hong',(side*1.237,(j-7.5)*.346,1.37),(.057,.17,2.48),colors[i],.010)
    for w in (-1,1):
     part('goc',(side*1.195,w*2.996,1.38),(.15,.18,2.72),steel,.015)
    part('tay_khoa',(side*.58,-3.085,1.40),(.075,.064,2.17),steel,.011)
    for z in (.45,2.2):part('neo_khoa',(side*.58,-3.116,z),(.21,.064,.12),steel,.014)
   part('cua_khe',(0,-3.065,1.45),(.047,.06,2.34),steel,.007)
   for j in range(15):part('song_noc',(0,(j-7)*.37,2.743),(2.21,.073,.04),colors[i],.007)
   text('so_cont',f'0{i+1}',move(.68,-3.106,2.29),.37,pale,(pi/2,0,direction))
  for i,p in enumerate([(-6.9,3.9,.13),(-2.56,4.35,.0),(5.90,2.9,-.11)]):container(i,*p)
  def fence(a,b):
   a,b=Vector(a),Vector(b);delta=b-a;n=max(2,int(delta.length/2.3))
   for j in range(n+1):
    p=a+delta*j/n;box('tru_luoi',(p.x,p.y,1.19),(.085,.085,2.38),steel,.012)
   for zz in (0.23,2.28):
    line('rail_hang_rao',[(a.x,a.y,zz),(b.x,b.y,zz)],.031,steel)
   u=delta.normalized()
   for dx in range(-6,int(delta.length/.49)+2):
    xx=dx*.49
    for flip in (-1,1):
     # Diagonals clipped to fence endpoints, for visible lightweight mesh.
     pts=[]
     for z in (.31,.70,1.09,1.48,1.87,2.26):
      t=xx+flip*(z-.31)*.93
      if 0<=t<=delta.length:
       p=a+u*t;pts.append((p.x,p.y,z))
     if len(pts)>1:line('soi_luoi_cheo',pts,.011,steel)
  for A,B in [((-11.0,-9.0,0),(-11,10.7,0)),((-11,10.7,0),(11,10.7,0)),((11,10.7,0),(11,-9,0)),((-11,-9,0),(-4,-9,0)),((3,-9,0),(11,-9,0))]:fence(A,B)
  for x in (-3.93,3.06):box('tru_cong',(x,-9,1.60),(.28,.31,3.20),steel,.044)
  for side,x in [(-1,-4),(1,3.0)]:
   a=(x,-9,0);b=(x+side*.56,-6.42,0)
   fence(a,b)
  box('barre_cong',(0,-9,3.02),(7.4,.25,.24),steel,.047)
  text('ten_bai','KHO SỐ 9',(0,-9.153,3.04),.29,cream,(pi/2,0,0))
  box('phong_bao_ve',(8,-5.6,1.29),(2.7,3.18,2.58),base,.070)
  box('cua_kinh',(7.84,-7.215,1.72),(1.68,.065,.78),blue,.05);box('mai_nha',(8,-5.6,2.66),(3.18,3.568,.17),steel,.053)
  for x in [-2.1,2.1]:
   for j in range(7):box('ke_san',(x,-6.8+j*1.26,.041),(.07,.72,.015),pale)
  for x,y in ((-10,9.9),(10,9.9),(10,-9.3),(-10,-9.3)):
   box('tru_chieu_sang',(x,y,2.9),(.14,.14,5.8),steel,.026);box('dau_den',(x,y,5.84),(.82,.44,.17),amber,.039)
  target=(0,0,1.40);pos=(22,-28,18.6);span=34.2;scale=2.5
  src+=' Kho có ba container khác màu, hàng rào lưới, cánh cổng mở, chòi bảo vệ và vạch sân.'
 elif k==6:
  # Use a genuine donor slab and bridge pier, then redesign the width and the deck layout.
  slab,_=glbmesh('xa_lo_tren_cao.glb',lambda o:o.name=='Mesh_0')
  pier,_=glbmesh('cau_can.glb',lambda o:18.9<o.dimensions.z<19.1 and o.dimensions.x<2.0)
  slab.materials.clear();slab.materials.append(asph);pier.materials.clear();pier.materials.append(base)
  def instance(n,me,p,d,angle=0):
   ph=bpy.data.objects.new(code+'_'+n,me);arch.objects.link(ph);ph.parent=root;ph.rotation_euler.z=angle;bpy.context.view_layer.update()
   vb=[Vector(v) for v in ph.bound_box];ctr=sum(vb,Vector())/8
   widths=[max(x[j] for x in vb)-min(x[j] for x in vb) for j in range(3)]
   dd=(d[1],d[0],d[2]) if abs(angle-pi/2)<.001 else d
   ph.scale=[dd[j]/max(widths[j],.0001) for j in range(3)]
   ph.location=p
   bpy.context.view_layer.update()
   # GLB donor meshes may have baked, nonzero mesh origin.
   ph.location-=ph.matrix_world.to_3x3()@ctr
   return ph
  for j in range(10):
   yy=-90+20*j;box('cau_200m_nep',(0,yy,7.55),(77.6,20,1.4),base,.09)
   instance('tam_asphalt_'+str(j),slab,(0,yy,8.351),(77.45,20,.058),pi/2)
   box('dai_phan_cach',(0,yy,8.81),(1.42,20,.91),base,.062)
   for si in (-1,1):box('ray_ben',(si*38.3,yy,8.90),(.34,20,1.1),base,.053)
  for j,y in enumerate((-78,-40,0,40,78)):
   for x in (-33.0,-20,-8,8,20,33):instance('tru_nhom_'+str(j),pier,(x,y,3.39),(1.85,2.31,6.8),0)
  for side in (-1,1):
   for j in range(1,10):
    for f in range(23):
     y=-96+f*8.7
     box('ke_lan',(side*(.84+j*3.65),y,8.40),(.126,4.0,.019),pale)
   for x in (1.02,37.82):box('ke_vien',(side*x,0,8.40),(.116,200,.021),pale)
   for f in range(7):
    y=-83+f*28
    box('tru_den',(side*38.03,y,11.1),(.21,.21,5.45),steel,.04)
    box('can_den',(side*36.64,y,13.85),(2.88,.125,.141),steel,.031)
    box('duc_sang',(side*35.42,y,13.83),(.43,.31,.07),amber,.028)
  for yy in (13.6,23.4):
   box('cau_vuot_xa',(0,yy,15.70),(108,8.6,1.0),base,.095)
   for xx in (-49,49):box('tru_cau_vuot',(xx,yy,7.8),(2.46,3.15,15.7),base,.065)
   for side in (-1,1):box('ray_cau_vuot',(0,yy+side*4.16,16.58),(107.8,.32,.86),steel,.036)
  for side in (-1,1):
   xx=side*40.9; yy=-45.6
   box('loi_thoat_ben',(xx,yy,8.4),(4.8,10.0,.59),base,.049)
   for j in range(22): box('bac_loi_thoat',(xx,yy-6.2-j*.35,8.35-j*.355),(3.80,.39,.35),base,.025)
   x0=xx-side*.84
   box('bang_loi_thoat',(x0,yy-3,10.62),(1.77,.17,.62),blue,.048)
   text('loi_thoat','LỐI THOÁT',(x0,yy-3.10,10.62),.232,cream,(pi/2,0,0))
  box('san_xa_lo',(0,0,-1),(155,212,2),base)
  text('ma_tuyen','XA LỘ 2097',(0,-81,9.01),2.38,cream)
  target=(0,2,6);pos=(112,-174,133);span=218;scale=14
  src='Giữ tấm mặt từ xa_lo_tren_cao.glb và trụ từ cau_can.glb của cùng repo. Bố cục gốc mới 20 làn có vạch, cầu vượt và lối thoát; Y dài đúng 200 m.'
  root['module_repeat_y_m']=200;root['lane_count_each_way']=10
 elif k==13:
  # Arc-length geometry: one 400 m curve, interior width 12.6 m.
  R=205
  def coord(v,u,z=0):
   a=u/R;return (R*(1-cos(a))+v*cos(a),-(R-v)*sin(a),z)
  def rectangular_piece(n,u,v,d,mat,bevel=.0):
   p=coord(v,u,d[2]);return box(n,p,(d[0],d[1],d[2]*2 if len(d)==3 else .1),mat,bevel,u/R)
  def shell(n,outline,mat):
   v=[];Nt=len(outline);N=100
   for i in range(N+1):
    for x,z in outline:v.append(coord(x,4*i,z))
   f=[(i*Nt+j,(i+1)*Nt+j,(i+1)*Nt+j+1,i*Nt+j+1) for i in range(N) for j in range(Nt-1)]
   o=mesh(n,v,f,mat)
   for f in o.data.polygons:f.use_smooth=True
   return o
  shell('nen_cong_400m',[(-6.50,0),(6.50,0)],asph)
  def arch_shell(rad,delta):
   n=24
   pts=[(-rad,0),(-rad,2.0)]
   pts.extend((rad*cos(pi-i*pi/n),2.0+rad*.76*sin(pi-i*pi/n)+delta) for i in range(1,n))
   pts.extend(((rad,2.0),(rad,0)))
   return pts
  shell('vo_ham_trong',arch_shell(6.50,0),base)
  shell('vo_ham_ngoai',list(reversed(arch_shell(6.85,.21))),base)
  shell('nep_duoi_trai',[(-6.56,.10),(-6.23,.10),(-6.23,.31),(-6.56,.31)],steel)
  shell('nep_duoi_phai',[(6.56,.10),(6.23,.10),(6.23,.31),(6.56,.31)],steel)
  for ii,u in enumerate(range(6,396,9)):
   ang=u/R
   for side in (-1,1):
    pp=coord(side*5.89,u,2.82);box('op_den_ham',pp,(.16,1.48,.29),steel,.061,ang)
    pp=coord(side*5.76,u,2.82);box('thanh_den_ham',pp,(.12,1.25,.11),amber,.035,ang)
    if ii<12:light('den_noi_that','POINT',coord(side*4.8,u,2.74),94,(1,.68,.31),.63)
   off=coord(.14,u,.006);box('ke_giua',off,(.094,4.8,.022),pale,0,ang)
  for f,u in enumerate(range(10,381,20)):
   for side in (-1,1):
    pp=coord(side*5.91,u,1.23);box('khoang_cua_phong',pp,(.34,2.55,2.43),blue,.093,u/R)
    pp=coord(side*5.71,u+.15,1.57);box('kinh_cua_phong',pp,(.071,1.5,.6),amber if f%3!=1 else steel,.035,u/R)
    pp=coord(side*5.65,u+.4,2.40);box('cong_phong',pp,(.21,1.41,.16),scrap,.035,u/R)
    if u<55:
     p=coord(side*5.657,u,2.41);text('so_phong',f'K{f+1:02d}',p,.212,cream,(pi/2,0,side*pi/2+u/R))
  # Reception counter built visually around salvaged vehicle-door shapes.
  box('mat_quay',(-3.2,-13.15,1.25),(4.15,1.23,.16),scrap,.088,ang=.07)
  box('thung_quay',(-3.20,-13.24,.54),(3.94,1.18,1.07),steel,.065,ang=.07)
  for j,xc in enumerate((-4.64,-3.34,-2.11)):
   box('cua_xe_thu_hoi',(xc,-12.602,.73),(1.16,.13,.98),blue if j%2 else scrap,.16,ang=.07)
   box('kinh_tren_mat_cua',(xc,-12.523,.93),(.86,.082,.35),steel,.056,ang=.07)
   box('tay_nam_quay',(xc+.32,-12.462,.65),(.21,.063,.047),pale,.022)
  box('bang_le_tan',(-3.18,-14.22,3.21),(3.59,.32,.66),steel,.095)
  text('le_tan','LỄ TÂN',(-3.18,-14.045,3.22),.40,cream,(pi/2,0,pi))
  for j in range(4):
   x=-3.60+j*.51;box('moc_chia_khoa',(x,-14.38,1.70),(.28,.21,.45),scrap,.05)
  light('bo_sung_le_tan','AREA',(-3.22,-10.49,3.65),425,(1,.70,.36),3.2,(-3.21,-13.12,1.25))
  light('anh_lanh_cua_ham','AREA',(1.3,-3.50,4.60),610,(.61,.76,1),4.2,(0,-18,1))
  cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));preview.objects.link(cam);s.camera=cam
  cam.location=(3.55,-6.57,2.48);cam.data.lens=18.6;cam.data.clip_end=500;aim(cam,(-1.32,-26.0,2.30))
  src='Hầm cong 400 m theo chiều dài cung, tách vỏ trong/ngoài, có cửa nhiều khoang, đèn vàng và quầy lễ tân mô phỏng bằng cửa xe phế liệu.'
  root['arc_length_m']=400;root['radius_m']=R;root['interior_width_m']=13
 if k!=13:
  c=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));preview.objects.link(c);s.camera=c
  c.location=pos;c.data.type='ORTHO';c.data.ortho_scale=span;c.data.clip_end=800;aim(c,target)
  for i,(p,e,col,size) in enumerate([((10,-14,17),3200,(1,.82,.64),9),((-10,-2,10),1800,(.65,.81,1),8),((6,14,15),2800,(.82,.95,1),7)]):
   light('studio_'+str(i),'AREA',Vector(p)*scale,e*scale**2,col,size*scale,target)
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;s.world=w
 b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.26,.29,.34,1);b.inputs[1].default_value=.38 if k!=13 else .05
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=(52 if k==13 else 32);s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=3
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-start,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,nguon=src),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
