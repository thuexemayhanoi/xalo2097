"""Standalone close-up detail kit, truck MAY-001 only. No footage."""
from pathlib import Path
import bpy,bmesh,math,random,json,time,resource,os
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
src=next((root/'tai-san/MAY').glob('MAY-001-*'))
out=src/'v3';out.mkdir(exist_ok=True)
code='MAY-001';p=code+'_v3_'
tm=time.monotonic()
bpy.ops.wm.open_mainfile(filepath=str(src/'v2'/f'{code}.blend'),load_ui=False)
s=bpy.context.scene
s.frame_set(1)
par=bpy.data.objects[code+'_than']
COL=bpy.data.collections.new(p+'canh_can');s.collection.children.link(COL)
old={o.name:(o.type,tuple(v for r in o.matrix_basis for v in r)) for o in s.objects}
R=random.Random(2097001)
def surface(n,c,metal,rough):
 m=bpy.data.materials.new(p+n);m.use_nodes=True
 t=m.node_tree;bs=t.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 tc=t.nodes.new('ShaderNodeTexCoord'); nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=490;nz.inputs['Detail'].default_value=2
 bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.001
 t.links.new(tc.outputs['Object'],nz.inputs['Vector']);t.links.new(nz.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
 return m
steel=surface('thep_va_xuoc',(.17,.16,.142),.79,.51)
dark=surface('ranh_han',(.051,.032,.019),.39,.74)
rust=surface('oxi_mep',(.118,.054,.029),.48,.80)
hot=surface('mui_han_xam',(.107,.088,.066),.70,.64)
raw=surface('thep_lo_moi',(.41,.38,.30),.85,.37)
cream=surface('chu_kem',(.68,.57,.37),.08,.52)
rubber=surface('ron_den',(.023,.027,.026),.03,.76)
def obj(n,d,m,loc=(0,0,0)):
 o=bpy.data.objects.new(p+n,d);COL.objects.link(o);o.parent=par;o.location=loc
 if m:d.materials.append(m)
 return o
def box(n,loc,dims,mat,bev):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=dims,verts=bm.verts)
 me=bpy.data.meshes.new(p+n);bm.to_mesh(me);bm.free()
 o=obj(n,me,mat,loc)
 if bev:
  q=o.modifiers.new('Bo V3','BEVEL');q.width=bev;q.segments=3
 return o
def path(n,coords,r,m):
 d=bpy.data.curves.new(p+n,'CURVE');d.dimensions='3D';d.resolution_u=1;d.bevel_depth=r;d.bevel_resolution=2
 f=d.splines.new('POLY');f.points.add(len(coords)-1)
 for v,q in zip(f.points,coords): v.co=(*q,1)
 return obj(n,d,m)
def bolt(n,loc,r,depth,axis,m,N=8):
 bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=N,radius1=r,radius2=r,depth=depth);me=bpy.data.meshes.new(p+n);bm.to_mesh(me);bm.free()
 o=obj(n,me,m,loc);o.rotation_euler=axis;return o
def label(n,t,loc,size,m,rot):
 cu=bpy.data.curves.new(p+n,'FONT');cu.body=t;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=6;cu.extrude=.0002
 default=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
 if default.is_file():cu.font=bpy.data.fonts.load(str(default),check_existing=True);cu.font.pack()
 o=obj(n,cu,m,loc);o.rotation_euler=rot;return o
# Layered repair patch on original left door; no new attachments change the outer silhouette.
x,y,z=-1.138,-2.042,1.430
box('bong_dem_mieng_va',(x+.008,y,z),(.018,.215,.152),dark,.005)
box('mieng_va_khac_ma',(x-.001,y,z),(.018,.204,.142),steel,.006)
side=(math.pi/2,0,-math.pi/2);front=(math.pi/2,0,0)
label('chu_mieng_va','TS / 098',(x-.011,y,z+.027),.022,cream,side)
label('chu_bao_tri','XUONG 09',(x-.011,y,z-.026),.012,cream,side)
for j in (-1,1):
 for i in (-1,1):
  bolt('dinh_mieng_va',(x-.013,y+j*.078,z+i*.052),.0064,.006,(0,math.pi/2,0),hot)
for j in (-1,1):
 for i in range(28):
  yy=y-.102+i*.00755+R.uniform(-.0012,.0012); zz=z+j*.071+R.uniform(-.0016,.0015)
  tip=R.uniform(.0006,.0014)
  # Short irregular overlapping beads instead of uniform zigzags.
  path('mui_han',[(x-.0085,yy-.0042,zz-.0009),(x-.0107-tip*.3,yy-.0018,zz+.0005),(x-.011,yy+.0017,zz+.0003),(x-.0088,yy+.0042,zz-.0006)],R.uniform(.0009,.0015),rust if i%7==0 else hot)
for i in range(14):
 y0=y+R.uniform(-.089,.075); z0=z+R.uniform(-.064,-.038);dy=R.uniform(.004,.023);dz=R.uniform(.002,.008)
 path('vet_xuoc_ngan',[(x-.0109,y0,z0),(x-.0111,y0+dy*.6,z0+dz*.5),(x-.0109,y0+dy,z0+dz)],R.uniform(.0003,.001),raw if i%4==0 else dark)
# Rounded amber lens with machined flutes, retaining original base lamp objects and placement.
glass=surface('kinh_den_ho_phach',(.31,.115,.025),.14,.31)
B=glass.node_tree.nodes.get('Principled BSDF')
B.inputs['Transmission Weight'].default_value=.24;B.inputs['Coat Weight'].default_value=.22
B.inputs['Emission Color'].default_value=(.61,.24,.06,1);B.inputs['Emission Strength'].default_value=.22
for sg in (-1,1):
 center=sg*.80
 vertices=[];faces=[]
 for rad,depth in ((.002,-2.865),(.045,-2.865),(.085,-2.863),(.122,-2.855),(.138,-2.847),(.143,-2.843),(.142,-2.832)):
  for t in range(56):
   a=math.tau*t/56; px=rad*math.cos(a); pz=rad*math.sin(a)
   vertices.append((center+px,depth-.0016*(.5+.5*math.cos(px*420)),1.10+pz))
 for k in range(6):
  for t in range(56):
   j=k*56+t; n=k*56+(t+1)%56
   faces.append((j,n,n+56,j+56))
 faces.extend([tuple(reversed(range(56))),tuple(range(336,392))])
 m=bpy.data.meshes.new(p+'mat_kinh_tron');m.from_pydata(vertices,[],faces);m.update()
 for poly in m.polygons:poly.use_smooth=len(poly.vertices)==4
 obj('mat_kinh_tron',m,glass)
# Quick-release lens hardware on the original lamp trim. Same emitter geometry and amber palette.
for sign in (-1,1):
 for i in range(4):
  a=math.pi*(.25+.50*i)
  xx=sign*.80+math.cos(a)*.159;zz=1.10+math.sin(a)*.159
  bolt('vit_vien_den',(xx,-2.85,zz),.007,.008,(math.pi/2,0,0),steel)
  path('ranh_vit_den',[(xx-.003,-2.8543,zz),(xx+.003,-2.8543,zz)],.00065,dark)
# Recessed radiator service data / typography, fictitious identifiers only.
box('bang_id',(.19,-2.883,1.192),(.163,.008,.047),rubber,.003)
label('chu_id','TS-098',(.19,-2.888,1.197),.018,cream,front)
label('chu_lo','LO 09 / 1998',(.19,-2.888,1.183),.0077,cream,front)
# Medium views retain the same broad neutral stage; macro views measured from lens to target.
tests=[
 ('preview.png',(6.4,-8.5,4.2),(0,.1,1.35),39,16),
 ('goc-02.png',(-6.4,-8.4,3.55),(0,.35,1.31),39,16),
 ('goc-03.png',(-6.2,6.1,3.9),(0,.5,1.34),42,16),
 ('goc-04.png',(.35,-9.5,2.9),(0,-1.1,1.28),48,16)]
for name,target,v,lens in (
 ('can-mieng-va-50cm.png',(x-.010,y,z),(-.97,-.18,.06),64),
 ('can-den-50cm.png',(-.795,-2.846,1.12),(-.14,-.98,.14),46),
 ('can-ma-50cm.png',(.19,-2.887,1.192),(.10,-.97,.14),65),
):
 start=Vector(target)+Vector(v).normalized()*.50
 tests.append((name,tuple(start),target,lens,28))
assert all(o in bpy.data.objects and tuple(v for r in bpy.data.objects[o].matrix_basis for v in r)==vals for o,(_,vals) in old.items())
# Camera is a new object to keep preexisting assets and camera transforms immutable.
cam=bpy.data.objects.new(p+'camera',bpy.data.cameras.new(p+'lens'));COL.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.07
s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('V3_THREADS','2'))
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
sizes=[]
for filename,pos,target,lens,samples in tests:
 if os.getenv('V3_REFRESH_MACRO') and not filename.startswith('can-'):continue
 if os.getenv('V3_REFRESH_WIDE') and filename.startswith('can-'):continue
 s.render.filepath=str(out/filename);cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_start=.018
 s.cycles.samples=min(samples,int(os.getenv('V3_SAMPLE_CAP','28'))); now=time.monotonic()
 bpy.ops.render.render(write_still=True)
 sizes.append(dict(file=filename,distance_m=round((cam.location-Vector(target)).length,4),seconds=round(time.monotonic()-now,2)))
 print('V3_STILL',sizes[-1],flush=True)
cam.location=tests[0][1];cam.rotation_euler=(Vector(tests[0][2])-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=tests[0][3]
s.render.filepath='//preview.png';s.render.image_settings.file_format='PNG';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/f'{code}.blend'),compress=True)
graph=bpy.context.evaluated_depsgraph_get(); tri=0
for o in s.objects:
 if o.type not in ('MESH','CURVE','FONT') or o.hide_render:continue
 e=o.evaluated_get(graph)
 mesh=e.to_mesh();mesh.calc_loop_triangles();tri+=len(mesh.loop_triangles);e.to_mesh_clear()
assert tri<=400000
if (out/'status.json').is_file() and (os.getenv('V3_REFRESH_MACRO') or os.getenv('V3_REFRESH_WIDE')):
 previous=json.loads((out/'status.json').read_text())['file_still']; new={x['file']:x for x in previous+sizes};sizes=[new[t[0]] for t in tests if t[0] in new]
st={'ma':code,'cap':'V3','trang_thai':'Chờ QA độc lập','tam_giac':tri,'nguon':'Xe V2 của dự án + lưới, vật liệu và chữ hư cấu tự tạo; phông DejaVu Bold giấy phép Bitstream Vera/DejaVu.','giay_phep':'Tài sản thuộc chủ dự án; giữ thông báo giấy phép phông DejaVu từ hệ thống.','file_still':sizes,'goc_goc_ngua':'Không đổi tên/ma trận các object V2','chua_the_xac_nhan':['Chưa có tệp turn.mp4; mẫu là ảnh tĩnh, không có video.','V2 và V3 chưa chứng nhận độc lập.'],'blender':bpy.app.version_string,'rss_dinh_mib':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),'wall_seconds':round(time.monotonic()-tm,1)}
(out/'status.json').write_text(json.dumps(st,ensure_ascii=False,indent=2)+'\n')
license=Path('/usr/share/doc/fonts-dejavu-core/copyright')
if license.is_file():(out/'GIAY-PHEP-FONT.txt').write_text('\n'.join(l.rstrip() for l in license.read_text().splitlines())+'\n')
