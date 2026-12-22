"""MAY-001 V2: chỉnh sơn và thùng gỗ, đo bánh. Không tự ghi Đạt."""
import bpy, math, json, time, sys, os
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
D=next((R/'tai-san/MAY').glob('MAY-001-*'))/'v2'
PRE=os.getenv('XALO_MAY001_INPUT',str(D/'MAY-001.blend'))
V=Path(os.getenv('XALO_MAY001_OUT',str(D))).resolve()
V.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=PRE,load_ui=False)
s=bpy.context.scene;c='MAY-001';p=c+'_v2_qa_';start=time.monotonic()
cam=s.camera
assert s.unit_settings.system=='METRIC'
orig={o.name:tuple(q for row in o.matrix_basis for q in row) for o in s.objects}
def nodes(m):
 n=m.node_tree.nodes;n.clear();l=m.node_tree.links
 def new(kind,name):
  q=n.new(kind);q.name=name;q.label=name;return q
 def link(a,b):l.new(a,b)
 coord=new('ShaderNodeTexCoord','Tọa độ thực')
 shape=new('ShaderNodeNewGeometry','Vị trí theo mét')
 out=new('ShaderNodeOutputMaterial','Vật liệu')
 bs=new('ShaderNodeBsdfPrincipled','Bề mặt')
 link(bs.outputs[0],out.inputs[0])
 def scale(v,a,name):
  q=new('ShaderNodeVectorMath',name);q.operation='MULTIPLY';q.inputs[1].default_value=a
  link(v,q.inputs[0]);return q.outputs[0]
 def noise(v,a,detail,name):
  q=new('ShaderNodeTexNoise',name);q.inputs['Scale'].default_value=a;q.inputs['Detail'].default_value=detail
  link(v,q.inputs['Vector']);return q.outputs['Fac']
 def ramp(v,stops,name):
  q=new('ShaderNodeValToRGB',name)
  for i,(x,co) in enumerate(stops):
   item=q.color_ramp.elements[i] if i<2 else q.color_ramp.elements.new(x)
   item.position=x;item.color=(*co,1)
  link(v,q.inputs[0]);return q.outputs['Color']
 def mathnode(op,a,b,name):
  q=new('ShaderNodeMath',name);q.operation=op
  for i,value in enumerate((a,b)):
   if isinstance(value,(float,int)):q.inputs[i].default_value=value
   else:link(value,q.inputs[i])
  return q.outputs[0]
 def split(v,axis,name):
  q=new('ShaderNodeSeparateXYZ',name);link(v,q.inputs[0]);return q.outputs[axis]
 def combine(x,y,z,name):
  q=new('ShaderNodeCombineXYZ',name)
  for i,v in enumerate((x,y,z)):
   if isinstance(v,(float,int)):q.inputs[i].default_value=v
   else:link(v,q.inputs[i])
  return q.outputs[0]
 def bump(v,dist,strength,name):
  q=new('ShaderNodeBump',name);q.inputs['Distance'].default_value=dist;q.inputs['Strength'].default_value=strength;link(v,q.inputs['Height']);link(q.outputs[0],bs.inputs['Normal'])
 return (bs,coord,shape,link,scale,noise,ramp,mathnode,split,combine,bump)
ms=next(m for m in bpy.data.materials if m.name==c+'_VL-004_son_cam')
bs,coord,g,L,scale,noise,ramp,ma,sp,co,bump=nodes(ms)
pos=g.outputs['Position']
a=noise(pos,11.7,3,'Bạc màu theo mảng')
f=noise(scale(pos,(.8,1.2,2.5),'Đốm bẩn theo chiều cao'),8.1,2.0,'Bụi đường')
lower=ma('MULTIPLY',ma('SUBTRACT',2.58,sp(pos,'Z','Độ cao thân'),'Khoảng tới mái'),.57,'Mức bụi thấp')
patina=ma('ADD',ma('MULTIPLY',a,.53,'Bạc màu'),ma('MULTIPLY',f,lower,'Dồn bụi ở thấp'),'Hỗn hợp patina')
L(ramp(patina,[(.25,(.44,.15,.064)),(.51,(.29,.090,.038)),(.70,(.163,.047,.022)),(.86,(.073,.045,.032))],'Sơn cam cũ, bụi và sát nền'),bs.inputs['Base Color'])
fine=noise(pos,152,2,'Hạt sơn nhỏ')
bump(fine,.00082,.21,'Nhám hạt sơn, không vân nhựa')
L(ramp(fine,[(.20,(.46,)*3),(.88,(.79,)*3)],'Độ nhám thay đổi'),bs.inputs['Roughness'])
bs.inputs['Metallic'].default_value=.14;bs.inputs['Coat Weight'].default_value=.05
mw=bpy.data.materials[c+'_go']
bs,coord,g,L,scale,noise,ramp,ma,sp,co,bump=nodes(mw)
pos=g.outputs['Position']; rand=coord.outputs['Object']
x=sp(pos,'X','Ngang thùng');y=sp(pos,'Y','Dọc thùng');z=sp(pos,'Z','Cao độ ván')
# Orientation switches per board: side/floor boards run along Y; cross beam across X.
# Main board grain uses Y elongated in world coordinates to avoid normalized tiny patterns.
vec=scale(pos,(9.5,.50,17.0),'Thớ kéo dài dọc xe')
b1=noise(vec,4.4,3.8,'Thớ gỗ sẫm sáng')
b2=noise(scale(pos,(5,.9,9),'Loang nước theo thớ'),3.0,2,'Ẩm và bạc nắng')
grain=ma('ADD',ma('MULTIPLY',b1,.67,'Thớ chính'),ma('MULTIPLY',b2,.33,'Vệt ẩm'),'Vệt gỗ tổng')
od=mw.node_tree.nodes.new('ShaderNodeObjectInfo')
grain=ma('ADD',grain,ma('MULTIPLY',od.outputs['Random'],.19,'Lệch sắc từng ván'),'Màu khác ván')
L(ramp(grain,[(.23,(.055,.025,.010)),(.48,(.159,.089,.043)),(.65,(.246,.164,.085)),(.88,(.37,.283,.171))],'Gỗ già màu bồ hóng'),bs.inputs['Base Color'])
L(ramp(b1,[(.22,(.48,)*3),(.78,(.81,)*3)],'Nhám xơ gỗ'),bs.inputs['Roughness'])
bump(b1,.0022,.30,'Vân nổi của xơ')
bs.inputs['Coat Weight'].default_value=0
# Exact saved model, with evidence sampled separately, keeping all base names/transforms.
ctrl=sorted([o for o in s.objects if o.type=='EMPTY' and o.name.startswith(c+'_v2_quay_banh_')],key=lambda o:o.name)
assert len(ctrl)==4
def z_min(o,dg):
 q=o.evaluated_get(dg)
 m=q.to_mesh(); z=min((q.matrix_world@v.co).z for v in m.vertices);q.to_mesh_clear();return z
wheel=[]
poses=(1,13,25,37,49,61,73,85,97)
for f in poses:
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 moves=[]
 for o in ctrl:
  ef=o.evaluated_get(dg);gai=[q for q in o.children if q.type=='MESH' and not q.hide_render and not q.hide_viewport]
  assert len(gai)>1
  az=min(z_min(q,dg) for q in gai)
  ex=(f-1)*math.tau/96; rot=ef.rotation_euler.x
  assert abs(rot-ex)<2e-6,(f,o.name,rot,ex)
  assert -.018 < az < .035,(f,o.name,az)
  moves.append({'object':o.name,'goc_rad':round(rot,6),'day_lop_m':round(az,6),'so_mesh':len(gai)})
 wheel.append({'frame':f,'banh':moves})
s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
meshes=[o for o in s.objects if o.type=='MESH' and not o.hide_render and not o.hide_viewport and o.name.startswith(c+'_')]
tri=0
for o in meshes:
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();tri+=len(m.loop_triangles);ev.to_mesh_clear()
assert tri<150000
assert all(tuple(q for row in bpy.data.objects[o].matrix_basis for q in row)==v for o,v in orig.items() if o!=cam.name)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.11
s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
cam.data.type='PERSP'
def aim(loc,at,lens):
 cam.location=loc;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
views=[
 ('preview.png',(6.4,-8.5,4.2),(0,.1,1.35),39),
 ('goc-02.png',(-6.4,-8.4,3.55),(0,.35,1.31),39),
 ('goc-03.png',(-6.2,6.1,3.9),(0,.5,1.34),42),
 ('goc-04.png',(.35,-9.5,2.9),(0,-1.1,1.28),48),
]
for j,(nm,loc,tgt,lens) in enumerate(views):
 t=time.monotonic();aim(loc,tgt,lens);s.cycles.samples=22
 s.render.filepath=str(V/nm);bpy.ops.render.render(write_still=True)
 print('MAY001_SUA_ANH',nm,round(time.monotonic()-t,2),flush=True)
aim(*views[0][1:]);s.render.filepath='//preview.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(V/'MAY-001.blend'),compress=True)
record={'ma':c,'cap':'V2','trang_thai':'Chờ QA độc lập','tam_giac_hien_thi_mesh_da_danh_gia':tri,'so_mesh':len(meshes),'nguon':'Xe gốc của dự án; lớp sơn và vân gỗ được tạo thủ tục trong Blender, không dùng asset tải ngoài.','giay_phep':'Thuộc chủ dự án; giữ giấy phép và tên nguồn ở V2 gốc.','script':'cong-cu/v2/may001_sua_qa.py','anh':[v[0] for v in views],'bang_banh':'kiem-banh-xe.json','note':'Chín mốc, 4 bộ điều khiển quay; các vật thể Boolean ẩn không tính dưới sàn. Không tự ghi Đạt.','giay':round(time.monotonic()-start,2)}
(V/'status.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
(V/'kiem-banh-xe.json').write_text(json.dumps({'truc_quay':'X','huong_goc_xe':'-Y','phuong_phap':'Đọc pose Blender đã đánh giá; đo bbox lưới con tại 9 mốc. Không kết luận kiểm va chạm toàn liên tục.','so_moc':len(wheel),'poses':wheel},ensure_ascii=False,indent=2)+'\n')
