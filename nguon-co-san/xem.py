"""python xem.py glb/ anh/   : nhập GLB vào Blender, chụp xem thử 640x360 nền xám, một bộ đèn chung"""
import bpy,sys,os,math,glob
from mathutils import Vector
src,out=sys.argv[-2:]; os.makedirs(out,exist_ok=True)
for f in sorted(glob.glob(src+"/*.glb")):
    n=os.path.basename(f)[:-4]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
    P=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=="MESH" for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length/2; flat=(hi-lo).z<.12*max((hi-lo).x,(hi-lo).y)
    cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera=cam; cam.data.lens=50; d=Vector((.62,-.78,.55 if flat else .36)).normalized(); cam.location=c+d*r*(2.3 if flat else 4.9 if (hi-lo).z>.75*max((hi-lo).x,(hi-lo).y) else 3.3); cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); cam.data.clip_end=r*20; cam.data.clip_start=r*.01
    for rot,e,col in(((.75,.1,.6),3.2,(1,.93,.82)),((1.1,0,-1.9),1.1,(.6,.75,1))):
        l=bpy.data.objects.new("l",bpy.data.lights.new("l","SUN")); l.data.energy=e; l.data.color=col; l.data.angle=.05; l.rotation_euler=rot; s.collection.objects.link(l)
    w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.23,.24,.25,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
    s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=12; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.resolution_x=640; s.render.resolution_y=360; s.view_settings.view_transform="AgX"; s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=88; s.render.filepath=os.path.abspath(f"{out}/{n}.jpg"); bpy.ops.render.render(write_still=True); print("ANH",n,[round(v,1) for v in (hi-lo)],flush=True)
