"""Pa lăng xích làm đạo cụ dàn cảnh, không phải thiết kế chịu tải."""
from pathlib import Path
from math import pi,sin,cos
from mathutils import Vector
import bpy, time, resource
start=time.monotonic()
out=Path(__file__).resolve().parent
code='DAOCU-019'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC'
def mat(n,c,rough,metal):
    m=bpy.data.materials.new(code+'_'+n);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
orange=mat('son_cam_cu',(.51,.155,.045),.52,.47)
steel=mat('thep_mat',(.29,.30,.29),.35,.82)
black=mat('dau_mo',(.058,.045,.032),.47,.71)
rust=mat('xich_gi_mo',(.15,.078,.035),.61,.63)
def finish(n,m):
    o=bpy.context.object;o.name=code+'_'+n;o.data.materials.append(m)
    return o
def cylinder(n,xyz,r,h,m,axis='Y'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=xyz)
    o=finish(n,m)
    if axis=='Y':o.rotation_euler.x=pi/2
    b=o.modifiers.new('Mep mon','BEVEL');b.width=.0025;b.segments=3
    o.modifiers.new('Mat dung','WEIGHTED_NORMAL')
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
def path(n,coords,width,m,loop=False):
    c=bpy.data.curves.new(code+'_'+n,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=width;c.bevel_resolution=3;c.use_fill_caps=True
    b=c.splines.new('POLY');b.points.add(len(coords)-1)
    for p,co in zip(b.points,coords):p.co=(*co,1)
    b.use_cyclic_u=loop
    o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);c.materials.append(m);return o
cylinder('than_cam',(0,0,.51),.107,.116,orange)
cylinder('mep_vien',(0,-.060,.51),.099,.012,steel)
cylinder('nop_son',(0,-.070,.51),.089,.019,orange)
cylinder('truc_kin',(0,-.082,.51),.028,.009,black)
for i in range(6):
    a=2*pi*i/6
    x,z=.075*cos(a),.51+.075*sin(a)
    cylinder('dinh_tan',(x,-.083,z),.008,.008,steel)
    path('son_bong',[(x+.005,-.087,z-.015),(x+.017,-.087,z-.018),(x+.01,-.087,z-.013)],.0019,steel)
def hook(n,x,y,z,mirror):
    coords=[(x,y,z+.047),(x,y,z+.031)]
    coords += [(x+mirror*(.028+.028*cos(a)),y,z+.028*sin(a)) for a in [pi+i*3.98/28 for i in range(29)]]
    path(n,coords,.0093,steel)
    end=coords[-1]
    path(n+'_luoi_chan',[(x,y-.004,z+.025),(end[0],y-.004,end[2])],.0035,black)
hook('moc_treo',-.010,0,.642,-1)
def link(n,x,y,z,alternate):
    coords=[]
    for i in range(28):
        a=2*pi*i/28
        coords.append((x+(0 if alternate else .010*cos(a)),y+(.010*cos(a) if alternate else 0),z+.018*sin(a)))
    path(n,coords,.0031,rust if n.endswith('1') else steel,True)
for k,z in enumerate([.405-.024*i for i in range(13)]):
    link('xich_tai_'+str(k),-.035,0,z,k%2)
link('xich_noi',-.035,0,.094,True)
for i in range(4):
    a=.75+i*.16
    path('vet_mo',[(.027*cos(a),-.088,.51+.027*sin(a)),(.038*cos(a+.15),-.088,.498+.025*sin(a)),(.042*cos(a+.18),-.088,.483+.024*sin(a))],.0014,black)
hook('moc_day',-.035,0,.039,1)
for side in (0,1):
    for k,z in enumerate([.436-.024*i for i in range(11)]):
        link('xich_keo_'+str(side)+'_'+str(k),.064+.035*side,.023,z,k%2)
for k in range(4):
    t=pi+k*pi/3
    link('xich_vong_'+str(k),.0815+.018*cos(t),.023,.19+.025*sin(t),k%2)
# Preview under floor and light. Geometry is open for reuse; nothing is load-rated.
ground=mat('nen_xam',(.13,.145,.15),.8,0)
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.013));finish('stage',ground)
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for i,(p,e,c,sz) in enumerate([((-.55,-.65,1.1),37,(1,.82,.65),.58),((.55,-.37,.83),17,(.64,.78,1),.60),((.19,.39,.93),39,(.93,.94,1),.40)]):
    l=bpy.data.lights.new(code+'_den_'+str(i),'AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=p;aim(o,(0,0,.42))
w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;s.world=w
w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.17,.18,1)
w.node_tree.nodes['Background'].inputs[1].default_value=.50
o=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(o);s.camera=o
o.location=(.72,-2.2,1.12);aim(o,(.014,0,.348));o.data.type='ORTHO';o.data.ortho_scale=1.47
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False
s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
bpy.ops.render.render(write_still=True)
print('BENCHMARK',round(time.monotonic()-start,2),round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
