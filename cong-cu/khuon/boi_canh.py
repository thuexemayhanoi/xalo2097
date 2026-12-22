"""Bối cảnh V1 của Thành Phố Số 9, giữ nguồn gốc và ba góc QA."""
from pathlib import Path
import bpy, math, random, json, time, sys, resource, shutil
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
def build(code,dest):
 t=time.monotonic();R=random.Random(2097)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 sc=(ROOT/'nguon-co-san/trau-sat-gara/scene.py').read_text()
 g={'bpy':bpy};exec(compile(sc.split('# ---------- materials\n')[1].split('# ---------- geometry helpers')[0],'shader-gara','exec'),g)
 simple=g['simple']; steel=g['STEEL'];wood=g['WOOD'];dark=g['DARK'];floor=g['FLOOR']; paint=g['PAINT']; brick=g['BRX']
 amber=g['emis']('den_am', (1,.46,.12),3); blue=g['emis']('dieu_khien',(.09,.55,1),2.8)
 def box(name,pos,dim,mat, bevel=.02):
  bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=code+'_'+name;o.dimensions=dim
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if bevel:
   q=o.modifiers.new('Mep','BEVEL');q.width=bevel;q.segments=2
  o.data.materials.append(mat);return o
 def text(word,at,size,mat):
  f=bpy.data.curves.new(code+'_chu','FONT');f.body=word;f.size=size;f.align_x='CENTER';f.extrude=.001
  try:f.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',check_existing=True)
  except RuntimeError:pass
  o=bpy.data.objects.new(f.name,f);s.collection.objects.link(o);o.location=at;o.rotation_euler.x=math.pi/2;f.materials.append(mat)
 if code=='CANH-001':
  for x,w in [(-3.65,4.7),(3.65,4.7)]:box('san',(x,0,-.14),(w,18,.28),floor)
  for y in [-6,6]:box('san',(0,y,-.14),(2.6,6,.28),floor)
  box('ham_day',(0,0,-1.45),(2.6,6,.2),brick)
  for x in [-1.23,1.23]:box('ham_vach',(x,0,-.73),(.15,6,1.46),brick)
  for x in [-5.9,5.9]:box('vach',(x,0,2.2),(.2,18,4.4),brick)
  box('vach_sau',(0,8.86,2.2),(12,.24,4.4),brick)
  for j in range(29):box('cua_cuon',(1.6,8.69,.085+j*.122),(4.4,.09,.108),steel)
  for x in [-3.1,3.1]:box('mai_ton',(x,2,4.4),(5.9,13.8,.11),g['TIN'])
  for y in range(-6,9,3):box('dam',(0,y,4.15),(11.65,.16,.19),steel);box('den',(0,y,4),(2.4,.10,.08),amber)
  for j in range(5):box('ke',(-5.05,4.5,.27+j*.49),(1.3,3.2,.07),steel)
  box('ban',(-4.6,.7,.90),(1.75,2.7,.11),wood)
  for x in [-5.2,-4]:
   for y in [-.4,1.8]:box('chan_ban',(x,y,.43),(.09,.09,.85),steel)
  bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=.38,depth=.08,location=(-3.9,8.69,3.15),rotation=(math.pi/2,0,0))
  bpy.context.object.name=code+'_dong_ho';bpy.context.object.data.materials.append(steel)
  text('2097',(-3.9,8.62,3),.22,amber);text('GARA SỐ 9',(1.6,8.62,3.89),.36,amber)
  views=[((0,-12,5),(0,1,1.1)),((4.2,-6.6,2.5),(-1.5,5,1.8)),((-4.5,3.5,2.4),(0,0,-.3))]
  source='Shader và mô-típ gara lấy từ nguon-co-san/trau-sat-gara/scene.py; bố cục 12 × 18 m dựng lại.'
 elif code=='CANH-004':
  bpy.ops.import_scene.gltf(filepath=str(ROOT/'nguon-co-san/glb/pho_cao_tang.glb'))
  imported=[o for o in s.objects if o.type=='MESH']; extra=s.objects[:]
  for o in imported:
   for i in range(len(o.data.materials)):
    o.data.materials[i]=steel if i%3 else dark
  bpy.context.view_layer.update()
  points=[o.matrix_world@Vector(c) for o in imported for c in o.bound_box]
  lo=Vector([min(x[k] for x in points) for k in range(3)]); hi=Vector([max(x[k] for x in points) for k in range(3)])
  factor=46/max(hi.x-lo.x,hi.y-lo.y,1)
  for o in extra:
   if not o.parent:o.location=(o.location-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)))*factor+Vector((0,19,0));o.scale*=factor
  box('nen_pho',(0,10,-.15),(62,78,.3),floor)
  for row in range(3):
   for side in (-1,1):
    for j in range(3):
     x=side*(8+6*j); y=-12+row*11+R.uniform(-1.3,1.3); h=R.uniform(4,14)+row*3
     box('modun_nha',(x,y,h/2),(4.2,4.8,h),steel if j%2 else brick,.06)
     for z in range(2,int(h),2):
      for k in (-1,0,1):
       if R.random()<.75:box('cua_so',(x+k*1.04,y-2.42,z),(.68,.035,.64),amber if row%2 else blue,0)
  for y in range(-22,12,3):box('vach_duong',(0,y,.009),(.14,1.45,.02),amber,0)
  for x in (-4.8,4.8):box('cong',(x,-10,2.45),(.5,.5,4.9),steel)
  box('bien_pho',(0,-10,4.9),(9.9,.44,.8),dark);text('THÀNH PHỐ SỐ 9   •   2097',(0,-10.24,4.72),.49,amber)
  views=[((26,-33,21),(0,9,5)),((3,-24,3.0),(0,11,6)),((-22,-13,17),(0,13,5))]
  source='Tái sử dụng glb/pho_cao_tang.glb của chủ dự án, đổi màu và thêm mô-đun theo quận.'
 else:
  box('vien_san',(0,0,-.06),(2.05,1.6,.12),dark)
  box('tap_lo',(0,-.67,.68),(1.98,.29,.31),steel)
  box('tuong_sau',(0,.77,.57),(2.02,.13,1.14),paint)
  for x in (-.96,.96):
   box('khung_cua',(x,0,.37),(.11,1.42,.74),paint)
   box('ghe_day',(x*.49,.31,.26),(.47,.53,.17),wood)
   box('ghe_lung',(x*.49,.56,.56),(.43,.12,.62),dark)
  bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,major_radius=.17,minor_radius=.026,location=(-.48,-.40,.84),rotation=(math.pi*.34,0,0))
  bpy.context.object.name=code+'_vo_lang';bpy.context.object.data.materials.append(dark)
  for i in range(3):box('dong_ho',(-.76+i*.16,-.505,.83),(.105,.033,.10),amber)
  box('bang_loi',(.36,-.49,.80),(.49,.05,.26),dark)
  for i in range(5):box('muc_loi',(.24+i*.054,-.457,.81),(.03,.015,.06+.015*i),blue)
  views=[((2.3,2,2.4),(0,-.25,.49)),((-1.25,.55,1.14),(-.27,-.56,.74)),((1,1.1,1.38),(.17,-.58,.70))]
  source='Bố cục mới theo kích thước cabin MAY-001; tái sử dụng vật liệu của gara.'
 world=bpy.data.worlds.new('troi_xam');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.26,.29,.34,1)
 def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
 for i,rot in enumerate(((.56,.35,-.25),(1.22,-.29,2.75))):
  l=bpy.data.lights.new(code+'_den','SUN');l.energy=2.5 if i==0 else 1.0;l.color=(1,.79,.64) if i==0 else (.54,.70,1);l.angle=.17
  o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.rotation_euler=rot
 if code!='CANH-004':
  l=bpy.data.lights.new(code+'_fill','AREA');l.energy=1050 if code=='CANH-001' else 130;l.size=4 if code=='CANH-001' else 1.8
  o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=(.4,-5,3.7) if code=='CANH-001' else (0,1.7,2.1);aim(o,(0,1,1))
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=29 if code!='CANH-009' else 38
 for o in s.objects:
  if not o.name.startswith(code+'_'):o.name=code+'_'+o.name
 cam.location=views[0][0];aim(cam,views[0][1])
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=8;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 dest.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();s.render.filepath='//preview.png'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=True)
 for i,(pos,at) in enumerate(views):
  cam.location=pos;aim(cam,at);s.render.filepath=str(dest/f'view-{i+1}.png');bpy.ops.render.render(write_still=True)
 shutil.copyfile(dest/'view-1.png',dest/'preview.png')
 dg=bpy.context.evaluated_depsgraph_get(); count=0
 for o in s.objects:
  if o.type=='MESH':
   e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();count+=len(m.loop_triangles);e.to_mesh_clear()
 (dest/'metrics.json').write_text(json.dumps(dict(nguon=source,tam_giac=count,giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string),ensure_ascii=False)+'\n')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(args[::2],args[1::2]):build(c,Path(d).resolve())
