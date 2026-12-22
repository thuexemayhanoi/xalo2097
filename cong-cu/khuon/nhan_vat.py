"""Bản dựng nhân vật nền dạng silhouette, dùng lưới người nguyên bản sẵn có."""
import bpy,sys,json,time,resource
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def build(code,dest):
 t=time.monotonic()
 bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene;s.unit_settings.system='METRIC'
 configs={'NGUOI-001':('ky_thuat_vien',1.78,[(.31,.20,.09),(.19,.23,.25),(.35,.09,.035),(.14,.18,.12)]),'NGUOI-021':('ky_thuat_vien',1.75,[(.17,.24,.28),(.24,.13,.07),(.15,.205,.12)]),'NGUOI-022':('nguoi_ao_lien_quan',1.66,[(.32,.13,.10),(.14,.20,.25),(.23,.26,.13)])}
 src,height,palette=configs[code]
 def mat(n,c,rough=.63):
  m=bpy.data.materials.new(code+'_'+n);m.diffuse_color=(*c,1);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=rough;return m
 def ball(n,pos,scale,m):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=pos);o=bpy.context.object;o.name=code+'_'+n;o.scale=scale;o.data.materials.append(m)
  for f in o.data.polygons:f.use_smooth=True
  return o
 def cube(n,pos,scale,m):
  bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=code+'_'+n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  bev=o.modifiers.new('bo','BEVEL');bev.width=.006;bev.segments=2;o.data.materials.append(m);return o
 dark=mat('vay_ao',(.025,.029,.032));skin=mat('da',(.32,.184,.118),.52)
 gray=mat('nen',(.19,.20,.21));hair=mat('toc',(.035,.023,.014))
 for k,c in enumerate(palette):
  before=set(s.objects)
  bpy.ops.import_scene.gltf(filepath=str(ROOT/f'nguon-co-san/glb/{src}.glb'))
  new=set(s.objects)-before; meshes=[o for o in new if o.type=='MESH']
  pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)])
  sc=height/(hi.z-lo.z); center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));shift=Vector(((k-(len(palette)-1)/2)*.78,0,0))
  outfit=mat('ao_'+str(k),c)
  for o in new:
   o.name=code+'_van_the_'+str(k)+'_'+o.name
   if not o.parent:o.location=(o.location-center)*sc+shift;o.scale*=sc
  bpy.context.view_layer.update()
  for o in meshes:
   z=sum((o.matrix_world@Vector(v)).z for v in o.bound_box)/8
   for idx in range(len(o.data.materials)):
    o.data.materials[idx]=skin if z>height*.863 and z<height*.977 else hair if z>=height*.977 else outfit if z>height*.47 else dark
  # Bổ sung phần mặt, lọn tóc và các biến thể áo thật ở tỷ lệ xa.
  ink=mat('mat_'+str(k),(.13,.075,.047))
  ball('mui_vol',(shift.x,-.111,height*.919),(.014,.023,.022),skin)
  for side in (-1,1):ball('mat_nho',(shift.x+side*.034,-.120,height*.941),(.011,.005,.005),ink)
  if code!='NGUOI-001':
   ball('toc_lon',(shift.x,.013,height*.972),(.100,.072,.041 if k==0 else .053+k*.009),hair)
   if code=='NGUOI-022':
    ball('toc_sau',(shift.x,.067,height*.919),(.096,.052,.072+k*.025),hair)
   for side in (-1,1):
    ball('lop_vai_vat_ao',(shift.x+side*.095,-.112,height*.658),(.073,.028,.16+k*.023),outfit)
  if code=='NGUOI-001':
   cube('mieng_va',(shift.x-.105,-.112,height*.68),(.09,.019,.080),mat('vai_va',(.38,.26,.13)))
   cube('khan',(shift.x,-.092,height*.827),(.21,.04,.082),mat('khan_co',(.18,.092,.042)))
  elif code=='NGUOI-022':
   cube('lop_ao_ngoai',(shift.x,-.083,height*.625),(.30,.06,.28),outfit)
  # Các bản nền dùng cho trung cảnh, giữ độc lập để có thể chọn từng biến thể.
  coll=bpy.data.collections.new(code+'_ban_'+str(k+1));s.collection.children.link(coll)
  for o in new:
   for old in list(o.users_collection):old.objects.unlink(o)
   coll.objects.link(o)
 cube('nen',(0,0,-.046),(20,20,.08),gray)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for i,(xyz,e,color) in enumerate([((2,-3,4),450,(1,.83,.62)),((-3,-1,3),370,(.58,.77,1)),((0,3,4),480,(1,.87,.75))]):
  l=bpy.data.lights.new(code+'_den','AREA');l.energy=e;l.color=color;l.size=3;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=xyz;aim(o,(0,0,.9))
 w=bpy.data.worlds.new(code+'_world');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.24,.26,.29,1)
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=3.95 if len(palette)==4 else 3.50
 views=[((1.3,-6,2),(0,0,.92)),((2.5,-6,2.0),(0,0,.92)),((-2.6,-6,2),(0,0,.92))]
 cam.location=views[0][0];aim(cam,views[0][1])
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=8;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 dest.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();s.render.filepath='//preview.png'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=True)
 for i,(pos,at) in enumerate(views):
  cam.location=pos;aim(cam,at);s.render.filepath=str(dest/('preview.png' if i==0 else f'view-{i+1}.png'));bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps(dict(nguon='nguon-co-san/glb/'+src+'.glb, biến thể tỷ lệ và đồ bảo hộ dựng mới.',giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,Path(d).resolve())
