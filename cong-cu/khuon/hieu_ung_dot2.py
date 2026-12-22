"""V1 hiệu ứng trình diễn nguyên bản. Render CPU; keyframe tạo hình, không có cơ chế thật."""
from pathlib import Path
import sys,random,time,resource,math,json
from math import pi,sin,cos
from mathutils import Vector
import bpy
def build(code,where):
 t=time.monotonic();out=Path(where);out.mkdir(parents=True,exist_ok=True);k=int(code[-3:]);rng=random.Random(2097000+k)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 s.frame_start=1;s.frame_end=240 if k==7 else 120;s.render.fps=24
 def coll(n):
  c=bpy.data.collections.new(code+'_'+n);s.collection.children.link(c);return c
 effects=coll('effect');stage=coll('preview');extra=effects
 def use(o,n,m=None,c=None):
  o.name=code+'_'+n
  for d in tuple(o.users_collection):d.objects.unlink(o)
  (c or extra).objects.link(o)
  if m:o.data.materials.append(m)
  return o
 def mat(n,c,r=.62,metal=0,emit=0,trans=0):
  m=bpy.data.materials.new(code+'_'+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF']
  p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
  p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit;p.inputs['Transmission Weight'].default_value=trans
  return m
 black=mat('co_cau_gia',(.047,.058,.065),.66,.57);steel=mat('kim_loai_thu',(.263,.293,.303),.52,.62)
 ground=mat('nen_thu',(.13,.145,.152),.85)
 def fog(n,c,density,scale=3.7,stretch=1,glow=False):
  m=bpy.data.materials.new(code+'_'+n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.remove(N['Principled BSDF'])
  v=N.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(*c,1);v.inputs['Anisotropy'].default_value=.12
  tex=N.new('ShaderNodeTexCoord');r=N.new('ShaderNodeVectorMath');r.operation='DISTANCE';r.inputs[1].default_value=(.5,.5,.5);L.new(tex.outputs['Generated'],r.inputs[0])
  fall=N.new('ShaderNodeMapRange');fall.inputs['From Min'].default_value=.08;fall.inputs['From Max'].default_value=.49;fall.inputs['To Min'].default_value=1;fall.inputs['To Max'].default_value=0
  L.new(r.outputs['Value'],fall.inputs[0]);p=N.new('ShaderNodeTexNoise');p.inputs['Scale'].default_value=scale;p.inputs['Detail'].default_value=2.8;L.new(tex.outputs['Generated'],p.inputs[0])
  amp=N.new('ShaderNodeMath');amp.operation='MULTIPLY';amp.inputs[1].default_value=density;L.new(p.outputs['Fac'],amp.inputs[0])
  mix=N.new('ShaderNodeMath');mix.operation='MULTIPLY';L.new(fall.outputs[0],mix.inputs[0]);L.new(amp.outputs[0],mix.inputs[1]);L.new(mix.outputs[0],v.inputs['Density'])
  if glow:
   v.inputs['Emission Color'].default_value=(*c,1);g=N.new('ShaderNodeMath');g.operation='MULTIPLY';g.inputs[1].default_value=.7;L.new(mix.outputs[0],g.inputs[0]);L.new(g.outputs[0],v.inputs['Emission Strength'])
  L.new(v.outputs[0],N['Material Output'].inputs['Volume']);return m
 def block(n,x,d,m,c=None):
  bpy.ops.mesh.primitive_cube_add(size=2,location=x);o=use(bpy.context.object,n,m,c);o.scale=d;return o
 def ball(n,x,d,m,c=None,steps=16):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=steps,ring_count=10,location=x);o=use(bpy.context.object,n,m,c);o.scale=d
  for f in o.data.polygons:f.use_smooth=True
  return o
 def cylinder(n,p,r,h,m,c=None,axis='Z',N=24):
  rot=(0,pi/2,0) if axis=='X' else ((pi/2,0,0) if axis=='Y' else (0,0,0))
  bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=h,location=p,rotation=rot)
  return use(bpy.context.object,n,m,c)
 def ring(n,p,rad,width,m,c=None,axis='Z'):
  pts=[(p[0]+rad*cos(i*pi/24),p[1]+rad*sin(i*pi/24),p[2]) if axis=='Z' else (p[0]+rad*cos(i*pi/24),p[1],p[2]+rad*sin(i*pi/24)) for i in range(48)]
  q=bpy.data.curves.new(code+'_'+n,'CURVE');q.bevel_depth=width;q.bevel_resolution=1;q.dimensions='3D'
  pl=q.splines.new('POLY');pl.points.add(len(pts)-1)
  for f,x in zip(pl.points,pts):f.co=(*x,1)
  pl.use_cyclic_u=True;o=bpy.data.objects.new(q.name,q);(c or extra).objects.link(o);o.data.materials.append(m);return o
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 def lamp(n,p,e,c,a,target=None,typ='AREA'):
  d=bpy.data.lights.new(code+'_'+n,typ);d.energy=e;d.color=c
  if typ=='AREA':d.size=a
  else:d.shadow_soft_size=a
  o=bpy.data.objects.new(d.name,d);stage.objects.link(o);o.location=p
  if target:aim(o,target)
  return o
 def keys(o,frame,p=None,scale=None,rot=None):
  if p is not None:o.location=p;o.keyframe_insert('location',frame=frame)
  if scale is not None:o.scale=scale;o.keyframe_insert('scale',frame=frame)
  if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=frame)
 def shade_anim(m,frames):
  p=m.node_tree.nodes['Principled BSDF'];e=p.inputs['Emission Strength']
  for frame,amp in frames:e.default_value=amp;e.keyframe_insert('default_value',frame=frame)
 def token(n):
  o=bpy.data.objects.new(code+'_'+n,None);effects.objects.link(o);o.empty_display_size=.13;return o
 groundobj=block('san_mau',(0,0,-.07),(150,150,.07),ground,stage)
 if k==4:
  wheel=cylinder('banh_thu',(-.77,-.47,.53),.49,.37,black,stage,'X',36)
  hub=cylinder('mam_thu',(-.98,-.47,.53),.244,.08,steel,stage,'X',24)
  root=token('moc_su_kien_banh');root['dau_vao']= 'tốc độ cảnh thử, m/s';root['tinh_chat']='Mây bụi hư cấu, không mô phỏng kỹ thuật xe'
  medium=fog('vol_bui_dat',(.51,.362,.242),4.8,4.5)
  for i in range(16):
   o=block('cum_bui'+str(i),(0,0,0),(1,1,1),medium)
   for f in range(1,121,3):
    a=((f+4*i)%96)/96
    velocity=1+.36*sin(pi*f/120)
    speed=max(.22,velocity); size=max(.004,(.13+1.12*a)*min(1,(1-a)*4.1))
    drift=3.78*a*speed
    keys(o,f,(-.72+.33*sin(i*3)*a,-.39+drift,.28+.79*a+.16*a*sin(i)),(size*.83,size*1.28,size*.59))
  for f,z in [(1,0),(60,7),(120,15)]:
   for o in (wheel,hub):
    o.rotation_euler.x=z;o.keyframe_insert('rotation_euler',frame=f)
  sc_target=(-.61,1.32,.73);pos=(7,-8,5.5);span=6.85;prev=54
 elif k==6:
  cylinder('ong_ket',(-.62,-.14,.66),.23,1.48,steel,stage,'Y')
  cylinder('mieng_ong',(-.62,-.96,.66),.17,.2,black,stage,'Y')
  medium=fog('vol_hoi_am',(.68,.75,.78),4.3,4.1)
  for i in range(15):
   o=block('hop_hoi'+str(i),(0,0,0),(1,1,1),medium)
   for f in range(1,121,2):
    a=((f+3*i)%64)/64; pulse=max(0,sin(pi*f/64))
    w=max(.002,(.13+.56*a)*min(1,(1-a)*4.1)*(.45+.55*pulse))
    keys(o,f,(-.62+.24*sin(i*1.16+2*a)*a,-.99-1.12*a,.67+1.3*a*a),(w,w*1.27,w*.83))
  sc_target=(-.35,-.57,.91);pos=(4.1,-6.2,3.0);span=3.6;prev=29
 elif k==7:
  barrel=mat('phuy_gi',(.263,.116,.049),.72,.46);flame=[mat('cam'+str(i),c,.46,.0,4+i) for i,c in enumerate([(.87,.166,.023),(1,.41,.039),(1,.73,.19)])]
  # Convex barrel outer prop and simple stylized light animation, not combustion modeling.
  cylinder('phuy_truoc',(0,0,.391),.273,.782,barrel,stage)
  for z in (.11,.36,.65,.772):ring('viec_go_phuy',(0,0,z),.274,.018,steel,stage)
  cylinder('mieng_toi',(0,0,.784),.235,.024,black,stage)
  loc=lamp('chieu_am',(0,0,.97),92,(1,.43,.13),.28,typ='POINT')
  for j in range(5):
   o=ball('lua_tong'+str(j),(0,0,0),(1,1,1),flame[j%3],steps=16)
   for vv in o.data.vertices:
    z=vv.co.z; taper=max(.045,1.11-.80*max(0,z)-.15*abs(z))
    vv.co.x=vv.co.x*taper+(.38*sin(j+.4)+.15)*max(0,z)**1.8
    vv.co.y=vv.co.y*taper+(.21*cos(j))*max(0,z)**2
    vv.co.z=z+.27*max(0,z)**2
   for f in range(1,242,6):
    a=(f-1)*2*pi/240;phase=a*(2+j%2)+j*1.9
    h=.25+.099*sin(phase)+.031*sin(3*phase)
    keys(o,f,(.10*sin(j*1.42)+.05*cos(phase),.094*cos(j*.76)+.028*sin(phase),.84+h*.62),(.108+.02*cos(phase),.089+.015*sin(phase),h),(sin(phase)*.20,cos(phase)*.18,0))
   o.data.materials[0].name=code+'_lua_cam'+str(j%3)
  medium=fog('vol_khoi_phuy',(.20,.21,.22),1.42,4.0)
  for j in range(8):
   o=block('khoi_nhe_'+str(j),(0,0,0),(1,1,1),medium)
   for f in range(1,242,6):
    a=(f-1)*2*pi/240;phase=a+j*.73;h=.89+j*.134
    keys(o,f,(.31*sin(phase)*j/8,.08*j,h),(.134+j*.023,.136+j*.022,.202+j*.022))
  for f in range(1,242,6):
   a=(f-1)*2*pi/240;loc.data.energy=98+23*sin(2*a)+12*cos(3*a);loc.data.keyframe_insert('energy',frame=f)
  s.frame_end=240
  sc_target=(0,0,.82);pos=(4,-6,3);span=3.27;prev=52
 elif k==11:
  glass=mat('manh_kinh',(.36,.61,.73),.24,.10,0,.72);rim=mat('mep_anh',(.42,.63,.71),.54,.46,.12)
  # Fictional preset timeline only, no device or attack is simulated.
  initial=block('kinh_truoc_vo',(0,0,1.03),(.72,.026,.71),glass)
  for f,u in [(1,1),(13,1),(14,0),(120,0)]:keys(initial,f,(0,0,1.03),(.72*u,.026*u,.71*u))
  for si in (-1,1):block('khung_mau',(si*.77,0,.98),(.045,.096,.90),steel,stage)
  for j in range(30):
   x=rng.uniform(-.67,.67);z=rng.uniform(.43,1.7);a=rng.uniform(.035,.102);b=rng.uniform(.028,.114)
   m=bpy.data.meshes.new(code+'_manh_'+str(j));m.from_pydata([(-a,0,-b),(a,.009,-b*.45),(a*.45,0,b),(0,-.013,b*.41)],[],[(0,1,2),(0,2,3)]);m.update()
   o=bpy.data.objects.new(m.name,m);effects.objects.link(o);m.materials.append(glass if j%3 else rim)
   so=o.modifiers.new('day_manh','SOLIDIFY');so.thickness=.013
   f0=14+int(j%5);vx=rng.uniform(-1.1,1.1);vy=rng.uniform(-.85,.75);vz=rng.uniform(.18,1.65)
   keys(o,1,(x,0,z),(0,0,0));keys(o,f0-1,(x,0,z),(0,0,0))
   for f in range(f0,121,3):
    u=(f-f0)/24;hv=z+vz*u-4.4*u*u
    if hv<.033:hv=.034+.19*abs(sin((u-.30)*10))*max(0,1.0-u*.78)
    ty=min(1.08,u);rz=min(1.3,u)
    keys(o,f,(x+vx*ty,vy*ty,hv),(1,1,1),(rz*(j%7),rz*(.77+j*.18),rz*.79))
   o['floor_contact_m']=.034
  sc_target=(0,0,1.01);pos=(3.5,-6.8,3.2);span=3.98;prev=22
 elif k==15:
  snow=mat('tuyet_trang',(.72,.86,.89),.77,0,1.25)
  atmos=mat('suong_xanh',(.48,.62,.72))
  N=atmos.node_tree.nodes;L=atmos.node_tree.links;N.remove(N['Principled BSDF']);q=N.new('ShaderNodeVolumePrincipled');q.inputs['Color'].default_value=(.56,.71,.81,1);q.inputs['Density'].default_value=.31;L.new(q.outputs[0],N['Material Output'].inputs['Volume'])
  block('vo_tam_nhin',(0,2.45,2.0),(6.4,4.63,2.4),atmos)
  for p in (0,3,6,9):
   for x in (-2.05,2.05):
    block('cot_do_tam_nhin',(x,p,.61),(.043,.05,.61),steel,stage)
    block('phan_quang',(x,p,1.08),(.067,.052,.107),snow,stage)
  block('ranh_tuyet',(0,3,.032),(2.4,8,.031),mat('mat_tuyet',(.51,.58,.597),.93),stage)
  proto=ball('hat_tuyet_mau',(0,0,0),(.021,.013,.014),snow,steps=8)
  for i in range(82):
   if i==0:o=proto
   else:o=proto.copy();effects.objects.link(o);o.name=code+'_hat_tuyet_'+str(i)
   seed=(rng.uniform(-4.,4.),rng.uniform(-1.5,8.5),rng.uniform(.12,3.2));z=rng.uniform(.012,.033)
   for f in range(1,122,4):
    u=((f+.43*i)%120)/120;fade=.13 if f%120<5 else 1
    keys(o,f,(seed[0]-2.55+5.5*u,seed[1]-.42*u,max(.055,seed[2]-.61*u)),(z*6.1*fade,z*fade,z*.68*fade))
  sc_target=(0,3.9,1.28);pos=(0,-6.9,2.60);span=6.3;prev=57
 elif k==16:
  hook=token('moc_gan_mieng');hook.location=(0,0,1.56)
  head=ball('mat_mau_anh_sang',(-.54,.08,1.64),(.30,.29,.38),black,stage,24)
  ball('khau_trang_mau',(-.37,-.14,1.57),(.20,.117,.126),steel,stage,18)
  medium=fog('vol_hoi_tho',(.72,.82,.83),3.7,4.3)
  for i in range(12):
   o=block('hoi_theo_loi_'+str(i),(0,0,0),(1,1,1),medium);o.parent=hook
   for f in range(1,121,2):
    a=((f+i*3)%68)/68;w=max(.001,(.05+.38*a)*min(1,(1-a)*4.6))
    keys(o,f,(-.17+.73*a,-.23-.42*a,.01+.272*a+.08*sin(i)*a),(w*1.27,w*.91,w*.68))
  sc_target=(-.1,-.25,1.66);pos=(4.5,-7,2.8);span=2.95;prev=33
 elif k==27:
  def field(n,c,emit,opacity):
   a=mat(n,c,.39,.13,emit);N=a.node_tree.nodes;L=a.node_tree.links;p=N['Principled BSDF'];out0=N['Material Output'];tc=N.new('ShaderNodeTexCoord');tex=N.new('ShaderNodeTexWave');tex.wave_type='RINGS';tex.rings_direction='SPHERICAL';tex.inputs['Scale'].default_value=9.4;tex.inputs['Distortion'].default_value=4.1;L.new(tc.outputs['Generated'],tex.inputs[0])
   amp=N.new('ShaderNodeMath');amp.operation='MULTIPLY_ADD';amp.inputs[1].default_value=opacity; amp.inputs[2].default_value=.018;L.new(tex.outputs['Fac'],amp.inputs[0])
   transparent=N.new('ShaderNodeBsdfTransparent');mix=N.new('ShaderNodeMixShader');L.new(amp.outputs[0],mix.inputs[0]);L.new(transparent.outputs[0],mix.inputs[1]);L.new(p.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out0.inputs[0]);return a
  blue=field('mang_vom',(.064,.44,.81),2.4,.16);aqua=field('mang_khien',(.10,.72,.78),2.55,.14);beam=field('mang_tia',(.17,.62,.96),2.25,.135)
  extra=coll('FX_VOM_CITY');s.collection.children.unlink(extra);effects.children.link(extra)
  # Build an open hemispherical over City #9 proxy; keep three effects independently addressable.
  v=[];N=36;L=14
  for j in range(L):
   t0=j*pi/(2*(L-1))
   for i in range(N):
    a=i*2*pi/N;v.append((-4.7+2.06*cos(t0)*cos(a),2.06*cos(t0)*sin(a),.08+2.06*sin(t0)))
  f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for i in range(N) for j in range(L-1)]
  m=bpy.data.meshes.new(code+'_vom');m.from_pydata(v,[],f);m.materials.append(blue);obj=bpy.data.objects.new(m.name,m);extra.objects.link(obj)
  ring('chan_vom',(-4.7,0,.093),2.05,.022,blue)
  for j in range(7):block('khoi_thanh_pho',(-5.70+(j%3)*.85,-.64+(j//3)*.61,.32+.13*(j%4)),(.24,.22,.32+.13*(j%4)),black,stage)
  shade_anim(blue,[(1,2.2),(36,4.2),(73,2.8),(120,2.2)])
  extra=coll('FX_TIA_LIFT');s.collection.children.unlink(extra);effects.children.link(extra)
  bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=1.25,radius2=.40,depth=3.3,location=(0,.12,1.69));co=use(bpy.context.object,'tia_hu_cau',beam)
  ring('vong_day_tia',(0,.12,.12),1.22,.033,beam)
  lift=block('mo_hinh_thu_nhac',(0,.12,.34),(.42,.34,.18),steel,stage)
  for f,z in [(1,.33),(33,.72),(62,1.16),(99,.56),(120,.33)]:
   keys(lift,f,(0,.12,z),rot=(0,f*.009,.12));keys(co,f,(0,.12,1.69),(1+.06*sin(f/20),1+.06*sin(f/20),1))
  extra=coll('FX_KHIEN_CORE');s.collection.children.unlink(extra);effects.children.link(extra)
  ball('mat_khien',(4.5,0,1.56),(1.78,1.66,1.53),aqua,steps=32)
  ring('vong_khien',(4.5,0,1.54),1.69,.028,aqua,axis='Y')
  block('thung_xe_diem_mau',(4.5,0,.47),(.85,.61,.35),steel,stage)
  for x in (4.0,5.0):cylinder('banh_mau',(x,-.4,.28),.265,.17,black,stage,'X')
  shade_anim(aqua,[(1,2.7),(44,4.65),(86,3.3),(120,2.7)])
  sc_target=(0,.05,1.55);pos=(0,-18,10.3);span=14.7;prev=44
 if k!=7: s.frame_end=120
 for i,(p,e,col,z) in enumerate([((4,-5,7),810,(1,.77,.56),4),((-3,-2,4.5),540,(.60,.80,1),3),((2,3,4.9),740,(.72,.84,1),3.2)]):lamp('studio_'+str(i),p,e,col,z,sc_target)
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.17,.22,.26,1);w.node_tree.nodes['Background'].inputs[1].default_value=.28
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);s.camera=cam
 cam.location=pos;cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.data.clip_end=300;aim(cam,sc_target)
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=30;s.cycles.use_denoising=False; s.cycles.volume_step_rate=2
 s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png';s.frame_set(prev)
 # Keep one snapshot; the editable scene still contains the verified keyframe timeline.
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,nguon='Hiệu ứng ánh sáng, hạt và keyframe hư cấu tạo mới cho Xá Lộ 2097, không dùng bản ghi ngoài.',fps=s.render.fps,khung_dau=s.frame_start,khung_cuoi=s.frame_end,khung_anh=prev),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
