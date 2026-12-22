"""V1 Trâu Sắt: tái dựng từ mã gara nguyên bản, giữ cabin và các nhóm bánh."""
from pathlib import Path
import bpy, math, time, random, json, sys, re, resource
import shutil
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
def build(code,dest):
 start=time.monotonic()
 src=ROOT/'nguon-co-san/trau-sat-gara/scene.py'
 cut=src.read_text().split('# ---------- garage',1)[0]
 cut=cut.replace('for i in range(30):','for i in range(10):').replace('a=2*math.pi*i/30','a=2*math.pi*i/10')
 cut=cut.replace('"X",56,W','"X",24,W').replace('"X",48,W','"X",20,W').replace('.013)', '.065)')
 # Giảm chi tiết trong V1 nhưng giữ thân, bánh, vá thép và cặp đèn.
 g={};exec(compile(cut,str(src),'exec'),g)
 s=bpy.context.scene; s.unit_settings.system='METRIC'
 T,W,box=g['T'],g['W'],g['box']
 box((-.52,-1.59,1.32),(.46,.42,.48),g['DARK'],T,.04)
 box((.48,-1.56,1.32),(.45,.36,.42),g['WOOD'],T,.045)
 box((0,-2.32,1.62),(1.70,.15,.19),g['DARK'],T,.04)
 if code=='MAY-002':
  for side in [-1,1]:
   for j in range(4):box((side*1.21,-.39+j*.93,1.57),(.06,.76,.49),g['PATCH'],T,.024,rot=(.025*(j-2),0,0))
   for j in range(5):box((side*1.052,-2.21+j*.18,2.08),(.033,.024,.57),g['STEEL'],T,.005)
  for side in [-1,1]:box((side*.54,-3.05,.5),(1.17,.14,.38),g['PATCH'],T,.025,rot=(.38,0,.24*side))
 g['LAMP'].node_tree.nodes['LEVEL'].inputs[1].default_value=6
 sc=s; bpy.context.view_layer.update()
 # Kiểm lưới theo hình đã đánh giá modifier; giảm các chi tiết/bo góc nếu cần.
 def triangles():
  dg=bpy.context.evaluated_depsgraph_get(); n=0
  for o in sc.objects:
   if o.type!='MESH' or o.hide_render:continue
   v=o.evaluated_get(dg); m=v.to_mesh();m.calc_loop_triangles();n+=len(m.loop_triangles);v.to_mesh_clear()
  return n
 for o in sc.objects:
  for mod in o.modifiers:
   if mod.type=='BEVEL':mod.segments=1
 bpy.context.view_layer.update()
 if triangles()>20000:
  for o in list(sc.objects):
   if o.type=='MESH' and not o.hide_render:
    mod=o.modifiers.new('V1 chi tiet nhe','DECIMATE');mod.ratio=.36
 bpy.context.view_layer.update(); total=triangles()
 assert 0<total<=20000,total
 for o in list(sc.objects):
  if not o.name.startswith(code+'_'):o.name=code+'_'+re.sub(r'^MAY-001_','',o.name)
 for m in bpy.data.materials:
  if not m.name.startswith(code+'_'):m.name=code+'_'+m.name
 try:bpy.ops.file.pack_all()
 except RuntimeError:pass
 bpy.context.preferences.filepaths.save_version=0
 s.render.engine='CYCLES'; s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=8
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 beige=g['simple'](code+'_nen',(.11,.12,.13),.7)
 box((0,0,-.055),(200,200,.06),beige,None,0)
 world=bpy.data.worlds.new(code+'_world');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.26,.28,.31,1)
 def aim(o,center):o.rotation_euler=(Vector(center)-o.location).to_track_quat('-Z','Y').to_euler()
 for i,(pos,e,c) in enumerate([((1,-5,6),3200,(1,.82,.67)),((-5,-2,4),2100,(.60,.74,1)),((3,6,6),4000,(1,.92,.80))]):
  l=bpy.data.lights.new(code+'_den'+str(i),'AREA');l.energy=e;l.color=c;l.size=5;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=pos;aim(o,(0,0,1))
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=8.7
 views=[(6,-9,4.4),(-7,-8,4.2),(7,8,4.7),(-9,1,2.9)]
 cam.location=views[0];aim(cam,(0,.15,1.05))
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png';dest.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=True)
 for i,pos in enumerate(views):
  cam.location=pos;aim(cam,(0,.15,1.05));s.render.filepath=str(dest/f'view-{i+1}.png');bpy.ops.render.render(write_still=True)
 shutil.copyfile(dest/"view-1.png",dest/"preview.png")
 (dest/'metrics.json').write_text(json.dumps({'tam_giac':total,'giay':round(time.monotonic()-start,2),'ram_dinh_mib':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),'blender':bpy.app.version_string},ensure_ascii=False)+'\n')
if __name__=='__main__':build(*[sys.argv[-2],Path(sys.argv[-1]).resolve()])
