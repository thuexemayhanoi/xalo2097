"""Original creature silhouettes and editable animation, derived from the SV-002 builder."""
import bpy,math,random,time,resource,json,sys
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
def build(C,out):
 t=time.monotonic();k=int(C[-3:]);R=random.Random(2097000+k);out=Path(out)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 def coll(n):
  c=bpy.data.collections.new(C+'_'+n);s.collection.children.link(c);return c
 mc=coll('model');studio=coll('preview')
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
 palettes={
  1:((.13,.165,.181),(.34,.39,.41),(.24,.31,.34)),
  3:((.032,.028,.023),(.107,.085,.055),(.139,.113,.083)),
  4:((.061,.088,.099),(.16,.24,.25),(.18,.139,.116)),
  5:((.058,.109,.141),(.166,.299,.343),(.105,.204,.262))}
 a,b,underC=palettes[k]
 skin=dapple('da_thu_tuc',a,b)
 belly=dapple('da_duoi',underC,a)
 ice=dapple('lop_bang',(.145,.279,.333),(.32,.48,.55))
 feather=dapple('long',(.18,.255,.29),(.33,.41,.43))
 membrane=m('mang_canh',(.14,.088,.068),.56)
 bs=membrane.node_tree.nodes['Principled BSDF'];bs.inputs['Subsurface Weight'].default_value=.16
 bs.inputs['Subsurface Radius'].default_value=(1,.46,.26);bs.inputs['Subsurface Scale'].default_value=.24
 # Simple subtree pivots: coordinates are local to the parent section.
 root=empty(mc,'goc')
 def pivot(n,xyz,p=root):
  q=empty(mc,n);q.parent=p;q.location=xyz;return q
 def B(n,xy,xyz,mat=skin,p=root):return blob(mc,p,n,xy,xyz,mat)
 def P(n,points,radii,mat=skin,p=root,nsteps=11):return pipe(mc,p,n,points,radii,mat,nsteps)
 def swing(obj,axis,sequence):
  for f,val in sequence:
   obj.rotation_euler[axis]=val;obj.keyframe_insert('rotation_euler',index=axis,frame=f)
 def line2(n,p,pts,r,mat):line(mc,p,n,pts,r,mat)
 stages=48
 if k==4:
  # Two wing membrane meshes kept separate from articulated bones.
  B('than',(0,.01,.78),(.47,1.03,.41))
  P('co',[(0,-.55,.80),(0,-.92,1.05),(0,-1.37,1.18)],[(.25,.21),(.18,.16),(.132,.12)])
  B('dau',(0,-1.46,1.24),(.24,.33,.219))
  P('mo',[(0,-1.62,1.19),(0,-2.03,1.10),(0,-2.50,1.00)],[(.164,.12),(.12,.07),(.008,.011)],belly)
  P('mao',[(0,-1.58,1.30),(0,-1.18,1.54),(0,-.76,1.79)],[(.09,.08),(.07,.046),(.009,.01)])
  P('duoi',[(0,.75,.82),(0,1.22,.84),(.08,1.91,.73)],[(.14,.13),(.11,.085),(.013,.012)])
  for i in (-1,1):
   B('mat',(i*.22,-1.51,1.28),(.036,.052,.043),black)
   B('ong_chan',(i*.27,.35,.43),(.085,.10,.34))
   B('ban_chan',(i*.27,.16,.126),(.113,.22,.126),belly)
   wing=pivot('khop_canh',(i*.33,-.31,.91))
   pts=[(0,0,0),(i*1.39,-.46,.45),(i*2.71,-.20,.76),(i*4.17,.68,.51),(i*3.36,1.40,.33),(i*2.12,1.71,.17),(i*.48,1.08,-.10)]
   mesh=bpy.data.meshes.new(C+'_mang');mesh.from_pydata(pts,[],[(j,j+1,6) for j in range(5)]);mesh.update();mesh.materials.append(membrane)
   o=bpy.data.objects.new(mesh.name,mesh);mc.objects.link(o);o.parent=wing
   mod=o.modifiers.new('bo day mang','SOLIDIFY');mod.thickness=.025
   P('xuong_canh',pts[:4],[(.13,.16),(.104,.09),(.058,.058),(.012,.014)],skin,wing)
   for j in (4,5,6):line2('gan_mang',wing,[pts[1],tuple((a+b)*.54 for a,b in zip(pts[1],pts[j])),pts[j]],.028,belly)
   swing(wing,1,[(1,.055*i),(13,-.43*i),(29,-.18*i),(43,.12*i),(49,.055*i)])
  spans=10.9;target=(0,0,.78);eye=(4.0,-9.2,5.9)
 else:
  B('than_bang',(0,1.7,2.52),(3.17,5.79,2.16))
  B('co_bang',(0,-2.27,1.98),(2.55,3.44,1.67))
  B('dau_nhan',(0,-6.32,1.44),(1.89,2.24,1.14),belly)
  B('ham_toi',(0,-6.87,.75),(1.65,1.65,.55),skin)
  tail=pivot('khop_duoi',(0,5.29,2.7))
  P('duoi_ham_bang',[(0,0,0),(.40,3.47,-.48),(1.0,6.19,-1.35),(1.24,8.44,-1.7),(1.79,11.18,-1.75)],[(1.76,1.54),(1.44,1.17),(.72,.72),(.44,.54),(.066,.13)],p=tail)
  for sgn in (-1,1):
   B('mat_nho',(sgn*1.72,-6.73,1.65),(.155,.27,.118),black)
   for i,(y,Z,xx) in enumerate([(-2.04,1.19,2.19),(3.60,1.28,2.45)]):
    q=pivot('khop_vay',(sgn*xx,y,Z+.09))
    P('vay_day',[(0,0,0),(sgn*.65,-.02,-.36),(sgn*1.87,.46,-.86),(sgn*2.72,1.35,-1.10)],[(.98,1.2),(.66,.80),(.31,.49),(.06,.16)],skin,q)
    swing(q,1,[(1,0),(13,.08*sgn),(28,-.13*sgn),(41,.07*sgn),(49,0)])
  for j in range(30):
   y=R.uniform(-3.1,6.6);x=R.uniform(-1.97,1.97);z=3.14+1.31*max(0,1-abs(x)/3-abs(y-1.1)/10)
   bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,z))
   o=bpy.context.object;o.name=C+'_go_bang';o.scale=(R.uniform(.20,.79),R.uniform(.56,1.24),R.uniform(.58,1.19));o.rotation_euler.z=R.random();o.data.materials.append(ice);attach(o,mc,root)
  swing(tail,2,[(1,0),(15,.14),(33,-.14),(49,0)])
  spans=34;target=(.04,2.0,1.66);eye=(20,-34,17.4)
 # Scale cue, separate from the asset collection, and 0-plane studio.
 rock=m('san_thu',(.135,.148,.154))
 accent=m('moc_do_cam',(.61,.24,.076),.49)
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.075));o=bpy.context.object;o.name=C+'_san_studio';o.scale=(100,100,.15);o.data.materials.append(rock);attach(o,studio,None)
 if k in (3,4,5):
  x=(3.8 if k!=5 else 9.2);y=(-1.80 if k!=5 else -4.6)
  blob(studio,None,'demo_kich_co',(x,y,.85),(.24,.32,.83),accent)
  blob(studio,None,'demo_mu',(x,y,1.61),(.202,.22,.22),rock)
 def aim(o):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 f0=spans/8
 for j,(pos,W,col,size) in enumerate([((4,-5,9),2020,(1,.83,.67),5.2),((-4,-1,5),810,(.63,.79,1),4.5),((2,4,7),1930,(.63,.76,1),2.6)]):
  d=bpy.data.lights.new(C+'_den'+str(j),'AREA');d.energy=.74*W*f0*f0;d.color=col;d.size=size*f0
  o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=Vector(pos)*f0;aim(o)
 world=bpy.data.worlds.new(C+'_nen');world.use_nodes=True;s.world=world
 world.node_tree.nodes['Background'].inputs[0].default_value=(.30,.32,.34,1);world.node_tree.nodes['Background'].inputs[1].default_value=.37
 d=bpy.data.cameras.new(C+'_may_quay');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);s.camera=o;o.location=eye;d.type='ORTHO';d.ortho_scale=spans;aim(o)
 s.frame_end=49;s.render.fps=24;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
 s.frame_set(1);bpy.context.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(C+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(elapsed=round(time.monotonic()-t,2),peak_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),version=bpy.app.version_string))+'\n')
if __name__=='__main__':
 aa=sys.argv[sys.argv.index('--')+1:]
 for c,f in zip(aa[::2],aa[1::2]):build(c,f)
