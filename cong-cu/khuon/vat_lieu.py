"""Dựng mẫu vật liệu V1; dùng lại phần shader gốc của gara, không chạy phần cảnh."""
from pathlib import Path
import bpy, sys, math, json, time, resource
from mathutils import Vector
from datetime import date

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'nguon-co-san/trau-sat-gara/scene.py'
REUSE={'001':'STEEL','004':'PAINT','010':'CHROME','011':'BEAD','013':'TIN','017':'RUB','021':'GLASS','023':'GLASS','030':'BRX','031':'FLOOR','034':'WOOD','046':'FLOOR','057':'LAMP','003':'PATCH'}
NEW={'012':((.14,.15,.15),.42,.85),'019':((.025,.023,.022),.64,0),'049':((.13,.19,.12),.82,0),'050':((.22,.16,.07),.8,0),'051':((.15,.067,.029),.58,0),'053':((.45,.24,.15),.48,0),'054':((.32,.167,.095),.62,0),'055':((.047,.029,.017),.44,0),'060':((.74,.17,.038),.48,.8)}
def one(code, dest):
 t=time.monotonic()
 bpy.ops.wm.read_factory_settings(use_empty=True)
 g={}
 shader=SRC.read_text().split('# ---------- materials\n',1)[1].split('# ---------- geometry helpers',1)[0]
 g={'bpy':bpy};exec(compile(shader,str(SRC),'exec'),g)
 mk=g['simple']; paint=g['painted']; key=code.split('-')[-1]
 if key in REUSE:
  mat=g[REUSE[key]]
 elif key=='002':
  mat=paint(code+'_thep_gi',(.25,.23,.20),.65,.36,.86,4,.0,1.0)
 else:
  col,rough,metal=NEW[key];mat=mk(code+'_chat_lieu',col,rough,metal,.44,15,.32,.002)
 mat.name=code+'_vat_lieu'; mat.asset_mark()
 p=mat.node_tree.nodes.get('Principled BSDF')
 if key in ('021','023'):
  p.inputs['Base Color'].default_value=(.32,.42,.43,1)
  p.inputs['Transmission Weight'].default_value=.95 if key=='021' else .5
  p.inputs['Roughness'].default_value=.055 if key=='021' else .29
 if key in ('049','050','051','054','055'):
  nd=mat.node_tree.nodes;lk=mat.node_tree.links; tex=nd.new('ShaderNodeTexCoord'); mp=nd.new('ShaderNodeVectorMath');mp.operation='MULTIPLY'
  mp.inputs[1].default_value=(90,90,10) if key=='055' else (32,28,36)
  lk.new(tex.outputs['Object'],mp.inputs[0]); n=nd.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=4
  lk.new(mp.outputs[0],n.inputs['Vector']); b=nd.new('ShaderNodeBump');b.inputs['Strength'].default_value=.38;b.inputs['Distance'].default_value=.0015
  lk.new(n.outputs['Fac'],b.inputs['Height']);lk.new(b.outputs[0],p.inputs['Normal'])
  if key=='054':
   pal=nd.new('ShaderNodeValToRGB');pal.color_ramp.elements[0].position=.26;pal.color_ramp.elements[0].color=(.065,.034,.025,1)
   pal.color_ramp.elements[1].position=.67;pal.color_ramp.elements[1].color=(.45,.23,.14,1)
   lk.new(n.outputs['Fac'],pal.inputs[0]);lk.new(pal.outputs[0],p.inputs['Base Color'])
 if key=='046':
  nd=mat.node_tree.nodes;lk=mat.node_tree.links;bc=p.inputs['Base Color']
  for o in tuple(bc.links):lk.remove(o)
  p.inputs['Base Color'].default_value=(.024,.037,.045,1);p.inputs['Metallic'].default_value=.35
  for socket in ['Roughness','Normal']:
   for o in tuple(p.inputs[socket].links):lk.remove(o)
  p.inputs['Roughness'].default_value=.075;p.inputs['Coat Weight'].default_value=.9;p.inputs['Thin Film Thickness'].default_value=325
 if key=='057': mat.node_tree.nodes['LEVEL'].inputs[1].default_value=4.0
 if key=='060':
  p.inputs['Emission Color'].default_value=(1,.13,.01,1);p.inputs['Emission Strength'].default_value=1.7
 dirty=mat.copy();dirty.name=code+'_ban';dirty.asset_mark()
 nd=dirty.node_tree.nodes; lk=dirty.node_tree.links; p2=nd.get('Principled BSDF')
 fac=nd.new('ShaderNodeValue');fac.name='DO_BAN';fac.label='Độ bẩn (0–1)';fac.outputs[0].default_value=.34
 bc=p2.inputs['Base Color']; mixer=nd.new('ShaderNodeMixRGB');mixer.inputs[2].default_value=(.105,.055,.026,1)
 if bc.is_linked: lk.new(bc.links[0].from_socket,mixer.inputs[1])
 else: mixer.inputs[1].default_value=bc.default_value
 lk.new(fac.outputs[0],mixer.inputs[0]);lk.new(mixer.outputs[0],bc)
 sc=bpy.context.scene; sc.unit_settings.system='METRIC'
 def box(name,loc,sz,m,bev=.025):
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
  o=bpy.context.object;o.name=code+'_'+name;o.dimensions=sz
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if bev:
   a=o.modifiers.new('Bo canh','BEVEL');a.width=bev;a.segments=3
   o.modifiers.new('Phap tuyen','WEIGHTED_NORMAL')
  o.data.materials.append(m); return o
 base=mk(code+'_nen',(.13,.14,.15),.77);box('nen',(0,0,-.04),(200,200,.08),base,0)
 def sample(x,m):
  if key=='012':
   for j in range(9):
    a=(j-4)*.12;box('song_doc',(x+a,0,.52),(.032,.034,1.04),m,.006)
    box('song_ngang',(x,-.018,.52+a),(1.04,.034,.032),m,.006)
  elif key=='013':
   for j in range(10):
    u=(j-4.5)*.105;box('song',(x+u,.012*(j%2),.51),(.108,.04,1.02),m,.014)
  elif key=='011':
   box('tam',(x,0,.48),(1.08,.11,.96),m)
   for j in range(15):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.032,location=(x,-.063,.09+j*.052))
    o=bpy.context.object;o.name=code+'_vet_han';o.scale=(1.35,.47,1);o.data.materials.append(dirty)
  elif key in ('021','023'):
   box('kinh',(x,0,.5),(1.06,.038,1.0),m,.01)
   for j in range(4):
    box('vach_mau',(x+(j-1.5)*.24,.19,.48),(.12,.08,.78),base if j%2 else mk(code+'_nen_ke',(.65,.38,.11),.7))
  elif key in ('017','057'):
   bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=16,major_radius=.4,minor_radius=.11,location=(x,0,.51),rotation=(math.pi/2,0,0))
   o=bpy.context.object;o.name=code+'_vong';o.data.materials.append(m)
   if key=='057':box('mat_den',(x,.02,.51),(.62,.04,.62),m,.09)
  elif key=='046':
   box('nen_be_tong',(x,0,.04),(1.25,1.45,.08),base)
   for j,(ox,oy,sz) in enumerate(((0,0,.38),(.23,.14,.28),(-.23,-.14,.24),(-.09,.30,.22))):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=12,location=(x+ox,oy,.083))
    o=bpy.context.object;o.name=code+'_vung_dau';o.scale=(sz,sz*.69,.005+j*.001);o.data.materials.append(m)
  elif key=='055':
   for j in range(9):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=(x+(j-4)*.11,0,.46+.11*math.sin(j/3)))
    o=bpy.context.object;o.name=code+'_lon_toc';o.scale=(.093,.10,.46);o.rotation_euler[1]=.22*math.cos(j*.38);o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
  elif key=='031':
   box('mau_san',(x,0,.035),(1.25,1.45,.07),m)
  elif key=='034':
   for j in range(4):box('mau_van',(x+(j-1.5)*.264,0,.46),(.255,.085,.92),m,.012)
  else:box('mau',(x,0,.48),(1.06,.18,.96),m,.045)
 sample(-.67,mat);sample(.67,dirty)
 def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for i,(xyz,e,col,size) in enumerate([((2,-3,4),480,(1,.82,.64),3.8),((-3,-2,2.8),370,(.63,.76,1),2.8),((0,3,4),500,(1,.92,.81),2.4)]):
  ld=bpy.data.lights.new(code+'_den'+str(i),'AREA');ld.energy=e;ld.color=col;ld.shape='DISK';ld.size=size
  o=bpy.data.objects.new(ld.name,ld);sc.collection.objects.link(o);o.location=xyz;look(o,(0,0,.42))
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));sc.collection.objects.link(cam);sc.camera=cam
 cam.location=(1.1,-4,2.65);look(cam,(0,0,.43));cam.data.type='ORTHO';cam.data.ortho_scale=3.25
 w=bpy.data.worlds.new(code+'_world');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.25,.25,1)
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.film_transparent=False
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 sc.render.threads_mode='FIXED';sc.render.threads=8
 bpy.context.preferences.filepaths.save_version=0;sc.render.image_settings.file_format='PNG';sc.render.filepath='//preview.png'
 dest.mkdir(parents=True,exist_ok=True)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{code}.blend'),compress=False)
 bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps({'giay':round(time.monotonic()-t,2),'ram_dinh_mib':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),'blender':bpy.app.version_string,'nguon':('nguon-co-san/trau-sat-gara/scene.py / '+REUSE[key]) if key in REUSE else 'Tự dựng bằng khuôn V1; hàm shader dùng lại từ gara'},ensure_ascii=False)+'\n')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for code,folder in zip(args[::2],args[1::2]):one(code,ROOT/folder)
