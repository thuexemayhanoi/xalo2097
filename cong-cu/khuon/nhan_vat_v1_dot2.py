"""Năm nhân vật hư cấu MPFB2 + bộ nền CC0, phụ kiện nguyên bản, V1."""
from pathlib import Path
from math import pi,sin,cos
import bpy,sys,tempfile,shutil,subprocess,math,time,random,json,resource,os
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'nguon-co-san/nguoi-va-giong'))
import mpfblib as mpfb
CFG={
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
 if k in (2,25):
  # Glasses follow the head bone; use two small lenses and padded nose bridge.
  wy=eye.y-.045 if k==25 else eye.y-.026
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
 if k in (2,15,23,24,25,29):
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
   line(n+'_cuff',[[tuple(B+d*r1*cos(j*pi/10)+e*r1*sin(j*pi/10)) for j in range(21)]],.006,fur if k==25 else seam,b)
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
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
 oidn=os.getenv('XALO_OIDN_CPU');denoise='Không bật trong build Blender'
 if oidn and Path(oidn).is_file():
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
