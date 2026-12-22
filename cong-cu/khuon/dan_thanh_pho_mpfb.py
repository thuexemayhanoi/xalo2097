"""MPFB2 + MakeHuman CC0; ba biến thể nhẹ cho dân nền V1, không mô phỏng người thật."""
from pathlib import Path
import bpy,sys,random,math,time,resource,tempfile,subprocess,shutil
from mathutils import Vector,Quaternion
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'nguon-co-san/nguoi-va-giong'))
import mpfblib as mp
def one(code,out):
    t=time.monotonic();out=Path(out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mp.enable()
    scene=bpy.context.scene;scene.unit_settings.system='METRIC'
    man=code.endswith('021');gender=1. if man else 0.
    rng=random.Random(2097+int(code[-3:]))
    clothes=('male_casualsuit02','male_casualsuit03','male_casualsuit04') if man else ('female_casualsuit01','female_casualsuit02','female_sportsuit01')
    hairs=('short01','short04','short03') if man else ('short04','ponytail01','short02')
    palette=[(.16,.21,.23),(.23,.12,.079),(.093,.17,.12)] if man else [(.21,.13,.088),(.093,.17,.18),(.24,.18,.12)]
    hh=[1.74,1.67,1.79] if man else [1.63,1.68,1.59]
    skin_colors=[(.31,.17,.10),(.40,.225,.148),(.25,.137,.080)]
    rigs=[]
    def material(name,c,rough):
        m=bpy.data.materials.new(code+'_'+name);m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
        return m
    for j in range(3):
        col=bpy.data.collections.new(code+'_ban_'+str(j+1));scene.collection.children.link(col)
        h=mp.make_person(code+'_base_'+str(j+1),gender=gender,age=(.37,.55,.63)[j],asian=.81+j*.05,weight=(.46,.56,.51)[j],height=.50,muscle=(.42,.63,.35)[j],hair=(hairs[j],),clothes=(clothes[j],'shoes04'),rig='default')
        assert any(clothes[j] in a for a in h['equipped']) and any(hairs[j] in a for a in h['equipped']),h['equipped']
        rig=h['rig'];rigs.append(rig);rig.name=code+'_rig_'+str(j+1)
        skin=material('da_'+str(j),skin_colors[j],.62)
        shirt=material('vai_'+str(j),palette[j],.85)
        shoe=material('giay_'+str(j),(.038,.046,.052),.79)
        hair=material('toc_'+str(j),((.033,.022,.013),(.057,.044,.031),(.024,.027,.026))[j],.60)
        for ob in [rig,*rig.children_recursive]:
            for old in list(ob.users_collection):old.objects.unlink(ob)
            col.objects.link(ob)
            nm=ob.name.lower()
            if ob.type=='MESH':
                if ob==h['mesh']: m=skin
                elif clothes[j] in nm:m=shirt
                elif 'shoes04' in nm:m=shoe
                elif hairs[j] in nm:
                    # Retain the alpha map with a solid colour; do not copy any clothing textures/logos.
                    m=None
                    for old in ob.data.materials:
                        if old and old.use_nodes:
                            n=old.node_tree.nodes.get('Principled BSDF')
                            if n:
                                for l in tuple(n.inputs['Base Color'].links):old.node_tree.links.remove(l)
                                n.inputs['Base Color'].default_value=hair.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value
                    if not ob.data.materials:m=hair
                else:m=None
                if m:
                    ob.data.materials.clear();ob.data.materials.append(m)
                for p in ob.data.polygons:p.use_smooth=True
                for modifier in ob.modifiers:
                    if modifier.type=='SUBSURF':modifier.levels=min(modifier.levels,1);modifier.render_levels=1
            if not ob.name.startswith(code):ob.name=code+'_'+ob.name
        for bone,axis in [('upperarm01.L',1),('upperarm01.R',-1)]:
            if bone in rig.pose.bones:
                b=rig.pose.bones[bone]
                b.rotation_mode='QUATERNION'
                local=b.matrix.to_quaternion().inverted()@Vector((0,1,0))
                b.rotation_quaternion=Quaternion(local,axis*math.radians(23+j*2))
        bpy.context.view_layer.update()
        meshes=[o for o in rig.children_recursive if o.type=='MESH' and not o.hide_render]
        def bounds():
            dg=bpy.context.evaluated_depsgraph_get()
            return [ob.matrix_world@Vector(co) for ob in meshes for co in ob.evaluated_get(dg).bound_box]
        pts=bounds();lo=min(p.z for p in pts);hi=max(p.z for p in pts)
        rig.scale=(hh[j]/(hi-lo),)*3
        bpy.context.view_layer.update()
        rig.location.z=-min(p.z for p in bounds())
        rig.rotation_euler.z=(j-1)*.12
        # Present on a shared stage in the preview, but center each root when saved separately.
        rig.location.x=(j-1)*.76
        col['chieu_cao_m']=hh[j];col['mo_ta']='Nhân vật nền, dùng theo từng collection'
    # Purge unused texture data from replacement clothing and preserve the remaining maps.
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    python=shutil.which("python") or shutil.which("python3")
    resize="""from PIL import Image
from pathlib import Path
import sys
p=Path(sys.argv[1]);im=Image.open(p)
im.thumbnail((384,384),Image.Resampling.LANCZOS)
if im.mode=="RGBA" and im.getextrema()[3] != (255,255): im.save(p,optimize=True)
else: im.convert("RGB").save(p,format="JPEG",quality=86,optimize=True)
"""
    with tempfile.TemporaryDirectory() as tmp:
        for tex in bpy.data.images:
            if tex.packed_file:
                p=Path(tmp,tex.name);p.write_bytes(tex.packed_file.data)
                subprocess.run([python,"-c",resize,str(p)],check=True)
                data=p.read_bytes();tex.pack(data=data,data_len=len(data))

    def aim(o,at):
        o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
    bpy.context.object.name=code+'_preview_floor';bpy.context.object.data.materials.append(material('nen',(.14,.16,.17),.85))
    world=bpy.data.worlds.new(code+'_world');world.use_nodes=True;scene.world=world
    world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.25,.26,1);world.node_tree.nodes['Background'].inputs[1].default_value=.35
    for i,(p,e,c) in enumerate([((-2,-3,4),360,(1,.87,.73)),((2,-2,3),180,(.66,.79,1)),((1,2,4),270,(1,.79,.56))]):
        l=bpy.data.lights.new(code+'_den_'+str(i),'AREA');l.energy=e;l.size=3;l.color=c;o=bpy.data.objects.new(l.name,l);scene.collection.objects.link(o);o.location=p;aim(o,(0,0,.9))
    d=bpy.data.cameras.new(code+'_lens');d.type='ORTHO';d.ortho_scale=3.53
    cam=bpy.data.objects.new(code+'_camera',d);scene.collection.objects.link(cam);scene.camera=cam
    cam.location=(.45,-6,2.5);aim(cam,(0,0,.85))
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.render.resolution_x=640;scene.render.resolution_y=360;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath='//preview.png'
    scene['note']='Ba collection mẫu, mỗi rig độc lập và có dịch X ±0.76 m để so dáng. Đặt Location X=0 khi dùng riêng.'
    bpy.context.preferences.filepaths.save_version=0
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
    bpy.ops.render.render(write_still=True)
    print('BENCHMARK',code,round(time.monotonic()-t,2),round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
if __name__=='__main__':
    one(*sys.argv[sys.argv.index('--')+1:])
