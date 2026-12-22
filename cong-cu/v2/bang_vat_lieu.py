"""Bảng thử vật liệu: cùng góc và cùng đèn, quả cầu + mặt phẳng 20/50 m."""
import bpy,sys,bmesh,math,json,os,time,resource
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def render(a):
 c=a['code'];d=ROOT/a['dir']/'v2';st=d/'status.json'
 if not st.exists():return
 status=json.loads(st.read_text());t=time.monotonic()
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 with bpy.data.libraries.load(str(d/(c+'.blend')),link=False) as (src,dst):
  dst.materials=[n for n in src.materials if n.startswith(c) and ('vat_lieu' in n or n.endswith('_ban'))]
 mats=sorted([m for m in dst.materials if m],key=lambda m:'vat_lieu' not in m.name)
 assert len(mats)==2,(c,[m.name for m in mats])
 def block(n,xyz,dims,mat,bev=0):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=dims,verts=bm.verts)
  me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);o.location=xyz;me.materials.append(mat)
  if bev:q=o.modifiers.new('Bờ','BEVEL');q.width=bev;q.segments=2
  return o
 base=bpy.data.materials.new('Nền trung tính');base.diffuse_color=(.16,.16,.16,1);base.use_nodes=True;b=base.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.16,.16,.16,1);b.inputs['Roughness'].default_value=.75
 for j,m in enumerate(mats):
  x=(j-.5)*1.43
  block('Mặt phẳng '+m.name,(x,-.48,.028),(1.11,.89,.056),m,.038)
  bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=(x,.47,.397));o=bpy.context.object;o.name='Quả cầu '+m.name;o.scale=(.397,)*3;o.data.materials.append(m)
  for f in o.data.polygons:f.use_smooth=True
 block('Sàn',(0,0,-.14),(20,20,.26),base)
 def area(name,xyz,p,color,span):
  l=bpy.data.lights.new(name,'AREA');l.energy=p;l.color=color;l.size=span;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=xyz;o.rotation_euler=(Vector((0,0,.18))-o.location).to_track_quat('-Z','Y').to_euler()
 area('Nguồn lớn',(-2.4,-2.9,4.4),410,(1,.89,.77),3.0)
 area('Rọi cạnh',(1.8,2.3,2.7),360,(.69,.83,1),2.05)
 area('Bù mềm',(3.4,-1.3,2.4),115,(.87,.92,1),2.2)
 world=bpy.data.worlds.new('Xám');s.world=world;world.use_nodes=True;w=world.node_tree.nodes['Background'];w.inputs[0].default_value=(.24,.24,.24,1);w.inputs[1].default_value=.47
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Lens'));s.collection.objects.link(cam);s.camera=cam
 cam.location=(.50,-4.8,3.0);cam.rotation_euler=(Vector((0,0,.34))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=3.46
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=14;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.1
 s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='AgX'
 s.render.filepath=str(d/'kiem-cau-mat-phang.png');bpy.ops.render.render(write_still=True)
 status['kiem_cau_mat_phang']={'file':'kiem-cau-mat-phang.png','oidn':True,'giay_render':round(time.monotonic()-t,2)}
 status['bo_tham_so_do_rieng']=['V2_Do_ban','V2_Do_xuoc','normal chi tiết theo tỷ lệ vật thể']
 st.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n');print('V2_SWATCH',c,status['kiem_cau_mat_phang']['giay_render'],flush=True)
if __name__=='__main__':
 req=set(sys.argv[sys.argv.index('--')+1:])
 for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
  if a['group']=='VL' and (not req or a['code'] in req):render(a)
