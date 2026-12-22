"""Năm nhân vật hư cấu MPFB2 + bộ nền CC0, phụ kiện nguyên bản, V1."""
from pathlib import Path
from math import pi,sin,cos
import bpy,sys,tempfile,shutil,subprocess,math,time,random,json,resource
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'nguon-co-san/nguoi-va-giong'))
import mpfblib as mpfb
CFG={
 2:('An',.0,.47,.48,.60,'short04','female_casualsuit01','middleage_asian_female',1.68,(.193,.236,.218)),
 3:('Ong Bay',1.,.84,.56,.38,'short03','male_casualsuit03','old_asian_male',1.66,(.134,.077,.047)),
 7:('Hang xom',1.,.50,.48,.57,'short01','male_casualsuit03','middleage_asian_male',1.74,(.342,.358,.315)),
 11:('Vi khach',1.,.55,.55,.57,'short02','male_elegantsuit01','middleage_asian_male',1.78,(.132,.157,.175)),
 25:('Dan vung bang',.0,.59,.61,.55,'short04','male_worksuit01','middleage_asian_female',1.72,(.29,.34,.38))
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
 if k in (2,25):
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
   sleeve('tay_ao_tren',U.lerp(E,.05),E.lerp(U,.025),.061 if k==2 else .073,.052 if k==2 else .062,n)
   sleeve('tay_ao_duoi',E.lerp(U,.056),W.lerp(E,.02),.055 if k==2 else .063,.034 if k==2 else .049,'lowerarm01.'+side)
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
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=36;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=4
 sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
 (out/'spec.json').write_text(json.dumps(dict(ma=code, nhan_vat=name, cap='V1', chieu_cao_m=mh, nguon_co_the='MPFB2 MakeHuman CC0', tai_san_nen=[hair,cloth,skin,'shoes04'], truc_truoc='-Y', rig=rig.name, so_xuong=len(rig.data.bones), khung_kiem_rig=[1,14,32], ghi_chu='Dáng thử V1, chưa khóa diễn xuất hay cận cảnh phim.'),ensure_ascii=False,indent=2)+'\n')
 (out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,kich_thuoc_m=mh,nguon='Nền và trang phục CC0 MPFB2 / MakeHuman (tương đương công cụ nền dùng cho Khải); thiết kế, phụ kiện, vật liệu và chỉnh pose nguyên bản của Xá Lộ 2097.'),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];one(a[0],a[1])
