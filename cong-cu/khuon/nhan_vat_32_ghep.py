"""Assemble four separately rigged original MPFB2 characters into the NV032 V1 delivery."""
from pathlib import Path
from mathutils import Vector
import bpy,json,sys,hashlib,time,resource
start=time.monotonic()
P=Path(sys.argv[sys.argv.index('--')+1]);outs=Path(sys.argv[sys.argv.index('--')+2])
base='NGUOI-032'
paths=[P/str(i)/(base+'.blend') for i in range(4)]
bpy.ops.wm.open_mainfile(filepath=str(paths[0]),load_ui=False)
sc=bpy.context.scene;actors=[bpy.data.collections[base+'_actor']]
for p in paths[1:]:
 with bpy.data.libraries.load(str(p),link=False) as (a,b):
  b.collections=[base+'_actor']
 cl=b.collections[0];sc.collection.children.link(cl);actors.append(cl)
assert len({a.as_pointer() for a in actors})==4
for i,a in enumerate(actors):
 a.name=base+'_bien_the_'+str(i+1)
 a['kieu']='Nam' if i<2 else 'Nữ'
 for o in a.all_objects:o.name=base+'_v'+str(i+1)+'_'+o.name.removeprefix(base+'_')
 rig=[o for o in a.objects if o.type=='ARMATURE'];assert len(rig)==1
 rig=rig[0];rig.location.x=-1.14+.76*i
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 vv=[o.evaluated_get(dg).matrix_world@Vector(z) for o in a.objects if o.type in ('MESH','CURVE') for z in o.evaluated_get(dg).bound_box]
 rig.location.z-=min(q.z for q in vv)
cam=sc.camera;cam.location=(.38,-6.18,1.59);cam.rotation_euler=(Vector((0,-.04,.94))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=3.82;sc.render.filepath='//preview.png'
common={}
for im in list(bpy.data.images):
 if im.packed_file:
  h=hashlib.sha256(im.packed_file.data).digest()
  if h in common:im.user_remap(common[h]);bpy.data.images.remove(im)
  else:common[h]=im
bpy.ops.outliner.orphans_purge(do_recursive=True)
outfile=outs/(base+'.blend')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(outfile),compress=True)
baked=[]
if outfile.stat().st_size>9_650_000:
 # A V1 crowd model needs live skeletal rigs; unused body morph channels can be folded into their current shape.
 for a in reversed(actors):
  for o in a.all_objects:
   if o.type!='MESH' or not o.data.shape_keys or len(o.data.shape_keys.key_blocks)<2:continue
   key=o.shape_key_add(name='Dang V1 da chon',from_mix=True)
   coords=[v.co.copy() for v in key.data]
   o.shape_key_clear()
   for v,q in zip(o.data.vertices,coords):v.co=q
   baked.append(o.name)
  bpy.ops.outliner.orphans_purge(do_recursive=True)
  bpy.ops.wm.save_as_mainfile(filepath=str(outfile),compress=True)
  if outfile.stat().st_size<=9_650_000:break
bpy.ops.render.render(write_still=True)
specs=[json.loads((p.parent/'spec.json').read_text()) for p in paths]
(outs/'spec.json').write_text(json.dumps(dict(ma=base,cap='V1',seed=2097032,truc_truoc='-Y',khung_kiem_rig=[1,14,32],bien_the=specs),ensure_ascii=False,indent=2)+'\n')
(outs/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-start,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,so_bien_the=4,kenh_morph_baked=baked,bytes_blend=outfile.stat().st_size,nguon='Bốn dáng và rig riêng khác nhau từ nền MPFB2 / MakeHuman CC0, phục trang mỏ và mũ kính nguyên bản. Chia sẻ các texture giống nhau theo byte.'),ensure_ascii=False)+'\n')
