"""XALO2097: Bạch Giáp fictional skyline hull and underside set. No functional equipment."""
import bpy, math, random, time, resource
from pathlib import Path
from mathutils import Vector

t=time.monotonic()
rng=random.Random(2097076)
out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='METERS'
code='MAY-076'
def collection(name):
    c=bpy.data.collections.new(code+'_'+name)
    s.collection.children.link(c)
    return c
wide=collection('tau_3000m')
near=collection('canh_gam_30m')
studio=collection('preview')
def material(name,color,metal,rough,glow=0):
    m=bpy.data.materials.new(code+'_'+name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    n=m.node_tree.nodes['Principled BSDF']
    n.inputs['Base Color'].default_value=(*color,1)
    n.inputs['Metallic'].default_value=metal
    n.inputs['Roughness'].default_value=rough
    if glow:
        n.inputs['Emission Color'].default_value=(*color,1)
        n.inputs['Emission Strength'].default_value=glow
    return m
white=material('su_trang',(.61,.66,.69),.31,.47)
cold=material('tam_xam_lanh',(.27,.32,.36),.54,.48)
dark=material('khe_dem',(.039,.061,.086),.52,.58)
blue=material('khe_xanh',(.05,.42,.79),.36,.52,2.2)
def piece(c,name,v,f,m):
    n=code+'_'+name
    me=bpy.data.meshes.new(n)
    me.from_pydata(v,[],f);me.update();me.materials.append(m)
    ob=bpy.data.objects.new(n,me)
    c.objects.link(ob);return ob
def prism(c,name,xy,z0,z1,m):
    n=len(xy)
    v=[(x,y,z) for z in (z0,z1) for x,y in xy]
    f=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    f.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    return piece(c,name,v,f,m)
def strip(c,name,x,y,w,l,z0,z1,m):
    return prism(c,name,[(x-w/2,y-l/2),(x+w/2,y-l/2),(x+w/2,y+l/2),(x-w/2,y+l/2)],z0,z1,m)
def body(c):
    # Closed stepped hull; all geometry is decorative.
    poly=[(-100,-1500),(100,-1500),(395,-1010),(450,-630),(695,-280),
          (710,705),(540,1230),(255,1450),(-255,1450),(-540,1230),
          (-710,705),(-695,-280),(-450,-630),(-395,-1010)]
    rings=[(0,.65,.90),(42,.85,.98),(105,1,1),(182,.84,.96),(252,.48,.81)]
    v=[(x*wx,y*wy,z) for z,wx,wy in rings for x,y in poly]
    n=len(poly);f=[tuple(reversed(range(n)))]
    f += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    f += [tuple(range((len(rings)-1)*n,len(rings)*n))]
    hull=piece(c,'vo',v,f,white)
    bevel=hull.modifiers.new('Mep vo duc', 'BEVEL')
    bevel.width=11;bevel.segments=3
    for face in hull.data.polygons: face.use_smooth=True
    hull.modifiers.new('Phan xa theo tam vo', 'WEIGHTED_NORMAL')
    # A thin nose tip completes the exact 3 km silhouette.
    prism(c,'mui',[(-100,-1500),(100,-1500),(178,-1325),(-178,-1325)],103,136,white)
    strip(c,'duoi',0,1450,240,100,105,138,white)
    prism(c,'song_bung',[(-34,-1080),(34,-1080),(78,-660),(95,829),(53,1200),(-53,1200),(-95,829),(-78,-660)], -22,8,cold)
    for sign in (-1,1):
        for ix in range(5):
            y=-385+ix*210
            p=[(sign*286,y-88),(sign*399,y-70),(sign*421,y+74),(sign*304,y+96)]
            tile=prism(c,f'mang_bung_{sign}_{ix}',p,-5,4,white if ix%3 else cold)
            bevel=tile.modifiers.new('Vien tam', 'BEVEL');bevel.width=2;bevel.segments=2
        for ix in range(9):
            y=-627+ix*159
            x=sign*(176+74*(1-abs(y)/1000))
            strip(c,f'khe_bung_{sign}_{ix}',x,y,33,110,0,9,dark)
            strip(c,f'den_bung_{sign}_{ix}',x,y,8,91,-.8,3,blue)
        for ix in range(7):
            y=-310+ix*167
            x=sign*(440+rng.uniform(-12,12))
            p=[(x-sign*67,y-61),(x+sign*68,y-38),(x+sign*68,y+48),(x-sign*67,y+68)]
            prism(c,f'tam_xep_{sign}_{ix}',p,46,62,cold if ix%3==0 else white)
body(wide)
for j in range(6):
    x=(j-2.5)*4.9
    strip(near,'gam_panel_'+str(j),x,0,4.72,20,2,2.52,white if j%2==0 else cold)
    strip(near,'gam_khe_'+str(j),x,0,.19,8,1.99,2.09,blue)
strip(near,'gam_canh_bao',0,0,1.3,20,0,1.8,dark)
near.hide_render=True;near.hide_viewport=True
world=bpy.data.worlds.new(code+'_khong_khi')
world.use_nodes=True;s.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.095,.14,.19,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.53
d=bpy.data.lights.new(code+'_sun','SUN');d.energy=2.9;d.color=(1,.89,.71);d.angle=.22
sun=bpy.data.objects.new(d.name,d);studio.objects.link(sun);sun.rotation_euler=(1.88,-.49,-.63)
d=bpy.data.lights.new(code+'_bounce','SUN');d.energy=.62;d.color=(.49,.72,1)
l=bpy.data.objects.new(d.name,d);studio.objects.link(l);l.rotation_euler=(2.85,.43,.82)
d=bpy.data.cameras.new(code+'_lens');d.type='ORTHO';d.ortho_scale=3240;d.clip_end=14000
cam=bpy.data.objects.new(code+'_camera',d);studio.objects.link(cam);s.camera=cam
cam.location=(3450,-4100,-2150)
cam.rotation_euler=(Vector((0,25,52))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36
s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
s['asset_note']='Tàu mẹ hư cấu; bật riêng collection canh_gam_30m khi dùng phần bụng gần'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
bpy.ops.render.render(write_still=True)
print('BENCHMARK',round(time.monotonic()-t,2),round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
