"""NGUOI-001: original stylized V3 close-up head, retain four outfits and V2 rig.
Outputs single-frame PNGs only. No positive independent QA claim is written."""
from pathlib import Path
import math, random, json, time, resource
import bpy
from mathutils import Vector, Matrix
from math import sin, cos, pi, exp, sqrt
R=Path(__file__).resolve().parents[2]
D=next((R/'tai-san/NGUOI').glob('NGUOI-001-*')); O=D/'v3'; O.mkdir(exist_ok=True)
CODE='NGUOI-001'; rng=random.Random(2097)
T=time.monotonic()
bpy.ops.wm.open_mainfile(filepath=str(D/'v2'/f'{CODE}.blend'),load_ui=False)
s=bpy.context.scene
def material(name,c,r=.45):
 m=bpy.data.materials.new(f'{CODE}_v3_{name}');m.use_nodes=True
 pr=m.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(*c,1);pr.inputs['Roughness'].default_value=r
 return m,pr
def tex(m,pr,choices,frequency,grain,scale=.00027):
 n=m.node_tree.nodes;l=m.node_tree.links
 tc=n.new('ShaderNodeTexCoord');f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=frequency;f.inputs['Detail'].default_value=2.;l.new(tc.outputs['Object'],f.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=(*choices[0],1);ramp.color_ramp.elements[1].position=.74;ramp.color_ramp.elements[1].color=(*choices[1],1)
 l.new(f.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],pr.inputs['Base Color'])
 gf=n.new('ShaderNodeTexNoise');gf.inputs['Scale'].default_value=grain;gf.inputs['Detail'].default_value=1.4;l.new(tc.outputs['Object'],gf.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=scale;b.inputs['Strength'].default_value=.18;l.new(gf.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],pr.inputs['Normal'])
skin,bs=material('da_mat_ga',(.35,.195,.123),.53);bs.inputs['Subsurface Weight'].default_value=.06
tex(skin,bs,((.189,.076,.039),(.398,.216,.127)),19,1320,.00026)
rim,_=material('mi_da_am',(.246,.102,.071),.51)
lip,_=material('moi_chen',(.185,.061,.053),.49)
cavity,_=material('mieng_sau',(.021,.006,.006),.59)
tooth,_=material('rang_nga',(.555,.446,.334),.46)
iris,p=material('mong_mat_nau',(.103,.046,.022),.29)
tex(iris,p,((.027,.012,.006),(.134,.050,.014)),170,1040,.000045)
ivory,p=material('cung_mac',(.51,.445,.353),.3);p.inputs['Coat Weight'].default_value=.23
pupil,p=material('dong_tu_uot',(.007,.005,.004),.105);p.inputs['Coat Weight'].default_value=.55
water,p=material('vien_nuoc',(.214,.143,.098),.19);p.inputs['Coat Weight'].default_value=.38
hair,p=material('toc_den_mai',(.021,.014,.011),.63)
tex(hair,p,((.012,.009,.008),(.038,.028,.020)),72,1030,.00026)
oil,p=material('vet_dau_tay_dinh',(.084,.050,.030),.38)
tex(oil,p,((.083,.047,.031),(.163,.098,.066)),175,850,.00014)
on=oil.node_tree.nodes;ol=oil.node_tree.links
stain=on.new('ShaderNodeTexNoise');stain.inputs['Scale'].default_value=310;stain.inputs['Detail'].default_value=2.3
ol.new(next(x for x in on if x.type=='TEX_COORD').outputs['Object'],stain.inputs['Vector'])
fade=on.new('ShaderNodeMapRange');fade.inputs['From Min'].default_value=.26;fade.inputs['From Max'].default_value=.76;fade.inputs['To Min'].default_value=.04;fade.inputs['To Max'].default_value=.51
ol.new(stain.outputs['Fac'],fade.inputs['Value']);ol.new(fade.outputs['Result'],p.inputs['Alpha'])
thread,p=material('chi_vai_bong',(.36,.242,.111),.76)
patch,p=material('vai_va_chan',(.127,.161,.139),.82)
tex(patch,p,((.073,.099,.087),(.160,.211,.184)),39,860,.00041)
zipmat,_=material('dong_xin_khoa_ao',(.184,.113,.058),.36)
capmat,p=material('mu_vai_cham',(.084,.080,.054),.86)
tex(capmat,p,((.064,.062,.042),(.126,.112,.074)),42,900,.00036)
def grouped(o,arm,bone):
 v=o.matrix_world.copy()
 o.parent=arm;o.parent_type='BONE';o.parent_bone=bone
 # Preserve object-relative positions and properties for driver compatibility.
 bm=arm.matrix_world@arm.pose.bones[bone].matrix @ Matrix.Translation((0,arm.pose.bones[bone].bone.length,0))
 o.matrix_parent_inverse=bm.inverted()
 return o
def obj_mesh(n,verts,faces,m):
 data=bpy.data.meshes.new(CODE+'_v3_'+n);data.from_pydata(verts,[],faces);data.update()
 o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o); o.data.materials.append(m)
 for p in data.polygons:p.use_smooth=True
 return o
def ell(n,xyz,abc,m,arm,bone='dau',segments=24):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=max(12,segments//2),location=xyz)
 o=bpy.context.object;o.name=CODE+'_v3_'+n;o.scale=abc;o.data.materials.append(m)
 for poly in o.data.polygons:poly.use_smooth=True
 return grouped(o,arm,bone)
def tube(n,coords,m,r,arm,bone='dau'):
 c=bpy.data.curves.new(CODE+'_v3_'+n,'CURVE');c.dimensions='3D';c.resolution_u=8;c.bevel_depth=r;c.bevel_resolution=3
 sp=c.splines.new('BEZIER');sp.bezier_points.add(len(coords)-1)
 for j,(b,v) in enumerate(zip(sp.bezier_points,coords)):
  b.co=v;b.handle_left_type=b.handle_right_type='AUTO';b.radius=.6 if j in (0,len(coords)-1) else 1.0
 o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);c.materials.append(m)
 return grouped(o,arm,bone)
def driver(owner,prop,idx,ctrl,pattern):
 f=owner.driver_add(prop,idx).driver
 for key,tag in [('Mo_mieng','a'),('Keo_khoe','k'),('Nang_may','m'),('Chop','b')]:
  vr=f.variables.new();vr.name=tag;vr.type='SINGLE_PROP';vr.targets[0].id=ctrl;vr.targets[0].data_path='["'+key+'"]'
 f.expression=pattern
def head_variant(k):
 arm=bpy.data.objects[f'{CODE}_v2_Rig{k+1}'];ctrl=bpy.data.objects[f'{CODE}_v2_Mat_{k+1}']
 prefix=f'{CODE}_van_the_{k}_'
 old=[o for o in s.objects if o.type=='MESH' and o.name.startswith(prefix)]
 source=next(o for o in old if o.name.startswith(prefix+'Mesh_0') and o.dimensions.z>.21)
 # Preserve old V2 placeholders and names inside candidate for backwards compatibility.
 source.hide_render=True;source.hide_set(True)
 for o in list(s.objects):
  if o.parent==arm and o.name.startswith(f'{CODE}_v2_'):
   o.hide_render=True;o.hide_set(True)
 X,Y,Z=source.matrix_world.translation;N=f'{k+1}_'
 X=float(X);Y=float(Y);Z=float(Z)
 W,DEP,HI=.105,.101,.133
 def width(z):return W*(.84+.13*exp(-((z-.009)/.072)**2)+.10*exp(-((z+.073)/.028)**2))
 def deform(x,z):
  g=lambda xc,zc,dx,dz:exp(-(((x-xc)/dx)**2+((z-zc)/dz)**2))
  return (-.009*g(0,.004,.022,.052)-.022*g(0,-.011,.023,.018)
          -.005*(g(-.016,-.025,.013,.011)+g(.016,-.025,.013,.011))
          + .014*(g(-.043,.040,.026,.014)+g(.043,.040,.026,.014))
          -.005*(g(-.054,.009,.023,.020)+g(.052,.010,.024,.024))
          -.009*g(0,-.057,.031,.020)-.010*g(0,-.098,.040,.021)
          +.003*g(0,-.038,.012,.009))
 def f(x,z):
  return Y-DEP*sqrt(max(0,1-(z/HI)**2-(x/width(z))**2))+deform(x,z)
 v=[];fs=[];row=64;col=96
 for i in range(1,row):
  phi=pi*i/row;z=HI*cos(phi);zz=Z+z
  for j in range(col):
   angle=2*pi*j/col;x=width(z)*sin(phi)*cos(angle);dy=DEP*sin(phi)*sin(angle)
   dy+=deform(x,z)*max(0,-sin(angle))**3
   v.append((X+x,Y+dy,zz))
 for i in range(row-2):
  for j in range(col):
   a=i*col+j;an=i*col+(j+1)%col
   fs.append((a,a+col,an+col,an))
 v.extend(((X,Y,Z+HI),(X,Y,Z-HI)));top=len(v)-2;bot=len(v)-1
 for j in range(col):
  fs.append((top,j,(j+1)%col));fs.append((bot,(row-2)*col+(j+1)%col,(row-2)*col+j))
 head=obj_mesh(N+'mat_dieu_khac',v,fs,skin);grouped(head,arm,'dau')
 for o in s.objects:
  if o.name.startswith(CODE+'_khan') and o.type=='MESH' and abs(o.matrix_world.translation.x-X)<.25:
   o.hide_render=True;o.hide_set(True)
  if o.name.startswith(CODE+'_mieng_va') and o.type=='MESH' and not o.parent and abs(o.matrix_world.translation.x-X)<.25:
   o.data.materials.clear();o.data.materials.append(patch);grouped(o,arm,'lung')
 for o in old:
  if o.matrix_world.translation.z>1.70 and o.name.split('_')[-1].split('.')[0] in ('1','2','3'):
   bo=o.modifiers.new('V3 mép vải tròn','BEVEL');bo.width=.032;bo.segments=3
   for poly in o.data.polygons:poly.use_smooth=True
  for slot in o.material_slots:
   if not slot.material:continue
   if (('Mesh_1' in o.name or 'Mesh_2' in o.name or 'Mesh_3' in o.name) and o.matrix_world.translation.z>1.70):
    slot.material=capmat
   if ('_da' in slot.material.name or 'mau_da_khoa' in slot.material.name):slot.material=skin
 for d in (-1,1):
  side='T' if d<0 else 'P';x=d*.043;z=.039;yy=f(x,z)
  for suffix,off,sizes,ma in [('mat_trang',.001,(.0215,.0105,.0094),ivory),('mong_mat',-.008,(.0074,.0034,.0076),iris),('dong_tu',-.011,(.0034,.0017,.0035),pupil)]:
   o=ell(N+suffix+side,(X+x+d*.0017,yy+off,Z+z),sizes,ma,arm)
   driver(o,'scale',2,ctrl,f'{sizes[2]}*(1-.92*b)')
  for sg,thickness,material_side in [(1,.0028,rim),(-1,.00175,water)]:
   pts=[]
   for j in range(9):
    t=j/8; xx=x+(t-.5)*.044; zz=z+sg*.0087*sin(pi*t)+(t-.5)*.0025*d
    pts.append((X+xx,min(f(xx,zz),yy-.004+.006*abs(t-.5)*2)-.001,Z+zz))
   eyelid=tube(N+f'mi_{sg}_'+side,pts,material_side,thickness,arm)
   driver(eyelid,'location',2,ctrl,f'{-.0073 if sg==1 else .0068}*b')
  pts=[]
  for j in range(7):
   t=j/6; xx=x+(t-.5)*.041;zz=z+.024+.004*sin(pi*t)-.007*(t-.5)*d
   pts.append((X+xx,f(xx,zz)-.0026,Z+zz))
  brow=tube(N+'chan_may_'+side,pts,hair,.0033,arm)
  driver(brow,'location',2,ctrl,'0.009*m')
  # Ear bowl and antihelix; use recessed warm center instead of a copied face.
  ell(N+'tai_'+side,(X+d*.098,Y+.007,Z-.004),(.014,.021,.030),skin,arm)
  ell(N+'tai_long_'+side,(X+d*.109,Y-.008,Z-.003),(.006,.009,.018),rim,arm)
  tube(N+'tai_nep_'+side,[(X+d*.113,Y-.012,Z+.018),(X+d*.116,Y-.017,Z+.008),(X+d*.116,Y-.014,Z-.009),(X+d*.111,Y-.01,Z-.022)],skin,.0025,arm)
  ell(N+'lo_mui_'+side,(X+d*.0103,f(d*.0103,-.028)-.001,Z-.028),(.0034,.0012,.0021),cavity,arm)
  pts=[(X+d*u,f(d*u,zz)-.00055,Z+zz) for u,zz in ((.029,.020),(.038,.018),(.051,.018),(.059,.022))]
  tube(N+'net_moi_mat_'+side,pts,rim,.00042,arm)
 # Modular upper lip, movable lower lip and oral cavity on the retained V2 controllers.
 z=-.060;y=f(0,z)
 mo=ell(N+'mieng',(X,y-.0018,Z+z),(.028,.006,.0042),cavity,arm)
 driver(mo,'scale',2,ctrl,'.0029 + .012*a')
 driver(mo,'scale',0,ctrl,'.028*(1+.23*k)')
 driver(mo,'location',2,ctrl,f'{Z+z}-.006*a')
 for off,th,low in [(+.0020,.0020,False),(-.0030,.00265,True)]:
  pts=[]
  for j in range(13):
   t=j/12; xx=(t-.5)*(.060 if not low else .056); zz=z+off+(abs(t-.5)*2)**2*.002+.0007*cos(t*4*pi)
   pts.append((X+xx,f(xx,zz)-.0055,Z+zz))
  lips=tube(N+('moi_duoi' if low else 'moi_tren'),pts,lip,th,arm)
  driver(lips,'location',2,ctrl,('-.013*a' if low else '0')+'+.003*k')
 teeth=ell(N+'rang_goi',(X,y-.0010,Z+z-.002),(.020,.003,.0027),tooth,arm)
 driver(teeth,'location',2,ctrl,f'{Z+z-.002}-.002*a')
 # Back hair: laid solid clumps, no hair-card translucency.
 for j in range(11):
  u=j/10; ang=-.26+u*(pi+.53); a=cos(ang);b=sin(ang)
  ell(N+f'lon_toc_{j}',(X+.082*a,Y+.076*b,Z+.050),(.016,.014,.040+.009*sin(j*1.4)),hair,arm)
 # Irregular translucent-looking oil deposits placed on temple and cheek only.
 for i,(px,pz,w,h,skew) in enumerate(((.055,-.019,.020,.0039,.006),(.049,-.026,.014,.0029,.004),(.046,-.033,.009,.0030,.001),(-.061,.007,.007,.0020,.002))):
  vv=[];ff=[]
  for j in range(17):
   u=j/16*2-1
   for t in range(3):
    xx=px+w*u;zz=pz+skew*u+h*(t-1)*sqrt(max(.01,1-u*u))*(.65+.3*sin(j*2.8+i))
    vv.append((X+xx,f(xx,zz)-.00085,Z+zz))
  for j in range(16):
   for q in range(2):
    a=j*3+q;ff.append((a,a+3,a+4,a+1))
  o=obj_mesh(N+f'vet_dau_{i}',vv,ff,oil);grouped(o,arm,'dau')
 # Snug fabric collar and chest repair. Attach details to torso rather than to the head.
 collar=[]
 for j in range(14):
  a=2*pi*j/13;collar.append((X+.076*cos(a),Y+.069*sin(a),Z-.154+.009*sin(a+.5)))
 tube(N+'khan_co_vai',collar,patch,.013,arm,'co')
 for j in range(3):
  pts=[(X-.067+i*.014,Y-.066-.025*sin(i*pi/11)-j*.002,Z-.147-j*.012+.008*sin(i*.5+j)) for i in range(12)]
  tube(N+f'nep_khan_{j}',pts,capmat if j==1 else patch,.010-j*.0016,arm,'co')
 for u in (-1,1):
  xs=[X+u*(.078+.005*i) for i in range(8)]
  for j,xx in enumerate(xs):
   z0=1.342-.004*j
   tube(N+f'chi_vai_{u}_{j}',[(xx,Y-.143,z0),(xx+.002,Y-.146,z0-.004),(xx+.005,Y-.145,z0-.007)],thread,.0009,arm,'lung')
 for j in range(13):
  ell(N+f'khoa_goi_{j}',(X+.012,Y-.139-j*.00045,1.343-j*.0072),(.004,.0027,.0016),zipmat,arm,'lung',12)
 return dict(variant=k+1,head=head.name,rig=arm.name,control=ctrl.name,x=X,y=Y,z=Z)

variants=[head_variant(k) for k in range(4)]
# Normalize lighting specifically for close-ups. Source objects outside model keep their names.
for light,power,sz,color,pos in zip([o for o in s.objects if o.type=='LIGHT'],(86,37,101),(2.5,2.1,1.9),((1,.83,.68),(.65,.78,1.),(1,.73,.45)),((.80,-.96,2.32),(-1.82,-.56,1.93),(-.71,.92,2.08))):
 light.data.energy=power;light.data.size=sz;light.data.color=color;light.location=pos
 light.rotation_euler=(Vector((-.55,0,1.47))-light.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.samples=16;s.cycles.adaptive_threshold=.065;s.cycles.use_auto_tile=True;s.cycles.tile_size=640;s.cycles.denoising_quality='BALANCED';s.cycles.denoising_prefilter='FAST';s.cycles.denoising_input_passes='RGB_ALBEDO'
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.camera.data.type='ORTHO';s.camera.data.ortho_scale=.58
def camera(a,r,h,target_z,world):
 x,y,z=world
 s.camera.location=(x+r*sin(a),y-r*cos(a),target_z+h)
 s.camera.rotation_euler=(Vector((x,y,target_z))-s.camera.location).to_track_quat('-Z','Y').to_euler()
def draw(n,w,h,sm=16):
 t=time.monotonic();s.cycles.samples=sm;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(O/(n+'.png'));bpy.ops.render.render(write_still=True);return round(time.monotonic()-t,2)
one=variants[0];X,Y,Z=(one[u] for u in ('x','y','z')); camera(.21,1.15,.065,Z-.018,(X,Y,Z))
s.render.filepath='//can-2k.png';s.render.resolution_x=2048;s.render.resolution_y=1152
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(CODE+'.blend')),compress=True)
# Hide adjacent outfits only for single-asset evidence renders, not in the deliverable .blend.
for k in range(1,4):
 an=bpy.data.objects[variants[k]['rig']]
 for o in list(s.objects):
  if o.name.startswith(f'{CODE}_van_the_{k}_') or o.parent==an:o.hide_render=True
times={}
ctrl=bpy.data.objects[one['control']]
for n,ex in [('binh-tinh',(.045,.02,.04,.03)),('quyet-tam',(.15,-.12,-.55,.17)),('chu-y-cau-noi',(.54,.13,.25,.02))]:
 for key,val in zip(('Mo_mieng','Keo_khoe','Nang_may','Chop'),ex):ctrl[key]=val
 ctrl.update_tag();bpy.context.view_layer.update()
 camera(.06,1.02,.035,Z-.019,(X,Y,Z));times[n]=draw(n,640,360,10)
for n in range(8):
 for key,val in zip(('Mo_mieng','Keo_khoe','Nang_may','Chop'),(.05,.03,0.,0.)):ctrl[key]=val
 ctrl.update_tag();a=pi*n/4; camera(a,2.0,.38,.9,(X,Y,Z));s.camera.data.ortho_scale=3.53
 times[f'goc-{n*45:03}']=draw(f'goc-{n*45:03}',640,360,7)
 if n==0:(O/'preview.png').write_bytes((O/'goc-000.png').read_bytes())
s.camera.data.ortho_scale=.58
camera(.21,1.15,.065,Z-.018,(X,Y,Z))
times['can-2k']=draw('can-2k',2048,1152,10)
spec=json.loads((D/'v2/spec.json').read_text())
spec.update(cap='V3',goc_mat_khoa=variants,chi_tiet=['mắt con ngươi ướt, mí trên và dưới có điều khiển', 'lỗ chân lông nhẹ theo phong cách', 'vết dầu cục bộ', 'tóc đắp lọn', 'khan và chỉ vá', 'gốc rig V2, bốn biến thể'],anh_mat='can-2k.png',nguon_file='V2 NGUOI-001 trong repo; chi tiết V3 procedural gốc của dự án.')
(O/'spec.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
res=dict(ma=CODE,cap='V3',trang_thai='Chờ QA độc lập',nguon='Tài sản dự án NGUOI-001 V2, nâng hình học/vật liệu gốc.',giay_phep='Chi tiết tự dựng thuộc dự án; giữ nguyên giấy phép nguồn V2.',do_dai_m=1.78,so_bien_the=4,co_anh_can_2k=[2048,1152],so_goc_tinh=8,so_tu_the_mat_tinh=3,render_giay=times,ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),tong_giay=round(time.monotonic()-T,2),gioi_han='Không xuất clip biểu cảm 10 giây theo yêu cầu; chưa kiểm chuyển động và biểu cảm theo thời gian. Không tự chấm hay ghi đạt.')
(O/'status.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print('V3_KHAI',times,flush=True)
