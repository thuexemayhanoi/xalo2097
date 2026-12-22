"""Đạo cụ phi chức năng cho cảnh gara; hình dáng đọc được ở bản V1."""
import bpy, math, sys, time, json, resource
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
def build(code,dest):
 start=time.monotonic();i=int(code.split('-')[1])
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 src=ROOT/'nguon-co-san/trau-sat-gara/scene.py';g={'bpy':bpy}
 exec(compile(src.read_text().split('# ---------- materials\n')[1].split('# ---------- geometry helpers')[0],str(src),'exec'),g)
 m=g['STEEL']; dark=g['DARK']; rust=g['PATCH']; wood=g['WOOD']; p=g['PAINT']; chrome=g['CHROME']; led=g['emis'](code+'_tin_hieu',(1,.48,.18),2)
 def mesh(n,points,faces,mat):
  data=bpy.data.meshes.new(code+'_'+n);data.from_pydata(points,[],faces);data.update();o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);data.materials.append(mat);return o
 def box(n,at,d,mat,be=.005,rot=0):
  bpy.ops.mesh.primitive_cube_add(size=1,location=at);o=bpy.context.object;o.name=code+'_'+n;o.dimensions=d
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=rot
  if be:
   f=o.modifiers.new('mep','BEVEL');f.width=be;f.segments=2
  o.data.materials.append(mat);return o
 def tube(n,a,b,r,mat,r2=None,N=18):
  a,b=Vector(a),Vector(b);u=b-a
  bpy.ops.mesh.primitive_cone_add(vertices=N,radius1=r,radius2=r if r2 is None else r2,depth=u.length,location=(a+b)/2)
  o=bpy.context.object;o.name=code+'_'+n;o.rotation_euler=u.to_track_quat('Z','Y').to_euler();o.data.materials.append(mat);return o
 def arc(n,at,r,th,begin,end,mat):
  x,y,z=at;v=[];f=[]
  for j in range(25):
   a=begin+(end-begin)*j/24;cc=math.cos(a);ss=math.sin(a)
   for rad,dz in [(r-th,0),(r,0),(r,.012),(r-th,.012)]:v.append((x+rad*cc,y+rad*ss,z+dz))
   if j:
    for k in range(4):f.append((4*(j-1)+k,4*j+k,4*j+(k+1)%4,4*(j-1)+(k+1)%4))
  f.extend([(0,1,2,3),(99,98,97,96)]);return mesh(n,v,f,mat)
 def wires(n,pts,r,mat):
  d=bpy.data.curves.new(code+'_'+n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
  sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
  for p1,q in zip(sp.points,pts):p1.co=(*q,1)
  o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);d.materials.append(mat)
 if i==1:
  for j,k in enumerate((.68,.85,1.02,1.18,1.34)):
   x=(j-2)*.075
   box('than',(x,0,.015),(.018*k,.18*k,.016),m,.005)
   arc('mieng_co_le',(x,-.093*k,.006),.032*k,.012*k,.72*math.pi,2.28*math.pi,rust)
   arc('vong',(x,.104*k,.005),.023*k,.010*k,0,2*math.pi,chrome)
 elif i==2:
  box('can',(0,.06,.023),(.044,.22,.033),rust,.01)
  box('goc_ham',(0,-.060,.026),(.115,.055,.035),m,.008)
  box('ham_tinh',(-.043,-.104,.027),(.029,.076,.037),m,.007)
  box('ham_truot',(.039,-.093,.028),(.022,.061,.038),chrome,.007)
  tube('num_khia',(-.021,-.044,.035),(.031,-.044,.035),.019,dark,N=14)
 elif i==3:
  box('de',(0,0,.022),(.25,.28,.044),rust,.01)
  tube('than_kich',(0,0,.044),(0,0,.21),.075,p)
  tube('truc',(0,0,.21),(0,0,.27),.033,chrome)
  tube('mam',(0,0,.27),(0,0,.29),.057,m)
  tube('tay_bom',(.053,.03,.085),(.15,.29,.15),.017,m)
 elif i in (4,6):
  wide=.42 if i==4 else .50
  box('vo',(0,0,.17),(wide,.51 if i==4 else .62,.33),p if i==4 else dark,.025)
  if i==6:
   for j in range(7):box('tan_nhiet',(.254,-.19+j*.064,.19),(.012,.033,.115),m,.002)
   box('vien_xanh',(0,-.291,.29),(.33,.018,.015),g['emis']('tin_hieu_lanh',(.07,.42,.83),1.3))
  box('mat',(0,-.261,.17),(wide*.92,.035,.3),rust,.016)
  for j in range(8):box('lo_gio',((j-3.5)*.032,-.283,.10),(.014,.008,.076),dark,.002)
  for x in [-.085,.085]:tube('nut',(x,-.282,.24),(x,-.307,.24),.024,chrome)
  box('man_hinh',(0,-.284,.262),(.075,.010,.034),led,.003)
  wires('quai',[(-.10,0,.33),(-.10,0,.39),(.10,0,.39),(.10,0,.33)],.014,dark)
  desttip=(.33,-.38,.025)
  wires('day',[(.11,-.27,.08),(.24,-.4,.02),(.46,-.43,.014),(.54,-.25,.02),desttip],.012,dark)
  tube('dau_cam',desttip,(.30,-.50,.047),.019,m if i==4 else rust,r2=.01)
 elif i==5:
  box('mat_na',(0,0,.142),(.245,.10,.28),dark,.038)
  box('khung_kinh',(0,-.057,.184),(.184,.026,.072),rust,.008)
  box('kinh',(0,-.076,.184),(.142,.014,.052),g['GLASS'],.005)
  wires('dai_sau',[(-.09,.048,.21),(-.11,.14,.23),(0,.18,.22),(.11,.14,.23),(.09,.048,.21)],.014,m)
 elif i==7:
  tube('vo_motor',(0,-.02,.055),(0,.17,.055),.042,rust,r2=.035)
  box('truyen_dong',(0,-.06,.062),(.09,.08,.07),m,.012)
  tube('dia',(0,-.12,.026),(0,-.12,.034),.071,dark,N=36)
  arc('chan_dia',(0,-.12,.034),.078,.020,-.3,3.9,m)
  tube('can_phu',(-.035,-.059,.069),(-.154,-.059,.069),.019,dark)
 elif i==8:
  tube('can',(0,.18,.039),(0,-.19,.039),.021,wood,r2=.027)
  box('dau_bua',(0,-.195,.046),(.176,.065,.080),rust,.01)
  for side in [-1,1]:box('mat_dap',(side*.087,-.195,.046),(.018,.072,.084),m,.003)
 elif i==9:
  for j in range(4):
   x=(j-1.5)*.055;k=.68+j*.18
   tube('can',(x,.095*k,.022),(x,.016,.022),.018,p if j%2 else dark,r2=.021)
   tube('mui',(x,.016,.022),(x,-.105*k,.022),.005,chrome,r2=.0028)
   box('dau_det',(x,-.108*k,.022),(.011,.012,.004),m,.001)
 elif i==10:
  box('mat_ban',(0,0,.94),(1.70,.74,.078),wood,.012)
  box('ke_duoi',(0,0,.26),(1.64,.64,.040),m,.006)
  for x in [-.76,.76]:
   for y in [-.30,.30]:box('chan',(x,y,.458),(.068,.068,.916),rust,.008)
  for j in range(3):box('ngan',(.51,-.01,.64+.08*j),(.53,.61,.069),m,.008)
 elif i==11:
  box('de',(0,0,.023),(.27,.23,.046),rust,.012)
  tube('mam_xoay',(0,0,.044),(0,0,.083),.104,m)
  box('than',(0,.017,.12),(.25,.30,.086),p,.017)
  for y in [-.115,.15]:
   box('ham',(0,y,.185),(.235,.057,.085),rust,.005)
   box('mat_ham',(0,y*.84,.208),(.226,.016,.039),chrome,.002)
  tube('vit',(0,-.25,.12),(0,-.138,.12),.021,chrome)
  tube('tay_quay',(-.118,-.247,.12),(.118,-.247,.12),.011,m)
 elif i==12:
  box('than',(0,0,.49),(.64,.40,.74),p,.027)
  box('nap',(0,0,.878),(.70,.46,.050),dark,.012)
  for j in range(4):
   z=.22+j*.16;box('mat_ngan',(0,-.208,z),(.55,.032,.126),rust,.004)
   box('tay_ngan',(0,-.234,z+.013),(.31,.021,.014),chrome,.003)
  for x in [-.24,.24]:
   for y in [-.13,.13]:tube('banh',(x-.026,y,.065),(x+.026,y,.065),.061,dark)
 elif i==13:
  for x in [-.29,.29]:
   box('de',(x,-.26,.08),(.095,1.31,.12),p,.014)
   tube('banh',(x-.033,-.77,.06),(x+.033,-.77,.06),.055,dark)
  box('dam_ngang',(0,.30,.11),(.67,.11,.16),rust,.01)
  tube('cot',(0,.30,.14),(0,.36,1.66),.066,p,N=4)
  tube('can_cau',(0,.35,1.56),(0,-.75,1.79),.048,p,N=4)
  tube('truc',(0,.29,.48),(0,-.17,1.57),.047,m)
  wires('moc',[(0,-.76,1.77),(0,-.76,1.60),(.034,-.76,1.54),(.092,-.76,1.58),(.09,-.76,1.64)],.017,m)
 elif i==14:
  tube('binh',(0,-.42,.30),(0,.42,.30),.207,p)
  for y in [-.42,.42]:tube('nap',(0,y,.30),(0,y+(.04 if y>0 else -.04),.30),.205,rust,r2=.14)
  box('cum_may',(0,.01,.65),(.35,.35,.24),dark,.032)
  tube('dong_ho',(0,-.18,.61),(0,-.214,.61),.08,chrome)
  tube('mat_dong_ho',(0,-.215,.61),(0,-.22,.61),.066,led)
  for x in [-.16,.16]:tube('banh',(x-.04,.32,.10),(x+.04,.32,.10),.10,dark)
 elif i==15:
  box('than_may',(0,0,.238),(.105,.29,.088),p,.024)
  tube('dau_siet',(0,-.124,.24),(0,-.203,.24),.037,m,N=12)
  tube('chup_luc_giac',(0,-.196,.24),(0,-.244,.24),.028,rust,N=6)
  tube('tay_cam',(0,.06,.215),(0,.087,.051),.032,dark,N=12)
  box('chan_pin',(0,.088,.032),(.125,.11,.06),rust,.015)
 elif i==16:
  for side in [-1,1]:
   tube('chan',(0,0,.045),(side*.28,-.19,.045),.02,m)
   tube('chan',(0,0,.045),(side*.28,.19,.045),.02,m)
  tube('cot',(0,0,.045),(0,0,1.18),.029,p)
  box('vo_den',(0,0,1.22),(.289,.13,.18),dark,.018)
  box('mat_den',(0,-.072,1.22),(.249,.022,.136),led,.009)
 elif i==17:
  for y in [-.13,.13]:tube('dia',(0,y,.24),(0,y+.025,.24),.225,rust,N=36)
  tube('loi',(0,-.14,.24),(0,.15,.24),.094,m)
  pts=[(.13*math.cos(j*.14),-.11+.22*j/176,.24+.13*math.sin(j*.14)) for j in range(177)]
  wires('cuon',pts,.016,dark)
  wires('chui',[(.11,.11,.3),(.33,.12,.25),(.40,.05,.08),(.38,-.13,.02)],.015,dark)
 elif i==18:
  for j in range(17):
   pts=[(.052*math.cos(t*math.pi/14),.071*math.sin(t*math.pi/14),0) for t in range(29)]
   if j%2:pts=[(a*.42,b,a*.85) for a,b,c in pts]
   x=.16*math.sin(j*.33);y=(j-8)*.082;z=.055 if j%2 else .017
   wires('mat_xich',[(a+x,b+y,c+z) for a,b,c in pts],.011,rust if j%3 else m)
 elif i==19:
  box('vo',(0,0,.277),(.233,.144,.196),p,.037)
  for sign in [-1,1]:
   z=.47 if sign==1 else .065
   wires('moc',[(0,0,z+.08*sign),(.042,0,z+.045*sign),(.036,0,z-.013*sign),(-.032,0,z-.025*sign),(-.063,0,z+.03*sign)],.017,chrome)
  for x in [-.06,.06]:
   for j in range(9):
    vars=[]
    for k in range(17):
     a=k*math.pi/8;vars.append((x+.028*math.cos(a) if j%2 else x,.028*math.cos(a) if not j%2 else 0,.193-j*.012+.023*math.sin(a)))
    wires('xich',vars,.005,rust)
 elif i==20:
  tube('thung',(0,0,.014),(0,0,.63),.233,dark,N=48)
  for z in [.038,.14,.49,.61]:tube('dai',(0,0,z-.019),(0,0,z+.019),.245,rust,N=48)
  tube('nap',(0,0,.626),(0,0,.65),.235,m,N=48)
  tube('nut',(.10,0,.649),(.10,0,.675),.039,chrome,N=24)
  box('nhan',(0,-.234,.39),(.21,.013,.095),p,.002)
 elif i==21:
  tube('pheu',(0,0,.12),(0,0,.345),.027,p,r2=.139,N=40)
  tube('ong',(0,0,.006),(0,0,.129),.028,p,N=25)
  arc('mieng',(0,0,.347),.145,.011,0,2*math.pi,m)
  tube('long_toi',(0,0,.345),(0,0,.351),.131,dark,N=40)
  wires('moc_treo',[(.13,0,.338),(.22,0,.33),(.23,0,.286),(.16,0,.274)],.008,m)
 elif i==22:
  leather=g['simple'](code+'_da',(.12,.075,.043),.63,0,.45,45,.3,.003)
  for side in [-1,1]:
   x=side*.086
   box('long_tay',(x,.01,.019),(.088,.11,.035),leather,.012)
   box('co_tay',(x,.077,.016),(.096,.042,.029),leather,.008)
   for j in range(4):
    off=(j-1.5)*.019;l=[.066,.079,.084,.062][j]
    tube('ngon',(x+off,-.036,.017),(x+off*1.05,-.036-l,.014),.010,leather,r2=.0085)
   tube('ngon_cai',(x+side*.038,.025,.017),(x+side*.089,-.015,.015),.013,leather,r2=.009)
 elif i==23:
  box('hop',(0,0,.042),(.085,.082,.079),p,.013)
  box('nut',(0,-.012,.086),(.036,.024,.009),dark,.003)
  box('bang_thuoc',(0,-.137,.009),(.018,.195,.012),g['CREAM'],.002)
  for j in range(10):box('vach',(0,-.047-j*.018,.0155),(.016 if j%5==0 else .008,.0017,.001),dark,0)
  box('moc_day',(0,-.236,.013),(.024,.012,.026),m,.002)
 elif i==24:
  for x in [-.52,.52]:
   box('tru',(x,0,.48),(.067,.64,.92),rust,.01)
  o=box('ban_nghieng',(0,0,.93),(1.28,.75,.070),wood,.012);o.rotation_euler.x=.24
  o=box('ban_ve',(0,-.043,.974),(.91,.51,.009),g['CREAM'],.002);o.rotation_euler.x=.24
  for j in range(4):box('ke',(0,-.24+j*.104,.929+j*.025),(.73,.007,.003),dark,0)
 elif i==25:
  box('vo',(0,0,.224),(.68,.09,.43),rust,.031)
  box('man',(0,-.055,.24),(.585,.022,.30),dark,.012)
  d=bpy.data.curves.new(code+'_so','FONT');d.body='07:00';d.align_x='CENTER';d.size=.18;d.extrude=.002
  o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(0,-.079,.176);o.rotation_euler.x=math.pi/2;d.materials.append(led)
  for x in (-.29,.29):box('tai_treo',(x,0,.447),(.037,.035,.033),m,.004)
 elif i==26:
  o=box('tam_giap',(0,0,.366),(.83,.065,.70),g['PATCH'],.018)
  for x in [-.31,.31]:
   for z in [.10,.60]:tube('bu_long',(x,-.044,z),(x,-.065,z),.029,m,N=6)
  for j in range(9):box('duong_han',(-.26+j*.063,-.042,.12),(.047,.010,.011),g['BEAD'],.004)
 elif i==27:
  # Cùng tiết diện lốp MAY-001, chi tiết mặt gai V1 rời.
  bpy.ops.mesh.primitive_torus_add(major_segments=56,minor_segments=20,major_radius=.355,minor_radius=.120,location=(0,0,.476),rotation=(math.pi/2,0,0))
  o=bpy.context.object;o.name=code+'_lop';o.data.materials.append(g['RUB'])
  for j in range(26):
   a=j*math.tau/26
   o=box('gai',(.463*math.cos(a),0,.476+.463*math.sin(a)),(.080,.17,.027),dark,.006);o.rotation_euler.y=-a+math.pi/2
 elif i==30:
  box('binh',(0,0,.146),(.35,.21,.29),dark,.013);box('nap',(0,0,.296),(.36,.22,.025),rust,.006)
  for x,tm in [(-.113,m),(.113,p)]:tube('coc',(x,-.062,.306),(x,-.062,.341),.026,tm,N=8)
  for x in [-.09,.09]:box('mui ten',(x,-.107,.21),(.053,.009,.041),m,.004)
 elif i==31:
  box('binh_dau',(0,0,.21),(.65,.25,.37),rust,.057)
  for x in [-.19,.20]:box('dai_thep',(x,0,.21),(.029,.254,.375),m,.016)
  tube('ong',(0,.03,.395),(0,.03,.464),.043,m)
  tube('nap',(0,.03,.464),(0,.03,.494),.060,chrome,N=12)
 elif i==33:
  box('than_may',(0,0,.26),(.55,.78,.44),rust,.045)
  box('dau_cyl',(0,0,.52),(.57,.81,.11),dark,.021)
  box('nap_dau',(0,0,.597),(.49,.68,.079),p,.019)
  for j in range(4):
   y=(j-1.5)*.159
   wires('co_xa',[(.24,y,.437),(.37,y,.437),(.39,y,.346),(.42,y,.306),(.48,y,.301)],.032,m)
  tube('buray',(0,-.36,.26),(0,-.46,.26),.18,dark,N=30)
  tube('tam_buray',(0,-.461,.26),(0,-.49,.26),.09,chrome,N=24)
 else:raise ValueError(i)
 meshes=[o for o in s.objects if o.type in ('MESH','CURVE')]
 bpy.context.view_layer.update()
 pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
 lo=Vector([min(x[k] for x in pts) for k in range(3)]);hi=Vector([max(x[k] for x in pts) for k in range(3)])
 shift=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
 for o in meshes:o.location-=shift
 size=max(hi-lo); z=(hi.z-lo.z)/2
 box('nen',(0,0,-.032),(10,10,.06),g['simple'](code+'_xam',(.18,.19,.20),.72),0)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for j,(x,y,z1,e,cl) in enumerate([(1,-2,3,440,(1,.83,.64)),(-2,-1,1.8,345,(.62,.76,1)),(0,2,2,420,(1,.9,.8))]):
  l=bpy.data.lights.new(code+'_den','AREA');l.energy=e*max(size,.35)**2;l.color=cl;l.size=size*1.8;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=(x*size,y*size,z1*size);aim(o,(0,0,z))
 w=bpy.data.worlds.new(code+'_world');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.23,.25,.28,1)
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=size*(2.42 if i in (12,13,16,17,19,20,21,24,25,27,30,31,33) else 2.15 if i in (2,5) else 1.64)
 cam.location=(size*.94,-size*1.47,size*(2 if i in (1,2,9) else 1.26));aim(cam,(0,0,z))
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=8
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 dest.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;s.render.filepath='//preview.png'
 bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=True);bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps(dict(nguon='Tự dựng hình dáng cho cảnh; dùng vật liệu gara có sẵn trong nguon-co-san/trau-sat-gara/scene.py.' if i not in (1,10) else 'Dựng lại đạo cụ bàn xưởng theo hình khối và vật liệu trong nguon-co-san/trau-sat-gara/scene.py.',giay=round(time.monotonic()-start,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,Path(d).resolve())
