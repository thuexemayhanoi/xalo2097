"""Chụp chân dung từ .blend nhân vật V2 (nền trong). blender -b -P chup_nhan_vat.py -- <file.blend> <tiền tố vật> <ảnh ra> <góc quay> <độ cười>. Ảnh DAOCU-122 dùng: NGUOI-021_2_ 10 .75; NGUOI-022_2_ -12 .85; 001 3 .7"""
import bpy,sys,math
from mathutils import Vector
f,tien,ra,quay,cuoi=sys.argv[sys.argv.index('--')+1:]; quay=float(quay); cuoi=float(cuoi)
bpy.ops.wm.open_mainfile(filepath=f); sc=bpy.context.scene; sc.frame_set(1)
def cua(o): return o.name.startswith(tien) if tien!='001' else (o.name.startswith(('NGUOI-001','Gathered','Tucked','Khai')) or not o.name.startswith('NG_'))
rig=next(o for o in sc.objects if o.type=='ARMATURE' and ((tien!='001' and o.name.endswith('rig_'+tien[-2])) or tien=='001'))
for o in list(sc.objects):
    if o.type=='LIGHT' or o.name.startswith('NG_nen'): bpy.data.objects.remove(o); continue
    if tien!='001' and o.type in('MESH','CURVES') and not o.name.startswith(tien): o.hide_render=True
kh=set()
for o in sc.objects:
    if o.type=='MESH' and o.data.shape_keys:
        o.data.shape_keys.animation_data_clear()
        for k in o.data.shape_keys.key_blocks:
            kh.add(k.name)
            v={'bc_mouth-corner-puller':cuoi,'bc_eye-left-slit':.16*cuoi/.6,'bc_eye-right-slit':.16*cuoi/.6,'bc_mouth-elevation':.0,'bc_eyebrows-left-up':.14,'bc_eyebrows-right-up':.14}.get(k.name)
            if v is not None:
                try: k.driver_remove('value')
                except Exception: pass
                k.value=v
print('KHOA',len(kh),sorted(x for x in kh if 'mile' in x)[:6])
if rig.animation_data: pass
bpy.context.view_layer.update(); hb=next(b for b in rig.pose.bones if b.name.lower()=='head'); H=rig.matrix_world@hb.head; T=rig.matrix_world@hb.tail
c=bpy.data.cameras.new('c'); c.lens=150; q=bpy.data.objects.new('c',c); sc.collection.objects.link(q); a=math.radians(quay); d=3.1; t=H+Vector((0,0,-.045)); q.location=t+Vector((math.sin(a)*d,-math.cos(a)*d,.06)); q.rotation_euler=(t-q.location).to_track_quat('-Z','Y').to_euler(); sc.camera=q
def den(p,e,s,col):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=col; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=t+Vector(p); o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
den((-1.6,-2.2,1.3),95,1.0,(1,.94,.84)); den((2.2,-2.0,.4),30,1.8,(.9,.95,1)); den((.8,1.8,1.6),55,.8,(1,.95,.88))
r=sc.render; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_adaptive_sampling=True; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; r.film_transparent=True; r.resolution_x,r.resolution_y,r.resolution_percentage=440,540,100; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.filepath=ra; sc.view_settings.exposure=.25; sc.use_nodes=False
bpy.ops.render.render(write_still=True); print('CHUP',ra,tuple(round(x,2) for x in H))
