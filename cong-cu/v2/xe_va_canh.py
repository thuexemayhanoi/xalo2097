"""V2: chỉ xe và bối cảnh có nguồn tại chỗ. Không dựng shot hay phim."""
import bpy,bmesh,math,json,random,sys,runpy,time,resource,os
from pathlib import Path
from mathutils import Vector,Matrix
RES=Path(__file__).resolve().parents[2]
matapi=runpy.run_path(str(Path(__file__).with_name('vat_lieu.py')))
def make(a):
 start=time.monotonic(); code=a['code']; d=RES/a['dir']; out=d/'v2';out.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(d/(code+'.blend')),load_ui=False); s=bpy.context.scene
 assert s.unit_settings.system=='METRIC'
 original={o.name:(o.type,tuple(sum((list(x) for x in o.matrix_basis),[]))) for o in s.objects}
 rng=random.Random(2097+int(code[-3:]))
 def ink(n,c,rough=.55,metal=0,em=0):
  m=bpy.data.materials.new(code+'_v2_'+n);m.use_nodes=True;B=m.node_tree.nodes.get('Principled BSDF');B.inputs['Base Color'].default_value=(*c,1);B.inputs['Roughness'].default_value=rough;B.inputs['Metallic'].default_value=metal;B.inputs['Emission Color'].default_value=(*c,1);B.inputs['Emission Strength'].default_value=em;return m
 def obj(n,mesh,m,loc,parent=None):
  o=bpy.data.objects.new(code+'_v2_'+n,mesh);s.collection.objects.link(o);o.parent=parent;o.location=loc
  if m:mesh.materials.append(m)
  return o
 def box(n,loc,dims,m,bevel=.014,parent=None):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  bmesh.ops.scale(bm,vec=dims,verts=bm.verts);me=bpy.data.meshes.new(code+'_v2_'+n);bm.to_mesh(me);bm.free()
  o=obj(n,me,m,loc,parent)
  if bevel:
   q=o.modifiers.new('Bo cạnh V2','BEVEL');q.width=bevel;q.segments=2
  return o
 def cyl(n,loc,r,h,m,parent=None,rot=(0,0,0),N=12):
  bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=N,radius1=r,radius2=r,depth=h);me=bpy.data.meshes.new(code+'_v2_'+n);bm.to_mesh(me);bm.free()
  o=obj(n,me,m,loc,parent);o.rotation_euler=rot
  for p in me.polygons:p.use_smooth=len(p.vertices)==4
  return o
 def cable(n,coords,r,m,parent=None):
  d=bpy.data.curves.new(code+'_v2_'+n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;q=d.splines.new('POLY');q.points.add(len(coords)-1)
  for p,x in zip(q.points,coords):p.co=(*x,1)
  return obj(n,d,m,(0,0,0),parent)
 def text(n,w,loc,size,m,parent=None,rot=(math.pi/2,0,0)):
  d=bpy.data.curves.new(code+'_v2_'+n,'FONT');d.body=w;d.size=size;d.align_x='CENTER';d.extrude=.0006
  fp=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
  if fp.is_file():d.font=bpy.data.fonts.load(str(fp),check_existing=True)
  o=obj(n,d,m,loc,parent);o.rotation_euler=rot;return o
 def light(n,t,loc,power,color,where,sharp=.8):
  d=bpy.data.lights.new(code+'_v2_'+n,t);d.energy=power;d.color=color
  if t=='AREA':d.shape='DISK';d.size=sharp
  o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(where)-o.location).to_track_quat('-Z','Y').to_euler()
  return o
 def match_materials(profiles):
  desc=[]
  for m in list(bpy.data.materials):
   if m.name.endswith('_nen') or not m.node_tree:continue
   qual=next((nick for frag,nick in profiles if frag in m.name.lower()),None)
   if qual and matapi['decorate'](m,qual):desc.append(m.name)
  return desc
 def clip(x,a=0,b=1):return min(b,max(a,x))
 gray=ink('thep_xam',(.145,.156,.163),.44,.83)
 rust=ink('gi_khe',(.119,.046,.022),.86,.37)
 black=ink('mat_den',(.022,.024,.027),.72,.10)
 gold=ink('den_vang',(.96,.45,.12),.43,.18,2.18)
 blue=ink('den_lanh',(.10,.36,.61),.40,.19,1.85)
 chalk=ink('chu_kem',(.64,.56,.37),.54,0)
 paths=[];items=[]; notes=[];shape_changes={}
 if code=='MAY-001':
  parent=bpy.data.objects[code+'_than']; mat=match_materials([('mat_den_pha','057'),('son_cam','004'),('thep_va','002'),('go','034'),('kinh','021'),('cao_su','017'),('crom','010'),('thep','001')])
  # Cabin V1 không có lớp kính trong suốt đúng vật lý. Giữ kính tối ở góc trước để không lộ bề mặt giả phía sau.
  for m in bpy.data.materials:
   if m.name.startswith(code) and m.name.endswith('_kinh'):
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Transmission Weight'].default_value=.14
    for sock in b.inputs['Base Color'].links[:]:m.node_tree.links.remove(sock)
    b.inputs['Base Color'].default_value=(.018,.032,.041,1)
    b.inputs['Coat Weight'].default_value=.29

  # Mặt kính vẫn ở chỗ cũ, thêm ron quanh mép và vít ở vùng sửa tay.
  for k in (-1,1):
   cable('ron_cua',[(k*1.105,-2.366,1.81),(k*1.065,-2.25,2.315),(k*1.019,-1.425,2.305),(k*1.037,-1.356,1.80),(k*1.105,-2.366,1.81)],.010,black,parent)
   for y in (-.58,.10,.81,1.52,2.23,2.95):
    for z in (1.39,1.70):
     cyl('bulong_thung',(k*1.214,y,z),.016,.016,gray,parent,(0,math.pi/2,0),6)
  # Dấu mòn tập trung trên bậc và vùng tay chạm, không phủ gỉ toàn xe.
  for n in range(18):
   x=rng.uniform(-.125,.125);y=rng.uniform(-.086,.07)
   q=box('vet_bac',(-1.035+x,-1.09+y,.517),(.012,rng.uniform(.014,.068),.0025),rust,.001,parent);q.rotation_euler.z=rng.uniform(-.18,.18)
  for y in (-2.35,-2.16,-1.96):
   cyl('vet_han_va_cua',(-1.129,y,1.42),.013,.012,gray,parent,(0,math.pi/2,0),9)
  label=box('bang_xuong_doi',(-.03,-2.816,1.288),(.40,.011,.049),black,.006,parent)
  text('so_bo_phan','XƯỞNG 09',(-.03,-2.826,1.281),.030,chalk,parent)
  # Nhóm bánh V1 giữ tên/vị trí. Hai trục lăn là điều khiển không phá lưới cũ.
  wheel_group=bpy.data.objects[code+'_banh']; source=[o for o in tuple(s.objects) if o.parent==wheel_group]
  groups={}
  for x in (-.98,.98):
   for y in (-1.90,1.75):
    ctrl=bpy.data.objects.new(code+'_v2_quay_banh_'+('T' if x<0 else 'P')+('1' if y<0 else '2'),None);s.collection.objects.link(ctrl);ctrl.parent=wheel_group;ctrl.location=(0,y,.48);ctrl.empty_display_type='CIRCLE';ctrl.empty_display_size=.21
    ctrl['huong_xe']='-Y';ctrl['ban_kinh_m']=.475; groups[(x<0,y<0)]=ctrl
  bpy.context.view_layer.update()
  for o in source:
   if o.type!='MESH':continue
   q=groups[(o.location.x<0,o.location.y<0)]
   # matrix_parent_inverse giữ nguyên transform cục bộ lẫn tọa độ thế giới mặc định.
   o.parent=q;o.matrix_parent_inverse=q.matrix_basis.inverted()
  bpy.context.view_layer.update()
  for j,q in enumerate(groups.values()):
   q['goc_mau_do']=0
   q.keyframe_insert('rotation_euler',frame=1,index=0)
   q.rotation_euler.x=math.tau;q.keyframe_insert('rotation_euler',frame=97,index=0)
   for f in q.animation_data.action.fcurves:
    for k in f.keyframe_points:k.interpolation='LINEAR'
  s.frame_set(1)
  items=[o.name for o in groups.values()]
  paths=[((6.4,-8.5,4.2),(0,.1,1.35),39),((-6.4,-8.4,3.55),(0,.35,1.31),39),((-6.2,6.1,3.9),(0,.5,1.34),42),((.35,-9.5,2.9),(0,-1.1,1.28),48)]
  notes=['Thêm ron cửa, dấu mòn bậc trái, chi tiết bu lông và nhãn hư cấu. Nhận diện cabin, đèn và hoa văn sơn nguyên trạng.','4 bộ điều khiển bánh lăn; chưa làm clip quay asset và chưa có QA độc lập.']
 elif code=='CANH-001':
  mat=match_materials([('san','031'),('gach','030'),('go','034'),('ton','013'),('thep','002')])
  for x in (-5.60,5.60):
   for y in (-6.3,-1.9,2.4,7.3):
    box('cot_tuong',(x,y,2.08),(.18,.24,4.16),gray,.016)
    box('ban_ma_cot',(x,y,.08),(.29,.34,.16),rust,.016)
  for y in (-5.8,-1.3,3.2,6.7):
   cable('day_thiet_bi',[(-5.67,y,3.66),(-3.94,y-.22,3.55),(-2.24,y-.03,3.56),(-.34,y+.02,3.68)],.013,black)
  for x,y in [(-4.9,3.12),(-4.3,3.44),(4.90,-2.7),(4.60,-2.3)]:
   q=cyl('thung_dau',(x,y,.434),.267,.867,rust,N=22)
   for z in (.21,.64,.845):cyl('dai_thung',(x,y,z),.279,.032,gray,N=22)
  for x in (-1.32,1.32):
   box('vien_ham',(x,0,.025),(.084,6.01,.073),gray,.014)
  for n in range(5):box('bac_ham',(0,2.9-n*.24,-.14-n*.24),(1.15,.23,.103),gray,.013)
  for x in (-.65,.65):cable('tay_vi_nam',[ (x,2.98,-.05),(x,2.98,.78),(x,1.79,-.16)],.025,gray)
  for x in (-2.05,2.43):
   for y in (-2.65,1.4,5.15):
    box('nguon_den_cong_nghiep',(x,y,4.065),(1.01,.115,.06),gold,.016)
  # Hai dải rọi từ khe mái; đạo cụ và đèn thật nằm đúng cụm, không đổi kích thước gara.
  for x,y in [(-2.60,.70),(3.13,2.75)]:
   roof=min([o for o in s.objects if 'mai_ton' in o.name],key=lambda o:abs(o.location.x-x))
   hole=box('dao_cat_khe_ton',(x,y,4.4),(.24,.90,.33),None,0);hole.hide_render=True;hole.display_type='WIRE'
   md=roof.modifiers.new('Khe tôn V2','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=hole
   light('roi_qua_khe','AREA',(x,y,4.77),185,(.47,.66,.94),(x*.52,y-.8,.60),.55)
  for o in s.objects:
   if o.name.startswith(code) and o.type=='LIGHT' and not o.name.startswith(code+'_v2'):
    o.data.energy*=.34
  light('den_ban','AREA',(-3.93,.73,2.98),160,(1,.62,.34),(-4.5,.92,.94),1.15)
  light('khe_cua','AREA',(2.22,7.01,.75),90,(.36,.62,1.0),(1.32,-1,.36),1.2)
  paths=[((4.54,-7.76,2.55),(-.93,3.78,1.58),28),((-4.49,-4.35,2.15),(.8,4.51,1.25),29),((3.93,5.1,2.55),(0,-2.2,1.05),27)]
  notes=['Gara giữ mặt bằng V1 12×18 m. Thêm khe tôn, nguồn sáng cửa, vị trí bậc hầm, lan can và dấu dầu tại bàn.','Có ba mức sáng và ba góc xem thử tĩnh; không dựng cảnh phim.']
 elif code=='CANH-004':
  mat=match_materials([('san','031'),('thep','002'),('gach','030')])
  districts={}
  for name,scale in [('Tây',.91),('Đông',1.0),('Trung tâm',.75)]:
   q=bpy.data.collections.new(code+'_v2_Quan_'+name);s.collection.children.link(q);districts[name]=q;q['he_so_sang']=scale
  for o in list(s.objects):
   if 'cua_so' in o.name:
    sign='Đông' if o.location.x>0 else 'Tây'
    cl=districts[sign]
    for old in tuple(o.users_collection):old.objects.unlink(o)
    cl.objects.link(o)
   if o.type=='LIGHT':o.data.energy*=.46
  # Các khu nhà xa thêm riêng, không can thiệp mô-đun đã đánh mã V1.
  fac=[ink('be_tong_'+str(i),c,.78,.06) for i,c in enumerate([(.086,.102,.111),(.116,.118,.113),(.084,.077,.066),(.053,.061,.068)])]
  vs={gold:([],[]),blue:([],[])}
  for i in range(34):
   row=i//8;x=(i%8-3.5)*9.2+rng.uniform(-2.3,2);y=30+row*10.0+rng.uniform(0,3.15);h=rng.uniform(7,23)+row*2.0
   if abs(x)<6 and row==0:h+=8
   width=rng.uniform(4.2,7.35);dep=rng.uniform(4.8,7.13)
   box('nha_vien', (x,y,h/2), (width,dep,h),fac[i%len(fac)],.04)
   box('tum_nha', (x+.5,y,h+.75), (width*.50,dep*.67,1.5),black,.041)
   front=y-dep/2-.014
   for z in range(2,int(h),2):
    for col in (-1.5,-.5,.5,1.5):
     if rng.random()<.42:continue
     m=gold if (i+z)%5 in (0,1) else blue
     v,f=vs[m];j=len(v);xx=x+col*width*.21
     v.extend([(xx-.38,front,z-.22),(xx+.38,front,z-.22),(xx+.38,front,z+.22),(xx-.38,front,z+.22)]);f.append((j,j+1,j+2,j+3))
  for m,(v,f) in vs.items():
   D=bpy.data.meshes.new(code+'_v2_luoi_den');D.from_pydata(v,[],f);D.update();o=obj('cum_den_ngoai_o',D,m,(0,0,0))
   for cl in tuple(o.users_collection):cl.objects.unlink(o)
   districts['Trung tâm'].objects.link(o)
  for x in (-4.5,4.5):
   for y in (-17,-7,3,13):
    cyl('cot_den',(x,y,2.1),.070,4.2,gray,N=10)
    box('can_den',(x*.88,y,4.21),(1.09,.086,.079),gray,.015)
    box('mat_den_duong',(x*.79,y,4.17),(.37,.24,.11),gold,.015)
    if y in (-17,-7):light('hat_mat_duong','AREA',(x*.79,y,4.15),95,(1.0,.57,.26),(x*.62,y,.1),.52)
  box('nen_do_thi',(0,41,-.36),(128,97,.36),fac[2],.018)
  if s.world and s.world.use_nodes:
   B=s.world.node_tree.nodes['Background'];B.inputs[0].default_value=(.081,.14,.24,1);B.inputs[1].default_value=.50
  paths=[((24,-33,20),(0,32,9.0),29),((2.1,-27,4),(0,18,6.9),30),((-25,-11,13),(-1,42,12),29)]
  notes=['Giữ mô-đun V1, thêm skyline nhiều lớp; đèn phân nhóm Tây/Đông/Trung tâm và có ô bật tắt từng quận.','Có ba mức sáng cho toàn cảnh; không dựng phim.']
 else:raise ValueError(code)
 assert all(original[k]==(bpy.data.objects[k].type,tuple(sum((list(x) for x in bpy.data.objects[k].matrix_basis),[]))) for k in original)
 primary=s.camera
 views=[]
 for k,(loc,target,lens) in enumerate(paths):
  ca=bpy.data.cameras.new(code+'_v2_cam'+str(k+1));o=bpy.data.objects.new(ca.name,ca);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();ca.lens=lens;ca.clip_end=500;views.append(o)
 if code.startswith('CANH-'):
  # Ba mức được lưu thành điều khiển scene trên tập đèn mới/cũ.
  s['Muc_sang_V2']=1.0
  ui=s.id_properties_ui('Muc_sang_V2');ui.update(min=.15,max=1.65,description='Gợi ý: 0.42 tối, 1.0 hỗn hợp, 1.30 sáng')
  for o in s.objects:
   if o.type!='LIGHT':continue
   d=o.data;power=d.energy
   if not power:continue
   f=d.driver_add('energy');dr=f.driver;v=dr.variables.new();v.name='muc';v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path='["Muc_sang_V2"]';dr.expression=f'{power}*muc'
  r=bpy.data.curves.new(code+'_v2_guong_duong_may','CURVE');r.dimensions='3D';q=r.splines.new('BEZIER');q.bezier_points.add(2)
  for k,p in enumerate(q.bezier_points):p.co=paths[k][0];p.handle_left_type='AUTO';p.handle_right_type='AUTO'
  o=bpy.data.objects.new(r.name,r);s.collection.objects.link(o);o.hide_render=True
 s.camera=views[0];s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=bool(int(os.getenv('XALO_DENOISE','0')));s.cycles.adaptive_threshold=.07
 s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='AgX'
 bpy.context.preferences.filepaths.save_version=0;s.render.filepath='//preview.png';bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
 metrics=[]
 for j,o in enumerate(views):
  s.camera=o;s.render.filepath=str(out/('preview.png' if j==0 else f'goc-{j+1:02}.png'));begin=time.monotonic()
  bpy.ops.render.render(write_still=True);metrics.append(round(time.monotonic()-begin,3))
 dg=bpy.context.evaluated_depsgraph_get();tri=0
 for o in s.objects:
  if o.type in ('MESH','CURVE','FONT') and not o.hide_render:
   e=o.evaluated_get(dg);m=e.to_mesh()
   if m:m.calc_loop_triangles();tri+=len(m.loop_triangles);e.to_mesh_clear()
 if code=='MAY-001':assert tri<=150000,tri
 (out/'status.json').write_text(json.dumps(dict(ma=code,cap='V2',trang_thai='Chờ QA độc lập',nguon=a['source'],giay_phep='Hình học và shader bổ sung tự dựng, giữ giấy phép tài sản gốc.',phien_ban=bpy.app.version_string,anh=[640,360],tam_giac=tri,render_tung_goc_giay=metrics,rss_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),tong_giay=round(time.monotonic()-start,3),dieu_khien=items,vat_lieu=mat,ghi_chu=notes,oidn=bool(s.cycles.use_denoising)),ensure_ascii=False,indent=2)+'\n')
 print('V2_REVIEW',code,tri,metrics,flush=True)
if __name__=='__main__':
 req=set(sys.argv[sys.argv.index('--')+1:])
 matdata=json.loads((RES/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']
 for a in matdata:
  if a['code'] in req:make(a)
