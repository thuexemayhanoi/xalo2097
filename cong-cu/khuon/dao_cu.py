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
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=size*(2.15 if i in (2,5) else 1.64)
 cam.location=(size*.94,-size*1.47,size*(2 if i in (1,2,9) else 1.26));aim(cam,(0,0,z))
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=8
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 dest.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;s.render.filepath='//preview.png'
 bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=True);bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps(dict(nguon='Tự dựng hình dáng cho cảnh; dùng vật liệu gara có sẵn trong nguon-co-san/trau-sat-gara/scene.py.' if i not in (1,10) else 'Dựng lại đạo cụ bàn xưởng theo hình khối và vật liệu trong nguon-co-san/trau-sat-gara/scene.py.',giay=round(time.monotonic()-start,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,Path(d).resolve())
