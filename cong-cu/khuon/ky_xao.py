"""Dựng kỹ xảo gara V1: hạt nảy, sương thể tích và bụi. Các mốc cố định, CPU."""
from pathlib import Path
import bpy,sys,math,random,json,time,resource,subprocess,tempfile
from mathutils import Vector
def build(code,dest):
 start=time.monotonic(); i=int(code[-3:]);rng=random.Random(2097+i);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 s.unit_settings.system='METRIC';s.frame_start=1;s.frame_end=24;s.render.fps=12
 def mat(name,col,em=0):
  m=bpy.data.materials.new(code+'_'+name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.79;b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=em;return m
 def add(name,at,scale,material,cube=False):
  if cube:bpy.ops.mesh.primitive_cube_add(size=2,location=at)
  else:bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=7,location=at)
  o=bpy.context.object;o.name=code+'_'+name;o.scale=scale;o.data.materials.append(material);return o
 def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 def light(name,type,p,t,power,col):
  l=bpy.data.lights.new(code+'_'+name,type);l.energy=power;l.color=col;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=p;aim(o,t);return o
 def vol(name,color,density):
  m=bpy.data.materials.new(code+'_'+name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links;n.remove(n.get('Principled BSDF'))
  p=n.new('ShaderNodeVolumePrincipled');p.inputs['Color'].default_value=(*color,1)
  tx=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=3.7;q.inputs['Detail'].default_value=3
  L.new(tx.outputs['Generated'],q.inputs['Vector']);mr=n.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.20;mr.inputs['From Max'].default_value=.71;mr.inputs['To Max'].default_value=density;L.new(q.outputs['Fac'],mr.inputs['Value'])
  if i==2:
   v=n.new('ShaderNodeVectorMath');v.operation='DISTANCE';v.inputs[1].default_value=(.5,.5,.5);L.new(tx.outputs['Generated'],v.inputs[0])
   edge=n.new('ShaderNodeMapRange');edge.inputs['From Min'].default_value=.17;edge.inputs['From Max'].default_value=.52;edge.inputs['To Min'].default_value=1;edge.inputs['To Max'].default_value=0;L.new(v.outputs['Value'],edge.inputs['Value'])
   g=n.new('ShaderNodeMath');g.operation='MULTIPLY';L.new(edge.outputs['Result'],g.inputs[0]);L.new(mr.outputs['Result'],g.inputs[1]);L.new(g.outputs[0],p.inputs['Density'])
  else:L.new(mr.outputs['Result'],p.inputs['Density'])
  L.new(p.outputs['Volume'],n.get('Material Output').inputs['Volume']);return m
 gray=mat('be_tong',(.055,.059,.065));metal=mat('may',(.12,.15,.17));add('nen',(0,0,-.07),(10,10,.07),gray,True)
 amb=light('mat_day','AREA',(2,-3,3.7),(0,0,.6),300,(.52,.65,1));amb.data.size=2.5
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.14;s.world=w
 if i==1:
  sp=[mat('tia'+str(j),c,6+j*2) for j,c in enumerate([(.85,.22,.035),(1,.46,.055),(1,.74,.29)])]
  add('tam_thep',(-.38,.22,.18),(.65,.09,.18),metal,True)
  lamp=light('mo_han','POINT',(0,.1,.52),(0,0,0),85,(1,.45,.13));lamp.data.shadow_soft_size=.14
  for f in [1,7,13,19,24]:
   lamp.data.energy=50 if f in (1,13,24) else 95;lamp.data.keyframe_insert('energy',frame=f)
  for j in range(60):
   q=add('hat',(-.06,.1,.53),(.011,.015,.010),sp[j%3]); born=rng.randint(-5,18);tau=rng.uniform(.31,.62);vx=rng.uniform(-1.55,1.55);vy=rng.uniform(-1.9,.5);vz=rng.uniform(.15,2.8)
   for f in range(1,25):
    a=(f-born)/12;live=0<=a<tau
    z=.52+vz*a-4.905*a*a;z=max(.014,abs(z)*.22 if z<0 else z)
    q.location=(-.06+vx*a,.1+vy*a,z);u=(1-a/tau) if live else 0;q.scale=(.014*u,.015*u,.010*u)
    q.keyframe_insert('location',frame=f);q.keyframe_insert('scale',frame=f)
  target=(0,0,.42);cam_pos=(2,-3,1.78);span=2.30
  notes='Đường đi cong và nảy sàn theo mô-típ hạt của trau-sat-gara/post.py; đèn giảm/tăng mềm.'
 elif i==2:
  add('cum_xa',(-.56,.15,.5),(.10,.12,.49),metal,True)
  s['toc_do_xe']=0.65
  for j in range(12):
   m=vol('the_tich_'+str(j),(.055,.061,.070),3.6);o=add('cum_khoi',(0,0,0),(1,1,1),m,True)
   for f in range(1,25):
    speed=s['toc_do_xe'];a=((j*2+f-1)%24)/24;d=(.115+.46*a)*min(1,(1-a)*3.9);o.location=(-.52+(0.32+speed*.40)*a,.15+.17*math.sin(a*6+j*.14),.86+.88*a);o.scale=(d,d*.83,d*1.14)
    o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
  light('ven','AREA',(0,2,2.5),(0,0,1.3),500,(1,.87,.7))
  target=(0,.1,1.04);cam_pos=(2,-4,2.3);span=3.35
  notes='Vệt khói loãng theo độ cao, dựa cách bố trí nguồn trong trau-sat-gara/fog.c; thay tốc độ trong tham số khi dựng lại.'
 else:
  v=vol('suong',(.55,.60,.67),.24 if i==3 else .075);add('vung_suong',(0,0,.88),(1.65,1.30,.88),v,True)
  lx=light('den_cua_so','SPOT',(1.6,.8,1.72),(-1,-.42,.33),800,(.71,.83,1));lx.data.spot_size=.41;lx.data.spot_blend=.26
  add('tuong_sau',(0,1.05,1.05),(1.5,.07,1.05),metal,True)
  if i==5:
   motes=mat('bui',(.7,.57,.37),.65)
   for k in range(61):
    a=rng.random();at=(1.28-2.2*a,.65-.93*a+rng.uniform(-.18,.18),1.63-1.2*a+rng.uniform(-.16,.16))
    size=rng.uniform(.002,.009);o=add('bui',at,(size,size,size),motes);o.keyframe_insert('location',frame=1);o.location+=Vector((-.10,.035,.06));o.keyframe_insert('location',frame=24)
  target=(0,0,.79);cam_pos=(2.1,-4.1,2.15);span=3.75
  notes='Sương và ánh cửa sổ theo fog.c; hạt bụi tái hiện bằng hình học và chuyển động chậm.' if i==5 else 'Thể tích xưởng lấy hướng sáng cửa sổ trong fog.c; pha mật độ nhẹ để không che nền.'
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.location=cam_pos;aim(cam,target)
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=9;s.cycles.use_denoising=False;s.cycles.volume_step_rate=2
 s.render.threads_mode='FIXED';s.render.threads=8;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 dest.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;s.frame_set(8)
 s.render.filepath='//preview.png';bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=True);bpy.ops.render.render(write_still=True)
 with tempfile.TemporaryDirectory() as temp:
  s.render.resolution_percentage=50;s.cycles.samples=4
  for f in range(1,25,2):
   s.frame_set(f);s.render.filepath=f'{temp}/{(f+1)//2:03d}.png';bpy.ops.render.render(write_still=True)
  subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','6','-i',temp+'/%03d.png','-c:v','libx264','-pix_fmt','yuv420p',str(dest/'preview.mp4')],check=True)
 (dest/'metrics.json').write_text(json.dumps(dict(nguon=notes,giay=round(time.monotonic()-start,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,Path(d).resolve())
