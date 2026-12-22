"""VL-057 only: two camera-locked stills at distinct keyframed dimmer values (no video)."""
from pathlib import Path
import bpy, sys, json, time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_macro_v3 import ROOT,ASSETS
c='VL-057';d=ROOT/ASSETS[c]['dir']/'v3';p=d/(c+'.blend');status=d/'status.json'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
s=bpy.data.scenes[c+'_V3_KiemCanh20cm'];bpy.context.window.scene=s
rig=[m for m in bpy.data.materials if m.name in (c+'_vat_lieu',c+'_ban')];assert len(rig)==2
keyframes={1:.04,24:2.25,48:6.65}
for m in rig:
 sock=m.node_tree.nodes['V3_Cuong_do_den'].outputs[0]
 for f,x in keyframes.items():
  s.frame_set(f);sock.default_value=x;sock.keyframe_insert('default_value',frame=f)
 for fc in m.node_tree.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_start=1;s.frame_end=48;s.render.fps=24
def set_test_lights(test):
 for o in s.objects:
  if o.type=='LIGHT':
   mat=o.data
   if test:
    mat['V3_studio_ban_dau']=mat.energy
    mat.energy*=.22
   else:mat.energy=mat['V3_studio_ban_dau'];del mat['V3_studio_ban_dau']
 old=s.world.node_tree.nodes['Background'].inputs[1]
 if test:
  s['V3_kiem_anh_sang_ban_dau']=old.default_value;old.default_value*=.16
 else:old.default_value=s['V3_kiem_anh_sang_ban_dau'];del s['V3_kiem_anh_sang_ban_dau']
set_test_lights(True)
s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.samples=8;s.render.resolution_x=640;s.render.resolution_y=360
meas={}
for f,filename in [(1,'den_thap.png'),(48,'den_cao.png')]:
 s.frame_set(f);vals=[m.node_tree.nodes['V3_Cuong_do_den'].outputs[0].default_value for m in rig]
 assert all(abs(val-keyframes[f])<1e-5 for val in vals),vals
 s.render.filepath=str(d/filename);t=time.monotonic();bpy.ops.render.render(write_still=True)
 meas[filename]=dict(frame=f,gia_tri=keyframes[f],giay=round(time.monotonic()-t,3))
set_test_lights(False)
s.frame_set(24);s.render.filepath='//macro_20cm.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
rec=json.loads(status.read_text());rec['kiem_nut_den']={'cau_hinh':'Máy 20cm khóa nguyên, cùng nguồn đèn yếu cho cả hai ảnh để nhìn đèn thực sự phát sáng. Bản .blend lưu key điều chỉnh và mở ở frame 24 mặc định.', 'keyframes':keyframes,'cung_kelvin':2570.0,'anh':meas}
status.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
print('V3_LOOK_DIMMER',meas,flush=True)
