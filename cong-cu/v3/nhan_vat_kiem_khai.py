"""Technical validation of the NGUOI-001 V3 blend; no independent score."""
from collections import Counter
from pathlib import Path
import bpy, json
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
D=next((R/'tai-san/NGUOI').glob('NGUOI-001-*'));O=D/'v3'
def snapshot():
 out={}
 for o in bpy.context.scene.objects:
  if o.type=='ARMATURE' and o.name.startswith('NGUOI-001_v2_'):
   out[o.name]={b.name:[list(b.head_local),list(b.tail_local),b.parent.name if b.parent else None] for b in o.data.bones}
 return out
def openv(ver):
 bpy.ops.wm.open_mainfile(filepath=str(D/ver/'NGUOI-001.blend'),load_ui=False)
openv('v2');existing=snapshot();old_name=set(bpy.context.scene.objects.keys())
openv('v3');assert snapshot()==existing
scene=bpy.context.scene
assert scene.unit_settings.system=='METRIC'
assert old_name.issubset(scene.objects.keys())
heads=[]
for o in scene.objects:
 if o.type=='MESH' and 'v3_' in o.name and o.name.endswith('_mat_dieu_khac'):
  edges=Counter(tuple(sorted((a,b))) for p in o.data.polygons for a,b in zip(p.vertices,list(p.vertices)[1:]+list(p.vertices)[:1]))
  assert edges and all(v==2 for v in edges.values()),o.name
  assert o.parent_type=='BONE' and o.parent_bone=='dau'
  o.data.calc_loop_triangles()
  heads.append(dict(object=o.name,watertight=True,triangles=len(o.data.loop_triangles)))
assert len(heads)==4
assert len(bpy.data.libraries)==0
# Verify face controls affect the evaluated mesh/curve objects in the delivered .blend.
rig=bpy.data.objects['NGUOI-001_v2_Rig1']
ctrl=bpy.data.objects['NGUOI-001_v2_Mat_1']
ids=['NGUOI-001_v3_1_mieng','NGUOI-001_v3_1_chan_may_T','NGUOI-001_v3_1_mat_trangT']
targets=[bpy.data.objects[n] for n in ids]
def evaluated():
 bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
 return [list(o.evaluated_get(dep).scale)+list(o.evaluated_get(dep).location) for o in targets]
base=evaluated()
for k,v in [('Mo_mieng',.75),('Nang_may',.71),('Chop',.87)]:ctrl[k]=v
ctrl.update_tag()
other=evaluated();assert all(any(abs(x-y)>1e-5 for x,y in zip(a,b)) for a,b in zip(base,other)),(base,other)
payload=dict(ma='NGUOI-001',cap='V3',bpy=bpy.app.version_string,he_4_rig_giu_nguyen=list(existing),ten_object_cu_giu_nguyen=len(old_name),heads=heads,du_lieu_ngoai=0,controls_checked=['Mo_mieng','Nang_may','Chop'],khong_quy_doi_thanh_diem='Chỉ kiểm kỹ thuật bằng cách mở lại .blend và đo; không phải QA độc lập.')
(O/'kiem-ky-thuat.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
print('V3_KHAI_TECH',payload)
