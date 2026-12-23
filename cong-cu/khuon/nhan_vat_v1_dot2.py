"""Năm nhân vật hư cấu MPFB2 + bộ nền CC0, phụ kiện nguyên bản, V1."""
from pathlib import Path
from math import pi,sin,cos
import bpy,sys,tempfile,shutil,subprocess,math,time,random,json,resource,os
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'nguon-co-san/nguoi-va-giong'))
import mpfblib as mpfb
CFG={
 4:('Linh phi hanh gia',0.,.532,.447,.61,'short04','female_casualsuit01','middleage_asian_female',1.694,(.343,.363,.346)),
 32:('Nguoi Mat Trang',1.,.52,.415,.65,'short02','male_worksuit01','middleage_asian_male',1.842,(.323,.317,.264)),
 9:('Ky su ngu dong',1.,.548,.53,.58,'short01','male_casualsuit03','middleage_asian_male',1.735,(.248,.304,.300)),
 10:('Cha cua Khai',1.,.462,.56,.58,'short04','male_worksuit01','middleage_asian_male',1.772,(.258,.191,.136)),
 19:('Tho lan gia',1.,.78,.65,.54,'short03','male_worksuit01','old_asian_male',1.761,(.162,.166,.117)),
 20:('Chi huy',1.,.60,.65,.63,'short02','male_worksuit01','middleage_asian_male',1.799,(.203,.22,.181)),
 27:('Thuy thu',1.,.51,.56,.59,'short01','male_casualsuit03','middleage_asian_male',1.748,(.310,.286,.173)),
 30:('Hanh khach tau',0.,.41,.50,.59,'short04','female_casualsuit01','middleage_asian_female',1.680,(.229,.288,.322)),
 12:('Truong tram thu phi',1.,.60,.68,.55,'short01','male_worksuit01','middleage_asian_male',1.763,(.217,.183,.141)),
 13:('Truong lang',1.,.76,.53,.49,'short03','male_casualsuit03','old_asian_male',1.680,(.255,.179,.114)),
 17:('Con gai Robot So 0',0.,.32,.49,.57,'short04','female_casualsuit01','middleage_asian_female',1.671,(.201,.259,.251)),
 26:('Dan sa mac',0.,.55,.53,.57,'short04','male_worksuit01','middleage_asian_female',1.716,(.370,.273,.166)),
 28:('Nong dan',1.,.64,.62,.53,'short01','male_casualsuit03','middleage_asian_male',1.734,(.292,.215,.143)),
 5:('Thay Lam',1.,.90,.51,.51,'short03','male_casualsuit03','old_asian_male',1.661,(.28,.21,.143)),
 6:('Nguoi gac deo',1.,.64,.63,.55,'short01','male_worksuit01','middleage_asian_male',1.731,(.25,.30,.36)),
 18:('Thi truong',1.,.69,.67,.56,'short04','male_casualsuit03','middleage_asian_male',1.745,(.25,.22,.145)),
 31:('Drovik',1.,.76,.51,.63,'short02','male_elegantsuit01','old_asian_male',1.798,(.050,.055,.061)),
 2:('An',.0,.47,.48,.60,'short04','female_casualsuit01','middleage_asian_female',1.68,(.193,.236,.218)),
 3:('Ong Bay',1.,.84,.56,.38,'short03','male_casualsuit03','old_asian_male',1.66,(.134,.077,.047)),
 7:('Hang xom',1.,.50,.48,.57,'short01','male_casualsuit03','middleage_asian_male',1.74,(.342,.358,.315)),
 11:('Vi khach',1.,.55,.55,.57,'short02','male_elegantsuit01','middleage_asian_male',1.78,(.132,.157,.175)),
 25:('Dan vung bang',.0,.59,.61,.55,'short04','male_worksuit01','middleage_asian_female',1.72,(.29,.34,.38)),
 8:('Nguoi loai bot',1.,.595,.50,.57,'short01','male_elegantsuit01','middleage_asian_male',1.741,(.215,.175,.15)),
 14:('Bac si Chim En',1.,.607,.52,.53,'short04','male_worksuit01','middleage_asian_male',1.732,(.205,.291,.266)),
 15:('Nu tai xe 07',0.,.391,.48,.58,'short04','female_casualsuit01','middleage_asian_female',1.682,(.089,.173,.311)),
 16:('Tai xe 09 22 tuoi',1.,.396,.44,.62,'short03','male_casualsuit03','middleage_asian_male',1.781,(.311,.198,.081)),
 23:('Tai xe nam',1.,.558,.62,.61,'short02','male_worksuit01','middleage_asian_male',1.772,(.12,.155,.19)),
 24:('Tai xe nu',0.,.432,.57,.57,'short04','female_casualsuit01','middleage_asian_female',1.663,(.215,.214,.183)),
 29:('Ky thuat vien',1.,.559,.51,.51,'short01','male_worksuit01','middleage_asian_male',1.749,(.240,.203,.112)),
}
def one(code,out):
 t=time.monotonic();out=Path(out);out.mkdir(parents=True,exist_ok=True);k=int(code[-3:]);rng=random.Random(2097000+k)
 name,gender,age,weight,height,hair,cloth,skin,mh,shade=CFG[k]
 if k==32:
  va=int(os.environ.get('XALO_NV32_VARIANT','0'));assert 0<=va<=3
  name,gender,age,weight,height,hair,cloth,skin,mh,shade=[
   CFG[k],('Nguoi Mat Trang hai',1.,.71,.54,.64,'short03','male_worksuit01','old_asian_male',1.854,(.182,.294,.288)),
   ('Nguoi Mat Trang ba',0.,.43,.43,.66,'short04','female_casualsuit01','middleage_asian_female',1.763,(.339,.291,.223)),
   ('Nguoi Mat Trang bon',0.,.58,.50,.64,'short01','female_casualsuit01','middleage_asian_female',1.789,(.247,.287,.338))
  ][va]
 bpy.ops.wm.read_factory_settings(use_empty=True);mpfb.enable()
 sc=bpy.context.scene;sc.unit_settings.system='METRIC'
 human=mpfb.make_person(code+'_'+name,gender=gender,age=age,asian=.92,weight=weight,height=height,muscle=.48,hair=(hair,),clothes=(cloth,'shoes04'),skin=(skin,),rig='default')
 assert any(cloth in a for a in human['equipped']) and any(hair in a for a in human['equipped'])
 rig=human['rig'];body=human['mesh'];rig.name=code+'_rig'
 actor=bpy.data.collections.new(code+'_actor');sc.collection.children.link(actor)
 stage=bpy.data.collections.new(code+'_preview');sc.collection.children.link(stage)
 def relink(o,c):
  for cc in tuple(o.users_collection):cc.objects.unlink(o)
  c.objects.link(o);return o
 for o in [rig,*rig.children_recursive]:
  relink(o,actor)
  if not o.name.startswith(code):o.name=code+'_'+o.name
 def rough(mat,scale=64,amp=.22):
  N=mat.node_tree.nodes;L=mat.node_tree.links;p=N.get('Principled BSDF');co=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale
  L.new(co.outputs['Object'],n.inputs['Vector']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=amp;b.inputs['Distance'].default_value=.004;L.new(n.outputs['Fac'],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
 def mat(n,c,r=.67,met=0,bump=False):
  a=bpy.data.materials.new(code+'_'+n);a.diffuse_color=(*c,1);a.use_nodes=True;p=a.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met
  if bump:rough(a)
  return a
 clothmat=mat('vai_ao',shade,.79 if k!=3 else .53,0,True)
 seam=mat('vai_vien',tuple(x*.70 for x in shade),.74,0,True)
 fabric=mat('khan_day',(.177,.085,.037) if k!=25 else (.41,.234,.104),.83,0,True)
 black=mat('cao_su',(.030,.036,.040),.71);glass=mat('kinh',(.049,.114,.13),.23,.35)
 metal=mat('nhom',(.37,.42,.43),.50,.70);fur=mat('long_vien',(.41,.369,.276),.87,0,True)
 gray=mat('rau_bac',(.40,.38,.33),.83,0,True)
 sm=mat('duong_chi',tuple(min(.8,x*1.25) for x in shade),.75)
 for o in rig.children_recursive:
  if o.type!='MESH':continue
  for pp in o.data.polygons:pp.use_smooth=True
  if cloth in o.name.lower():
   o.data.materials.clear();o.data.materials.append(clothmat)
  elif 'shoe' in o.name.lower():
   o.data.materials.clear();o.data.materials.append(black)
  elif hair in o.name.lower():
   for ma in o.data.materials:
    if not ma or not ma.use_nodes:continue
    p=ma.node_tree.nodes.get('Principled BSDF')
    if p is None:continue
    z=p.inputs['Base Color'];L=ma.node_tree.links
    for e in tuple(z.links):L.remove(e)
    z.default_value=(.26,.247,.21,1) if k==3 else (.035,.029,.020,1)
    p.inputs['Roughness'].default_value=.71
  for mo in o.modifiers:
   if mo.type=='SUBSURF':mo.levels=min(1,mo.levels);mo.render_levels=1
 def attach(o,b):
  relink(o,actor);bpy.context.view_layer.update();M=o.matrix_world.copy()
  o.parent=rig
  if b in rig.pose.bones:o.parent_type='BONE';o.parent_bone=b
  o.matrix_world=M;return o
 def box(n,p,dim,m,bevel,b='spine01',rot=(0,0,0)):
  bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rot)
  o=bpy.context.object;o.name=code+'_'+n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
  if bevel:
   q=o.modifiers.new('mep vai','BEVEL');q.width=bevel;q.segments=3;o.modifiers.new('phap tuyen','WEIGHTED_NORMAL')
  return attach(o,b)
 def orb(n,p,axes,m,b='head'):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=25,ring_count=15,location=p);o=bpy.context.object;o.name=code+'_'+n;o.scale=axes;o.data.materials.append(m)
  for f in o.data.polygons:f.use_smooth=True
  return attach(o,b)
 def line(n,paths,r,m,b):
  cv=bpy.data.curves.new(code+'_'+n,'CURVE');cv.dimensions='3D';cv.bevel_depth=r;cv.bevel_resolution=1;cv.use_fill_caps=True
  for pts in paths:
   p=cv.splines.new('POLY');p.points.add(len(pts)-1)
   for q,z in zip(p.points,pts):q.co=(*z,1)
  o=bpy.data.objects.new(cv.name,cv);actor.objects.link(o);o.data.materials.append(m);return attach(o,b)
 def skinmesh(n,v,f,m,b,solid=.0):
  mesh=bpy.data.meshes.new(code+'_'+n);mesh.from_pydata(v,[],f);mesh.update();mesh.materials.append(m)
  o=bpy.data.objects.new(mesh.name,mesh);actor.objects.link(o)
  for face in mesh.polygons:face.use_smooth=True
  if solid:q=o.modifiers.new('do day vai','SOLIDIFY');q.thickness=solid
  return attach(o,b)
 def rotate(b,axis,degrees):
  q=rig.pose.bones.get(b)
  if q:
   q.rotation_mode='QUATERNION';a=q.bone.matrix_local.to_quaternion().inverted()@Vector(axis);q.rotation_quaternion=Quaternion(a,math.radians(degrees))
 for side,sgn in [('L',1),('R',-1)]:
  rotate('upperarm01.'+side,(0,1,0),sgn*(29 if k in(11,25) else 33))
  rotate('lowerarm01.'+side,(1,0,0),(8 if side=='L' else -5) if k!=11 else 3)
  for i in range(2,6):rotate(f'finger{i}-2.{side}',(1,0,0),8+2*i if k!=11 else 23)
 rotate('head',(0,0,1),0)
 if k==7:
  rotate('oris03.L',(0,1,0),-4.7);rotate('oris03.R',(0,1,0),4.7)
  rotate('oculi01.L',(0,1,0),-2.0);rotate('oculi01.R',(0,1,0),2.0)
  for si,side in [(1,'L'),(-1,'R')]:
   for n,a in [('oris03',1),('oris02',.60)]:
    p=rig.pose.bones.get(n+'.'+side)
    if p:p.location=p.bone.matrix_local.to_quaternion().inverted()@Vector((si*.005*a,.001,.008*a))
 bpy.context.view_layer.update()
 def bone(name,tail=False):
  p=rig.pose.bones[name];return rig.matrix_world@(p.tail if tail else p.head)
 h=bone('head');top=bone('head',True);eye=(bone('eye.L')+bone('eye.R'))*.5
 brow_span=abs(bone('eye.L').x-bone('eye.R').x)
 brow_z=eye.z+(.062 if k==2 else .005)
 chin=bone('jaw',True)
 if k in (2,5,25):
  # Glasses follow the head bone; use two small lenses and padded nose bridge.
  wy=eye.y-(.062 if k==5 else .045 if k==25 else .026)
  lens_w=.074 if k==2 else .086;he=.041 if k==2 else .050
  for si in (-1,1):
   x=eye.x+si*brow_span*.56
   box('gong_kinh',(x,wy,brow_z),(lens_w+.016,.032,he+.016),black,.015,'head')
   box('mat_kinh',(x,wy-.019,brow_z),(lens_w,.016,he),glass,.013,'head')
  line('day_kinh',[[(eye.x-.088,wy,brow_z),(eye.x-.098,h.y+.023,brow_z+.003),(eye.x+.098,h.y+.023,brow_z+.003),(eye.x+.088,wy,brow_z)]],.007,black,'head')
  box('song_mui',(eye.x,wy-.008,brow_z),(brow_span*.47,.022,.018),metal,.005,'head')
 if k==2:
  torso=bone('spine02',True)
  coat=next(o for o in rig.children_recursive if cloth in o.name.lower())
  dg=bpy.context.evaluated_depsgraph_get();ev=coat.evaluated_get(dg);me=ev.to_mesh()
  tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[f.vertices[:] for f in me.polygons]);ev.to_mesh_clear()
  def front(x,z,offset):
   hit,*_=tree.ray_cast(Vector((x,-.75,z)),Vector((0,1,0)),1.1)
   return (hit.y if hit is not None else -.119)+offset
  for side in (-1,1):
   for j in range(2):
    x=side*(.077+.004*j);z=torso.z+.026-.136*j
    y=front(x,z,-.008)
    box('tui_ao',(x,y,z),(.086,.022,.073),seam,.016,'spine02')
    box('nap_tui',(x,y-.014,z+.035),(.09,.011,.022),sm,.007,'spine02')
  box('but_chi',(.099,front(.10,torso.z+.066,-.022),torso.z+.067),(.009,.011,.063),metal,.004,'spine02')
  z1,z0=torso.z+.145,torso.z-.247
  line('khoa_ao_ky_su',[[(0,front(0,z,-.009),z) for z in [z0+(z1-z0)*j/12 for j in range(13)]]],.006,black,'spine02')
 if k==3:
  # Cap has a low crown and a pre-curved bill, not the stock fedora.
  hz=top.z-.035
  orb('chop_mu',(h.x,h.y+.016,hz),(.103,.113,.079),seam,'head')
  orb('luoi_trai',(h.x,h.y-.101,hz-.026),(.102,.108,.015),clothmat,'head')
  paths=[]
  dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg)
  mesh=ev.to_mesh();coords=[ev.matrix_world@v.co for v in mesh.vertices];tree=BVHTree.FromPolygons(coords,[p.vertices[:] for p in mesh.polygons]);ev.to_mesh_clear()
  for j in range(300):
   u=rng.uniform(-1,1);v=rng.uniform(0,1)
   x=chin.x+u*.083;z=chin.z-.016+.057*v+abs(u)*.037
   hit,no,_,_=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),1.50)
   if hit is not None and hit.y < h.y-.04:
    xx=hit+no*.001
    if abs(u)<.86 or v>.37:paths.append([tuple(xx),tuple(xx+no*.005+Vector((.001*u,-.004,-rng.uniform(.009,.019))))])
  if paths:line('rau_bac',paths,.00128,gray,'head')
 if k==7:
  torso=bone('spine02',True)
  for j in range(5):orb('nut_so_mi',(-.006,-.119,torso.z+.085-j*.064),(.010,.008,.011),seam,'spine02')
  box('tui_so_mi',(.108,-.122,torso.z+.078),(.092,.013,.106),clothmat,.016,'spine02')
 if k in (2,6,9,12,15,18,19,20,23,24,25,26,27,29):
  # Separate fitted fabric sleeves, controlled by each existing arm bone.
  def sleeve(n,A,B,r0,r1,b):
   A=Vector(A);B=Vector(B);axis=(B-A).normalized();d=Vector((0,1,0));d=(d-axis*d.dot(axis)).normalized();e=axis.cross(d);pts=[]
   for v in range(5):
    u=v/4;w=r0+(r1-r0)*u; p=A.lerp(B,u)
    for j in range(20):
     a=2*pi*j/20; m=w*(1+.045*sin(4*a)*sin(pi*u))
     pts.append(tuple(p+d*m*cos(a)+e*m*sin(a)))
   faces=[(i*20+j,i*20+(j+1)%20,(i+1)*20+(j+1)%20,(i+1)*20+j) for i in range(4) for j in range(20)]
   o=skinmesh(n,pts,faces,clothmat,b,.004)
   line(n+'_cuff',[[tuple(B+d*r1*cos(j*pi/10)+e*r1*sin(j*pi/10)) for j in range(21)]],.006,fur if k in (6,25) else seam,b)
  for side in ('L','R'):
   U=bone('upperarm01.'+side);E=bone('lowerarm01.'+side);W=bone('wrist.'+side);n='upperarm01.'+side
   sleeve('tay_ao_tren',U.lerp(E,.05),E.lerp(U,.025),.063 if k in (2,15,24) else .073,.052 if k in (2,15,24) else .062,n)
   sleeve('tay_ao_duoi',E.lerp(U,.056),W.lerp(E,.02),.055 if k in (2,15,24) else .063,.035 if k in (2,15,24) else .047,'lowerarm01.'+side)
   if k==25:
    mid=W.lerp(bone('wrist.'+side,True),.63);orb('gang_len',mid,(.034,.031,.050),fur,'wrist.'+side)
 if k in (11,25):
  # A draped overcoat shell follows the spine; rounded panels break up the silhouette.
  z=bone('neck03').z;length=.117 if k==25 else .21
  rows=[(z-.037,.133,.105),(z-.103,.253,.171),(z-.30,.294,.208),(z-.52,.300,.164),
        (max(length,z-.78),.347,.19),(max(length,z-(1.11 if k==11 else .81)),.39 if k==11 else .34,.20)]
  vs=[];n=38
  for j,(h0,rx,ry) in enumerate(rows):
   for i in range(n):
    w=.64+(2*pi-1.28)*i/(n-1)
    dr=1+.018*j*sin(8*w+.34*j)+.018*j*cos(3*w)
    vs.append((rx*sin(w)*dr,.036-ry*cos(w)*dr,h0+.023*j*sin(4*w)))
  faces=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n-1)]
  skinmesh('ao_choang' if k==11 else 'ao_khoac_bang',vs,faces,clothmat,'spine01',.012)
  for at in (0,n-1):line('vien_day',[[vs[j*n+at] for j in range(len(rows))]],.018,fur if k==25 else seam,'spine01')
  if k==25:
   for si in (-1,1):
    x=si*.145; z=bone('spine02',True).z-.10
    box('tui_ao_bang',(x,-.136,z),(.131,.059,.145),seam,.033,'spine02')
   line('khan_giu_am',[[(.122*cos(i*pi/16),-.028+.128*sin(i*pi/16),bone('neck03').z-.026) for i in range(33)]],.034,fabric,'spine01')
  else:
   # Hood opens in front; the face is not copied or hidden completely.
   rows2=[(top.z+.012,.070,.069),(top.z-.009,.119,.108),(top.z-.080,.141,.122),(h.z-.037,.131,.120)]
   pts=[]
   for z,rx,ry in rows2:
    for j in range(27):
     a=.81+(2*pi-1.62)*j/26;pts.append((h.x+rx*sin(a),h.y+.022-ry*cos(a),z))
   ff=[(i*27+j,i*27+j+1,(i+1)*27+j+1,(i+1)*27+j) for i in range(3) for j in range(26)]
   skinmesh('mu_trum',pts,ff,seam,'head',.013)
   wr=bone('wrist.R',True);wr.x-=.04
   box('va_li_kim_loai',(wr.x,wr.y,wr.z-.237),(.35,.17,.29),metal,.052,'hand.R',rot=(.07,-.08,.03))
   for si in (-1,1):box('gau_va_li',(wr.x+si*.135,wr.y-.093,wr.z-.253),(.034,.025,.249),black,.014,'hand.R')
   line('quai_xach', [[(wr.x-.09,wr.y,wr.z-.07),(wr.x-.085,wr.y,wr.z-.018),(wr.x+.081,wr.y,wr.z-.018),(wr.x+.093,wr.y,wr.z-.075)]],.013,black,'hand.R')
 if k in (5,6,18,31):
  torso=bone('spine02',True)
  mid=bone('spine01',True)
  dg=bpy.context.evaluated_depsgraph_get()
  coat=next(o for o in rig.children_recursive if cloth in o.name.lower());ev=coat.evaluated_get(dg);mesh=ev.to_mesh()
  tr=BVHTree.FromPolygons([ev.matrix_world@v.co for v in mesh.vertices],[f.vertices[:] for f in mesh.polygons]);ev.to_mesh_clear()
  def snug(x,z,off):
   hit,*_=tr.ray_cast(Vector((x,-.74,z)),Vector((0,1,0)),1.25)
   return (hit.y if hit is not None else -.142)+off
  if k==5:
   leather=mat('da_tap_de',(.22,.108,.055),.67,0,True)
   pts=[]
   for j in range(9):
    a=j/8;z=torso.z+.08-a*.60;span=.12+.10*min(1,a*2.3)
    for i in range(13):
     x=(i/6-1)*span;pts.append((x,snug(x,z,-.017)+.006*cos(i*.8+j*.6),z))
   faces=[(i,i+1,i+14,i+13) for i in range(104) if i%13<12]
   skinmesh('tap_de_da',pts,faces,leather,'spine02',.007)
   for si in (-1,1):line('day_tap_de',[[(si*.100,snug(si*.10,z,-.024),z) for z in (torso.z+.08,torso.z+.125,torso.z+.18)]],.010,leather,'spine02')
   box('tui_tap_de',(.094,snug(.094,mid.z-.025,-.028),mid.z-.02),(.123,.027,.119),seam,.021,'spine01')
   for si in (-1,1):line('mai_toc_bac',[[(si*(.075+.003*sin(j)),h.y-.031+j*.004,h.z+.136+.007*cos(j)) for j in range(9)]],.007,gray,'head')
   for si,side in ((-1,'R'),(1,'L')):
    w=rig.pose.bones.get('wrist.'+side)
    if not w:continue
    base=w.rotation_quaternion.copy(); ax=w.bone.matrix_local.to_quaternion().inverted()@Vector((1,0,0))
    for fr,a in ((1,0),(4,.9),(8,-.9),(12,.7),(16,-.6),(21,0),(32,0)):
     w.rotation_mode='QUATERNION';w.rotation_quaternion=base@Quaternion(ax,math.radians(a*si));w.keyframe_insert('rotation_quaternion',frame=fr)
  elif k==6:
   py=(h.y+eye.y)*.5
   zc=chin.z+.036
   for j in range(4):
    z=zc+j*.020
    line('khan_che',[[(h.x+.103*cos(w*pi/20),py-.095*sin(w*pi/20),z+.012*sin(w*pi/20)) for w in range(21)]],.012,fabric,'head')
   rows=[(torso.z+.17,.109,.10),(torso.z+.09,.144,.125),(torso.z+.018,.166,.135)]
   pts=[(rx*cos(j*2*pi/30),mid.y+ry*sin(j*2*pi/30),z) for z,rx,ry in rows for j in range(30)]
   ff=[(i*30+j,i*30+(j+1)%30,(i+1)*30+(j+1)%30,(i+1)*30+j) for i in range(2) for j in range(30)]
   skinmesh('vien_long_ao',pts,ff,fur,'spine02',.018)
   for x,z in ((-.12,torso.z-.02),(.13,torso.z-.145),(-.10,mid.z-.019)):
    box('mieng_va_long',(x,snug(x,z,-.012),z),(.073,.022,.098),fur,.015,'spine02',rot=(0,.14 if x>0 else -.18,0))
   # Coat body joins the sleeve over the stock work-shirt's short cuff.
   v=[]
   for j in range(8):
    a=j/7;z=torso.z+.16-a*.48
    for q in range(25):
     ang=q*2*pi/25;rx=.207+.031*sin(pi*a);ry=.146+.050*sin(pi*a)
     v.append((rx*cos(ang),mid.y+ry*sin(ang),z+.009*sin(q*2.1+j*1.7)))
   faces=[(j*25+q,j*25+(q+1)%25,(j+1)*25+(q+1)%25,(j+1)*25+q) for j in range(7) for q in range(25)]
   shell=mat('ao_long_xam',(.27,.299,.296),.94,0,True)
   skinmesh('vo_ao_long',v,faces,shell,'spine02',.007)
   for x,z in ((-.114,torso.z-.009),(.114,torso.z-.152),(-.102,mid.z-.011)):
    box('va_ao_tren_vo',(x,mid.y-.189,z),(.071,.012,.091),fur,.013,'spine02',rot=(0,.18 if x>0 else -.16,0))
  elif k==18:
   for x in (-.107,.10):
    line('nep_len_ao',[[(x+.009*sin(j),snug(x,torso.z+.12-j*.038,-.007),torso.z+.12-j*.038) for j in range(12)]],.007,sm,'spine02')
   sweater=mat('len_gan_soi',(.335,.28,.180),.93,0,True)
   for q in range(13):
    x=-.142+q*.0234
    line('gan_det_len',[[(x,snug(x,z,-.013),z) for z in (torso.z+.037-j*.028 for j in range(11))]],.0031,sweater,'spine02')
   line('co_ao_len',[[(.105*cos(j*pi/15),mid.y-.007+.096*sin(j*pi/15),torso.z+.148) for j in range(31)]],.021,sweater,'spine02')
   px=.127; qz=mid.z-.196;y=snug(px,qz,-.038)
   line('vong_chia_khoa',[[(px+.037*cos(j*2*pi/20),y,qz+.038*sin(j*2*pi/20)) for j in range(21)]],.005,metal,'spine01')
   for j in range(5):
    x=px+(.02-.01*j);z=qz-.041-j*.016
    box('chia_khoa',(x,y-.008-.007*j,z),(.015,.013,.071+.006*j),metal,.004,'spine01',rot=(.06,0,.20+j*.13))
  else:
   dev=mat('vai_choang_den',(.043,.050,.055),.74,0,True)
   pts=[]
   for row in range(10):
    q=row/9;z=torso.z+.105-q*.902
    for i in range(26):
     a=.82+(2*pi-1.64)*i/25;rx=.250+.048*q;ry=.174+.042*q
     pts.append((sin(a)*rx,mid.y-cos(a)*ry+.024*q*cos(i*.7),z+.04*q*sin(a)))
   ff=[(r*26+i,r*26+i+1,(r+1)*26+i+1,(r+1)*26+i) for r in range(9) for i in range(25)]
   skinmesh('ao_choang_toi',pts,ff,dev,'spine02',.010)
   zz=chin.z+.063; yy=h.y-.104
   orb('mat_na_ho_hap',(h.x,yy,zz),(.085,.060,.069),black,'head')
   for si in (-1,1):
    orb('canh_mat_na',(h.x+si*.063,yy-.014,zz-.017),(.031,.028,.038),seam,'head')
    line('day_mat_na',[[(h.x+si*.066,yy-.011,zz),(h.x+si*.106,h.y-.04,zz+.018),(h.x+si*.099,h.y+.043,zz+.027)]],.009,black,'head')
    syn='L' if si>0 else 'R';w=(bone('wrist.'+syn)+bone('wrist.'+syn,True))*.5
    orb('goc_gang',(w.x,w.y,w.z),(.039,.034,.043),black,'hand.'+syn)
 if k in (12,13,17,26,28):
  chest=bone('spine02',True);waist=bone('spine01',True)
  coat=next(o for o in rig.children_recursive if cloth in o.name.lower());dg=bpy.context.evaluated_depsgraph_get();ev=coat.evaluated_get(dg);me=ev.to_mesh()
  tr=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[f.vertices[:] for f in me.polygons]);ev.to_mesh_clear()
  def near(x,z,off=-.010):
   hit,*_=tr.ray_cast(Vector((x,-.80,z)),Vector((0,1,0)),1.55)
   return (hit.y if hit is not None else -.129)+off
  if k==12:
   sign=mat('son_bien_cu',(.355,.211,.093),.65,.45,True)
   for side in (-1,1):
    x=side*.113;z=chest.z-.039
    box('bien_giap_manh',(x,near(x,z,-.028),z),(.182,.036,.218),sign,.032,'spine02',rot=(.03,-.15*side,.043*side))
    for j in range(4):
     line('net_hinh_thoi',[[(x-.046,near(x,z,-.051),z+.047-j*.025),(x-.008,near(x,z,-.059),z+.069-j*.025),(x+.044,near(x,z,-.051),z+.052-j*.025)]],.009,sm,'spine02')
   box('bang_hong_hu_cau',(0,near(0,waist.z-.156,-.026),waist.z-.156),(.171,.032,.093),metal,.016,'spine01')
  elif k==13:
   hat=mat('non_sau_cat',(.423,.301,.159),.82,0,True)
   orb('chop_non_rong',(h.x,h.y+.015,top.z-.042),(.112,.136,.080),hat,'head')
   orb('vanh_non_rong',(h.x,h.y-.010,top.z-.070),(.201,.229,.028),hat,'head')
   for j in range(8):
    z=chest.z+.04-j*.051;box('duong_khau_ao_kho',(.034,near(.034,z,-.009),z),(.026,.009,.010),sm,.003,'spine02')
   w=bone('wrist.R',True)
   line('gay_can_so',[[(w.x-.016,w.y-.016,w.z-.046),(w.x+.031,w.y-.030,w.z-.290),(w.x+.039,w.y-.047,w.z-.509)]],.015,metal,'wrist.R')
   orb('dau_tay_cam',(w.x-.017,w.y-.015,w.z-.037),(.041,.039,.039),seam,'wrist.R')
  elif k==17:
   canvas=mat('vai_balo_cu',(.19,.237,.219),.82,0,True)
   z=chest.z-.118
   box('balo_cu',(0,.145,z),(.339,.155,.387),canvas,.063,'spine02')
   box('nap_balo',(0,.220,z+.089),(.296,.028,.151),seam,.030,'spine02')
   for si in (-1,1):
    line('quai_balo',[[(si*.111,.115,z+.170),(si*.141,.016,z+.210),(si*.128,near(si*.128,z+.14),z+.139),(si*.128,near(si*.128,z-.123),z-.126)]],.015,canvas,'spine02')
   w=bone('wrist.L',True)
   paper=mat('giay_anh_tu_ve',(.528,.421,.237),.82)
   box('anh_gia_dinh',(w.x,w.y-.057,w.z-.008),(.076,.012,.094),paper,.007,'wrist.L',rot=(-.16,.16,0))
   for i in range(3):orb('dang_nguoi_trong_anh',(w.x-.022+i*.019,w.y-.066,w.z-.003+i*.002),(.009,.003,.024 if i<2 else .018),seam,'wrist.L')
  elif k==26:
   scarf=mat('khan_cat_day',(.361,.224,.130),.86,0,True)
   z=chin.z+.056
   for j in range(5):
    line('khan_bui',[[(h.x+.099*cos(a*pi/17),h.y-.15*sin(a*pi/17),z+j*.015+.012*cos(a*pi/17)) for a in range(18)]],.014,scarf,'head')
   for si in (-1,1):
    x=eye.x+si*brow_span*.58;yy=eye.y-.049
    box('gong_bui',(x,yy,eye.z+.008),(.073,.027,.048),black,.013,'head')
    box('kinh_bui',(x,yy-.023,eye.z+.008),(.058,.012,.036),glass,.010,'head')
   line('khoa_kinh_bui',[[(h.x-.106,h.y-.09,eye.z),(h.x-.104,h.y+.051,eye.z+.004),(h.x+.104,h.y+.051,eye.z+.004),(h.x+.106,h.y-.09,eye.z)]],.012,scarf,'head')
  else:
   coarse=mat('vai_hat_tho',(.290,.213,.116),.93,0,True)
   for z in (chest.z+.018,waist.z-.119):
    for si in (-1,1):
     x=si*.082;y=near(x,z,-.017)
     box('tui_vai_tho',(x,y,z),(.112,.017,.100),coarse,.022,'spine02')
     line('chi_xuong_tui',[[(x-.046,y-.012,z-.029),(x+.046,y-.012,z-.029)]],.0034,sm,'spine02')
   line('day_vai_tho',[[(x,near(x,waist.z-.149,-.021),waist.z-.149+.012*sin(j)) for j,x in enumerate([-.15+i*.025 for i in range(13)])]],.010,coarse,'spine01')
 if k in (9,10,19,20,27,30):
  torso=bone('spine02',True);waist=bone('spine01',True)
  dg=bpy.context.evaluated_depsgraph_get()
  coat=next(o for o in rig.children_recursive if cloth in o.name.lower());ev=coat.evaluated_get(dg);mesh=ev.to_mesh()
  Bv=BVHTree.FromPolygons([ev.matrix_world@v.co for v in mesh.vertices],[f.vertices[:] for f in mesh.polygons]);ev.to_mesh_clear()
  def fit(x,z,add=-.009):
   hit,*_=Bv.ray_cast(Vector((x,-.85,z)),Vector((0,1,0)),1.65)
   return (hit.y if hit is not None else -.144)+add
  def wrap(n,rows,mt,b='spine02',opening=.0):
   M=24;vs=[];faces=[]
   for Z,rx,ry in rows:
    for i in range(M+1):
     a=opening+(2*pi-2*opening)*i/M
     vs.append((rx*sin(a),waist.y-ry*cos(a),Z+.008*cos(a*4)))
   for r in range(len(rows)-1):
    for j in range(M):
     x=r*(M+1)+j;faces.append((x,x+1,x+M+2,x+M+1))
   return skinmesh(n,vs,faces,mt,b,.008)
  if k==9:
   pale=mat('vai_ao_phong_thi_nghiem',(.478,.522,.482),.83,0,True)
   wrap('ao_thi_nghiem',[(torso.z+.19,.174,.106),(torso.z+.10,.225,.136),(waist.z-.12,.217,.147),(waist.z-.27,.204,.151)],pale,opening=.16)
   for x in (-.118,.122):
    z=torso.z+.055
    box('tui_vet_muc',(x,fit(x,z,-.040),z),(.100,.025,.092),seam,.022,'spine02')
    line('chi_tui_cu',[[(x-.042,fit(x,z,-.050),z+.040),(x+.045,fit(x,z,-.049),z+.034)]],.004,sm,'spine02')
   box('the_phong_thi_nghiem',(.126,fit(.126,torso.z+.173,-.076),torso.z+.173),(.048,.019,.083),metal,.012,'spine02')
  elif k==10:
   warm=mat('vai_tho_xuong_cu',(.244,.159,.083),.83,0,True)
   for x in (-.102,.103):
    z=torso.z+.002
    box('tui_tho_doi_cu',(x,fit(x,z,-.021),z),(.106,.026,.112),warm,.019,'spine02')
    box('nut_va',(x,fit(x,z,-.041),z+.040),(.026,.014,.021),metal,.006,'spine02')
   line('day_lung_tho', [[(x,fit(x,waist.z-.187,-.022),waist.z-.187) for x in [-.16,-.1,0,.1,.16]]],.018,seam,'spine01')
   for i in range(9):
    z=torso.z+.10-i*.037
    box('khoa_ao_cu',(.024,fit(.024,z,-.019),z),(.010,.016,.023),black,.005,'spine02')
  elif k==19:
   na=mat('dong_lan_xuoc',(.269,.153,.071),.58,.55,True)
   case=mat('cao_su_mu_lan',(.078,.096,.084),.76)
   hz=h.z+.144; hy=h.y+.006
   orb('mu_chup_lan',(0,hy,hz),(.142,.158,.155),na,'head')
   orb('cua_so_lan',(0,hy-.136,hz-.016),(.108,.061,.099),case,'head')
   orb('kinh_cua_so_lan',(0,hy-.187,hz-.017),(.083,.019,.083),glass,'head')
   for j in range(9):
    a=j*2*pi/9
    orb('ghe_oc_mu_lan',(.097*cos(a),hy-.174,hz-.010+.101*sin(a)),(.008,.008,.008),metal,'head')
   box('lop_than_lan_cu',(0,.151,waist.z-.32),(.271,.194,.372),case,.053,'spine01')
   orb('vien_ao_lan_thap',(0,hy+.016,hz-.128),(.139,.143,.052),na,'head')
   for x in (-.109,.109):
    box('dai_vai_lan_cu',(x,fit(x,torso.z-.161,-.018),torso.z-.161),(.049,.029,.286),case,.018,'spine02')
   for q in (-1,1):line('ong_trang_tri',[[(q*.109,hy+.052,hz-.062),(q*.151,hy+.111,hz-.144),(q*.166,.174,torso.z-.137),(q*.115,.234,waist.z-.244)]],.014,case,'head')
  elif k==20:
   armor=mat('tam_cong_trinh',(.283,.247,.174),.59,.46,True)
   for x in (-.120,.120):
    z=torso.z+.035
    box('tam_giap_xuong',(x,fit(x,z,-.044),z),(.206,.044,.23),armor,.037,'spine02',rot=(.021,.16 if x>0 else -.16,.025))
    for j in range(3):
     zz=z-.049+j*.05
     line('vien_giap_thu',[[(x-.075,fit(x,zz,-.080),zz),(x+.077,fit(x,zz+.013,-.077),zz+.013)]],.005,metal,'spine02')
  elif k==27:
   oil=mat('ao_mua_dau',(.278,.291,.205),.50,.10,True)
   wrap('than_ao_mua',[(torso.z+.09,.157,.104),(torso.z-.002,.194,.144),(waist.z-.195,.205,.169),(waist.z-.34,.204,.159)],oil,opening=.12)
   for si,sx in (('L',1),('R',-1)):
    p=bone('ankle.'+si) if 'ankle.'+si in rig.pose.bones else bone('foot.'+si)
    box('co_ung',(p.x,p.y-.003,max(.154,p.z+.105)),(.121,.164,.243),black,.050,'foot.'+si)
   orb('mu_mua_gap',(h.x,h.y+.075,h.z+.006),(.111,.079,.106),oil,'head')
   for x in (-.108,.108):
    box('mang_tui_di_bien',(x,fit(x,torso.z-.178,-.025),torso.z-.178),(.099,.027,.093),seam,.017,'spine02')
   line('duong_ao_mua',[[(0,fit(0,z,-.044),z) for z in [waist.z-.33+j*.043 for j in range(7)]]],.007,seam,'spine02')
  elif k==30:
   # Six editable costuming variants sharing one approved base rig; only one shown in V1.
   for si in ('L','R'):
    p=bone('foot.'+si)
    box('co_giay_nep_vai',(p.x,p.y-.003,max(.129,p.z+.073)),(.104,.147,.140),seam,.032,'foot.'+si)
   names=('ao_choang_du_lich','ong_thu_giac','khan_vai_mau','mu_ga','tui_di_lich','ao_phu_tho')
   tones=[(.24,.269,.278),(.196,.254,.224),(.352,.185,.108),(.163,.213,.278),(.311,.242,.164),(.306,.319,.347)]
   for j,n in enumerate(names):
    obset=set(actor.objects)
    c0=mat(n,tones[j],.74,0,True)
    if j in (0,5):
     wrap(n,[(torso.z+.09,.141,.101),(torso.z+.016,.185,.143),(waist.z-.166,.196,.143),(waist.z-.34,.188,.146)],c0,opening=.19)
    elif j==1:
     w=bone('wrist.L',True);box(n,(w.x-.011,w.y-.038,w.z-.092),(.081,.068,.243),c0,.021,'hand.L')
    elif j==2:
     for h0 in range(4):
      z=torso.z+.143+h0*.020
      line(n,[[(.114*sin(a*.209),fit(.114*sin(a*.209),z,-.019),z+.009*cos(a*.209)) for a in range(15)]],.012,c0,'spine02')
    elif j==3:
     orb(n,(h.x,h.y,top.z-.041),(.101,.112,.048),c0,'head')
     orb('luoi_mu_ga',(h.x,h.y-.082,top.z-.077),(.103,.118,.014),c0,'head')
    else:
     box(n,(0,.168,torso.z-.097),(.315,.161,.349),c0,.052,'spine02')
     for h0 in (-1,1):line('quai_tui_day', [[(h0*.12,.103,torso.z+.040),(h0*.121,-.009,torso.z+.124),(h0*.139,fit(h0*.139,torso.z-.091),torso.z-.091)]],.013,c0,'spine02')
    part=bpy.data.collections.new(code+'_bien_the_'+str(j+1));actor.children.link(part)
    for ob in set(actor.objects)-obset:actor.objects.unlink(ob);part.objects.link(ob)
    part.hide_render=(j!=0);part.hide_viewport=(j!=0)
 if k in (4,32):
  torso=bone('spine02',True);waist=bone('spine01',True)
  mask=mat('vo_mu_van_ho',(.421,.481,.493),.72,.33,True)
  visor=mat('kinh_mat_mo',(.105,.226,.275),.20,.16)
  P=visor.node_tree.nodes['Principled BSDF']
  P.inputs['Transmission Weight'].default_value=(.31 if k==32 else .67)
  patch=mat('mau_vai_doi_mo',tuple(min(.9,.25+x*.70) for x in shade),.76,0,True)
  chin_c=(h.x,h.y-.031,eye.z-.073)
  if k==4:
   # Open raised visor keeps both eyes and hairstyle readable.
   orb('bui_toc_buoc_thap',(h.x,h.y+.108,h.z+.04),(.055,.077,.094),black,'head')
   orb('day_buoc_toc',(h.x,h.y+.082,h.z+.088),(.059,.020,.020),metal,'head')
   side=mat('nhua_mu_cu',(.34,.31,.27),.72,.25,True)
   orb('mu_tren_doc',(h.x,h.y-.023,top.z-.011),(.123,.154,.048),mask,'head')
   for sx in [-1,1]:orb('chot_kinh_treo',(h.x+sx*.103,h.y-.024,eye.z+.013),(.025,.04,.047),side,'head')
   rotate('spine02',(1,0,0),-4)
   rotate('head',(0,1,0),-3)
  else:
   for sx in [-1,1]:
    orb('vien_kinh_mo',(h.x+sx*.052,h.y-.091,eye.z),(.072,.036,.054),mask,'head')
    orb('mat_kinh_mo',(h.x+sx*.052,h.y-.116,eye.z+.009),(.059,.018,.037),visor,'head')
   orb('vanh_mu_mo',(h.x,h.y+.023,top.z-.025),(.119,.123,.072),mask,'head')
   box('mieng_canh_mu',chin_c,(.138,.047,.048),mask,.021,'head')
  co=next(o for o in rig.children_recursive if cloth in o.name.lower())
  dg=bpy.context.evaluated_depsgraph_get();ev=co.evaluated_get(dg);me=ev.to_mesh()
  BV=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[f.vertices[:] for f in me.polygons]);ev.to_mesh_clear()
  def front(x,z,add=0):
   hit,*_=BV.ray_cast(Vector((x,-.90,z)),Vector((0,1,0)),1.7)
   return (hit.y if hit is not None else -.13)+add
  waistcoat=mat('mang_ao_bay_da_dung',(.214,.269,.281) if k==4 else tuple(min(.9,c*.72+.041) for c in shade),.81,0,True)
  panel=mat('nep_vai_phong',(.45,.222,.122) if k==4 else (.38,.318,.228),.79,0,True)
  for j in range(3):
   z=torso.z+.073-.073*j
   x=.126 if j==1 else .142
   for side in (-1,1):
    box('phoi_vai_mem',(x*side,front(x*side,z,-.006),z),(.078+(j%2)*.022,.017,.069),waistcoat,.014,'spine02',rot=(0,side*(.106+.058*j),0))
  for z in (waist.z-.268,waist.z-.228):
   line('lung_nep_vai',[[(x,front(x,z,-.009),z) for x in [-.166,-.11,0,.11,.166]]],.009,waistcoat,'spine01')
  if k==4:
   for x in (-.121,.121):
    box('day_ao_bay_xuoc',(x,front(x,torso.z-.022,-.022),torso.z-.022),(.046,.028,.221),panel,.013,'spine02')
   orb('mang_mu_treo_sau',(h.x,h.y+.055,top.z-.011),(.108,.112,.043),waistcoat,'head')
   # Folded cloth around collar; keep face readable in a first-pass frontal preview.
   line('co_ao_bay_xam',[[(.132*sin(j*pi/12),-.114*cos(j*pi/12),torso.z+.141+.012*sin(j*pi/12)) for j in range(25)]],.011,waistcoat,'spine02')
  else:
   for si,sg in (('L',1),('R',-1)):
    pt=bone('upperarm01.'+si);z=pt.z-.102
    box('mau_vai_mo_rieng',(pt.x+.022*sg,pt.y-.061,z),(.075,.016,.14 if va in (0,2) else .088),panel if sg>0 else waistcoat,.015,'upperarm01.'+si,rot=(0,.16*sg,0))
   if va in (1,3):
    line('nep_tren_nguc',[[(x,front(x,torso.z-.105,-.012),torso.z-.105+.032*sin(10*x)) for x in (-.128,-.078,0,.08,.129)]],.011,panel,'spine02')
  jmax=4 if k==4 else 6
  for j in range(jmax):
   x=(-1 if j%2 else 1)*(.092+j*.006);z=torso.z+.11-j*.065
   w=.061+.012*sin(j*1.1)
   box('vai_va_ngoai',(x,front(x,z,-.009),z),(w,.022,.063),patch if j%3==0 else seam,.012,'spine02',rot=(0,.31*cos(j),0))
  pts=[]
  for j in range(15):
   z=waist.z-.19+(torso.z-waist.z+.30)*j/14
   pts.append((0,front(0,z,-.007),z))
  lockline=line('duong_khoa_ao_ngoai',[pts],.0045,sm,'spine02')
  for j in range(3):
   z=torso.z+.097-.065*j
   box('kep_ao_tho_rieng',(0,front(0,z,-.017),z),(.053,.012,.022),metal,.0055,'spine02')
 if k in (8,14,15,16,23,24,29):
  chest=bone('spine02',True)
  coat=next(o for o in rig.children_recursive if cloth in o.name.lower())
  dg=bpy.context.evaluated_depsgraph_get();ev=coat.evaluated_get(dg);me=ev.to_mesh()
  tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[f.vertices[:] for f in me.polygons]);ev.to_mesh_clear()
  def face(x,z,offset=-.009):
   hit,*_=tree.ray_cast(Vector((x,-.8,z)),Vector((0,1,0)),1.45)
   return (hit.y if hit is not None else -.147)+offset
  def patch(n,x,z,w,t,m,bevel=.011,tilt=0):
   return box(n,(x,face(x,z),z),(w,.020,t),m,bevel,'spine02',rot=(0,tilt,0))
  def mark(n,x,z,s0,m):
   patch(n+'_ngang',x,z,s0,.025,m,.003)
   patch(n+'_doc',x,z,.025,s0,m,.003)
  def loop(n,radx,rady,z,m,r):
   return line(n,[[(h.x+radx*cos(i*pi/20),h.y+rady*sin(i*pi/20),z+.010*sin(i*pi/20)) for i in range(41)]],r,m,'head')
  def cap(name,color,brim=True):
   f0=top.z-.014
   a=orb(name,(h.x,h.y+.012,f0),(.121,.117,.059),color,'head')
   o=[a,loop('vien_noc_'+name,.108,.114,f0-.012,seam,.010)]
   if brim:
    o.append(box('luoi_trai_'+name,(h.x,h.y-.122,f0-.037),(.185,.122,.024),color,.011,'head',rot=(.12,0,0)))
   else:
    o.append(orb('lan_mu_'+name,(h.x,h.y+.003,f0+.013),(.103,.111,.060),color,'head'))
   return o
  def scarf(name,m,theta=0):
   z=bone('neck03').z-.012
   a=line(name+'_vong',[[(.106*cos(j*pi/18),-.017+.113*sin(j*pi/18),z+.014*sin(j*pi/18+theta)) for j in range(37)]],.019 if k==24 else .024,m,'spine02')
   side=.09 if theta>=0 else -.085
   b=box(name+'_duoi',(side,face(side,z-.175,-.033),z-.151),(.094,.028,.253),m,.023,'spine02',rot=(0,theta*.15 or -.17,0));return [a,b]
  def variant(label,items,show):
   cc=bpy.data.collections.new(code+'_bien_the_'+label);actor.children.link(cc)
   for q in items:relink(q,cc)
   cc.hide_render=not show;cc.hide_viewport=not show
   cc['cach_chon']='Bật một bộ phụ kiện cùng lúc; ba bộ dùng chung rig.'
  green=mat('chu_thap_hu_cau',(.105,.373,.260),.77,0,True)
  yellow=mat('phan_quang_dong_phuc',(.72,.496,.103),.43,.19,True)
  graypatch=mat('vet_bui_vai',(.303,.231,.155),.82,0,True)
  red=mat('vai_dac_trung',(.27,.092,.055),.81,0,True)
  if k==8:
   z=chest.z-.057
   patch('ca_vat_cu',0,z,.061,.267,fabric,.012,-.067)
   patch('nut_that',0,z+.151,.071,.064,fabric,.011,.14)
   for si in (-1,1):
    patch('ve_vest',si*.073,z+.071,.062,.222,seam,.011,si*.23)
    patch('vet_bui_vai_vest',si*.108,z-.148,.063,.041,graypatch,.013,si*.24)
   rotate('oris03.L',(0,1,0),2.8);rotate('oris03.R',(0,1,0),-2.8)
   rotate('oculi01.L',(0,1,0),3);rotate('oculi01.R',(0,1,0),-3)
   rotate('head',(1,0,0),-3)
  elif k==14:
   z=chest.z-.071
   x=-.139
   bag=box('tui_y_te_cu',(x,face(x,z-.19,-.081),z-.19),(.229,.151,.273),seam,.052,'spine02')
   line('day_tui_y_te',[[(-.16,face(-.16,z-.121,-.08),z-.125),(-.013,face(-.013,z+.055,-.034),z+.055),
                        (.15,face(.15,z+.244,-.026),z+.244),(.17,.031,z+.229)]],.017,graypatch,'spine02')
   x0=bone('upperarm01.L').lerp(bone('lowerarm01.L'),.32);ang=-.19
   box('bang_tay_y_te',(x0.x,x0.y-.062,x0.z),(.12,.038,.108),seam,.028,'upperarm01.L',rot=(0,ang,.012))
   box('dau_y_te_ngang',(x0.x,x0.y-.085,x0.z),(.078,.009,.029),green,.006,'upperarm01.L',rot=(0,ang,.012))
   box('dau_y_te_doc',(x0.x,x0.y-.085,x0.z),(.029,.009,.076),green,.006,'upperarm01.L',rot=(0,ang,.012))
   y=face(x,z-.19,-.159)
   box('dau_tui_ngang',(x,y,z-.188),(.091,.007,.026),green,.005,'spine02')
   box('dau_tui_doc',(x,y,z-.188),(.024,.007,.089),green,.005,'spine02')
  elif k==15:
   patch('khoa_ao_day',0,chest.z-.073,.018,.28,seam,.004)
   for ss in (-1,1):patch('tui_ao_khoac_xanh',ss*.103,chest.z-.155,.091,.079,seam,.017,ss*.09)
   z0=eye.z-.019
   line('quai_tai_nghe', [[(h.x+.112*cos(i*pi/25),eye.y+.093,z0+.183*sin(i*pi/25)) for i in range(26)]],.016,black,'head')
   for side in (-1,1):
    orb('op_tai_radio',(h.x+side*.112,eye.y+.083,z0),(.032,.058,.065),black,'head')
    box('tam_op_tai',(h.x+side*.136,eye.y+.08,z0),(.019,.079,.060),metal,.011,'head')
   line('can_micro_tinh',[[(h.x-.125,eye.y+.062,z0-.049),(h.x-.115,eye.y-.047,z0-.094),(h.x-.049,eye.y-.094,z0-.097)]],.010,black,'head')
   for side in (-1,1):patch('day_ao_radio',side*.103,chest.z-.073,.027,.228,seam,.008,-side*.155)
  elif k==16:
   for side in (-1,1):
    patch('tui_ao_rong',side*.109,chest.z-.131,.139,.13,seam,.025,side*.10)
    nm='lowerarm01.'+('L' if side>0 else 'R');wname='wrist.'+('L' if side>0 else 'R')
    w0=bone(wname);b0=bone(nm);ax=(w0-b0).normalized();a=Vector((0,1,0));d=(ax.cross(a)).normalized();e=ax.cross(d).normalized()
    for j in range(3):
     p=w0-ax*(.024+.013*j)
     line('vien_gang_rach',[[p+d*.046*cos(i*pi/13)+e*.038*sin(i*pi/13) for i in range(23)]],.008,black,nm)
    box('mieng_gang_rach',(w0.x,w0.y-.018,w0.z-.039),(.061,.047,.060),black,.016,'hand.'+('L' if side>0 else 'R'))
  elif k==23:
   patch('doc_khoa_ao',0,chest.z-.074,.027,.243,seam,.006)
   variant('01_mu_vai',cap('mu_vai_tx',seam)+[patch('vi_nguc',.132,chest.z-.092,.080,.093,red)],True)
   variant('02_mu_len',cap('mu_len_tx',fabric,False)+scarf('khan_xuong',seam,.7),False)
   variant('03_mu_nang',cap('mu_nang_tx',graypatch)+[patch('the_so_xe',-.10,chest.z-.018,.127,.076,metal)],False)
  elif k==24:
   patch('duong_ao_khoac',0,chest.z-.12,.019,.253,seam,.004)
   variant('01_khan_co',scarf('khan_co',fabric,-.9)+[patch('nap_tui',.102,chest.z-.124,.096,.041,graypatch)],True)
   variant('02_khan_toi',scarf('khan_toi',seam,.8)+cap('mu_nhe',black,False),False)
   variant('03_khan_do',scarf('khan_do_nau',red,-.4)+[patch('nap_tui_gio',-.103,chest.z-.128,.129,.075,graypatch)],False)
  elif k==29:
   for side in (-1,1):
    zs=chest.z
    ps=(side*.119,face(side*.119,zs-.146,-.018),zs-.146)
    patch('vai_phan_quang',side*.111,zs-.039,.048,.301,yellow,.011,side*.21)
    patch('lung_phan_quang',side*.102,zs-.263,.168,.038,yellow,.009,side*.095)
   patch('bang_ten_trong',.105,chest.z+.008,.104,.050,metal,.008)
   patch('hop_dong_ho_tinh',-.127,chest.z-.111,.098,.108,black,.020)
 def cap_images():
  bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.file.pack_all()
  py=shutil.which("python") or shutil.which("python3")
  code_s="""from PIL import Image
import sys
from pathlib import Path
p=Path(sys.argv[1]);i=Image.open(p)
s=640 if any(x in p.name.lower() for x in ('skin','asian','diffuse2')) else 384
i.thumbnail((s,s),Image.Resampling.LANCZOS)
if i.mode=='RGBA' and i.getextrema()[3]!=(255,255):i.save(p,optimize=True)
else:i.convert('RGB').save(p,format='JPEG',quality=88,optimize=True)
"""
  with tempfile.TemporaryDirectory() as tmp:
   for tex in bpy.data.images:
    if tex.packed_file:
     p=Path(tmp,tex.name);p.write_bytes(tex.packed_file.data)
     subprocess.run([py,'-c',code_s,str(p)],check=True)
     data=p.read_bytes();tex.pack(data=data,data_len=len(data))
 def bounds():
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  v=[o.matrix_world@Vector(q) for o in actor.objects if o.type in ('MESH','CURVE') and not o.hide_render for q in o.evaluated_get(dg).bound_box]
  return [min(q[i] for q in v) for i in range(3)],[max(q[i] for q in v) for i in range(3)]
 low,high=bounds();scale=mh/(high[2]-low[2]);rig.scale=(scale,)*3
 low,high=bounds();rig.location.z-=low[2]
 cap_images()
 sc.frame_start=1;sc.frame_end=32;sc.render.fps=24
 for name_b, axis, degrees in [('head',(0,0,1),7),('lowerarm01.L',(1,0,0),13),('lowerarm01.R',(1,0,0),-6)]:
  pb=rig.pose.bones[name_b];pb.rotation_mode='QUATERNION';original=pb.rotation_quaternion.copy()
  unit=pb.bone.matrix_local.to_quaternion().inverted()@Vector(axis)
  for frame,weight in [(1,0),(14,1),(32,0)]:
   pb.rotation_quaternion=Quaternion(unit,math.radians(degrees*weight))@original
   pb.keyframe_insert('rotation_quaternion',frame=frame)
 sc.frame_set(1)
 base=mat('nen',(.115,.129,.136),.8);bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005));o=bpy.context.object;o.name=code+'_stage';o.data.materials.append(base);relink(o,stage)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for j,(p,e,c,rad) in enumerate([((-2.6,-3.5,4),360,(1,.85,.70),2.9),((2.1,-1.7,3),139,(.64,.81,1),2.7),((1.2,1.7,3.5),288,(1,.80,.64),1.8)]):
  a=bpy.data.lights.new(code+'_den_'+str(j),'AREA');a.energy=e;a.size=rad;a.color=c;o=bpy.data.objects.new(a.name,a);stage.objects.link(o);o.location=p;aim(o,(0,0,.87))
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.19,.23,.26,1);w.node_tree.nodes['Background'].inputs[1].default_value=.36
 cam=bpy.data.objects.new(code+'_camera',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);sc.camera=cam
 cam.location=(.93,-4.8,1.58);aim(cam,(0,-.02,mh*.50));cam.data.type='ORTHO';cam.data.ortho_scale=mh*2.03
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=36;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True) if not (k==32 and os.getenv('XALO_NV32_COMBINE')) else None
 oidn=os.getenv('XALO_OIDN_CPU');denoise='Không bật trong build Blender'
 if oidn and Path(oidn).is_file() and (out/'preview.png').is_file():
  cmd=r"""from pathlib import Path
from PIL import Image
import sys,subprocess,numpy as np
p=Path(sys.argv[1]); oidn=sys.argv[2]; inpf=Path(sys.argv[3]); outpf=inpf.with_name('o.pfm')
with Image.open(p) as im:
 a=np.asarray(im.convert('RGB')).astype('<f4')/255.
with inpf.open('wb') as f:
 h,w,_=a.shape
 f.write(f'PF\n{w} {h}\n-1.0\n'.encode()); f.write(np.flipud(a).astype('<f4').tobytes())
subprocess.run([oidn,'--device','cpu','--threads','2','--ldr',str(inpf),'--srgb','-q','high','-o',str(outpf)],check=True,capture_output=True)
with outpf.open('rb') as f:
 assert f.readline().strip()==b'PF';w,h=map(int,f.readline().split());scale=float(f.readline())
 b=np.frombuffer(f.read(),dtype='<f4' if scale<0 else '>f4').reshape(h,w,3)
assert np.isfinite(b).all()
Image.fromarray(np.rint(np.clip(np.flipud(b),0,1)*255).astype('uint8'),'RGB').save(p,optimize=True)
"""
  with tempfile.TemporaryDirectory() as td:
   subprocess.run([shutil.which('python') or shutil.which('python3'),'-c',cmd,str(out/'preview.png'),oidn,str(Path(td)/'in.pfm')],check=True)
  denoise='Open Image Denoise CPU hậu xử lý preview'
 (out/'spec.json').write_text(json.dumps(dict(ma=code, nhan_vat=name, cap='V1', seed=2097000+k, chieu_cao_m=mh, nguon_co_the='MPFB2 MakeHuman CC0', tai_san_nen=[hair,cloth,skin,'shoes04'], truc_truoc='-Y', rig=rig.name, so_xuong=len(rig.data.bones), khung_kiem_rig=[1,14,32], ghi_chu='Dáng thử V1, chưa khóa diễn xuất hay cận cảnh phim.'),ensure_ascii=False,indent=2)+'\n')
 (out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,kich_thuoc_m=mh,preview_denoise=denoise,nguon='Nền và trang phục CC0 MPFB2 / MakeHuman (tương đương công cụ nền dùng cho Khải); thiết kế, phụ kiện, vật liệu và chỉnh pose nguyên bản của Xá Lộ 2097.'),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];one(a[0],a[1])
