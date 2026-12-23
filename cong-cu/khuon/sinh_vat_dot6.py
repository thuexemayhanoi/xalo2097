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
 cold=dapple('da_bien',(.064,.122,.139),(.183,.283,.237))
 under=dapple('da_lang',(.105,.197,.217),(.272,.333,.248))
 shell=dapple('hau_lung',(.207,.224,.182),(.443,.404,.296))
 kelp=dapple('rong_xanh',(.045,.162,.102),(.214,.334,.178))
 eyeM=m('mat_xanh',(.06,.273,.247),.25);be=eyeM.node_tree.nodes['Principled BSDF'];be.inputs['Emission Color'].default_value=(.06,.43,.32,1);be.inputs['Emission Strength'].default_value=.45
 root=empty(mc,'goc')
 def pivot(n,p,par=root):
  ob=empty(mc,n);ob.parent=par;ob.location=p;return ob
 def P(n,pts,r,mt,p=root,ns=18):return pipe(mc,p,n,pts,r,mt,ns)
 def B(n,p,sz,m0,par=root):return blob(mc,par,n,p,sz,m0)
 def swing(q,ax,seq):
  for f,v in seq:q.rotation_euler[ax]=v;q.keyframe_insert('rotation_euler',index=ax,frame=f)
 def forms(par,part):
  L=[(0,-3.69,3.62),(0,-2.84,3.86),(0,-1.48,3.51),(0,-.21,2.90),(.05,1.31,2.52),(.14,2.78,2.18),(.21,4.05,1.82),(1.03,5.53,1.27)]
  R0=[(.44,.61),(.91,.92),(1.18,1.04),(1.17,1.02),(1.05,.91),(.76,.69),(.49,.47),(.078,.106)]
  P(part+'_than_thuy',L,R0,cold,par)
  B(part+'_ham_duoi',(0,-2.93,3.115),(.66,.84,.30),under,par)
  for sx in (-1,1):
   B(part+'_mat', (sx*.770,-2.82,3.78),(.105,.15,.12),eyeM,par)
   B(part+'_go_mat', (sx*.680,-2.68,3.87),(.19,.40,.197),cold,par)
   a=pivot(part+'_khop_vay',(sx*.76,-.91,2.84),par)
   P(part+'_vay_nguc',[(0,0,0),(sx*.73,.27,-.38),(sx*1.18,.61,-.94),(sx*1.35,.89,-1.71)],[(.22,.28),(.31,.236),(.193,.23),(.034,.039)],under,a,13)
   swing(a,1,[(1,0),(16,sx*.21),(31,-sx*.16),(49,0)])
   for j in range(3):
    y=-1.52+j*.67
    line(mc,par,part+'_khia_mang',[ (sx*.91,y,3.37),(sx*1.12,y+.07,3.16),(sx*.99,y+.18,2.90) ],.063,under)
  for i in range(18):
   y=-1.41+i*.32;x=(R.random()*2-1)*.77;z=3.94-.27*(y+1.43)
   bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,z))
   o=bpy.context.object;o.name=C+'_'+part+'_hau_lung';o.scale=(.13+.15*R.random(),.22+.22*R.random(),.093+.088*R.random());o.rotation_euler.z=R.random()*.79;o.data.materials.append(shell);attach(o,mc,par)
   if i%3==0:
    for j in range(3):
     line(mc,par,part+'_rong_lung',[(x,y,z),(x+.13*j,y-.09,z+.25+R.random()*.15),(x+.13*j+R.random()*.27,y-.19,z+.46+R.random()*.18)],.045,kelp)
 if k==9:
  big=pivot('con_lon',(0,0,0));small=pivot('con_non',(-58,-47,.03))
  forms(big,'lon');forms(small,'non')
  big.scale=(25.2,25.2,25.2);small.scale=(3.20,3.20,3.20)
  def Vlegs(par):
   for sx in (-1,1):
    for y in (-.31,1.4):
     P('chan_dung_lon',[(sx*.53,y,2.38),(sx*.81,y+.21,1.73),(sx*.91,y+.52,.78),(sx*.95,y+.18,.083)],[(.41,.52),(.38,.42),(.32,.28),(.36,.47)],cold,par,15)
     B('chan_dat_lon',(sx*.95,y+.11,.115),(.42,.63,.116),under,par)
  Vlegs(big)
  for sx in (-1,1):
   B('vay_non_cham',(sx*.98,-.20,.12),(.49,.81,.121),under,small)
   P('vay_non_duoi',[(sx*.50,.50,2.29),(sx*.98,.31,1.24),(sx*1.08,-.09,.18)],[(.43,.63),(.44,.441),(.26,.37)],under,small,14)
  for f,q in ((1,0),(13,-.028),(31,.034),(49,0)):big.rotation_euler.y=q;big.keyframe_insert('rotation_euler',frame=f)
  span=289;target=(0,11.6,47.8);eye=(110,-255,148)
 else:
  # Broad ocean shape with eight ribboned curved tentacles for a fictional compositing plate.
  P('than_nhieu_voi',[(0,-18,6),(0,-7,11),(-.5,1,14),(-.8,12,13),(0,22,8),(0,26,4)],[(5.3,5.2),(8.79,7.94),(11.2,10.34),(9.7,8.88),(6.88,5.59),(1.1,1.32)],cold,root,23)
  for j in range(8):
   a=j*2*pi/8+.28;x0=8.8*cos(a);y0=6.1*sin(a)
   o=pivot('khop_voi', (x0,y0,6.1))
   linepts=[]
   for n in range(12):
    v=n/11;ang=a+.40*sin(v*3.7+j*.4)+.22*v
    rr=68*v;linepts.append((rr*cos(ang),rr*sin(ang),-1.9+1.14*cos(j*.78)+v*1.69+5.73*sin(pi*v)**2))
   rad=[(max(.57,4.13-3.86*(n/11)),max(.49,3.23-3.0*(n/11))) for n in range(12)]
   P('voi_day_mo',linepts,rad,under,o,17)
   for z in range(9):
    xyz=Vector(linepts[z+2]); xyz.z+=rad[z+2][1]*.68
    B('gia_day_voi',xyz,(rad[z+2][0]*.61,rad[z+2][0]*.85,.39),cold,o)
   swing(o,2,[(1,0),(13,.112*sin(j+.5)),(32,.177*cos(j)),(49,0)])
  # A separate near-side tentacle silhouette curls around a dummy film-set post.
  jj=6; a=jj*2*pi/8+.28
  part=mc.objects.get(C+'_khop_voi.'+f'{jj:03d}')
  if part is None:part=[o for o in mc.objects if o.name.startswith(C+'_khop_voi')][jj]
  org=Vector(part.location)
  V=[]
  for f in range(13):
   u=f/12;angle=-2.42+u*3.91;rad=3.5-.86*u
   q=(21+rad*cos(angle),-22+rad*sin(angle),3.7+4.15*u)
   V.append(Vector(q)-org)
  P('vong_quan_voi',V,[(1.34-.058*k0,1.12-.056*k0) for k0 in range(13)],under,part,16)
  for sx in (-1,1):B('mat_sau',(sx*5.78,-13.34,10.45),(1.13,1.46,1.05),eyeM)
  shelf=empty(studio,'moc_gian_khoan')
  for sx in (-1,1):
   for sy in (-1,1):B('moc_ty_le_cot',(21+sx*2.49,-22+sy*2.49,5.53),(.54,.54,5.52),nails,shelf)
  span=184;target=(0,0,9.8);eye=(60,-135,94)
 sand=m('nen_bien_xam',(.080,.127,.138),.80)
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.15));x=bpy.context.object;x.name=C+'_nen_xam';x.scale=(900,900,.30);x.data.materials.append(sand);attach(x,studio,None)
 def aim(o):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 R0=span/10
 for j,(p,W,col0,sz) in enumerate([((4,-5,8),1460,(.93,.83,.66),4.3),((-4,-1,4),750,(.54,.75,1),3.8),((2,4,7),1260,(.58,.83,.94),3.1)]):
  d=bpy.data.lights.new(C+'_den'+str(j),'AREA');d.energy=W*R0*R0;d.color=col0;d.size=sz*R0
  o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=Vector(p)*R0;aim(o)
 world=bpy.data.worlds.new(C+'_nen');world.use_nodes=True;s.world=world
 world.node_tree.nodes['Background'].inputs[0].default_value=(.19,.26,.32,1);world.node_tree.nodes['Background'].inputs[1].default_value=.38
 d=bpy.data.cameras.new(C+'_may_quay');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);s.camera=o;o.location=eye;d.type='ORTHO';d.ortho_scale=span;d.clip_end=3000;aim(o)
 s.frame_end=49;s.render.fps=24;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png';s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(C+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(elapsed=round(time.monotonic()-t,2),peak_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),version=bpy.app.version_string))+'\n')
if __name__=='__main__':
 aa=sys.argv[sys.argv.index('--')+1:]
 for c,f in zip(aa[::2],aa[1::2]):build(c,f)
