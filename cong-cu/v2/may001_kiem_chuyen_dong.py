"""Chỉ dùng khi chủ dự án bật kiểm tra video riêng cho MAY-001.
48 ảnh mẫu, 12 FPS hiệu dụng, 4 giây. Không có cảnh phim, lời, nhạc hay người.
"""
import os,math,subprocess,tempfile,sys,json,time
from pathlib import Path
import bpy
from mathutils import Vector
if os.getenv('XALO_QA_CLIP_APPROVED')!='1':
 raise SystemExit('Chưa bật xác nhận đoạn kiểm 4 giây. Không xuất tệp.')
d=Path(sys.argv[-1]); inp=d/'MAY-001.blend'
bpy.ops.wm.open_mainfile(filepath=str(inp),load_ui=False)
s=bpy.context.scene;cam=s.camera;c='MAY-001'
truck=[bpy.data.objects[c+'_than'],bpy.data.objects[c+'_banh']]
# Wheel-arch/door cutters can be world roots in V2. Translate them with the cabin.
def ancestor_is_truck(o):
 while o.parent:
  o=o.parent
  if o in truck:return True
 return False
cutters={m.object for o in s.objects if ancestor_is_truck(o) for m in o.modifiers if m.type=='BOOLEAN' and m.object and not ancestor_is_truck(m.object)}
moving=truck+sorted(cutters,key=lambda o:o.name)
startpos=[o.location.copy() for o in moving]
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True
s.cycles.samples=7;s.cycles.adaptive_threshold=.15
s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=384;s.render.resolution_y=216;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.film_transparent=False
cam.data.type='PERSP';cam.data.lens=46
start=time.monotonic()
with tempfile.TemporaryDirectory(prefix='xalo-may001-48-',dir='/tmp') as path:
 for i in range(48):
  frame=1+2*i;s.frame_set(frame);ang=-2.0+math.tau*(i/48)
  step=.475*math.tau*(frame-1)/96
  for o,p in zip(moving,startpos):o.location=p+Vector((0,-step,0))
  tgt=Vector((0,.20-step,1.28))
  cam.location=tgt+Vector((math.cos(ang)*9.4,math.sin(ang)*9.4,2.17))
  cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=f'{path}/{i:04d}.png'
  bpy.ops.render.render(write_still=True)
  if i%8==0:print('MAY001_QA_CLIP',i+1,'/48',flush=True)
 dst=d/'turn.mp4'
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','12','-i',f'{path}/%04d.png','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)],check=True)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',str(dst)]))
 assert len(probe['streams'])==1 and abs(float(probe['format']['duration'])-4)<.01 and probe['streams'][0]['codec_name']=='h264' and probe['streams'][0]['nb_frames']=='48'
 subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(dst),'-f','null','-'],check=True)
 for i,name in [(0,'dau'),(24,'giua'),(47,'cuoi')]:
  (d/('kiem-turn-'+name+'.png')).write_bytes(Path(f'{path}/{i:04d}.png').read_bytes())
 report={'ma':c,'duration_s':4,'fps':12,'frames':48,'pixel':[384,216],'am_thanh':False,'boolean_helpers_follow_camion':len(cutters),'hoan_tat_decode':True,'khoang_cach_banh_theo_goc_quay_m':round(.475*math.tau*94/96,5),'muc_dich':'Chỉ quay quanh tài sản trên nền tĩnh, đồng thời kiểm bánh quay và thân dịch chuyển. Không phải cảnh phim.','giay_tong':round(time.monotonic()-start,1)}
 (d/'kiem-turn.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print('MAY001_QA_CLIP_OK',report,flush=True)
