"""SV-011, original fictional astronomical silhouette. Editable original scene for V1, QA required separately."""
from pathlib import Path
import bpy,sys,math,time,json,resource
from mathutils import Vector
from math import sin,cos,pi
U=100000.
def build(code,dest):
 assert code=='SV-011';dest=Path(dest)
 start=time.monotonic();dest.mkdir(exist_ok=True,parents=True)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
 def coll(n):
  c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
 asset=coll('SV-011_model');stage=coll('SV-011_preview')
 def mat(name,c,e=0):
  m=bpy.data.materials.new(name);m.use_nodes=True
  s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1)
  s.inputs['Roughness'].default_value=.71;s.inputs['Emission Color'].default_value=(*c,1);s.inputs['Emission Strength'].default_value=e
  return m
 dark=mat('than den',(.003,.007,.017),.34);warm=mat('vanh nong mau',(.91,.21,.072),1.7);light=mat('hot tim mau',(.35,.12,.98),2.7);dust=mat('anh mat trang mau',(.28,.31,.369),.1);st=mat('sao tuyet mua',(.68,.76,.89),2.1)
 a=bpy.data.objects.new('SV-011_root',None);asset.objects.link(a)
 mover=bpy.data.objects.new('SV-011_chuyen_dong',None);asset.objects.link(mover);mover.parent=a
 def mesh(n,v,f,ma,col=asset,par=mover):
  d=bpy.data.meshes.new(n);d.from_pydata([Vector(k)*U for k in v],[],f);d.update();d.materials.append(ma)
  o=bpy.data.objects.new(n,d);col.objects.link(o)
  if par:o.parent=par
  return o
 def xyz(t,j):
  # z=0 at underside of model, front is -Y.
  xx=-20+t*40;rad=4.5*(.28+.72*t)**1.4
  y=(.8*sin(t*5.8)-1.7*t)+cos(j)*rad*(1+.12*sin(t*17+j*3))
  z=3.96+1.22*sin((t+.1)*3.6)+sin(j)*rad*(.7+.25*t)
  return (xx,y,z)
 n=72;m=32
 v=[xyz(i/(n-1),2*pi*j/m) for i in range(n) for j in range(m)]
 f=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]+[tuple(reversed(range(m)))]
 o=mesh('SV-011_bong_dai_4_trieu_met',v,f,dark)
 for p in o.data.polygons:p.use_smooth=True
 def ring(name,rr,width,m0,phase):
  vx=[];ff=[];n=112;q=8
  for i in range(n):
   a=i*2*pi/n; r=rr+.07*cos(a*7+phase)+.026*sin(a*13)
   for j in range(q):
    h=2*pi*j/q;rad=r+width*cos(h)*(.69+.31*sin(4*a+phase)**2)
    # Tilt the ellipse for a partial glowing crescent in the chosen camera.
    vx.append((20+.68*cos(a)+width*sin(h), -1.7+rad*cos(a),3.76+rad*.78*sin(a)))
  for i in range(n):
   for j in range(q):ff.append((i*q+j,((i+1)%n)*q+j,((i+1)%n)*q+(j+1)%q,i*q+(j+1)%q))
  ob=mesh(name,vx,ff,m0)
  for p in ob.data.polygons:p.use_smooth=True
 ring('SV-011_vanh_sang_lon',4.46,.088,warm,0)
 ring('SV-011_vanh_sang_manh',4.63,.035,light,1.55)
 # Opaque disk fills the interior rather than letting background stars shine through.
 cap=[(20.04+.68*cos(j*2*pi/m),-1.7+4.41*cos(j*2*pi/m),3.76+3.42*sin(j*2*pi/m)) for j in range(m)]
 mesh('SV-011_long_toi',cap,[tuple(range(len(cap)))],dark)
 floor_z=min(n.co.z for o in asset.objects if o.type=='MESH' for n in o.data.vertices); mover.location.z=-floor_z
 sc.frame_end=192
 mover.keyframe_insert('rotation_euler',frame=1)
 mover.rotation_euler.z=math.radians(2.5);mover.keyframe_insert('rotation_euler',frame=192);sc.frame_set(1)
 import random
 rng=random.Random(2097011)
 for i in range(122):
  y=rng.uniform(-17,23);z=rng.uniform(-2,17);rr=rng.uniform(.011,.059)
  x=-27-rng.random()*28
  mesh('sao_nen',[(x,y-rr,z),(x,y,z+rr),(x,y+rr,z),(x,y,z-rr)],[(0,1,2,3)],st,stage,None)
 sc.world=bpy.data.worlds.new('SV-011 den xa');sc.world.use_nodes=True
 sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.016,.025,.046,1)
 sc.world.node_tree.nodes['Background'].inputs[1].default_value=.43
 cam=bpy.data.objects.new('SV-011_camera_phan_than',bpy.data.cameras.new('SV-011 ong kinh'));stage.objects.link(cam);sc.camera=cam
 cam.location=Vector((32,-36,14))*U
 cam.rotation_euler=(Vector((19.4,-1,4.8))*U-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO';cam.data.ortho_scale=16.9*U;cam.data.clip_start=20000;cam.data.clip_end=1e8
 # Draw an editable field aligned to the delivery camera, behind the creature.
 centre=Vector((19.4,-1,4.8))
 look=(centre-cam.location/U).normalized()
 right=look.cross(Vector((0,0,1))).normalized();up=right.cross(look).normalized()
 mid=centre+look*31
 for j in range(230):
  x=rng.uniform(-8.45,8.45);y=rng.uniform(-4.65,4.65)
  rr=.008+rng.random()*.011+(j%37==0)*.014
  q=mid+right*x+up*y
  verts=[q-right*rr,q+up*rr,q+right*rr,q-up*rr]
  mesh('sao_troi_che_sang',verts,[(0,1,2,3)],st if j%13 else light,stage,None)
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=32;sc.cycles.use_denoising=False
 sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.filepath='//preview.png'
 sc['qa_scope']='Phối cảnh chỉ hiện một phần thân. Tổng chiều dài được kiểm trong mô hình riêng, đây là sinh vật hư cấu.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/'SV-011.blend'),compress=True)
 bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-start,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string)))
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];build(a[0],a[1])
