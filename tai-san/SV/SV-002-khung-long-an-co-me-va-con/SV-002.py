"""Cặp khủng long ăn cỏ nguyên bản, tư thế đứng hiền và cùng một tỷ lệ cảnh."""
import bpy, math, random, time, resource, json
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
t=time.monotonic();R=random.Random(2097002);out=Path(__file__).resolve().parent;C='SV-002'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
def coll(n):
 c=bpy.data.collections.new(C+'_'+n);s.collection.children.link(c);return c
mc=coll('me');yc=coll('con');studio=coll('preview')
def m(n,color,rough=.74):
 a=bpy.data.materials.new(C+'_'+n);a.diffuse_color=(*color,1);a.use_nodes=True;p=a.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
 return a
def dapple(n,a,b):
 mat=m(n,a);N=mat.node_tree.nodes;L=mat.node_tree.links;p=N['Principled BSDF'];p.inputs['Subsurface Weight'].default_value=.035
 co=N.new('ShaderNodeTexCoord');broad=N.new('ShaderNodeTexNoise');broad.inputs['Scale'].default_value=1.68;broad.inputs['Detail'].default_value=3.1;L.new(co.outputs['Object'],broad.inputs['Vector'])
 ramp=N.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.27;ramp.color_ramp.elements[0].color=(*a,1);ramp.color_ramp.elements[1].position=.75;ramp.color_ramp.elements[1].color=(*b,1);L.new(broad.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs[0],p.inputs['Base Color'])
 g=N.new('ShaderNodeTexNoise');g.inputs['Scale'].default_value=26;g.inputs['Detail'].default_value=2;L.new(co.outputs['Object'],g.inputs[0]);q=N.new('ShaderNodeBump');q.inputs['Strength'].default_value=.34;q.inputs['Distance'].default_value=.036;L.new(g.outputs['Fac'],q.inputs['Height']);L.new(q.outputs[0],p.inputs['Normal']);return mat
olive=dapple('da_xanh_rong',(.049,.076,.046),(.194,.219,.124))
baby=dapple('da_non_nau_reu',(.115,.098,.055),(.257,.212,.108))
under=dapple('da_bung',(.181,.152,.102),(.302,.248,.172));nails=m('mong_xam',(.12,.104,.081))
black=m('dong_tu',(.014,.019,.013),.22);iris=m('mong_mat_dong',(.296,.174,.068),.35)
mouth=m('duong_mieng',(.078,.060,.037),.68)
def attach(o,col,p):
 for cc in tuple(o.users_collection):cc.objects.unlink(o)
 col.objects.link(o)
 if p:o.parent=p
 return o
def empty(col,n):
 o=bpy.data.objects.new(C+'_'+n,None);col.objects.link(o);return o
def blob(col,par,n,p,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=10,location=p)
 o=bpy.context.object;o.name=C+'_'+n;o.scale=scale;o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 attach(o,col,par);return o
def pipe(col,par,n,centers,radii,mat,steps=13):
 v=[];f=[]
 cs=[Vector(x) for x in centers]
 for j,c in enumerate(cs):
  axis=(cs[min(j+1,len(cs)-1)]-cs[max(j-1,0)]).normalized()
  a=Vector((1,0,0))
  if abs(a.dot(axis))>.96:a=Vector((0,1,0))
  a=(a-axis*axis.dot(a)).normalized();b=axis.cross(a).normalized();ra,rb=radii[j]
  for i in range(steps):
   q=2*pi*i/steps;v.append(tuple(c+a*(ra*cos(q))+b*(rb*sin(q))))
 for j in range(len(cs)-1):
  for k in range(steps):i=j*steps+k;l=j*steps+(k+1)%steps;f.append((i,l,l+steps,i+steps))
 f.extend([tuple(reversed(range(steps))),tuple(range(len(v)-steps,len(v)))])
 shape=bpy.data.meshes.new(C+'_'+n);shape.from_pydata(v,[],f);shape.update();o=bpy.data.objects.new(shape.name,shape);col.objects.link(o);o.parent=par;shape.materials.append(mat)
 for q in shape.polygons:q.use_smooth=True
 mod=o.modifiers.new('chuyen da','SUBSURF');mod.levels=1;mod.render_levels=1
 return o
def line(col,p,n,pts,r,mat):
 cv=bpy.data.curves.new(C+'_'+n,'CURVE');cv.dimensions='3D';cv.bevel_depth=r;cv.bevel_resolution=2;q=cv.splines.new('POLY');q.points.add(len(pts)-1)
 for z,v in zip(q.points,pts):z.co=(*v,1)
 o=bpy.data.objects.new(cv.name,cv);col.objects.link(o);o.parent=p;cv.materials.append(mat)
def beast(col,key,skin,small=False):
 root=empty(col,key)
 # compact low torso, broad shoulders, tall neck easing into a small grazing head
 blob(col,root,key+'_than',(0,.54,2.53),(1.15,2.38,1.33),skin)
 blob(col,root,key+'_bung',(0,.48,2.20),(.88,2.04,.86),under)
 blob(col,root,key+'_vai',(0,-.70,2.52),(.93,1.19,1.13),skin)
 blob(col,root,key+'_hong',(0,1.81,2.44),(.92,1.26,1.06),skin)
 ns=[(0,-.91,2.69),(.01,-1.55,2.92),(.08,-2.16,3.38),(.15,-2.81,3.97),(.20,-3.41,4.47),(.21,-4.03,4.75),(.21,-4.61,4.84),(.20,-4.93,4.82)]
 radii=[(.65,.74),(.62,.68),(.52,.54),(.42,.43),(.32,.36),(.25,.28),(.20,.23),(.19,.21)]
 pipe(col,root,key+'_co',ns,radii,skin,14)
 ts=[(0,2.02,2.58),(.04,2.94,2.39),(.10,3.85,1.91),(.25,4.85,1.38),(.49,5.95,1.18),(.73,7.03,1.20),(.95,8.11,1.57),(1.04,8.90,1.86)]
 if small:ts=[(x,y*.94,z) for x,y,z in ts]
 pipe(col,root,key+'_duoi',ts,[(.68,.67),(.55,.55),(.40,.42),(.29,.31),(.18,.20),(.105,.12),(.055,.069),(.018,.023)],skin,14)
 blob(col,root,key+'_hop_so',(.20,-5.01,4.87),(.38,.65,.41),skin)
 blob(col,root,key+'_mom',(.20,-5.48,4.73),(.325,.40,.22),skin)
 blob(col,root,key+'_ham',(.20,-5.20,4.60),(.34,.55,.14),under)
 for a in (-1,1):
  x=.20+a*.29
  blob(col,root,key+'_go_mat',(x,-5.15,4.95),(.133,.16,.119),skin)
  blob(col,root,key+'_mong_mat',(x+a*.077,-5.18,4.952),(.071,.094,.087),iris)
  blob(col,root,key+'_dong_tu',(x+a*.122,-5.192,4.952),(.031,.050,.059),black)
  blob(col,root,key+'_mui',(.20+a*.20,-5.709,4.801),(.046,.046,.029),mouth)
  line(col,root,key+'_mieng',[(.20+a*.31,-5.68,4.656),(.20+a*.359,-5.49,4.620),(.20+a*.369,-5.30,4.615),(.20+a*.35,-5.16,4.641)],.013,mouth)
  for hind in (0,1):
   leg=('sau' if hind else 'truoc')+('L' if a>0 else 'R')
   x=a*(.64 if not hind else .73); y=(-.75 if not hind else 1.66)+.07*a
   centers=[(x,y,2.49),(x*1.10,y+(.11 if hind else .015),1.83),(x*1.17,y+(.26 if hind else -.02),1.14),(x*1.17,y+.09,.56),(x*1.17,y-.04,.20)]
   rr=[(.52,.65),(.43,.49),(.33,.36),(.295,.33),(.32,.40)]
   pipe(col,root,key+'_chan_'+leg,centers,rr,skin,12)
   blob(col,root,key+'_ban_chan_'+leg,(x*1.17,y-.14,.20),(.355,.49,.20),skin)
   for j in range(3):
    blob(col,root,key+'_mong_'+leg,(x*1.17+(j-1)*.15,y-.53+.037*abs(j-1),.118),(.079,.118,.058),nails)
 def rig_beast():
  da=bpy.data.armatures.new(C+'_'+key+'_armature'); rig=bpy.data.objects.new(C+'_'+key+'_rig',da);col.objects.link(rig);rig.parent=root
  bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
  nodes={}
  def bone(n,a,b,parent=None):
   q=da.edit_bones.new(n);q.head=a;q.tail=b
   if parent:q.parent=da.edit_bones[parent]
   nodes[n]=(Vector(a),Vector(b))
  bone('hip',(0,1.79,2.43),(0,.96,2.53))
  bone('spine',(0,.96,2.53),(0,-.91,2.69),'hip')
  last='spine'
  for i,(lo,hi) in enumerate([(0,2),(2,4),(4,7)]):
   name='neck_'+str(i+1);bone(name,ns[lo],ns[hi],last);last=name
  bone('head',ns[-1],(.20,-5.69,4.73),last)
  bone('jaw',(.20,-4.87,4.66),(.20,-5.63,4.57),'head')
  last='hip'
  for j,(lo,hi) in enumerate([(0,2),(2,4),(4,6),(6,7)]):
   name='tail_'+str(j+1);bone(name,ts[lo],ts[hi],last);last=name
  for side in (-1,1):
   for hind in (0,1):
    leg=('sau' if hind else 'truoc')+('L' if side>0 else 'R')
    x=side*(.64 if not hind else .73); y=(-.75 if not hind else 1.66)+.07*side
    pts=((x,y,2.49),(x*1.17,y+(.26 if hind else -.02),1.14),(x*1.17,y-.04,.20),(x*1.17,y-.53,.12))
    bone(leg+'_thigh',pts[0],pts[1],'hip' if hind else 'spine')
    bone(leg+'_shin',pts[1],pts[2],leg+'_thigh')
    bone(leg+'_foot',pts[2],pts[3],leg+'_shin')
  bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
  def distance(p,a,b):
   u=b-a; f=max(0,min(1,(p-a).dot(u)/u.length_squared))
   return (p-a-u*f).length
  for mesh in list(col.objects):
   if mesh.type=='CURVE' and '_mieng' in mesh.name:
    w=mesh.matrix_world.copy();mesh.parent=rig;mesh.parent_type='BONE';mesh.parent_bone='head';mesh.matrix_world=w
    continue
   if mesh.type!='MESH':continue
   n=mesh.name
   if n.startswith(C+'_'+key+'_co'): picks=['spine','neck_1','neck_2','neck_3','head']
   elif n.startswith(C+'_'+key+'_duoi'): picks=['hip','tail_1','tail_2','tail_3','tail_4']
   elif '_chan_' in n:
    leg=n.split('_chan_')[-1].split('.')[0];picks=[leg+x for x in ('_thigh','_shin','_foot')]
   elif '_ban_chan_' in n or '_mong_' in n and '_mong_mat' not in n:
    leg=n.split('_')[-1].split('.')[0];picks=[leg+'_foot']
   elif '_ham' in n:picks=['jaw']
   elif any(v in n for v in ('_hop_so','_mom','_mat','_mui','_dong_tu')):picks=['head']
   else:picks=['spine','hip']
   groups={a:mesh.vertex_groups.new(name=a) for a in picks}
   for v in mesh.data.vertices:
    x=mesh.matrix_world@v.co
    rank=sorted((distance(x,*nodes[a]),a) for a in picks)[:2]
    raw=[(1/(e+.19)**3,a) for e,a in rank];den=sum(v for v,a in raw)
    for val,a in raw:groups[a].add([v.index],val/den,'REPLACE')
   am=mesh.modifiers.new('rig co the','ARMATURE');am.object=rig;am.use_deform_preserve_volume=True
  da.display_type='OCTAHEDRAL'
  # Short pose block for rig verification; no V2 gait promised.
  for frame,a0,j0 in [(1,0,0),(13,.08,.12),(25,-.04,-.13),(36,0,0)]:
   for name,vals in [('neck_3',(a0,0,j0*.3)),('head',(-a0*.6,0,j0)),('jaw',(.65*max(a0,0),0,0)),('tail_3',(0,0,-j0*.7)),('truocL_thigh',(a0*.45,0,0)),('sauR_thigh',(-a0*.45,0,0))]:
    pb=rig.pose.bones[name];pb.rotation_mode='XYZ';pb.rotation_euler=vals;pb.keyframe_insert('rotation_euler',frame=frame)
  s.frame_set(1)
 rig_beast()
 return root
a=beast(mc,'me',olive);b=beast(yc,'con',baby,True)
def bounds(c):
 bpy.context.view_layer.update()
 gg=[o.matrix_world@Vector(p) for o in c.objects if o.type in ('MESH','CURVE') for p in o.bound_box]
 return [min(p[i] for p in gg) for i in range(3)],[max(p[i] for p in gg) for i in range(3)]
lo,hi=bounds(mc);sz=18/(hi[1]-lo[1]);a.scale=(sz,)*3;a.location=(0,-(hi[1]+lo[1])*sz*.5,-lo[2]*sz)
lo2,hi2=bounds(yc);sz2=1/(hi2[2]-lo2[2]);b.scale=(sz2,)*3;b.location=(2.16,-5.28,-lo2[2]*sz2)
b.rotation_euler.z=-.11
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
floor=m('nen',(.177,.188,.177));bpy.ops.mesh.primitive_plane_add(size=250,location=(0,0,-.007));g=bpy.context.object;g.name=C+'_nen_thu';g.data.materials.append(floor);attach(g,studio,None)
for j,(p,e,c,z) in enumerate([((8,-11,12),8500,(1,.78,.58),9),((-7,-3,8),4300,(.62,.78,1),8),((4,9,10),6700,(.85,.88,1),6)]):
 l=bpy.data.lights.new(C+'_den_'+str(j),'AREA');l.energy=e;l.color=c;l.size=z;o=bpy.data.objects.new(l.name,l);studio.objects.link(o);o.location=p;aim(o,(0,-1,2.6))
w=bpy.data.worlds.new(C+'_world');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.24,.28,.32,1);w.node_tree.nodes['Background'].inputs[1].default_value=.30
cam=bpy.data.objects.new(C+'_camera',bpy.data.cameras.new(C+'_lens'));studio.objects.link(cam);s.camera=cam
cam.location=(17,-24,12);aim(cam,(0,-.58,2.56));cam.data.type='ORTHO';cam.data.ortho_scale=19.5
s.frame_start=1;s.frame_end=36;s.render.fps=24
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False
s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(C+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
(out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,nguon='Tạo hình sinh vật ăn cỏ hư cấu của dự án: mesh xương sống, thân, bốn chân, đầu và vật liệu tự tạo, không dùng mẫu ngoài.'),ensure_ascii=False)+'\n')
