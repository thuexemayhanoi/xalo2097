import bpy, sys, math, time
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]); mode=args[1]; size=int(args[2]); out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
rig=bpy.data.objects['Khai_MPFBRig']
def target(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,p,power,color,sz):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=sz
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=xyz;target(o,p)
def camera(xyz,p,lens,f=0):
    d=bpy.data.cameras.new('Khai | camera');d.lens=lens
    o=bpy.data.objects.new(d.name,d); s.collection.objects.link(o); s.camera=o;o.location=xyz;target(o,p)
    if f:d.dof.use_dof=True;d.dof.focus_distance=(o.location-Vector(p)).length;d.dof.aperture_fstop=f
def floor():
    bpy.ops.mesh.primitive_plane_add(size=200)
    o=bpy.context.object;o.name='Photo stage'
    a=bpy.data.materials.new('Charcoal grey floor');a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.032,.041,.044,1);p.inputs['Roughness'].default_value=.81
    o.data.materials.append(a);o.location.z=-.013
    # Cyclorama with a matte, curved transition; no hard horizon behind the subject.
    vs=[];fs=[]
    yz=[(2+2*math.sin(j*math.pi/48),2-2*math.cos(j*math.pi/48)-.012) for j in range(25)]
    yz.extend([(4,3),(4,8)])
    for y,z in yz:vs.extend(((-60,y,z),(60,y,z)))
    for j in range(len(yz)-1):fs.append((2*j,2*j+1,2*j+3,2*j+2))
    me=bpy.data.meshes.new('Cove');me.from_pydata(vs,[],fs);me.materials.append(a)
    for p in me.polygons:p.use_smooth=True
    backdrop=bpy.data.objects.new('Cove',me);s.collection.objects.link(backdrop)
def append(path,name,skip):
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):dst.scenes=src.scenes[:1]
    src=dst.scenes[0];coll=bpy.data.collections.new(name);s.collection.children.link(coll)
    keep=[o for o in src.objects if o.type not in {'CAMERA','LIGHT'} and not any(w in o.name.lower() for w in skip)]
    for o in keep:coll.objects.link(o)
    return keep
def move_roots(objs,off):
    for o in objs:
        if o.parent not in objs:o.location+=Vector(off)
if mode=='gara':
    append(out.parent/'gara.blend','CANH-001 existing garage',())
    car=append(out.parent/'trau.blend','MAY-001 existing truck',('ground','stage','floor','san','plane','nen'))
    move_roots(car,(1.4,2.3,0))
    rig.location=(-1.24,-1.28,0);rig.rotation_euler.z=-.22
    ctarget=(.28,.48,1.49)
    camera((-4.05,-7.68,2.31),ctarget,37)
    light('Gara • cửa mở',(-2.65,-5.6,4.0),ctarget,1250,(.83,.91,1),3.4)
    light('Gara • đèn bảo trì',(4.6,1.7,3.8),(.8,0,1.2),720,(1,.63,.32),3.0)
    light('Gara • dải huỳnh quang',(1.0,5.3,3.9),(.8,1.0,1),450,(.53,.73,1),3.0)
    light('Gara • phản xạ mặt',(-3.0,-3.1,2.5),(-.95,-.7,1.6),72,(1,.85,.69),1.5)
else:
    floor()
    if mode=='can-mat':
        p=(.0,-.10,1.678)
        camera((.32,-1.64,1.71),p,96,7.1)
        light('Key • phản cửa xưởng',(-.64,-.88,2.07),p,19,(1,.87,.74),.68)
        light('Fill • ánh trời',(.91,-.56,1.88),p,9,(.60,.78,1),.54)
        light('Rim • đèn kiểm máy',(.42,.45,1.99),p,9,(1,.73,.48),.35)
    else:
        p=(0,-.06,.91)
        camera((1.12,-4.65,1.28),p,44,7.1)
        light('Key • panel lớn',(-2,-2.4,3.1),p,250,(1,.85,.71),2.4)
        light('Fill • ánh trời',(2.55,-1.65,2.1),p,130,(.62,.79,1),2.9)
        light('Rim • garage',(.9,1.5,2.8),p,310,(1,.61,.28),1.4)
s.world=bpy.data.worlds.new('Industrial blue ambience');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.18,.24,.29,1);bg.inputs[1].default_value=.29 if mode=='gara' else .19
if mode!='gara':
    nodes=s.world.node_tree.nodes; links=s.world.node_tree.links
    lp=nodes.new('ShaderNodeLightPath');back=nodes.new('ShaderNodeBackground');back.inputs[0].default_value=(.024,.035,.042,1);back.inputs[1].default_value=1
    mix=nodes.new('ShaderNodeMixShader');links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);links.new(bg.outputs[0],mix.inputs[1]);links.new(back.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],nodes.get('World Output').inputs['Surface'])
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=(18 if mode=='gara' else 35) if size>=1920 else 12;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.055
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.render.threads_mode='FIXED';s.render.threads=4
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x=size;s.render.resolution_y=size*9//16;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.render.filepath=str(out/(mode+('.jpg' if size>=1920 else '-proof.jpg')))
t=time.monotonic();bpy.ops.render.render(write_still=True)
print('RENDER_SEC',mode,round(time.monotonic()-t,2))
