"""Đạo cụ V1: 10 mô hình ngoài nguyên bản, không cấu tạo vận hành."""
from pathlib import Path
import bpy,sys,math,time,resource,random,json
from mathutils import Vector
from math import pi,cos,sin
def build(code,where):
 out=Path(where);out.mkdir(parents=True,exist_ok=True);k=int(code[-3:]);t=time.monotonic();rnd=random.Random(2097000+k)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 def coll(n):
  c=bpy.data.collections.new(code+'_'+n);s.collection.children.link(c);return c
 stage=coll('preview'); group=coll('asset')
 anchor=bpy.data.objects.new(code+'_root',None);group.objects.link(anchor)
 twin=k>=51; off=0; parent=anchor
 def md(n,col,r=.58,met=0,bad=None,glow=0,trans=0):
  m=bpy.data.materials.new(code+'_'+n);m.diffuse_color=(*col,1);m.use_nodes=True
  N=m.node_tree.nodes;L=m.node_tree.links;a=N['Principled BSDF'];a.inputs['Base Color'].default_value=(*col,1);a.inputs['Metallic'].default_value=met;a.inputs['Roughness'].default_value=r;a.inputs['Transmission Weight'].default_value=trans
  if glow:a.inputs['Emission Color'].default_value=(*col,1);a.inputs['Emission Strength'].default_value=glow
  if bad:
   tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=7.5;no.inputs['Detail'].default_value=4;L.new(tc.outputs['Generated'],no.inputs[0]);b=N.new('ShaderNodeValToRGB');b.color_ramp.elements[0].position=.38;b.color_ramp.elements[0].color=(*col,1);b.color_ramp.elements[1].position=.73;b.color_ramp.elements[1].color=(*bad,1);L.new(no.outputs[0],b.inputs[0]);L.new(b.outputs[0],a.inputs[0])
  return m
 tire=md('cao_su',(.024,.028,.028),.85,0,(.066,.055,.039))
 steel=md('thep',(.28,.31,.32),.46,.67);dark=md('gang',(.065,.076,.079),.59,.56)
 orange=md('son_vang',(.61,.32,.056),.52,.34); cream=md('mau_chu',(.79,.67,.44),.55)
 olive=md('son_xanh',(.14,.216,.187),.54,.42);paper=md('giay',(.51,.429,.268),.78)
 ice=md('anh_tin_hieu',(.89,.208,.037),.37,.18,glow=2.0,trans=.22)
 glass=md('kinh',(.82,.88,.78),.12,0,trans=.88)
 def bind(o,n,m,p=True):
  o.name=code+'_'+n
  for g in tuple(o.users_collection):g.objects.unlink(o)
  (group if p else stage).objects.link(o)
  if m:o.data.materials.append(m)
  if p:o.parent=parent
  return o
 def box(n,p,sz,m,b=.012,rotation=(0,0,0)):
  bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rotation);o=bind(bpy.context.object,n,m);o.dimensions=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if b:q=o.modifiers.new('bo canh','BEVEL');q.width=b;q.segments=1;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 def cyl(n,p,r,h,m,axis='z',N=20):
  rot=(0,pi/2,0) if axis=='x' else ((pi/2,0,0) if axis=='y' else (0,0,0))
  bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=h,location=p,rotation=rot);o=bind(bpy.context.object,n,m)
  for f in o.data.polygons:
   if len(f.vertices)==4:f.use_smooth=True
  q=o.modifiers.new('mep','BEVEL');q.width=min(r*.12,h*.18,.008);q.segments=1;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 def lathe(n,p,profile,m,steps=24):
  v=[];f=[]
  for r,z in profile:
   for j in range(steps):a=j*2*pi/steps;v.append((r*cos(a),r*sin(a),z))
  for i in range(len(profile)-1):
   for j in range(steps):a=i*steps+j;b=i*steps+(j+1)%steps;f.append((a,b,b+steps,a+steps))
  f.extend([tuple(reversed(range(steps))),tuple(range(len(v)-steps,len(v)))])
  me=bpy.data.meshes.new(code+'_'+n);me.from_pydata(v,[],f);me.update();me.materials.append(m)
  for q in me.polygons:
   if len(q.vertices)==4:q.use_smooth=True
  o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent;o.location=p;return o
 def line(n,p,r,m,closed=False):
  d=bpy.data.curves.new(code+'_'+n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=0;d.resolution_u=1;d.use_fill_caps=True
  s0=d.splines.new('POLY');s0.points.add(len(p)-1)
  for z,a in zip(s0.points,p):z.co=(*a,1)
  s0.use_cyclic_u=closed
  o=bpy.data.objects.new(d.name,d);group.objects.link(o);o.parent=parent;o.data.materials.append(m);return o
 def badge(n,phrase,p,size,m=cream):
  c=bpy.data.curves.new(code+'_'+n,'FONT');c.body=phrase;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.resolution_u=3
  o=bpy.data.objects.new(c.name,c);group.objects.link(o);o.parent=parent;o.location=p;o.rotation_euler.x=pi/2;o.data.materials.append(m)
 def origin(n,x):
  o=bpy.data.objects.new(code+'_'+n,None);group.objects.link(o);o.parent=anchor;o.location.x=x;return o
 target=(0,0,.15);span=.95
 if k==28:
  s0=.526;steps=48;profile=[(.31,-.185),(.34,-.214),(.435,-.210),(.514,-.166),(.526,-.12),(.538,.037),(.521,.173),(.46,.213),(.35,.218),(.31,.17),(.31,-.185)]
  v=[(rr*cos(j*2*pi/steps),y,s0+rr*sin(j*2*pi/steps)) for rr,y in profile for j in range(steps)]
  f=[(i*steps+j,i*steps+(j+1)%steps,(i+1)*steps+(j+1)%steps,(i+1)*steps+j) for i in range(len(profile)-1) for j in range(steps)]
  me=bpy.data.meshes.new(code+'_lop_thao');me.from_pydata(v,[],f);me.materials.append(tire)
  o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=anchor
  for ff in me.polygons:ff.use_smooth=True
  for j in range(19):
   a=j*2*pi/19
   for side in (-1,1):
    aa=a+.087*side
    plate=box('gai_mon',( .529*cos(aa),side*.087,s0+.529*sin(aa) ),(.061,.126,.022),tire,.007,rotation=(0,pi/2-aa,0))
  cracks=md('nut_den',(.014,.015,.014),.84)
  for j in range(23):
   a=rnd.uniform(0,2*pi);ds=rnd.uniform(.015,.065)
   points=[((.465+x*.014)*cos(a+ds*x*.45),-.208+(x-1)*.006,s0+(.465+x*.014)*sin(a+ds*x*.45)) for x in range(3)]
   line('not_ran',points,.0029,cracks)
  target=(0,0,.53);span=2.26
 elif k==39:
  cyl('de_bat',(0,0,.042),.108,.084,dark)
  cyl('vien_kep',(0,0,.082),.103,.032,steel)
  lathe('chup_tin_hieu',(0,0,0),[(.083,.091),(.079,.192),(.070,.223),(.041,.242),(.01,.242)],ice)
  for i in range(12):
   a=i*pi/6;line('gan_kinh',[(.08*cos(a),.08*sin(a),.105),(.075*cos(a),.075*sin(a),.189),(.056*cos(a),.056*sin(a),.229)],.0027,orange)
  box('tam_chu',(0,-.107,.049),(.118,.021,.032),dark,.008)
  badge('so_thu','TÍN HIỆU',(0,-.119,.052),.021)
  target=(0,0,.124);span=.58
 elif k==49:
  box('vo_radio',(0,0,.084),(.341,.172,.168),olive,.022)
  box('mat_radio',(0,-.091,.093),(.322,.036,.139),dark,.017)
  box('kinh_tan_so',(-.061,-.113,.126),(.143,.012,.043),md('kinh_hu_cau',(.084,.18,.19),.31,.18),.006)
  badge('kenh','SÓNG 09',(-.061,-.121,.126),.021);badge('chu','TẦN SỐ',(-.06,-.117,.089),.013)
  for x in (-.118,-.044,.028,.107):
   cyl('nut',(x,-.120,.060),.018,.028,steel,'y',18)
  for z in (.089,.102,.115,.128,.141):
   box('khe_loa',(.100,-.116,z),(.092,.01,.004),steel,.002)
  line('ang_ten',[[(.126,.056,.16),(.172,.057,.249),(.224,.062,.402)][i] for i in range(3)],.006,steel)
  line('quai_radio',[(-.10,.019,.165),(-.10,.02,.212),(.099,.02,.212),(.099,.019,.165)],.013,dark)
  target=(.02,0,.182);span=.77
 else:
  sp={51:.50,53:.64,55:.205,56:.68,57:.69,59:.43,60:.42}[k]
  for worn in (0,1):
   parent=origin('ban_da_dung' if worn else 'ban_moi',(-.52 if not worn else .52)*sp)
   cm=md('vo_cu' if worn else 'vo_moi',(.52,.191,.055) if k in (51,59) else (.16,.257,.212),.54,.42,(.122,.094,.073) if worn else None)
   if k==51:
    box('than_can',(0,0,.166),(.232,.111,.332),cm,.026)
    line('quai_can',[(-.092,0,.31),(-.089,0,.359),(-.052,0,.376),(.048,0,.376),(.079,0,.332)],.016,cm)
    cyl('nap_kin',(.076,0,.349),.031,.035,dark,'z',18)
    box('gan_doc',(0,-.060,.170),(.163,.013,.217),cm,.013)
    line('dan_gan',[(a,.063,z) for a,z in [(-.066,.092),(.063,.249)]],.008,steel if worn else cm)
    badge('dung_tich','5 L',(0,-.069,.166),.059)
    badge('nhan_hu_cau','KHO 09',(0,-.070,.109),.027)
   elif k==53:
    blu=md('xanh_can_nuoc',(.121,.34,.46),.51,.08,(.087,.193,.220) if worn else None)
    lathe('than_thung',(0,0,0),[(.139,0),(.157,.032),(.153,.104),(.153,.345),(.143,.409),(.081,.433),(.060,.438)],blu)
    cyl('nut_nap',(0,0,.462),.066,.052,dark)
    for x in (-1,1):line('khuyen_quai',[(x*.123,0,.356),(x*.168,0,.367),(x*.181,0,.435)],.013,steel)
    box('the_nuoc',(0,-.155,.240),(.147,.016,.112),cream,.008)
    badge('nhan','NƯỚC',(0,-.165,.25),.037,dark)
    badge('ma_nuoc','N-09',(0,-.165,.212),.019,dark)
   elif k==55:
    tin=md('ton_hop',(.48,.46,.39),.42,.58,(.19,.145,.095) if worn else None)
    lathe('than_hop',(0,0,0),[(.056,.003),(.058,.007),(.058,.123),(.056,.128)],tin)
    for z in (.008,.12):cyl('ven_day',(0,0,z),.061,.008,tin)
    # Worn label leaves a shorter wrap and reveals the steel.
    a0=.35 if worn else 0;a1=5.89 if worn else 6.27
    pts=[(.059*cos(a0+(a1-a0)*j/36),.059*sin(a0+(a1-a0)*j/36),z) for z in (.027,.105) for j in range(37)]
    me=bpy.data.meshes.new(code+'_nhan_giay');me.from_pydata(pts,[],[(i,i+1,i+38,i+37) for i in range(36)]);me.materials.append(md('nhan_cu',(.57,.386,.19),.79,0,(.21,.149,.08) if worn else None))
    o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent
    badge('ten_hop','KHO 9',(0,-.060,.076),.028,dark)
    line('khoen_nap',[(.016*cos(j*pi/12),.010*sin(j*pi/12),.133) for j in range(24)],.0036,steel,True)
   elif k==56:
    cloth=md('vai_bao',(.409,.322,.177),.88,0,(.20,.154,.078) if worn else None)
    v=[];N=30;rows=[(.02,.15,.105),(.065,.201,.146),(.28,.193,.137),(.47,.160,.112),(.515,.14,.091)]
    for k0,(z,rx,ry) in enumerate(rows):
     for j in range(N):
      a=2*pi*j/N;d=1+.07*sin(3*a+.5*k0)+.04*cos(5*a+.1*k0)
      v.append((rx*cos(a)*d,ry*sin(a)*d,z+.014*sin(7*a)*(k0/4)))
    f=[tuple(reversed(range(N))),tuple(range(4*N,5*N))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for j in range(N) for i in range(4)]
    me=bpy.data.meshes.new(code+'_bao');me.from_pydata(v,[],f);me.materials.append(cloth)
    for z in me.polygons:z.use_smooth=True
    o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent;q=o.modifiers.new('nep bao','SUBSURF');q.levels=1;q.render_levels=1
    line('mieng_khau',[(j*.018-.13,-.037+.009*sin(j*.8),.509+.009*cos(j*.6)) for j in range(15)],.0043,cream)
    box('tu_igao',(0,-.142,.294),(.153,.008,.103),paper,.009)
    badge('ten_bao','GẠO',(0,-.149,.299),.054,dark)
   elif k==57:
    box('thung_pin',(0,0,.068),(.390,.270,.135),cm,.019)
    for x in (-1,1): box('vach_thung',(x*.182,0,.15),(.035,.26,.178),cm,.009)
    for y in (-1,1): box('vach_hong',(0,y*.123,.159),(.36,.028,.171),dark,.009)
    for x in (-.112,0,.112):
     for y in (-.062,.062):
      cyl('pin_do_hoa',(x,y,.169),.039,.154,orange);cyl('hat_pin',(x,y,.249),.024,.014,dark)
    box('nap_roi',(0,.113,.264),(.386,.071,.06),cm,.016,rotation=(.57,0,0))
    box('the_pin',(0,-.142,.103),(.187,.014,.073),paper,.006)
    badge('chu_pin','PIN 09',(0,-.151,.108),.034,dark)
   elif k==59:
    cyl('than_bep',(0,0,.072),.144,.144,cm)
    cyl('vien_gang',(0,0,.161),.145,.032,dark)
    for j in range(3):
     a=2*pi*j/3
     box('chan_kieng',(.106*cos(a),.106*sin(a),.191),(.108,.028,.042),steel,.008,rotation=(0,0,a))
    cyl('mat_nau_gia',(0,0,.180),.044,.023,steel)
    cyl('nut_ben_mat',(0,-.149,.089),.023,.031,dark,'y',18)
    badge('ma_bep','BẾP 9',(0,-.148,.047),.026)
   elif k==60:
    lathe('de_lantern',(0,0,0),[(.095,0),(.106,.032),(.102,.066),(.082,.074)],cm)
    lathe('chup_kinh',(0,0,0),[(.061,.073),(.076,.145),(.081,.214),(.061,.265),(.057,.284)],glass)
    cyl('chup_den',(0,0,.291),.091,.048,steel)
    lathe('mieng_noc',(0,0,0),[(.084,.31),(.068,.334),(.047,.35),(.017,.354)],cm)
    cyl('bong_ao',(0,0,.144),.025,.10,md('mat_am',(.91,.42,.065),.50,.0,glow=.76))
    for side in (-1,1):
     line('gong_bao_ve',[(side*.082,0,.04),(side*.123,0,.128),(side*.122,0,.256),(side*.068,0,.298)],.013,steel)
    line('quai_xach',[(.101*cos(a*pi/24),0,.31+.101*sin(a*pi/24)) for a in range(25)],.008,steel)
    box('the_den',(0,-.106,.035),(.122,.014,.037),cm,.008)
    badge('ten_den','ĐÈN 9',(0,-.114,.036),.022)
    for si in (-1,1):box('neo_quai',(si*.094,0,.294),(.038,.035,.044),steel,.009)
  highs={51:.38,53:.49,55:.135,56:.54,57:.28,59:.20,60:.42};target=(0,0,highs[k]*.47)
  span=max(sp*2.20,highs[k]*2.38)
 def number(o,dg):
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();n=len(m.loop_triangles);e.to_mesh_clear();return n
 normals=[o for o in group.objects if o.type in ('MESH','FONT','CURVE')]
 dg=bpy.context.evaluated_depsgraph_get();tri=sum(number(o,dg) for o in normals)
 if tri>3000:
  for o in list(normals):
   n=number(o,dg)
   if n<=47:continue
   if o.type in ('FONT','CURVE'):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);x=bpy.data.objects.new(o.name+'_baked',me)
    group.objects.link(x);x.parent=o.parent;x.matrix_local=o.matrix_local.copy();nm=o.name;bpy.data.objects.remove(o,do_unlink=True);x.name=nm;o=x
   d=o.modifiers.new('Gioi han luoi 3k','DECIMATE');d.ratio=max(.18,min(.72,2450/tri))
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  tri=sum(number(o,dg) for o in group.objects if o.type in ('MESH','FONT','CURVE'))
 assert 0<tri<=3000,(code,tri)
 floor=md('tien_canh',(.146,.155,.158),.81)
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.004));bind(bpy.context.object,'san_preview',floor,False)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 sc=max(.35,span);z=max(.08,target[2])
 for j,(p,e,c) in enumerate([((2.1,-2.9,4.2),260,(1,.84,.73)),((-2,-1.2,2.4),116,(.65,.80,1)),((.53,2.3,3.7),291,(.89,.93,1))]):
  d=bpy.data.lights.new(code+'_studio','AREA');d.energy=e*sc**2;d.color=c;d.size=2.8*sc;o=bpy.data.objects.new(d.name,d);stage.objects.link(o);o.location=Vector(p)*sc;aim(o,target)
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.30,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.location=(1.10*sc,-3.4*sc,2.19*sc);aim(cam,target)
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,tam_giac=tri,nguon='Mô hình ngoài và vật liệu nguyên bản của dự án, dấu hiệu hư cấu. Chỉ dùng làm đạo cụ hình ảnh V1.'),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
