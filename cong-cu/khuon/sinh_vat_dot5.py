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
 # The three far silhouettes have deliberate angular mass, not repeated spheres.
 earth=dapple('da_cat',(.069,.041,.030),(.219,.120,.063))
 plate=dapple('mat_giap_da',(.076,.049,.035),(.28,.171,.092))
 chitin=dapple('vo_bom',(.031,.025,.020),(.125,.082,.045))
 wingskin=m('mang_to',(.20,.121,.077),.70)
 x0=wingskin.node_tree.nodes['Principled BSDF'];x0.inputs['Subsurface Weight'].default_value=.17
 x0.inputs['Subsurface Radius'].default_value=(1,.38,.23)
 base=empty(mc,'goc')
 def pivot(n,p,par=base):
  a=empty(mc,n);a.parent=par;a.location=p;return a
 def B(n,p,scale,mt,par=base):
  return blob(mc,par,n,p,scale,mt)
 def P(n,p,rr,mt,par=base,ns=14):
  return pipe(mc,par,n,p,rr,mt,ns)
 def V(n,ps,fs,m0,par=base):
  mesh=bpy.data.meshes.new(C+'_'+n);mesh.from_pydata(ps,[],fs);mesh.update();mesh.materials.append(m0)
  q=bpy.data.objects.new(mesh.name,mesh);mc.objects.link(q);q.parent=par;return q
 def swing(q,ax,states):
  for f,v in states:q.rotation_euler[ax]=v;q.keyframe_insert('rotation_euler',index=ax,frame=f)
 def pebble(n,p,size,mt,par=base,detail=2):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail,radius=1,location=p);o=bpy.context.object;o.name=C+'_'+n;o.scale=size;o.data.materials.append(mt);attach(o,mc,par);return o
 if k==6:
  spine=[(0,-13.3,3.82),(0,-9.3,3.92),(-.17,-6.4,3.55),(.19,-3.2,3.13),(.95,.43,2.74),(2.17,4.42,2.48),(3.41,8.3,2.20),(4.43,12.2,1.72),(4.78,16.8,1.43),(4.21,20.1,1.13),(3.43,24.47,.78),(2.89,25.94,.63)]
  rr=[(1.37,1.66),(2.64,2.36),(2.55,2.28),(2.35,1.8),(2.18,1.54),(2.07,1.47),(1.82,1.28),(1.51,1.22),(1.15,.88),(.77,.60),(.44,.37),(.073,.068)]
  P('day_than_da',spine,rr,earth,ns=20)
  hood=pivot('khop_vo_dau',(0,-9.2,3.9))
  for sgn in (-1,1):
   pts=[(0.0,-4.54,-1.29),(.69*sgn,-4.86,-1.10),(1.83*sgn,-4.40,.10),(2.13*sgn,-2.35,1.61),(1.87*sgn,.59,1.22),(.42*sgn,.82,.35),(.17*sgn,-1.64,-.14),(.18*sgn,-4.68,-.78)]
   ob=V('manh_dau',(pts+[(.91*sgn,-2.91,.52),(.98*sgn,-.57,.58)]),[(0,1,8,7),(1,2,8),(2,3,8),(3,4,9,8),(4,5,9),(5,6,9),(6,7,8,9)],plate,hood)
   q=ob.modifiers.new('mat_giap','SOLIDIFY');q.thickness=.26
   for i in range(4):
    a=i*pi/5;p0=(sgn*(1.2+.12*i),-3.86+.66*i,.31+.03*cos(a))
    line(mc,hood,'net_noi_da',[p0,(p0[0]+sgn*.26,p0[1]+.40,p0[2]+.13),(p0[0]+sgn*.48,p0[1]+.68,p0[2]+.24)],.042,mouth)
  for i,(p0,rr0) in enumerate(zip(spine[1:-2],rr[1:-2])):
   for j in range(3):
    x=p0[0]+(j-1)*rr0[0]*.64;y=p0[1]+.19*j;z=p0[2]+rr0[1]*(1-.16*abs(j-1))
    o=pebble('giap_xep',(x,y,z),(.49+rr0[0]*.33,1.29+.19*R.random(),.47+.38*R.random()),plate)
    o.rotation_euler.z=(j-1)*.34+.29*sin(i)
  # The vertical graphic seam opens slightly, with no details of harm.
  swing(hood,0,[(1,0),(13,-.09),(28,.11),(42,-.08),(49,0)])
  for ob in base.children:ob.location.z-=.445
  for j in range(11):
   zy=spine[j][1];zx=spine[j][0];zz=spine[j][2]+rr[j][1]-.42
   if j%2:
    line(mc,base,'vet_giap_kho',[((j%3-1)*.15+zx-.76,zy-.48,zz-.36),(zx-.35,zy-.12,zz-.38),(zx+.17,zy+.01,zz-.23),(zx+.45,zy+.71,zz-.19)],.048,mouth)
  target=(0,6.2,2.37);eye=(33,-48,22);span=50
 elif k==7:
  # Shingled carapace; tapered lower-body rings and a six-joint limb set.
  pts=[(0,-1.21,.76),(0,-.74,.84),(0,-.23,.91),(0,.39,1.02),(0,1.00,1.06),(0,1.49,.89),(0,1.73,.73)]
  rr=[(.275,.251),(.56,.38),(.74,.46),(.81,.49),(.75,.45),(.52,.32),(.092,.091)]
  P('vo_nau_day',pts,rr,chitin,ns=17)
  for j in range(5):
   y=-.25+j*.38;w=.81-.034*abs(2-j);z=1.39-.049*abs(2-j)
   p=[(-w,y,.84),(-w*.79,y-.16,.99),(-w*.39,y-.21,z),(0,y-.24,z+.213),(w*.39,y-.21,z),(w*.79,y-.16,.99),(w,y,.84)]
   q=V('tam_vo_giap',p+[(x*.96,b+.293,c-.023) for x,b,c in p],[(i,i+1,i+8,i+7) for i in range(6)],plate)
   o=q.modifiers.new('day_vo','SOLIDIFY');o.thickness=.073
  for sx in (-1,1):
   line(mc,base,'rau_dau',[(sx*.16,-1.06,.88),(sx*.26,-1.46,1.11),(sx*.47,-1.72,1.22)],.039,earth)
   B('mat_nho',(sx*.269,-.994,.902),(.036,.064,.051),black)
   for i in range(3):
    y=-.61+i*.68;ob=pivot('khop_chan',(sx*.56,y,.89))
    P('dot_chan',[(0,0,0),(sx*.30,.13,.14),(sx*.55,.18,-.23),(sx*.77,.35,-.71),(sx*.88,.46,-.84)],[(.12,.14),(.13,.12),(.090,.10),(.058,.072),(.030,.033)],earth,ob,10)
    swing(ob,2,[(1,0),(14,sx*.15*(-1)**i),(29,-sx*.18*(-1)**i),(49,0)])
  # Two simple linked previews use each mesh without duplicating its data.
  for j,(px,py,rz) in enumerate(((-2.33,1.61,.16),(2.09,2.07,-.20))):
   if j==1:break
   q=bpy.data.collections.new(C+'_prototype');objs={ob:ob.copy() for ob in [base,*base.children_recursive]}
   for ob,rep in objs.items():q.objects.link(rep);rep.parent=objs.get(ob.parent)
   ins=empty(mc,'bo_nhan_ban');ins.instance_type='COLLECTION';ins.instance_collection=q;ins.location=(px,py,0);ins.scale=(.77,)*3;ins.rotation_euler.z=rz
  base.scale=(.91,.91,.91);target=(-.3,.38,.63);eye=(4.65,-6.9,3.42);span=7.1
 else:
  # Dry, irregular bones on a compact elongated body; four-metre reference.
  P('than_bay',[(0,-1.04,.67),(0,-.62,.71),(0,-.24,.70),(0,.32,.67),(0,.76,.61),(0,1.20,.66)],[(.036,.026),(.18,.17),(.26,.22),(.24,.17),(.14,.11),(.015,.025)],earth)
  for si in (-1,1):
   B('mat_cham',(si*.134,-.66,.757),(.032,.047,.036),black)
   P('chan_hau',[(si*.15,.25,.69),(si*.23,.43,.36),(si*.26,.72,.14),(si*.30,.76,.047)],[(.066,.059),(.052,.047),(.034,.035),(.018,.025)],plate,ns=8)
   B('chan_dat',(si*.28,.55,.047),(.061,.211,.047),black)
   o=pivot('khop_mang_canh',(si*.19,-.33,.73))
   pts=[(0,0,0),(si*.57,-.235,.30),(si*1.11,-.253,.44),(si*1.81,.17,.37),(si*1.52,.80,.11),(si*.713,.904,-.02),(si*.22,.57,-.08)]
   q=V('mang_dai',pts+[(si*.62,.26,.17)],[(j,(j+1)%7,7) for j in range(7)],wingskin,o)
   for f in q.data.polygons:f.use_smooth=True
   q.modifiers.new('day_mang','SOLIDIFY').thickness=.012
   for j in (2,3,4,5):line(mc,o,'gan_mang',[pts[1],pts[7] if len(pts)>7 else (si*.61,.26,.21),pts[j]],.021,plate)
   swing(o,1,[(1,si*.053),(13,-si*.45),(35,si*.13),(49,si*.053)])
  low=bpy.data.collections.new(C+'_ban_xa')
  mesh=bpy.data.meshes.new(C+'_proxy')
  vp=[(0,-.73,.060),(-1.02,-.48,.33),(-2,.10,.40),(-1.64,.40,.26),(-.72,.46,.061),(-.16,.64,.052),(0,.87,.033),(.16,.64,.052),(.72,.46,.061),(1.64,.40,.26),(2,.10,.40),(1.02,-.48,.33)]
  mesh.from_pydata(vp,[],[(0,1,4,5),(1,2,3,4),(0,5,6,7),(0,7,8,11),(11,8,9,10)]);mesh.update();mesh.materials.append(plate)

  o=bpy.data.objects.new(C+'_proxy_4m',mesh);low.objects.link(o)
  for i in range(12):
   ob=empty(mc,'ban_xa_nhan_ban');ob.instance_type='COLLECTION';ob.instance_collection=low;ob.location=(-4.31+(i%6)*1.55,2.23+(i//6)*1.40,1.08+R.random()*1.51);ob.scale=(.44,)*3;ob.rotation_euler.z=R.uniform(-.28,.20)
  target=(0,.69,.78);eye=(4.5,-8.5,4.25);span=9.9
 sand=m('nen_kho',(.154,.132,.108),.86)
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.081));o=bpy.context.object;o.name=C+'_nen_xam';o.scale=(110,110,.16);o.data.materials.append(sand);attach(o,studio,None)
 if k==6:
  def shelf(n,loc,scale,m0):
   bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=C+'_'+n;o.scale=scale;o.data.materials.append(m0);return attach(o,studio,None)
  orange=m('xe_can_co',(.355,.155,.046),.7);rubber=m('moc_kich_den',(.041,.039,.033),.72)
  shelf('mui_xe_can',(3.6,-8.3,.58),(2.1,4.30,1.12),orange)
  shelf('kinh_xe_can',(3.6,-8.4,1.43),(1.92,2.13,.58),rubber)
  shelf('mai_xe_can',(3.6,-8.3,1.75),(2.03,2.12,.23),orange)
 def aim(o):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 r=span/10
 for j,(p0,W,col0,sz) in enumerate([((4,-5,8),1770,(1,.76,.56),4.1),((-4,-1,4),825,(.69,.77,1),3.4),((2,4,7),1510,(1,.86,.59),3.1)]):
  d=bpy.data.lights.new(C+'_den'+str(j),'AREA');d.energy=.84*W*r*r;d.color=col0;d.size=sz*r
  o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=Vector(p0)*r;aim(o)
 world=bpy.data.worlds.new(C+'_nen');world.use_nodes=True;s.world=world
 world.node_tree.nodes['Background'].inputs[0].default_value=(.26,.28,.32,1);world.node_tree.nodes['Background'].inputs[1].default_value=.34
 d=bpy.data.cameras.new(C+'_may_quay');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);s.camera=o;o.location=eye;d.type='ORTHO';d.ortho_scale=span;aim(o)
 s.frame_end=49;s.render.fps=24;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=33;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png';s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(C+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(elapsed=round(time.monotonic()-t,2),peak_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),version=bpy.app.version_string))+'\n')
if __name__=='__main__':
 aa=sys.argv[sys.argv.index('--')+1:]
 for c,f in zip(aa[::2],aa[1::2]):build(c,f)
