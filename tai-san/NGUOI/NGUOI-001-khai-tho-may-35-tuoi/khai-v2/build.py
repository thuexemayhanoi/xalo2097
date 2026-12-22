"""Original NGUOI-001 from MPFB2; no reference to the old character."""
import argparse, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from math import sin, cos, pi
args=argparse.ArgumentParser()
args.add_argument('--repo',type=Path,required=True)
args.add_argument('--out',type=Path,required=True)
ns=args.parse_args(sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(ns.repo/'nguon-co-san/nguoi-va-giong'))
import mpfblib as m
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
m.enable()
h=m.make_person('NGUOI-001 Khải', gender=1., age=.53, asian=.91,weight=.56,height=.58,muscle=.71, hair=('short04',), clothes=('male_worksuit01','shoes04'),skin=('middleage_asian_male',),rig='default')
body,rig=h['mesh'],h['rig']
rig.name='Khai_MPFBRig'
assert len(body.data.vertices)==19158
assert all(f'finger{i}-1.{side}' in rig.pose.bones for side in 'LR' for i in range(1,6))
assert any('worksuit' in c.lower() for c in h['equipped']),h
def mat(name,c,r=.6):
    a=bpy.data.materials.new(name); a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r
    return a
def noise_bump(a,scale,strength,distance):
    n=a.node_tree.nodes; l=a.node_tree.links; p=n.get('Principled BSDF')
    c=n.new('ShaderNodeTexCoord'); f=n.new('ShaderNodeTexNoise')
    l.new(c.outputs['Object'],f.inputs['Vector'])
    f.inputs['Scale'].default_value=scale
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=distance
    if p.inputs['Normal'].is_linked:l.new(p.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
    l.new(f.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    return f,c
def set_rough(ob,r):
    for sl in ob.material_slots:
        if sl.material and sl.material.use_nodes:
            p=next((n for n in sl.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if p: p.inputs['Roughness'].default_value=r
for ob in rig.children_recursive:
    nm=ob.name.lower()
    if 'worksuit' in nm:
        suit=ob
        m.tint(ob,(.39,.41,.29),.85)
        for sl in ob.material_slots:
            if sl.material and sl.material.use_nodes:noise_bump(sl.material,650,.17,.0007)
    if 'short04' in nm:
        haircut=ob
        for sl in ob.material_slots:
            if not sl.material or not sl.material.use_nodes:continue
            tr=sl.material.node_tree
            sh=next((n for n in tr.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if sh is None:continue
            for lk in list(sh.inputs['Base Color'].links):tr.links.remove(lk)
            sh.inputs['Base Color'].default_value=(.018,.012,.009,1)
            sh.inputs['Roughness'].default_value=.77
            sh.inputs['Specular IOR Level'].default_value=.24
            noise_bump(sl.material,510,.14,.00045)
    if 'shoe' in nm: set_rough(ob,.71)
set_rough(body,.63)
# Oil absorbed in the skin only across the dorsal hand, fingers and distal wrists.
# A rest-space color attribute travels with the rig.
attr=body.data.attributes.new(name='Khai_oil_mask',type='FLOAT',domain='POINT')
rng=random.Random(2097)
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co
    dominant=1 if x>0 else .76
    vmask=max(0.,min(1.,(abs(x)-.425)/.065))
    vmask*=max(0.,min(1.,(-y-.153)/.065))
    vmask*=.42+.21*sin(71*y+38*z)+.19*cos(96*x-53*z)
    attr.data[i].value=max(0.,min(1.,1.95*vmask*dominant))
beard=body.data.attributes.new(name='Khai_stubble',type='FLOAT',domain='POINT')
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co
    chin=max(0.,1.-((z-1.522)/.104)**2)
    fwd=max(0.,min(1.,(-y-.047)/.092))
    beard.data[i].value=.46*chin*fwd if z<1.605 else 0.
for sl in body.material_slots:
    if not sl.material or not sl.material.use_nodes:continue
    n=sl.material.node_tree.nodes;l=sl.material.node_tree.links
    p=next((k for k in n if k.type=='BSDF_PRINCIPLED'),None)
    if not p:continue
    fac=n.new('ShaderNodeAttribute');fac.attribute_name=attr.name
    nz,tc=noise_bump(sl.material,970,.08,.00020)
    mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY'
    l.new(fac.outputs['Fac'],mult.inputs[0]);l.new(nz.outputs['Fac'],mult.inputs[1])
    mix=n.new('ShaderNodeMixRGB');l.new(mult.outputs[0],mix.inputs[0])
    old=p.inputs['Base Color']
    if old.is_linked:l.new(old.links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=old.default_value
    previous=mix.inputs[1].links[0].from_socket if mix.inputs[1].is_linked else None
    skin_grade=n.new('ShaderNodeMixRGB');skin_grade.blend_type='MULTIPLY';skin_grade.inputs[0].default_value=.70
    if previous:l.new(previous,skin_grade.inputs[1])
    else:skin_grade.inputs[1].default_value=mix.inputs[1].default_value
    skin_grade.inputs[2].default_value=(.56,.45,.35,1)
    if sl.material.name.endswith(('.body','.ears')):
        st=n.new('ShaderNodeAttribute');st.attribute_name=beard.name
        gray=n.new('ShaderNodeMixRGB');l.new(st.outputs['Fac'],gray.inputs[0]);l.new(skin_grade.outputs[0],gray.inputs[1]);gray.inputs[2].default_value=(.045,.030,.021,1);l.new(gray.outputs[0],mix.inputs[1])
    else:l.new(skin_grade.outputs[0],mix.inputs[1])
    if sl.material.name.endswith('.lips'):p.inputs['Roughness'].default_value=.65
    mix.inputs[2].default_value=(.031,.021,.013,1)
    l.new(mix.outputs[0],old)

# Pose with stable footing and different arm silhouettes. Rotate each bone around
# a world-space axis converted to its own rest-local frame.
def rotate(name,axis,degrees):
    b=rig.pose.bones[name]; b.rotation_mode='QUATERNION'
    a=b.bone.matrix_local.to_quaternion().inverted()@Vector(axis)
    b.rotation_quaternion=Quaternion(a,math.radians(degrees))
for side,sign in [('L',1),('R',-1)]:
    rotate('upperarm01.'+side,(0,1,0),sign*37)
    rotate('lowerarm01.'+side,(1,0,0),8 if side=='L' else -8)
    rotate('wrist.'+side,(0,0,1),-sign*9)
    for i in range(2,6):
        rotate(f'finger{i}-2.{side}',(1,0,0),7+2*i+(3 if side=='L' else 0))
rotate('spine01',(0,0,1),-4)
rotate('head',(0,0,1),11)
for side in 'LR': rotate('eye.'+side,(0,0,1),3)
rotate('neck03',(0,1,0),-2.8)
rotate('oculi01.L',(0,1,0),-4.7)
rotate('oris03.L',(0,1,0),-3)
bpy.context.view_layer.update()
def surf(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg)
    return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[p.vertices[:] for p in e.data.polygons])
def surface_object(name,vs,fs,material):
    d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o);d.materials.append(material)
    for f in d.polygons:f.use_smooth=True
    return o
def curve(name,vs,material,rad):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=2
    ss=d.splines.new('POLY');ss.points.add(len(vs)-1)
    for i,v in enumerate(vs): ss.points[i].co=(*v,1)
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(material)
    return o
def bind(o,bone):
    bpy.context.view_layer.update()
    M=o.matrix_world.copy()
    o.parent=rig;o.parent_type='BONE';o.parent_bone=bone
    o.matrix_world=M
patchmat=mat('Olive cotton repair canvas',(.132,.166,.118),.90)
rustmat=mat('Burnt khaki mending cloth',(.255,.137,.069),.86)
thread=mat('Sand coloured repair stitching',(.32,.226,.12),.88)
scarf=mat('Scarf • faded brick dyed cotton',(.20,.058,.027),.87)
for a in (patchmat,rustmat,scarf):noise_bump(a,620,.22,.00075)
bvh=surf(suit)
def project(x,z,offset):
    co,n,_,_=bvh.ray_cast(Vector((x,-.70,z)),Vector((0,1,0)))
    if co is None:raise RuntimeError(f'Patch ray missed: {x} {z}')
    return co+n*offset
def repair(name,cx,cz,w,h,a,angle,bone):
    f=lambda u,v,o:project(cx+u*cos(angle)-v*sin(angle),cz+u*sin(angle)+v*cos(angle),o)
    n=8
    vs=[f(w*(i/n-.5),h*(j/n-.5),.0021) for j in range(n+1) for i in range(n+1)]
    fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    ob=surface_object(name,vs,fs,a);sol=ob.modifiers.new('Canvas thickness','SOLIDIFY');sol.thickness=.0007
    bind(ob,bone)
    for side in (-1,1):
        for i in range(9):
            u=w*(i/10-.41); t=h*.42*side
            bind(curve(name+' stitches',[f(u,t,.003),f(u+.005,t+.001,.004),f(u+.009,t,.003)],thread,.00060),bone)
repair('Patched chest pocket',-.093,1.245,.104,.074,patchmat,-.09,'spine01')
repair('Second mending patch',.071,1.106,.067,.053,rustmat,.15,'spine01')
# Gathered asymmetric scarf. The fabric is a thin pleated tube with a tucked tail.
rows,cols=10,72
vs=[]; fs=[]
for j in range(rows+1):
    v=j/rows
    for i in range(cols):
        ang=2*pi*i/cols
        fold=.0035*sin(3*ang+v*9)+.0022*sin(7*ang-v*13)
        vs.append(((.102-.026*v+fold)*cos(ang),-.028+(.105-.033*v+fold)*sin(ang),
                   1.415+.070*v+.013*cos(ang-1)+.006*cos(2*ang+5*v)))
for j in range(rows):
    for i in range(cols):fs.append((j*cols+i,j*cols+(i+1)%cols,(j+1)*cols+(i+1)%cols,(j+1)*cols+i))
ob=surface_object('Gathered neck scarf',vs,fs,scarf);mod=ob.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.002;bind(ob,'neck01')
vs=[];fs=[]
for j in range(16):
    v=j/15
    for i in range(9):
        u=i/8-.5
        vs.append((-.043+.063*v+u*(.064-.011*v),-.111-.044*v+.009*sin(u*9+4*v),1.452-.112*v+.006*cos(5*u+v)))
for j in range(15):
    for i in range(8):fs.append((j*9+i,j*9+i+1,(j+1)*9+i+1,(j+1)*9+i))
ob=surface_object('Tucked scarf tail',vs,fs,scarf);sm=ob.modifiers.new('Folds','SUBSURF');sm.levels=1
mod=ob.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.002;bind(ob,'spine01')

# Small layered swept locks on the CC0 haircut, not individual fibers.
hb=surf(haircut)
charcoal=mat('Hair • dark tapered locks',(.015,.010,.008),.79)
warm=mat('Hair • warm edge locks',(.020,.013,.010),.80)
for mm in (charcoal,warm):
    noise_bump(mm,680,.27,.00045)
    mm.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.20
for k in range(19):
    v=[]; f=[]; xx=-.071+.0077*k+.0021*sin(2.51*k)
    for j in range(16):
        t=j/15
        sy=-.092+.131*t+.018*cos(.88*k)*(.85-.7*t)
        mid=xx+(.034*math.sin(pi*.65*t))*(1-.32*k/15)
        width=(.0049+.0015*cos(k*1.31))*math.sin(pi*(.03+.95*t))**.67
        for w in range(5):
            u=w/4-.5
            hit,n,_,_=hb.ray_cast(Vector((mid+u*width*2,sy,2.1)),Vector((0,0,-1)))
            if hit is None:
                v.append(None)
            else:
                rise=.00045+.0036*(1-4*u*u)*math.sin(pi*(.05+.91*t))*(.77+.23*cos(k))
                v.append(hit+n*rise)
    inds={}
    for j,q in enumerate(v):
        if q is not None:inds[j]=len(inds)
    for j in range(15):
        for w in range(4):
            ix=(j*5+w,j*5+w+1,(j+1)*5+w+1,(j+1)*5+w)
            if all(x in inds for x in ix):f.append(tuple(inds[x] for x in ix))
    if f:bind(surface_object('Swept lock %02d'%k,[p for p in v if p is not None],f,warm if k%4==0 else charcoal),'head')

# Preserve only character objects in the editable source. Scale physical height to 1.74 m.
rig.scale=(1.055,)*3
bpy.context.view_layer.update()
for o in rig.children_recursive:
    if o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
        for mod in o.modifiers:
            if mod.type=='SUBSURF': mod.levels=min(mod.levels,1);mod.render_levels=min(max(1,mod.render_levels),2)
s=bpy.context.scene
s['character']='NGUOI-001 Khải';s['build_source']='MPFB2 2.0.18; CC0 MakeHuman system assets'
ns.out.mkdir(exist_ok=True,parents=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ns.out/'Khai.blend'),compress=True)
print('EQUIPPED',h['equipped'])
