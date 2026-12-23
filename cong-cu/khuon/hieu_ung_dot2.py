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
 elif k in (8,9,10,12,13,14,19,22,23,25):
  sc_target=(0,.02,1.30);pos=(5.1,-8.5,4.7);span=5.85;prev=39
  warm=mat('ho_phach_gia',(.74,.206,.026),.51,.11,1.9)
  hot=mat('vang_cam_tao_hinh',(.91,.42,.103),.54,.10,2.05)
  cyan=mat('anh_lanh_gia',(.08,.39,.69),.42,.18,1.1)
  pale=mat('trang_tan_sang',(.57,.68,.746),.73,.02,.32)
  def child(n,h=False):
   b=coll(n);s.collection.children.unlink(b);effects.children.link(b);b.hide_render=h;b.hide_viewport=h;return b
  def strip(n,verts,faces,ma,x=None):
   if x is None:x=extra
   me=bpy.data.meshes.new(code+'_'+n);me.from_pydata(verts,[],faces);me.update();me.materials.append(ma)
   for f in me.polygons:f.use_smooth=True
   o=bpy.data.objects.new(me.name,me);x.objects.link(o);return o
  def phrase(n,txt,p,size,ma,x=None):
   if x is None:x=extra
   q=bpy.data.curves.new(code+'_'+n,'FONT');q.body=txt;q.size=size;q.align_x='CENTER';q.align_y='CENTER';q.resolution_u=4;q.materials.append(ma)
   o=bpy.data.objects.new(q.name,q);x.objects.link(o);o.location=p;o.rotation_euler.x=pi/2;return o
  def ghost(n,color,mixlevel,em):
   h=mat(n,color,.52,0,em);N=h.node_tree.nodes;L=h.node_tree.links;a=N['Principled BSDF'];c=N['Material Output']
   tr=N.new('ShaderNodeBsdfTransparent');m=N.new('ShaderNodeMixShader');m.inputs[0].default_value=mixlevel
   L.new(tr.outputs[0],m.inputs[1]);L.new(a.outputs[0],m.inputs[2]);L.new(m.outputs[0],c.inputs['Surface'])
   return h
  if k in (8,9):
   # Artistic smoke/flash choreography only. No fire, combustion, fuel or blast physics.
   if k==8:
    for i in range(6):block('be_mat_mau',((i-2.5)*.51,.28,.19),(.217,.43,.19),steel,stage)
   def colored_flame(n,low,high,energy):
    a=mat(n,low,.49,.0,energy)
    N=a.node_tree.nodes;L=a.node_tree.links;bs=N['Principled BSDF']; co=N.new('ShaderNodeTexCoord');sep=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Generated'],sep.inputs[0])
    ramp=N.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[0].color=(*low,1)
    ramp.color_ramp.elements[1].position=.91;ramp.color_ramp.elements[1].color=(.16,.017,.008,1)
    m0=ramp.color_ramp.elements.new(.53);m0.color=(*high,1);L.new(sep.outputs[2],ramp.inputs[0]);L.new(ramp.outputs[0],bs.inputs['Base Color']);L.new(ramp.outputs[0],bs.inputs['Emission Color'])
    return a
   red0=colored_flame('sac_cam_trong_phim',(.83,.29,.041),(.92,.408,.097),1.57)
   hot0=colored_flame('vang_phan_quang',(.91,.54,.111),(.99,.621,.227),1.87)
   options=[('dam_chay_hinh_anh',1.0,False)] if k==8 else [('co_nho',.64,True),('co_vua',1.,False),('co_lon',1.49,True)]
   for nm,scv,hide in options:
    extra=child(nm,hide); smoke=fog(nm+'_dam_mau',(.28,.238,.20),2.3 if k==8 else 2.95,4.5)
    for j in range(10 if k==8 else 8):
     a=j*1.78;x=.98*sin(a);y=.57*cos(a);z=.40+.046*j
     o=ball('chop_lua_ao',(0,0,0),(1,1,1),hot0 if j%3==0 else red0,steps=16)
     for v in o.data.vertices:
      p=v.co.z;v.co.x=v.co.x*(.97-.67*max(0,p))+.56*max(0,p)**1.6*((j%3)-1);v.co.y*=.94-.40*max(0,p);v.co.z+=.27*max(0,p)**2
     for f,L in [(1,.10),(13,.18),(24,1.2),(41,.77),(62,.98),(82,.51),(105,.57),(120,.46)]:
      if k==9:L*=max(.014,1-abs(f-25)/38)
      rr=(.23+.16*abs(sin(a+f*.038)))*scv;L*=.60+.51*sin(a+f*.045)**2
      if k==8:keys(o,f,(x*scv*(.94+.05*sin(f*.061)),y*scv,scv*(z+.29+.55*L)),(rr*max(.04,L),rr*max(.04,L),.81*L*scv),(0,.23*sin(a+f*.044),0))
      else:keys(o,f,(x*scv*(.38+f*.008),y*scv*(.62+f*.006),scv*(.45+.61*L+.29*sin(a))),(rr*L*1.85,rr*L*1.74,.46*L*scv),(.21*sin(a),.54*cos(a),0))
    if k==9:
     for jj in range(18):
      aa=jj*2.399;az=.13+.59*sin(jj*1.41)
      st=ball('hat_sang_do_hoa',(0,0,0),(1,1,1),hot0,steps=8)
      for FF,rad,sz in [(1,.03,.001),(17,.28,.006),(25,.71,.051),(37,1.39,.045),(62,1.76,.010),(93,1.78,.001),(120,1.78,.001)]:
       keys(st,FF,(scv*rad*cos(aa),scv*rad*sin(aa),.59+scv*max(-.46,az*rad)),(.12*sz/.05,.042*sz/.05,.029*sz/.05),(0,0,aa))

    for j in range(10):
     o=block('khoi_ao_mang',(0,0,0),(1,1,1),smoke)
     for f in (1,16,28,43,58,83,103,120):
      a=(f+8*j)/120 if k==8 else (f-10+j*4)/120;a=max(0,a)
      w=max(.01,scv*(.12+.64*a)*max(.09,1-.61*a));z=scv*(.58+2.82*a)
      keys(o,f,(.53*sin(j)*scv+.36*a, .28*cos(j)*scv,z),(w,w*.85,w*.69))
   pos=(6,-8,4.8);sc_target=(0,0,1.60 if k==8 else 1.31);span=6.65 if k==8 else 5.55;prev=31 if k==9 else 48
  elif k==10:
   mist=ghost('mat_khong_khi_mo',(.35,.64,.74),.190,.94)
   dry=fog('lop_bui_trang_tri',(.52,.418,.321),4.10,5.1)
   v=[];faces=[]
   for j in range(48):
    a=j*pi/24;r=1+.081*sin(a*7)
    v.extend([(r*cos(a),r*sin(a),.27+.20*sin(a*3)),(1.23*r*cos(a),1.23*r*sin(a),.038)])
   for i in range(48):faces.append((2*i,2*((i+1)%48),2*((i+1)%48)+1,2*i+1))
   wave=strip('mang_mo_ao',v,faces,mist)
   for j in range(16):
    a=j*pi/8
    o=block('cum_bui_vong',(0,0,0),(1,1,1),dry)
    for f,rr,w0 in [(1,.20,.013),(14,.74,.065),(27,1.36,.239),(44,2.08,.351),(70,2.99,.25),(104,3.7,.07),(120,3.91,.012)]:
     keys(o,f,(rr*cos(a),rr*sin(a),.14+w0*.34),(w0*.89,w0*1.52,w0*.65),(0,0,a))
   for f,r0 in [(1,.20),(14,.55),(27,1.03),(44,1.70),(70,2.48),(104,3.14),(120,3.51)]:
    keys(wave,f,(0,0,.03),(r0,r0,max(.22,1-(f/135))))
   sc_target=(0,0,.39);pos=(4,-7,5.6);span=6.4;prev=48
  elif k==12:
   # Staged abstract debris animation, no model of real-world failure, force or attack.
   extra=child('manh_lon'); cement=mat('be_tong_vo_gia',(.245,.232,.213),.88,.05)
   for j in range(8):
    x=(j%4-1.5)*.56;z=.63+(j//4)*.75;angle=rng.uniform(-.18,.18)
    o=strip('manh_da_lon',[(-.23,-.16,-.28),(.26,-.19,-.17),(.22,-.15,.27),(.05,-.16,.38),(-.16,-.15,.14),(-.17,.18,-.20),(.28,.17,-.14),(.17,.17,.34),(-.08,.166,.28),(-.18,.16,.08)],[(0,1,2,3,4),(5,9,8,7,6),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)],cement)
    for poly in o.data.polygons:poly.use_smooth=False
    n0=cement.node_tree.nodes;l0=cement.node_tree.links
    if not n0.get('net_da'):
     n=n0.new('ShaderNodeTexNoise');n.name='net_da';n.inputs['Scale'].default_value=31;n.inputs['Detail'].default_value=2.5
     t0=n0.new('ShaderNodeBump');t0.inputs['Strength'].default_value=.47;t0.inputs['Distance'].default_value=.035;l0.new(n.outputs['Fac'],t0.inputs['Height']);l0.new(t0.outputs[0],n0['Principled BSDF'].inputs['Normal'])
    for f,yy,dz,rr in [(1,0,0,0),(22,0,0,0),(39,-.37,-.25,angle*2),(59,-1.18,-.46,angle*6),(89,-1.62,-.60,angle*7),(120,-1.62,-.60,angle*7)]:
     keys(o,f,(x+yy*.16,yy,.34+max(0,z+dz-.40)),rot=(rr,rr*.51,angle+rr))
   extra=child('manh_nho')
   for j in range(25):
    x=rng.uniform(-1.2,1.2);ys=rng.uniform(-1.49,.88);rr=rng.uniform(.037,.104);z0=rng.uniform(.43,1.61)
    o=block('soi_phim',(0,0,0),(rr,rr*.61,rr*.49),cement)
    for f,q,e in [(1,0,.001),(19,0,.001),(34,.26,.9),(51,.62,1),(75,1,1),(120,1,1)]:
     keys(o,f,(x+ys*.34*q,ys*q,(1-q)*z0+.061),(rr*e,rr*.73*e,rr*.57*e),(.7*q,.93*j*q,.15*j*q))
   extra=child('bui_tach_lop');h=fog('bui_sap',(.46,.432,.379),3.8,5.2)
   for j in range(7):
    o=block('vol_mong',(0,0,0),(1,1,1),h)
    for f,w0 in [(1,.005),(21,.005),(40,.29),(61,.58),(87,.41),(120,.17)]:
     keys(o,f,(.31*sin(j),-.31-.23*j-.007*f,.16+.087*j+.003*f),(w0,w0*.74,w0*.5))
   sc_target=(0,-.52,.83);prev=46;span=4.75
  elif k==13:
   steel0=mat('thep_kim_cu',(.27,.32,.355),.37,.79); p0=steel0.node_tree.nodes['Principled BSDF'];p0.inputs['Coat Weight'].default_value=.31
   for ss in (-1,1):block('go_thu_chat_lieu',(ss*2.22,.19,.41),(.153,.38,.41),steel,stage)
   for si in(-1,1):
    v=[(si*j*.155,-.12*cos(i*pi/7),.122*i+.091*sin(j*.68+i)) for j in range(11) for i in range(9)]
    fs=[(j*9+i,(j+1)*9+i,(j+1)*9+i+1,j*9+i+1) for j in range(10) for i in range(8)]
    o=strip('thep_mang_bien_dang',v,fs,steel0)
    mo=o.modifiers.new('day_mau_tao_hinh','SOLIDIFY');mo.thickness=.074
    o.shape_key_add(name='Chua_Uon');bend=o.shape_key_add(name='Uon_Gia')
    for i,v0 in enumerate(bend.data):v0.co.y+=.35*sin((i//9)*pi/10);v0.co.z+=.081*cos(i*.42)
    for f,q,path in [(1,0,0),(22,0,0),(42,.88,0),(62,1,.26),(78,.77,.34),(110,.76,.43),(120,.76,.43)]:
     bend.value=q;bend.keyframe_insert('value',frame=f)
     keys(o,f,(si*path,.05,.66),rot=(0,si*path*.42,si*path*.26))
   sc_target=(0,0,1.08);span=4.85;prev=77
  elif k==14:
   proto=ball('hat_tuyet_hinh_goc',(0,0,0),(.028,.024,.027),pale,steps=8)
   for n,L,hide in [('nhe',25,True),('vua',58,False),('day',104,True)]:
    extra=child(n,hide)
    for j in range(L):
     q=proto.copy();extra.objects.link(q);q.name=code+'_'+n+'_hat'+str(j)
     xyz0=(rng.uniform(-2.38,2.38),rng.uniform(-1.1,2.6),rng.uniform(0,2.6))
     for f in range(1,122,4):
      u=((f+4.2*j)%120)/120
      keys(q,f,(xyz0[0]+.43*u+.071*sin(j+5*u),xyz0[1]-.17*u,(xyz0[2]+3.3-2.6*u)%3.3))
   bpy.data.objects.remove(proto,do_unlink=True)
   for x in (-1.72,1.72):block('cot_mau_tuyet',(x,.27,.64),(.138,.12,.64),steel,stage)
   pos=(4,-7,4);sc_target=(0,.27,1.16);span=5.5;prev=54
  elif k==19:
   extra=child('giot_roi');water=ghost('giot_thin',(.23,.53,.73),.35,.72)
   for j in range(55):
    x=rng.uniform(-2.24,2.12);y=rng.uniform(-1.43,2.1);z=rng.uniform(0,2.8)
    o=block('vet_mua',(0,0,0),(.013,.012,.091),pale)
    for f in range(1,121,4):
     u=((f+1.8*j)%120)/120
     keys(o,f,(x+.17*u,y,(z+3.1-4.8*u)%3.1),rot=(0,.18,0))
   extra=child('vet_tren_kinh')
   screen=block('tam_kinh_mau',(-.69,.43,1.08),(.90,.047,1.02),water,stage)
   for j in range(23):
    x=-1.48+j*.073;y=.377;z=rng.uniform(.15,1.82);L=rng.uniform(.06,.20)
    o=block('duong_nuoc_kinh',(0,0,0),(.009,.007,L),water)
    for f in (1,26,51,76,101,120):keys(o,f,(x,y,.10+(z-.10+1.95-f*.011)%1.90))
   extra=child('vet_uot_duong')
   for j in range(11):
    a=j*pi/5.5;o=ball('vung_nuoc',(1.0*cos(a),1.22*sin(a),.007),(.39,.31,.004),water,steps=18)
   pos=(4.8,-7.7,3.9);sc_target=(0,.07,1.19);span=5.75;prev=49
  elif k==22:
   # Purely stylized rays and glow; no actual electrical wiring or parameters.
   extra=child('vet_dien_ao');spark=ghost('anh_dien_trang',(.42,.67,1),.29,2.0)
   block('hop_kinh_hu_cau',(0,.1,.91),(.83,.31,.84),steel,stage)
   for j in range(10):
    ang=j*2.39;pts=[(.37,-.27,.93)]
    for n in range(1,7):pts.append((.37+.047*n*cos(ang)+.058*sin(j+n),-.27-.026*n,.93+.078*n*sin(ang)+.066*cos(n*3.01+j)))
    cu=bpy.data.curves.new(code+'_tia_dien','CURVE');cu.dimensions='3D';cu.bevel_depth=.023;cu.bevel_resolution=1
    vv=cu.splines.new('POLY');vv.points.add(len(pts)-1)
    for po,xyz in zip(vv.points,pts):po.co=(*xyz,1)
    cu.materials.append(spark)
    o=bpy.data.objects.new(code+'_tia_chia_moi',cu);extra.objects.link(o)
    for f,L in [(1,.07),(19,.12),(34,1),(51,.09),(68,.21),(88,.80),(104,.10),(120,.07)]:keys(o,f,(0,0,0),(L,L,L))
   L=lamp('anh_em_nhe',(.32,-.31,1.02),32,(.38,.67,1),.30,typ='POINT')
   for f,v0 in ((1,12),(34,64),(60,14),(88,53),(120,12)):L.data.energy=v0;L.data.keyframe_insert('energy',frame=f)
   sc_target=(.10,-.11,.91);pos=(3.6,-6.3,3);span=3.85;prev=35
  elif k==23:
   boxbase=block('bang_loi_thu',(0,.08,1.28),(1.87,.24,1.02),black,stage)
   for a,x in enumerate((-.91,.91)):block('ray_xuong',(x,.10,.29),(.085,.11,.28),steel,stage)
   title=phrase('chu_loi','BẢNG LÕI 09',(0,-.176,1.89),.183,hot)
   st=phrase('chu_trang_thai','TRẠNG THÁI',(-.81,-.177,1.67),.123,warm)
   for j in range(7):
    o=block('vach_gia_tri',(-.82+.27*j,-.164,.90),(.11,.019,.15),warm)
    for f,z in ((1,.23),(30,.46),(53,.63),(92,.29),(120,.23)):keys(o,f,(-.82+.27*j,-.164,.69+z*.51),(.11,.019,z*(.72+.25*sin(j))))
   o=phrase('bao_tin','ĐÃ ĐỒNG BỘ',(0,-.172,.37),.129,hot)
   for f,z in [(1,.001),(43,.001),(61,1),(104,1),(120,.001)]:keys(o,f,(0,-.172,.37),(z,z,z))
   pos=(1.89,-8.54,3.19);sc_target=(0,.04,1.18);span=5.2;prev=75
  else:
   curtain=ghost('mang_cuc_quang',(.128,.48,.40),.26,2.8)
   for j in range(4):
    v=[];q=[]
    for i in range(38):
     x=-3.25+i*.176;y=(j-1.5)*.37+.38*sin(x*.95+j);z=1.0+.33*sin(x*1.6+j*.82)
     v.extend([(x,y,z),(x,y+.32+.19*sin(x+j),z+.93+.26*sin(x*.61))])
    for i in range(37):q.append((2*i,2*i+1,2*i+3,2*i+2))
    o=strip('rem_cuc_quang',v,q,curtain)
    for f in (1,31,61,91,120):keys(o,f,(.17*sin(f*.051+j),.25*cos(f*.056+j),.38+.10*sin(f*.09+j)))
   for j in range(48):
    x=rng.uniform(-3.14,3.14);y=rng.uniform(-.58,1.53);z=rng.uniform(.42,3.23)
    o=ball('hat_vang_sang',(0,0,0),(.020,.020,.028),warm if j%8==0 else cyan,steps=8)
    for f in (1,36,69,102,120):keys(o,f,(x+.54*f/120,y+.14*sin(j+f*.031),(z+f*.004)%3.46))
   sc_target=(0,.05,1.70);pos=(2.75,-8.3,4.95);span=8.7;prev=58
 elif k in (32,34):
  # Fictional video layers only; no real data/control or weapon hardware.
  blue=mat('xanh_niem_tin',(.049,.39,.73),.37,.14,2.80)
  orange=mat('cam_nghe_thuat',(.89,.211,.029),.34,.12,3.0)
  snow=mat('trang_tin_hieu',(.61,.73,.79),.44,.03,1.25)
  d0=mat('dep_den',(.047,.062,.078),.55,.28)
  def group(n,y=False):
   c=coll(n);s.collection.children.unlink(c);effects.children.link(c);c.hide_render=y;c.hide_viewport=y;return c
  def tube_fx(n,pts,r,m,g):
   cu=bpy.data.curves.new(code+'_'+n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;cu.use_fill_caps=True
   p=cu.splines.new('POLY');p.points.add(len(pts)-1)
   for a,b in zip(p.points,pts):a.co=(*b,1)
   cu.materials.append(m);o=bpy.data.objects.new(cu.name,cu);g.objects.link(o);return o
  if k==32:
   board=block('bang_tin_roi',(0,.035,1.26),(1.42,.117,1.02),d0,stage)
   group0=group('lop_bong_trang');proto=block('pixel_goc',(0,0,0),(.027,.008,.027),snow,group0)
   count=0
   for x in range(-18,19):
    for z in range(-22,23):
     X=x/18;Z=z/22
     incl=(X/.29)**2+((Z-.55)/.31)**2<1 or .82<X*X/.88+((Z+.39)/.35)**2<.89 or (X/.69)**2+((Z+.32)/.39)**2<1
     if not incl or (rng.random()<.12):continue
     # Shared geometry and mild, nonflashing visual dissolve. Display-independent scene layer.
     count+=1
     if count%2 and abs(X)>.41 and rng.random()<.49:continue
     p=proto.copy();group0.objects.link(p);p.name=code+'_hat_nhieu_'+str(count)
     x1=x*.044;z1=1.31+z*.035
     ro=(rng.uniform(-.99,.99),-.112,rng.uniform(.51,2.11))
     for f,q,w0 in [(1,.87,.12),(22,.49,.43),(42,.06,.94),(73,.0,1.0),(101,.54,.54),(120,.96,.046)]:
      keys(p,f,(x1*(1-q)+ro[0]*q,-.104,z1*(1-q)+ro[2]*q),(.030*w0,.013,.026*w0))
   bpy.data.objects.remove(proto,do_unlink=True)
   for j in range(13):
    x=rng.uniform(-1.03,1.05);z=rng.uniform(.50,2.05)
    o=block('duong_qua_man',(x,-.132,z),(.21,.009,.013),snow,group0)
    for f in range(1,121,6):
     keys(o,f,(x+.31*sin(f*.064+j),-.135,z+.07*sin(j+f*.029)),(.36+.13*sin(j+f*.11),.008,.009))
   sc_target=(0,0,1.20);pos=(1.8,-7.4,3.22);span=4.15;prev=63
  else:
   # Broad strokes for compositing, not a targeting, weapon or laser model.
   for index,mat0 in enumerate((blue,orange)):
    extra=group('vet_lanh' if not index else 'vet_am')
    z=.58+index*.96
    o=tube_fx('vet_anh_ao',[(-1.7,-.37,z),(-.85,-.26,z+.09),(0,-.19,z+.16),(.81,-.11,z+.25),(1.67,-.05,z+.27)],.036,mat0,extra)
    for f,p,q in ((1,-1.2,.013),(19,-.20,.17),(33,.33,1),(47,.70,.88),(68,1.53,.08),(92,1.71,.003),(120,1.8,.002)):
     keys(o,f,(p*.52,0,.012*cos(f*.04)),(q,1,1))
    stage0=block('tam_hung_trang_tri',(1.97,.18,z+.096),(.192,.62,.37),steel,stage)
    char=mat('vet_do_am',(.55,.123,.045),.62,.16,1.05)
    for j in range(7):
     tau=j*.90;x=1.96+.082*cos(tau);z0=z+.097+.092*sin(tau);y=-.151
     q=ball('net_chay_hu_cau',(0,0,0),(1,1,1),char,extra,16)
     for f,L in ((1,.003),(31,.01),(44,.94),(71,.74),(105,.35),(120,.19)):
      keys(q,f,(x,y,z0),(.049*L,.022,.047*L))
   sc_target=(.10,0,1.20);pos=(2.8,-9.8,4.06);span=6.35;prev=44
 elif k in (28,29):
  white=mat('tuyet_vet',(.70,.83,.92),.89)
  gray=mat('tuyet_am',(.38,.50,.59),.85)
  rock=mat('day_nui',(.060,.078,.085),.91)
  frost=mat('vo_tuyet',(.55,.68,.76),.85)
  ind=mat('tram_gac_mo_hinh',(.24,.212,.179),.82)
  amber=mat('den_tram',(.75,.35,.082),.44,.1,1.3)
  lava=mat('the_re_cam',(.81,.105,.013),.51,.06,1.95)
  blacklava=mat('da_dong',(.061,.031,.027),.86)
  def texture(m,A,B,sc,strength,dist):
   N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=4
   L.new(t.outputs['Generated'],n.inputs['Vector'])
   ramp=N.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.27;ramp.color_ramp.elements[0].color=(*A,1);ramp.color_ramp.elements[1].position=.77;ramp.color_ramp.elements[1].color=(*B,1)
   L.new(n.outputs['Fac'],ramp.inputs[0]);BS=N['Principled BSDF'];L.new(ramp.outputs[0],BS.inputs['Base Color'])
   bm=N.new('ShaderNodeBump');bm.inputs['Distance'].default_value=dist;bm.inputs['Strength'].default_value=strength;L.new(n.outputs['Fac'],bm.inputs['Height']);L.new(bm.outputs[0],BS.inputs['Normal'])
  texture(rock,(.034,.042,.049),(.161,.177,.184),6.5,.57,.16)
  texture(frost,(.36,.49,.57),(.74,.83,.89),8.9,.39,.10)
  texture(white,(.52,.67,.77),(.89,.94,.96),7.9,.38,.09)
  texture(blacklava,(.024,.015,.014),(.156,.072,.036),11.0,.68,.098)
  def mesh(n,v,f,m):
   data=bpy.data.meshes.new(code+'_'+n);data.from_pydata(v,[],f);data.update()
   for poly in data.polygons:poly.use_smooth=True
   return use(bpy.data.objects.new(data.name,data),n,m)
  def land(n,rows,mat0):
   w=len(rows[0]);vs=[a for row in rows for a in row]
   faces=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(rows)-1) for i in range(w-1)]
   o=mesh(n,vs,faces,mat0);o.modifiers.new('day_dia_hinh','SOLIDIFY').thickness=.08;return o
  def tube(n,coords,r,m):
   d=bpy.data.curves.new(code+'_'+n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=1
   a=d.splines.new('POLY');a.points.add(len(coords)-1)
   for p,v in zip(a.points,coords):p.co=(*v,1)
   o=bpy.data.objects.new(d.name,d);effects.objects.link(o);o.data.materials.append(m);return o
  o=block('nen_tuyet',(0,0,.005),(5.7,4.8,.008),gray,stage)
  if k==28:
   yz=[(-2.7,.04),(-1.5,.12),(-.46,.27),(.55,.78),(1.55,1.5),(2.4,2.37),(3.3,2.98),(3.75,3.09)]
   rows=[[(x*(1+.14*sin(y*.79)),y+.17*sin(x*1.6+j*.35),z*(.86+.13*sin(x*.66+j*.41))+.086*cos(j*.72+x)) for x in (-4.4,-3.1,-1.74,-.64,.5,1.61,2.8,4.2)] for j,(y,z) in enumerate(yz)]
   land('suon_trang',rows,frost)
   for x in (-3.4,3.35):
    for j in range(5):
     y=.1+j*.67;q=ball('mui_da',(x+rng.uniform(-.32,.27),y,.27+j*.35),(.37+rng.random()*.35,.50+rng.random()*.29,.46+.08*j),rock,steps=14)
     q.rotation_euler.z=rng.uniform(-.29,.29)
   b=block('tram_gac',(1.29,-1.53,.31),(.47,.35,.28),ind,stage)
   o=block('mai_nho',(1.29,-1.53,.63),(.53,.38,.07),black,stage);o.rotation_euler.y=.11
   block('cua_den',(1.29,-1.89,.37),(.15,.013,.11),amber,stage)
   snowcloud=fog('hoi_tuyet_trang',(.80,.90,.98),4.1,6.3)
   for j in range(22):
    t0=28+(j%6)*3;x=-2.63+j*.24;start=Vector((x,2.4+(j%3)*.18,2.84+.08*cos(j)))
    dest=Vector((x*1.34,-2.65+(j%4)*.22,.41))
    o=block('cuon_bui_tuyet',(0,0,0),(1,1,1),snowcloud)
    for f,g in ((1,0),(t0,.10),(t0+22,.54),(t0+52,1),(120,1)):
     p=start.lerp(dest,g);p.z+=.43*sin(pi*g);q=(.13+.95*sin(pi*g)) if f!=120 else .14
     keys(o,f,p,(q*.92,q*1.24,q*.80))
   for j in range(36):
    x=rng.uniform(-2.75,2.75);u=rng.uniform(0,.83)
    o=ball('mang_tuyet_truot',(0,0,0),(1,1,1),white if j%3 else gray,steps=12)
    a=Vector((x,2.71+u,2.89+.4*u));b=Vector((x*1.17,-1.08-u,.14))
    q=(.14+rng.random()*.36,.21+rng.random()*.32,.072+rng.random()*.13)
    for f,v in ((1,0),(24+(j%6),0),(53+(j%5)*2,.50),(86+(j%5),1),(120,1)):
     keys(o,f,a.lerp(b,v)+Vector((0,0,.18*sin(pi*v))),q,(.12*v,.18*v,.14*sin(j)))
   prev=78;sc_target=(0,0,1.1);pos=(6.16,-11.9,7.3);span=12.45
  else:
   rr0=[(0,2.7),(1.0,2.80),(2.1,2.24),(3.1,1.12),(4.5,.03)]
   verts=[];faces=[]
   for j,(rad,z) in enumerate(rr0):
    for i in range(35):
     a=i*2*pi/35;w=.87+.13*sin(a*4)+.12*cos(a*3+j*.56)
     r=max(.55,rad)*w;verts.append((r*cos(a)-.54,r*sin(a)+1.46,z+.21*sin(i*.55+j)*min(1,z)))
   for j in range(4):
    for i in range(35):
     a=j*35+i;b=j*35+(i+1)%35;faces.append((a,b,b+35,a+35))
   mesh('nui_lua_tuyet',verts,faces,rock)
   for i in range(12):
    a=i*2*pi/12;q=ball('tuyet_day_nui',(-.53+4.3*cos(a),1.41+3.7*sin(a),.15),(.73,.92,.22),frost,steps=13)
   flows=[]
   for j in range(4):
    pts=[(-.53+.17*j,1.1,2.85),(-.66+.24*j,.66,2.61),(-.82+.52*j,.17,2.30),(-.96+.67*j,-.41,1.78),(-1.22+.76*j,-1.05,1.29),(-1.43+.93*j,-1.65,.79),(-1.65+1.06*j,-2.46,.25),(-1.10+1.12*j,-3.25,.06),(-.78+1.20*j,-3.69,.036)]
    pts=[(x+.095*sin(i*1.12+j*.84),y+.047*cos(i*1.39),z) for i,(x,y,z) in enumerate(pts)]
    o=tube('dai_dung_nham',pts,.058+.019*j,lava)
    o.data.bevel_factor_end=.02;o.data.keyframe_insert('bevel_factor_end',frame=1)
    o.data.bevel_factor_end=.36;o.data.keyframe_insert('bevel_factor_end',frame=26+j*2)
    o.data.bevel_factor_end=1.;o.data.keyframe_insert('bevel_factor_end',frame=73+j*4)
    for i,(x,y,z) in enumerate(pts[1:]):
     q=ball('vo_den_ran',(x+.093*sin(i+j),y,z+.044),(.14,.14,.052),blacklava,steps=12)
     for f,v in ((1,.001),(26+i*12,.001),(42+i*12,1),(120,1)):keys(q,f,None,(.13*v,.17*v,.08*v))
   smoke=fog('cot_tro',(.22,.197,.181),2.86,5.8)
   hot=fog('loi_hoi_cam',(.79,.28,.08),.58,4.9,glow=True)
   for j in range(12):
    x=-.57+.16*cos(j);y=1.33+.23*sin(j);z=2.82
    o=block('tang_tro_day',(0,0,0),(1,1,1),hot if j<3 else smoke)
    for f,q,v in ((1,.14,0),(29+j,.31,.32),(62+j,.66,.76),(96+j,.58,.96),(120,.48,1)):
     keys(o,f,(x+.78*v+.19*j/12,y+.44*v+.13*cos(j),z+v*(.75+j*.245)),(q*.85,q*.83,q*1.29))
   for j in range(26):
    a=rng.uniform(-pi*.8,pi*.8);r=rng.uniform(.36,2.41);z=rng.uniform(.45,1.14)
    o=ball('than_hong_tu_nhien',(0,0,0),(1,1,1),lava,steps=12)
    t0=36+j%23
    for f,v,q in ((1,0,.003),(t0,0,.050),(t0+13,.54,.067),(t0+29,1,.038),(120,1,.009)):
     keys(o,f,(-.50+r*sin(a)*v,1.48-r*cos(a)*v,2.84+z*sin(pi*v)-1.93*v),(q,q*.87,q*.91))
   lamp('phan_quang_am',(1.15,-1.61,1.75),194,(1,.27,.056),1.88,typ='POINT')
   prev=72;sc_target=(0,.38,2.37);pos=(5.74,-12.3,7.7);span=14.85
 elif k in (17,18,20):
  ochre=mat('cat_nau',(.367,.214,.099),.93)
  beige=mat('hat_cat_sang',(.60,.398,.211),.86)
  blu=mat('nuoc_xanh',(.119,.366,.451),.19,.12,trans=.57)
  basin=mat('be_xam',(.135,.179,.188),.74)
  warm=fog('mui_cat',(.68,.45,.243),1.91 if k==17 else 1.33,5.8)
  def line82(n,coords,r,m):
   q=bpy.data.curves.new(code+'_'+n,'CURVE');q.dimensions='3D';q.bevel_depth=r;q.resolution_u=1
   l=q.splines.new('POLY');l.points.add(len(coords)-1)
   for p,v in zip(l.points,coords):p.co=(*v,1)
   o=bpy.data.objects.new(q.name,q);effects.objects.link(o);o.data.materials.append(m);return o
  if k==17:
   block('nen_cat',(0,0,.025),(5.2,4.4,.036),ochre,stage)
   for j in range(9):
    y=-3.7+j*.95;x=-2.25+.17*sin(j*.8)
    block('moc_khoang_cach',(x,y,.316),(.13,.13,.30),steel,stage)
    if j%2==0:ball('cham_den',(x,y,.676),(.079,.079,.062),mat('do_mat_den',(.72,.37,.066),.54,emit=1.5),stage,12)
   for j in range(38):
    x=-4.6+(j%12)*.79;y=2.13+(j//12)*.71;p0=(x,y,.49+.480*(j%4))
    o=block('vet_tuong_bui',p0,(1,1,1),warm)
    for f,u,v in ((1,0,.03),(34,.16,.36),(69,.49,.91),(97,.83,1),(120,1,.85)):
     keys(o,f,(x+1.1*u,y-5.7*u,p0[2]+.31*sin(pi*u)+.13*cos(j)),(v*(.56+.23*(j%3)),v*.90,v*(.72+.18*(j%4))))
   for j in range(37):
    x=rng.uniform(-4,4);y=rng.uniform(-.9,3.1);z=rng.uniform(.45,2.1)
    o=ball('net_hat_cat',(0,0,0),(1,1,1),beige,steps=9)
    for f,u,q in ((1,0,.001),(35,.2,.016),(69,.53,.028),(98,.80,.019),(120,1,.002)):
     keys(o,f,(x+.92*u,y-3.6*u,z+.21*sin(pi*u)),(q*1.8,q,q*.64))
   prev=79;pos=(5,-13.4,5.07);sc_target=(.0,0,1.24);span=12.8
  elif k==18:
   block('nen_vet_cat',(0,0,.009),(4.32,3.05,.021),ochre,stage)
   root=token('moc_toc_do');root['gia_tri_minh_hoa']=1.0
   wheel=cylinder('banh_mau',(-1.10,-.21,.58),.58,.342,black,stage,'X',36)
   hub=cylinder('mam_mau',(-1.29,-.21,.58),.24,.053,steel,stage,'X',24)
   for j in range(52):
    at=12+j%29;a0=rng.uniform(.4,.98);rel=rng.uniform(.32,1.71)
    code0=ball('hat_tung',(0,0,0),(1,1,1),beige if j%2 else ochre,steps=10)
    for f,u,q in ((1,0,.001),(at,0,.013),(at+13,.46,.037),(at+32,1,.020),(115,1,.001)):
     keys(code0,f,(-1.07+u*rel,-.16+u*(.96+.67*a0)+.12*sin(j),.06+.16*u+sin(u*pi)*a0*(1.1+(j%3)*.34)),(q,q*.61,q*.75))
   for j in range(12):
    x=-1.+.08*j
    o=block('bung_bui_banh',(0,0,0),(1,1,1),warm)
    for f,u,v in ((1,0,.034),(34,.27,.26),(63,.64,.61),(92,.91,.43),(120,1,.11)):keys(o,f,(x+u*.50,.04+u*1.75,.11+.47*sin(pi*u)+.09*sin(j)),(v,v*.60,v*.31))
   prev=46;pos=(2.75,-6.9,3.48);sc_target=(-.27,.36,.67);span=6.15
  else:
   block('nen_ho',(0,.22,.019),(3.71,2.61,.038),basin,stage)
   for x in (-1.56,1.56):block('vien_be_doc',(x,.32,.13),(.16,1.98,.26),basin,stage)
   block('bo_tan',(0,1.91,.13),(1.57,.14,.25),basin,stage)
   pool=block('nuoc_tran',(0,.51,.044),(1.55,1.51,.023),blu)
   for f,v,q in ((1,.22,.04),(31,.43,.30),(60,.68,.71),(86,1,.96),(120,1,1)):
    keys(pool,f,(0,.86-.28*v,.038),(1.53*v,1.47*q,.033))
   p=ring('song_bien_do',(0,.12,.091),.61,.021,blu)
   for f,q in ((1,.01),(34,.21),(56,1.10),(81,1.38),(120,1.61)):keys(p,f,None,(q,q,1))
   for j in range(39):
    a=2*pi*j/39;z1=.31+.62*rng.random();rad=.52+rng.random()*.83
    o=ball('giot_nuoc',(0,0,0),(1,1,1),blu,steps=13)
    at=23+(j%13)*3
    for f,u,q in ((1,0,.002),(at,0,.017),(at+16,.55,.044),(at+35,1,.023),(120,1,.001)):
     keys(o,f,(rad*cos(a)*u,.17+rad*sin(a)*u,.09+z1*sin(pi*u)),(q,q,q*1.26))
   for j in range(5):
    a=.37*j
    line82('vet_tia_nuoc',[(.08*cos(a),.19+.07*sin(a),.09),(.29*cos(a),.19+.31*sin(a),.56),(.54*cos(a),.21+.63*sin(a),.46),(.99*cos(a),.26+1.12*sin(a),.086)],.017,blu)
   prev=59;pos=(4.2,-7.41,4.45);sc_target=(0,.41,.36);span=6.88
 elif k in (21,30):
  from mathutils import Matrix
  ocean=mat('nuoc_den',(.030,.152,.211),.19,.11,trans=.32)
  darko=mat('nuoc_day',(.013,.073,.101),.28,.13)
  icefoam=mat('bot_dai',(.60,.789,.802),.44,0,.11)
  ripple=mat('song_phu',(.079,.368,.424),.22,.28,.01,.48)
  mist=fog('hoi_nuoc',(.62,.760,.80),.95,5.3)
  def wavegrid(n,nx,ny,w,l,h,offset=(0,0,0),mt=ocean,stage0=None):
   ps=[];fs=[]
   dx,dy,dz=offset
   for j in range(ny):
    yy=l*j/(ny-1)-l*.5
    for i in range(nx):
     xx=w*i/(nx-1)-w*.5
     a=math.exp(-((yy-l*.07)/(l*.156))**2)
     curl=a*(.58+.32*sin(xx/max(1,w*.12)+.44)+.099*cos(xx/max(.5,w*.027)))
     y=yy-l*.16*curl*cos(xx/(w*.14))
     z=h*max(.004, curl+.028*cos(xx*.21+yy*.33))
     ps.append((xx+dx,y+dy,z+dz))
   for j in range(ny-1):
    for i in range(nx-1):
     q=j*nx+i;fs.append((q,q+1,q+nx+1,q+nx))
   m=bpy.data.meshes.new(code+'_'+n);m.from_pydata(ps,[],fs);m.update()
   for q in m.polygons:q.use_smooth=True
   o=use(bpy.data.objects.new(m.name,m),n,mt,stage0)
   base=o.shape_key_add(name='Mat uon V1')
   drift=o.shape_key_add(name='Ngon nuoc cuon')
   for q in drift.data:
    x,y,z=q.co;g=min(1,max(0,(z-dz)/h))
    q.co.y-=l*.12*g*(.36+.63*sin(1.95*g))
    q.co.z+=h*.19*g*cos(x/max(.2,w*.047))
   for f,v in ((1,.07),(20,.21),(43,.76),(73,1),(103,.61),(120,.32)):
    drift.value=v;drift.keyframe_insert('value',frame=f)
   o.modifiers.new('goi_song','SUBSURF').levels=1
   return o
  def lmo(n,pt,r,mat0):
   m=bpy.data.curves.new(code+'_'+n,'CURVE');m.bevel_depth=r;m.bevel_resolution=1;m.dimensions='3D'
   q=m.splines.new('POLY');q.points.add(len(pt)-1)
   for x,a in zip(q.points,pt):x.co=(*a,1)
   o=bpy.data.objects.new(m.name,m);effects.objects.link(o);o.data.materials.append(mat0);return o
  H=7.8 if k==21 else 100.0
  W=18.4 if k==21 else 186.0;L=14.1 if k==21 else 150.0
  if k==21:
   root=Path(__file__).resolve().parents[2];pth=root/'nguon-co-san/glb/bien_bao.glb'
   assert pth.exists()
   before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(pth));bpy.context.view_layer.update()
   added=list(set(s.objects)-before);meshes=[o for o in added if o.type=='MESH']
   if meshes:
    a=max(meshes,key=lambda x:x.dimensions.x*x.dimensions.y)
    a.parent=None;a.rotation_euler=(0,0,0);a.location=(0,5.31,.64);a.dimensions=(19.7,10.1,1.02)
    a.data=a.data.copy();a.data.materials.clear();use(a,'dai_bien_nguon_noi_bo',darko,stage)
    for obj in added:
     if obj!=a:bpy.data.objects.remove(obj,do_unlink=True)
  else:
   far=bpy.data.collections.new(code+'_ban_xa_duoi_duong_chan_troi');s.collection.children.link(far)
   # Full near region by default; extra view collection is independently editable.
   q=wavegrid('song_xa',24,22,102,81,34,(102,65,.27),darko,far);far.hide_render=True
   q['goc_chon']='Dùng trên phối cảnh xa, không mô phỏng tai họa thật.'
  g=wavegrid('mat_song_thu',48 if k==30 else 42,37,W,L,H)
  block('nen_nuoc', (0,0,.011),(W*.65,L*.72,.016),darko,stage)
  def crest(i,u,w):
   nx=48 if k==30 else 42;ny=37;j=min(ny-1,max(0,int((.57+u)*36)))
   ix=max(0,min(nx-1,int(i)))
   n=j*nx+ix
   P=g.data.shape_keys.key_blocks[0].data[n].co
   Q=g.data.shape_keys.key_blocks[1].data[n].co
   cv=P.lerp(Q,w);cv.z+=H*.008
   return cv
  for j in range(17):
   x=(-.46+j*.054)*W
   h=H*(.57+.27*sin(x/(W*.12)+.44))
   y=.07*L-.10*L*(h/H)
   nx=48 if k==30 else 42; ix=int((.038+j*.054)*(nx-1))
   q=lmo('duong_bot_minh_hoa',[crest(ix+u,0,.07) for u in range(4)],H*.0051,icefoam)
   for frame,w in ((1,.07),(20,.21),(43,.76),(73,1),(103,.61),(120,.32)):
    for m,point in enumerate(q.data.splines[0].points):
     p0=crest(ix+m,.021*sin(j*.77+m*.58),w)
     point.co=(*p0,1);point.keyframe_insert(data_path='co',frame=frame)
   if j%2==1:
    r=block('mui_suong_tren_song',(0,0,0),(1,1,1),mist)
    for f,v in ((1,.08),(26,.29),(55,.58),(83,.98),(120,.54)):
     keys(r,f,(x,y-v*L*.108,h*(.85+.12*v)),(W*.046*v,L*.055*v,H*.109*v))
  for j in range(28):
   x=rng.uniform(-.44,.44)*W;h=H*(.58+.26*sin(x/(W*.12)+.44));yz=.10*L+rng.uniform(-.02,.05)*L
   o=ball('hat_bot_tach',(0,0,0),(1,1,1),icefoam,steps=10)
   for fr,t,q in ((1,0,.002),(31,.29,.006),(58,.64,.010),(88,1,.006),(120,1,.003)):
    keys(o,fr,(x+W*.044*t,yz-L*.30*t,h*(.78+.18*sin(t*pi))), (H*q,H*q*.91,H*q*.92))
  if k==21:
   rain=mat('mua_dem_tuong_trung',(.16,.39,.49),.53,0,.17)
   for j in range(21):
    x=rng.uniform(-.36,.36)*W;y=rng.uniform(-.27,.29)*L;z=H*(.76+.35*rng.random())
    q=lmo('mua_do_hoa',[(x,y,z),(x-.055*H,y+.031*H,z+.18*H)],H*.00195,rain)
    for f,w in ((1,0),(58,.7),(120,1)):keys(q,f,(.12*H*w,-.08*H*w,-.28*H*w))
  if k==30:
   lamp('anh_toan_song',(95,-135,174),285000,(.60,.82,1),108,(0,0,41))
   lamp('vien_anh_song',(-96,66,130),196000,(.52,.87,1),93,(0,0,32))
   for j in range(10):
    x=-.37*W+j*.078*W;y=-.18*L+.045*L*sin(j);z=3.6+.60*(j%4)
    d=block('manh_go_minh_hoa',(0,0,0),(1.08+(j%4)*.55,.42,.33),darko)
    for f,w in ((1,0),(40,.32),(69,.64),(120,1)):keys(d,f,(x+W*.020*w,y-L*.155*w,z+.58*sin(j+2*pi*w)),None,(.09*w,0,j*.25+.43*w))
   camB=bpy.data.objects.new(code+'_camera_canh_xa',bpy.data.cameras.new(code+'_lens_xa'));stage.objects.link(camB)
   camB.location=(213,-282,226);camB.data.type='ORTHO';camB.data.ortho_scale=295;camB.data.clip_end=1100;aim(camB,(0,0,44))
   s['quy_mo_tham_chieu_m']=100.
   pos=(78,-160,99);sc_target=(0,0,46);span=242;prev=57
  else:
   pos=(8.7,-16.9,8.6);sc_target=(0,0,2.88);span=21.5;prev=62
 elif k in (24,31,33):
  ember=mat('net_cam_tuong_trung',(.87,.23,.038),.38,emit=2.9)
  neon=mat('vien_sang_xam_hong',(.77,.37,.351),.31,emit=1.75)
  pearl=mat('net_xanh_lanh',(.092,.477,.715),.33,emit=2.3)
  faint=mat('nen_bong_dam',(.077,.091,.106),.78)
  def stroke(n,pts,r,m):
   d=bpy.data.curves.new(code+'_'+n,'CURVE'); d.dimensions='3D';d.bevel_resolution=1;d.bevel_depth=r;d.use_fill_caps=True
   poly=d.splines.new('POLY');poly.points.add(len(pts)-1)
   for q,(x,y,z) in zip(poly.points,pts):q.co=(x,y,z,1)
   o=bpy.data.objects.new(d.name,d);return use(o,n,m)
  if k==24:
   centre=token('vet_troi_hu_cau')
   for j in range(27):
    angle=(j-13)*.36;edge=.25+.12*(j%4);lag=.15*j
    count=13+j%4;powers=[1-i/19 for i in range(count)]
    v=[]
    for i,fade in enumerate(powers):
     u=i/17
     v.append((-2.75+4.65*u+edge*fade*cos(angle), 2.48-3.87*u+edge*fade*sin(angle)+lag*.12, 3.54-2.03*u+edge*cos(angle+.71)*fade+.20*sin(pi*u)))
    p=stroke('net_khi_quyen',v,(.010+.009*(j%5)/4),ember if j%4 else neon);p.parent=centre
   smog=fog('man_troi_toi',(.214,.109,.073),.30,3.8,stretch=1.36,glow=False)
   for j in range(6):
    b=block('mang_sang_loang',(0,-1.1+j*1.25,.92+j*.163),(1.04+j*.16,2.3,1.38),smog);b.parent=centre
   for j in range(20):
    a=(j-9.5)*.312;q=ball('manh_sang_roi',(0,0,0),(1,1,1),neon if j%5==0 else ember,steps=8)
    for f,u,t0 in ((1,0,.0008),(21,.18,.032),(57,.65,.062),(97,.99,.020),(120,1,.0003)):
     keys(q,f,(.40*cos(a)+u*1.94*sin(a),-1.02+(j%5)*.203+u*(2.52+.292*(j%4)),.94+1.30*sin(pi*u)*(.22+.114*(j%8))), (t0,t0*.52,t0*.72))
    q.parent=centre
   for f,y,z in ((1,1.8,1.44),(54,0,.60),(120,-1.4,.032)):keys(centre,f,(0,y,z))
   prev=54;pos=(5.3,-9.9,5.95);sc_target=(0,.3,2.0);span=8.1
  elif k==31:
   # One abstract white flash, simple expanding illustration, no physical blast or real-world data.
   flash=mat('chop_trang_mot',(.85,.91,1.0),r=.8,emit=0)
   p=ball('chop_trang_ngan',(0,0,.68),(1,1,1),flash,steps=13)
   shade_anim(flash,[(1,0),(24,0),(27,5.1),(31,0),(120,0)])
   for f,j in ((1,.001),(24,.001),(27,1),(31,.001),(120,.001)):keys(p,f,None,(j,j*.71,j*.88))
   ring0=ring('luon_sang_tuong_trung',(0,0,.077),1.11,.093,neon)
   for f,v in ((1,.0001),(26,.156),(38,1.02),(63,2.26),(88,.002),(120,.0001)):keys(ring0,f,None,(v,v,.88))
   flare=ball('cau_anh_tuong_trung',(0,0,.6),(1,1,1),ember,steps=18)
   for f,u in ((1,.0001),(25,.03),(32,.72),(48,.98),(66,.43),(82,.001),(120,.0001)):keys(flare,f,(0,0,.20+u), (u,u*.72,u*.91))
   haze=fog('cot_khoi_do_hoa',(.199,.186,.242),.68,3.9,glow=False)
   for j in range(8):
    o=block('lop_may_phim',(0,0,.5),(1,1,1),haze)
    por=(j-3.5)*.85
    for f,v,g in ((1,.05,.002),(27,.10,.08),(48,1.00,.84),(73,1.24,1.21),(120,1.7,.43)):
     keys(o,f,(.34*v*sin(j*1.71),.22*v*cos(j*.45),.31+v*(.3+.31*j)),(g*(1.12-.07*j),g*.72,g*.51))
   prev=42;pos=(4.84,-9.72,5.48);sc_target=(0,0,1.1);span=9.18
  else:
   src=next((Path(__file__).resolve().parents[2]/'tai-san/MAY').glob('MAY-008-*'))/'MAY-008.blend'
   with bpy.data.libraries.load(str(src),link=False) as (a,b):b.collections=['MAY-008_model']
   C=b.collections[0];s.collection.children.link(C);s.frame_set(1);bpy.context.view_layer.update()
   pts=[];DG=bpy.context.evaluated_depsgraph_get()
   for o in C.all_objects:
    if o.type not in ('MESH','CURVE') or o.hide_render:continue
    eo=o.evaluated_get(DG);me=eo.to_mesh()
    pts.extend(eo.matrix_world@me.vertices[i].co for i in range(0,len(me.vertices),max(1,len(me.vertices)//240)))
    eo.to_mesh_clear()
   assert len(pts)>500
   for o in list(C.objects):bpy.data.objects.remove(o,do_unlink=True)
   bpy.data.collections.remove(C)
   mi_z=min(p.z for p in pts);scale=3.66/(max(p.z for p in pts)-mi_z)
   rng.shuffle(pts);pts=[Vector((p.x*scale,p.y*scale,(p.z-mi_z)*scale+.07)) for p in pts[:716]]
   verts=[];f=[]
   for j,p in enumerate(pts):
    r=.021+.029*rng.random();n=6*j
    verts.extend([p+Vector(v)*r for v in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))])
    f.extend(tuple(n+q for q in a) for a in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)))
   m=bpy.data.meshes.new(code+'_vat_vo_trau_sat');m.from_pydata(verts,[],f);m.update()
   o=bpy.data.objects.new(m.name,m);use(o,'hat_khoi_hinh_trau_sat',ember)
   o.shape_key_add(name='Dáng Trâu Sắt nội bộ'); key=o.shape_key_add(name='Tản cam hư cấu')
   offsets=[Vector((rng.uniform(-2.9,3.1),rng.uniform(-1.6,1.3),rng.uniform(-.75,1.48))) for j in pts]
   for i,p in enumerate(key.data):
    p.co+=offsets[i//6];p.co.z=max(.055,p.co.z)
   for f0,amp in ((1,0),(19,0),(54,1),(63,1),(82,.58),(112,0),(120,0)):
    key.value=amp;key.keyframe_insert('value',frame=f0)
   seed=ball('hat_goi_quay_ve',(0,-.12,2.49),(.091,.109,.088),pearl)
   for f,z in ((1,2.49),(58,1.45),(86,1.92),(112,2.49)):keys(seed,f,(0,-.12,z))
   s['dao_nguoc']='Đổi playback hoặc đổi cặp key 1–54 và 63–112. Không mô phỏng phá hủy vật lý.'
   s['nguon_noi_bo']='MAY-008.blend, mẫu bề mặt chỉnh kích thước chỉ dùng để tạo hạt.'
   prev=87;pos=(5.72,-9.65,4.51);sc_target=(0,0,1.8);span=8.26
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
