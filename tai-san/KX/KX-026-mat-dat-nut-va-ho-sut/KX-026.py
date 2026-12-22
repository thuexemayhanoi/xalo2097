"""Stylized animated asphalt failure for a fictional film. Procedural, CPU-only."""
import bpy,math,random,time,resource
from mathutils import Vector
from pathlib import Path
start=time.monotonic();rng=random.Random(2097026);D=Path(__file__).resolve().parent;c='KX-026'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.frame_start=1;s.frame_end=48;s.render.fps=24
def material(n,col,rough=.85):
    m=bpy.data.materials.new(c+'_'+n);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough
    return m
asphalt=material('nhua_duong',(.105,.114,.120));edge=material('canh_dat',(.19,.121,.076))
stripe=material('son_ke_cu',(.53,.46,.30));pit=material('vuc',(.025,.018,.015))
def block(n,xy,top,h,mat,side):
    x=sum(p[0] for p in xy)/len(xy); y=sum(p[1] for p in xy)/len(xy);N=len(xy)
    v=[(a-x,b-y,z) for z in (-h,0) for a,b in xy]
    f=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
    mesh=bpy.data.meshes.new(c+'_'+n);mesh.from_pydata(v,[],f);mesh.update();mesh.materials.append(mat);mesh.materials.append(side)
    for q in mesh.polygons:
        if q.index!=1:q.material_index=1
    o=bpy.data.objects.new(mesh.name,mesh);s.collection.objects.link(o);o.location=(x,y,top);return o
def rectangle(n,x0,x1,y0,y1,z,h,m):
    return block(n,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,h,m,m)
rectangle('day_ho',-6,6,-6,6,-1.45,.11,pit)
ys=[-4.6,-3.4,-2.5,-1.65,-.8,0,.8,1.65,2.45,3.4,4.6]
xs=[.3,-.17,.17,-.46,-.29,.25,.064,.64,.31,.59,.83]
for i,(y0,y1) in enumerate(zip(ys,ys[1:])):
    a,b=xs[i],xs[i+1]; span=.74*math.exp(-((i-5)/2.3)**2)+.12
    left=block('lech_trai_'+str(i),[(-4,y0),(a,y0),(b,y1),(-4,y1)],0,.31,asphalt,edge)
    right=block('mang_sut_'+str(i),[(a,y0),(3.7,y0),(3.7,y1),(b,y1)],0,.30,asphalt,edge)
    x0,z0=right.location.x,right.location.z
    first=5+i*3
    right.keyframe_insert('location',frame=1)
    right.keyframe_insert('location',frame=first)
    right.keyframe_insert('rotation_euler',frame=1)
    right.keyframe_insert('rotation_euler',frame=first)
    right.location.x=x0+span;right.location.z=z0-.65*span
    right.rotation_euler.y=-.28*span
    right.keyframe_insert('location',frame=min(48,first+12))
    right.keyframe_insert('rotation_euler',frame=min(48,first+12))
    interval=(y0+.13,min(y1-.08,y0+.61))
    if interval[1]>interval[0] and i%2==0:
        ln=rectangle('son_trai_'+str(i),-1.07,-.98,*interval,.006,.006,stripe)
        rn=rectangle('son_phai_'+str(i),1.35,1.45,*interval,.006,.006,stripe)
        pos=rn.matrix_world.translation.copy()
        s.frame_set(1);bpy.context.view_layer.update();pos=rn.location.copy();rn.parent=right
        rn.matrix_parent_inverse=right.matrix_world.inverted();rn.location=pos
for i in range(28):
    z=rng.uniform(.12,.65);y=rng.uniform(-1.6,1.7);x=rng.uniform(-.2,.48)
    f=14+int((y+1.6)*5)+rng.randint(0,7)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.02,.09),location=(x,y,-.1))
    o=bpy.context.object;o.name=c+'_manh_'+str(i);o.data.materials.append(edge);o.scale=(0,0,0);o.keyframe_insert('scale',frame=f-1)
    o.scale=(1,.66,.43);o.keyframe_insert('scale',frame=f+1);o.keyframe_insert('location',frame=f)
    o.location=(x+rng.uniform(-.40,.40),y+rng.uniform(-.3,.3),z);o.keyframe_insert('location',frame=f+5)
    o.location.z=-.95;o.keyframe_insert('location',frame=f+13);o.scale=(0,0,0);o.keyframe_insert('scale',frame=f+15)
d=bpy.data.materials.new(c+'_bui');d.use_nodes=True;nd=d.node_tree.nodes;lk=d.node_tree.links
nd.remove(nd.get('Principled BSDF'))
vol=nd.new('ShaderNodeVolumePrincipled');vol.inputs['Color'].default_value=(.54,.41,.27,1)
tex=nd.new('ShaderNodeTexCoord');dist=nd.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,.5);lk.new(tex.outputs['Generated'],dist.inputs[0])
den=nd.new('ShaderNodeMapRange');den.inputs['From Min'].default_value=.08;den.inputs['From Max'].default_value=.5;den.inputs['To Min'].default_value=1.6;den.inputs['To Max'].default_value=0;lk.new(dist.outputs['Value'],den.inputs[0]);lk.new(den.outputs[0],vol.inputs['Density'])
lk.new(vol.outputs['Volume'],nd.get('Material Output').inputs['Volume'])
for i in range(5):
    y=-1.5+i*.63;x=(0.1 if i%2 else -.19)
    o=rectangle('cum_bui_'+str(i),x-.37,x+.37,y-.43,y+.43,.67,1,d)
    f=17+i*3;o.scale=(.001,)*3;o.keyframe_insert('scale',frame=f)
    o.location.z=.23;o.keyframe_insert('location',frame=f)
    o.scale=(1.12,1.0,.8);o.location.z=.49;o.keyframe_insert('scale',frame=f+8);o.keyframe_insert('location',frame=f+8)
    o.scale=(.001,)*3;o.location.z=.71;o.keyframe_insert('scale',frame=min(48,f+23));o.keyframe_insert('location',frame=min(48,f+23))
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for i,(p,e,col) in enumerate([((-2.8,-4.8,5.5),1310,(.83,.90,1)),((3.8,4.2,3.5),840,(1,.68,.44))]):
    l=bpy.data.lights.new(c+'_den_'+str(i),'AREA');l.energy=e;l.size=4;l.color=col;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=p;aim(o,(0,0,0))
w=bpy.data.worlds.new(c+'_world');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs[1].default_value=.32
cd=bpy.data.cameras.new(c+'_lens');cd.type='ORTHO';cd.ortho_scale=7.2
cam=bpy.data.objects.new(c+'_cam',cd);s.collection.objects.link(cam);s.camera=cam
cam.location=(5,-7,7);aim(cam,(0,0,-.1))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.volume_step_rate=2
s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
s.frame_set(32);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/(c+'.blend')),compress=True)
bpy.ops.render.render(write_still=True)
print('BENCHMARK',round(time.monotonic()-start,2),round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
