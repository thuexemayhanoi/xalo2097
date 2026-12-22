import bpy, bmesh, math, random, sys, json, time
from mathutils import Vector, Matrix, noise
import numpy as np
R=random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; COL=sc.collection
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# ---------- materials
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes["Principled BSDF"]
def N(n,t,**k):
    x=n.new(t)
    for a,v in k.items(): setattr(x,a,v)
    return x
def noise_n(n,l,vec,scale,detail=6,rough=.6):
    z=N(n,"ShaderNodeTexNoise"); z.inputs["Scale"].default_value=scale; z.inputs["Detail"].default_value=detail; z.inputs["Roughness"].default_value=rough; l.new(vec,z.inputs["Vector"]); return z.outputs["Fac"]
def ramp(n,l,fac,a,b,ca=(0,0,0,1),cb=(1,1,1,1)):
    r=N(n,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=ca; e[1].color=cb; l.new(fac,r.inputs[0]); return r.outputs[0]
def mix(n,l,f,a,b):
    m=N(n,"ShaderNodeMix",data_type="RGBA")
    for i,v in ((0,f),(6,a),(7,b)):
        if isinstance(v,(int,float,tuple)): m.inputs[i].default_value=v
        else: l.new(v,m.inputs[i])
    return m.outputs[2]
def math_n(n,l,op,a,b=0.0):
    m=N(n,"ShaderNodeMath",operation=op,use_clamp=op in("ADD","MULTIPLY"))
    for i,v in enumerate((a,b)):
        if isinstance(v,(int,float)): m.inputs[i].default_value=v
        else: l.new(v,m.inputs[i])
    return m.outputs[0]
def painted(name,col,rust=.5,rough=.42,metal=0.0,scale=2.2,zlow=.5,zhigh=1.6,coat=0.0):
    """faded paint over rusty steel: blotches + vertical streaks + heavier rust and dust near the ground"""
    m,n,l,b=nodes(name); g=N(n,"ShaderNodeNewGeometry"); P=g.outputs["Position"]
    mp=N(n,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(9,9,.7); l.new(P,mp.inputs["Vector"])
    big=noise_n(n,l,P,scale,9,.68); streak=noise_n(n,l,mp.outputs[0],1.6,6,.6); fine=noise_n(n,l,P,34,8,.7)
    sp=N(n,"ShaderNodeSeparateXYZ"); l.new(P,sp.inputs[0])
    mr=N(n,"ShaderNodeMapRange"); mr.inputs["From Min"].default_value=zlow; mr.inputs["From Max"].default_value=zhigh; mr.inputs["To Min"].default_value=.13; mr.inputs["To Max"].default_value=0; l.new(sp.outputs[2],mr.inputs["Value"])
    s=math_n(n,l,"ADD",math_n(n,l,"MULTIPLY",big,.62),math_n(n,l,"MULTIPLY",streak,.26)); s=math_n(n,l,"ADD",s,math_n(n,l,"MULTIPLY",fine,.12)); s=math_n(n,l,"ADD",s,mr.outputs[0])
    t=.66-.16*rust
    mask=ramp(n,l,s,t,t+.045); halo=ramp(n,l,s,t-.07,t+.02)
    rustc=mix(n,l,fine,(.055,.018,.008,1),(.30,.105,.035,1))
    fade=mix(n,l,big,tuple(c*.62 for c in col)+(1,),tuple(min(1,c*1.18+.02) for c in col)+(1,))
    dirty=mix(n,l,math_n(n,l,"MULTIPLY",halo,.55),fade,(.10,.055,.03,1))
    l.new(mix(n,l,mask,dirty,rustc),b.inputs["Base Color"])
    l.new(mix(n,l,mask,(rough,)*3+(1,),(.88,)*3+(1,)),b.inputs["Roughness"]); b.inputs["Metallic"].default_value=metal; b.inputs["Coat Weight"].default_value=coat
    bp=N(n,"ShaderNodeBump"); bp.inputs["Strength"].default_value=.35; bp.inputs["Distance"].default_value=.004
    h=math_n(n,l,"ADD",math_n(n,l,"MULTIPLY",mask,.5),math_n(n,l,"MULTIPLY",fine,.4)); l.new(h,bp.inputs["Height"]); l.new(bp.outputs[0],b.inputs["Normal"]); return m
def simple(name,col,rough,metal=0,var=.35,scale=8,bump=.25,dist=.004):
    m,n,l,b=nodes(name); P=N(n,"ShaderNodeNewGeometry").outputs["Position"]; f=noise_n(n,l,P,scale,8,.65); g=noise_n(n,l,P,scale*5,6,.6)
    l.new(mix(n,l,f,tuple(c*(1-var) for c in col)+(1,),tuple(min(1,c*(1+var)) for c in col)+(1,)),b.inputs["Base Color"])
    l.new(ramp(n,l,g,.2,.8,(max(.03,rough-.13),)*3+(1,),(min(1,rough+.13),)*3+(1,)),b.inputs["Roughness"]); b.inputs["Metallic"].default_value=metal
    bp=N(n,"ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=dist; l.new(g,bp.inputs["Height"]); l.new(bp.outputs[0],b.inputs["Normal"]); return m
def emis(name,col,st):
    m,n,l,b=nodes(name); b.inputs["Base Color"].default_value=(.02,.02,.02,1); b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=st; return m
PAINT=painted("VL-004_son_cam",(.66,.185,.035),.50,.40,coat=.15); PATCH=painted("thep_va",(.20,.20,.19),.95,.38,.75,3.4,.0,2.4)
STEEL=simple("thep",(.20,.19,.18),.42,.9); DARK=simple("khung_den",(.022,.021,.02),.55,.3); RUB=simple("cao_su",(.018,.017,.016),.82,0,.4,14,.4); CHROME=simple("crom_cu",(.52,.49,.44),.17,1,.25,6,.12)
WOOD=simple("go",(.115,.062,.03),.78,0,.5,3.0,.6,.006); CREAM=simple("son_kem",(.78,.70,.52),.55,0,.25,30,.2); BEAD=simple("moi_han",(.17,.16,.16),.38,1,.5,40,.6,.003)
GLASS,_,_,b_=nodes("kinh"); b_.inputs["Base Color"].default_value=(.008,.011,.012,1); b_.inputs["Roughness"].default_value=.07; b_.inputs["Coat Weight"].default_value=.5
AMBER=emis("den_nho",(1,.33,.04),0.0); LAMP=emis("den_pha",(1,.66,.32),0.0); DASH=emis("tap_lo",(1,.5,.16),0.0); BULB=emis("bong_treo",(1,.55,.24),9)
def lens():
    m,n,l,b=nodes("mat_den_pha"); b.inputs["Base Color"].default_value=(.30,.29,.26,1); b.inputs["Metallic"].default_value=.6; b.inputs["Roughness"].default_value=.16; b.inputs["Emission Color"].default_value=(1,.66,.32,1)
    P=N(n,"ShaderNodeTexCoord").outputs["Object"]; sp=N(n,"ShaderNodeSeparateXYZ"); l.new(P,sp.inputs[0])
    r=math_n(n,l,"SQRT",math_n(n,l,"ADD",math_n(n,l,"MULTIPLY",sp.outputs[0],sp.outputs[0]),math_n(n,l,"MULTIPLY",sp.outputs[2],sp.outputs[2])))
    core=ramp(n,l,r,.0,.135,(1,1,1,1),(.10,.10,.10,1)); sn=math_n(n,l,"SINE",math_n(n,l,"MULTIPLY",sp.outputs[0],1.0) if False else (lambda q:(setattr(q,"use_clamp",False),q.outputs[0])[1])(mulraw(n,l,sp.outputs[0],520)))
    rib=math_n(n,l,"ADD",math_n(n,l,"MULTIPLY",sn,.28),.72); st=N(n,"ShaderNodeMath",operation="MULTIPLY"); st.name="LEVEL"; l.new(math_n(n,l,"MULTIPLY",core,rib),st.inputs[0]); st.inputs[1].default_value=0; l.new(st.outputs[0],b.inputs["Emission Strength"])
    bp=N(n,"ShaderNodeBump"); bp.inputs["Strength"].default_value=.5; bp.inputs["Distance"].default_value=.004; l.new(rib,bp.inputs["Height"]); l.new(bp.outputs[0],b.inputs["Normal"]); return m
def mulraw(n,l,a,k):
    q=N(n,"ShaderNodeMath",operation="MULTIPLY"); l.new(a,q.inputs[0]); q.inputs[1].default_value=k; return q
LAMP=lens()
# floor: oily concrete with puddles
FLOOR,n,l,b=nodes("san_dinh_dau"); P=N(n,"ShaderNodeNewGeometry").outputs["Position"]; A=noise_n(n,l,P,.55,5,.55); B=noise_n(n,l,P,5,10,.7); C=noise_n(n,l,P,60,6,.6)
wet=ramp(n,l,A,.50,.60); base=mix(n,l,B,(.055,.052,.048,1),(.17,.16,.145,1)); oil=ramp(n,l,noise_n(n,l,P,1.3,8,.7),.55,.68)
base=mix(n,l,math_n(n,l,"MULTIPLY",oil,.8),base,(.012,.011,.010,1)); l.new(mix(n,l,math_n(n,l,"MULTIPLY",wet,.6),base,(.02,.019,.018,1)),b.inputs["Base Color"])
l.new(mix(n,l,wet,ramp(n,l,B,.3,.75,(.34,)*3+(1,),(.66,)*3+(1,)),(.055,)*3+(1,)),b.inputs["Roughness"])
bp=N(n,"ShaderNodeBump"); bp.inputs["Distance"].default_value=.006; h=math_n(n,l,"ADD",math_n(n,l,"MULTIPLY",B,.7),math_n(n,l,"MULTIPLY",C,.3)); l.new(h,bp.inputs["Height"]); l.new(mix(n,l,wet,(.55,)*3+(1,),(.01,)*3+(1,)),bp.inputs["Strength"]); l.new(bp.outputs[0],b.inputs["Normal"])
# brick wall
def brick(name,axis):
    m,n,l,b=nodes(name); g=N(n,"ShaderNodeNewGeometry"); s=N(n,"ShaderNodeSeparateXYZ"); l.new(g.outputs["Position"],s.inputs[0]); c=N(n,"ShaderNodeCombineXYZ"); l.new(s.outputs[axis],c.inputs[0]); l.new(s.outputs[2],c.inputs[1])
    t=N(n,"ShaderNodeTexBrick"); t.inputs["Scale"].default_value=1; t.inputs["Brick Width"].default_value=.24; t.inputs["Row Height"].default_value=.085; t.inputs["Mortar Size"].default_value=.009; t.inputs["Mortar Smooth"].default_value=.3
    t.inputs["Color1"].default_value=(.16,.062,.035,1); t.inputs["Color2"].default_value=(.085,.036,.024,1); t.inputs["Mortar"].default_value=(.10,.09,.08,1); l.new(c.outputs[0],t.inputs["Vector"])
    P=g.outputs["Position"]; f=noise_n(n,l,P,1.1,8,.7); k=noise_n(n,l,P,22,8,.7)
    pl=ramp(n,l,f,.50,.55); wallc=mix(n,l,pl,t.outputs["Color"],mix(n,l,k,(.12,.115,.10,1),(.24,.225,.19,1))); l.new(mix(n,l,ramp(n,l,noise_n(n,l,P,.6,6,.6),.35,.7),wallc,(.03,.027,.024,1)),b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.9
    bp=N(n,"ShaderNodeBump"); bp.inputs["Strength"].default_value=.8; bp.inputs["Distance"].default_value=.012; hh=mix(n,l,pl,math_n(n,l,"MULTIPLY",math_n(n,l,"SUBTRACT",1.0,t.outputs["Fac"]),.7),(1,)*4); l.new(math_n(n,l,"ADD",hh,math_n(n,l,"MULTIPLY",k,.3)),bp.inputs["Height"]); l.new(bp.outputs[0],b.inputs["Normal"]); return m
BRX=brick("gach_x",0); BRY=brick("gach_y",1); TIN=painted("ton",(.11,.12,.125),.8,.5,.6,1.2,0,9)
# ---------- geometry helpers
def link(me,name,mat,par=None,bev=0,seg=2,smooth=40):
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(smooth))
    if bev:
        m=o.modifiers.new("b","BEVEL"); m.width=bev; m.segments=seg; m.limit_method="ANGLE"; m.angle_limit=math.radians(30); m.harden_normals=True
    if par: o.parent=par
    return o
def bm_obj(bm,name,mat,**k):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return link(me,name,mat,**k)
def box(c,s,mat,par=None,bev=.006,rot=None,name="box",seg=2):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts); o=bm_obj(bm,name,mat,par=par,bev=bev,seg=seg); o.location=c
    if rot: o.rotation_euler=rot
    return o
def cyl(c,r,h,mat,par=None,rot=None,v=24,bev=.004,r2=None,name="cyl"):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=h); o=bm_obj(bm,name,mat,par=par,bev=bev); o.location=c
    if rot: o.rotation_euler=rot
    return o
def lathe(pts,mat,c,axis="X",v=48,par=None,name="lathe",bev=0):
    bm=bmesh.new(); rings=[]
    for r,x in pts:
        ring=[]
        for i in range(v):
            a=2*math.pi*i/v; p=(x,r*math.cos(a),r*math.sin(a)) if axis=="X" else ((r*math.cos(a),x,r*math.sin(a)) if axis=="Y" else (r*math.cos(a),r*math.sin(a),x)); ring.append(bm.verts.new(p))
        rings.append(ring)
    for a,b in zip(rings,rings[1:]):
        for i in range(v): bm.faces.new((a[i],a[(i+1)%v],b[(i+1)%v],b[i]))
    o=bm_obj(bm,name,mat,par=par,bev=bev); o.location=c; return o
def tube(pts,r,mat,par=None,v=10):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new("BEZIER"); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type="AUTO"
    o=bpy.data.objects.new("tube",cu); COL.objects.link(o); cu.materials.append(mat); o.parent=par; return o
RIV=None
def rivet(p,par,r=.011,mat=None):
    global RIV
    if RIV is None:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=6,radius=1); RIV=bpy.data.meshes.new("riv"); bm.to_mesh(RIV); bm.free(); RIV.materials.append(STEEL)
        for f in RIV.polygons: f.use_smooth=True
    o=bpy.data.objects.new("riv",RIV); COL.objects.link(o); o.location=p; o.scale=(r,)*3; o.parent=par; return o
# ---------- truck (front = -Y)
T=bpy.data.objects.new("MAY-001_than",None); COL.objects.link(T); W=bpy.data.objects.new("MAY-001_banh",None); COL.objects.link(W)
prof=[(-2.74,.80),(-2.80,1.30),(-2.78,1.62),(-2.56,2.50),(-2.44,2.60),(-1.18,2.63),(-1.06,2.52),(-1.04,.80)]
bm=bmesh.new(); hw=[1.08,1.10,1.10,1.0,.97,.97,1.0,1.08]
Lv=[bm.verts.new((-w,y,z)) for (y,z),w in zip(prof,hw)]; Rv=[bm.verts.new((w,y,z)) for (y,z),w in zip(prof,hw)]
bm.faces.new(Lv); bm.faces.new(Rv[::-1])
for i in range(len(prof)): j=(i+1)%len(prof); bm.faces.new((Lv[i],Rv[i],Rv[j],Lv[j]))
cab=bm_obj(bm,"MAY-001_cabin",PAINT,par=T)
def cut(tgt,c,s,rot=None,cylr=None):
    o=box(c,s,DARK,bev=0,rot=rot) if cylr is None else cyl(c,cylr,s[0],DARK,rot=(0,math.pi/2,0),v=48,bev=0)
    m=tgt.modifiers.new("c","BOOLEAN"); m.operation="DIFFERENCE"; m.object=o; m.solver="EXACT"; o.hide_render=True; o.hide_viewport=True; o.display_type="WIRE"; return o
sl=math.atan2(.22,.88) # windshield slope
cut(cab,(0,-2.70,2.06),(1.72,.12,.70),rot=(-sl,0,0)); 
for s in(-1,1):
    cut(cab,(s*1.06,-1.86,2.06),(.12,.98,.62),rot=(0,s*-.11,0)); cut(cab,(s*1.0,-1.9,.48),(.62,0,0),cylr=.66)
cut(cab,(0,-2.80,1.12),(1.10,.14,.40))
m=cab.modifiers.new("b","BEVEL"); m.width=.035; m.segments=4; m.limit_method="ANGLE"; m.angle_limit=math.radians(28); m.harden_normals=True
box((0,-2.655,2.06),(1.74,.02,.72),GLASS,T,0,rot=(-sl,0,0)); box((0,-2.74,2.05),(.035,.05,.72),PAINT,T,.008,rot=(-sl,0,0))
for s in(-1,1):
    box((s*1.015,-1.86,2.06),(.02,1.0,.64),GLASS,T,0,rot=(0,s*-.11,0)); box((s*1.045,-1.52,2.06),(.03,.03,.62),PAINT,T,.005,rot=(0,s*-.11,0))
    # door seams, handle, hinges
    for y in(-2.40,-1.28): box((s*1.098,y,1.62),(.012,.012,1.55 if y>-2 else 1.75),DARK,T,0,rot=(0,s*-.02,0))
    box((s*1.106,-1.84,1.18),(.012,1.12,.012),DARK,T,0); box((s*1.13,-1.45,1.50),(.035,.17,.03),CHROME,T,.01)
    for z in(1.32,1.60): box((s*1.115,-2.41,z),(.03,.05,.10),STEEL,T,.006)
    # fender lip + step + mirror
    a=[(s*1.12,-1.9+.70*math.cos(t),.48+.70*math.sin(t)) for t in np.linspace(.42,math.pi-.42,9)]; tube(a,.028,DARK,T)
    box((s*1.02,-1.12,.50),(.34,.34,.03),STEEL,T,.006); box((s*1.02,-1.12,.74),(.30,.03,.46),DARK,T,.004)
    tube([(s*1.06,-2.52,2.36),(s*1.34,-2.68,2.38),(s*1.38,-2.68,1.72),(s*1.10,-2.62,1.58)],.013,DARK,T); box((s*1.37,-2.70,2.06),(.21,.05,.42),DARK,T,.02); box((s*1.37,-2.672,2.06),(.18,.004,.38),CHROME,T,0)
    # headlight
    c=(s*.80,-2.80,1.10); lathe([(.0,.10),(.09,.085),(.142,.01),(.150,-.035)],CHROME,c,"Y",48,T,"chao_den"); lathe([(.150,-.055),(.176,-.050),(.185,-.02),(.180,.03),(.150,.035)],CHROME,c,"Y",48,T,"vien_den")
    lathe([(.0,-.012),(.05,-.012),(.132,-.004),(.132,.002),(.0,.002)],LAMP,c,"Y",40,T,"mat_den"); 
    for q in(-.07,0,.07): box((c[0]+q,c[1]-.052,c[2]),(.006,.006,2*math.sqrt(.15**2-q*q)),DARK,T,0)
    box((c[0],c[1]-.052,c[2]),(.30,.006,.006),DARK,T,0)
    lathe([(0,-.05),(.045,-.045),(.052,0),(.052,.05)],AMBER,(s*.98,-2.80,1.42),"Y",24,T); lathe([(.052,-.02),(.062,-.02),(.062,.05)],DARK,(s*.98,-2.80,1.42),"Y",24,T)
    # wiper
    tube([(s*.10+.1,-2.80,1.70),(s*.10+.35,-2.735,2.00)],.008,DARK,T); box((s*.10+.36,-2.728,2.02),(.012,.012,.52),DARK,T,0,rot=(-sl,.32,0))
# grille
box((0,-2.735,1.12),(1.10,.02,.40),DARK,T,0)
for i in range(7): box((0,-2.80,.955+i*.055),(1.08,.05,.020),STEEL if i%3 else CHROME,T,.004,rot=(.35,0,0))
box((0,-2.835,1.335),(1.16,.03,.03),CHROME,T,.008); box((0,-2.835,.905),(1.16,.03,.03),CHROME,T,.008)
# nameplate, bumper, tow hooks
box((0,-2.835,1.47),(.62,.02,.13),PATCH,T,.006)
t=bpy.data.curves.new("ten","FONT"); t.body="TRÂU SẮT"; t.size=.095; t.extrude=.005; t.align_x="CENTER"; t.align_y="CENTER"
try: t.font=bpy.data.fonts.load(FONT)
except Exception as e: print("font",e)
o=bpy.data.objects.new("ten",t); COL.objects.link(o); o.location=(0,-2.852,1.468); o.rotation_euler=(math.pi/2,0,0); o.parent=T; t.materials.append(CREAM)
for x in(-.29,.29):
    for z in(1.425,1.515): rivet((x,-2.847,z),T,.008)
box((0,-2.98,.62),(2.30,.16,.27),PATCH,T,.03,seg=4); box((0,-3.065,.62),(2.05,.012,.05),DARK,T,.003)
for s in(-1,1):
    box((s*.62,-2.87,.66),(.09,.22,.16),DARK,T,.006); tube([(s*.45,-3.05,.56),(s*.45,-3.15,.55),(s*.45,-3.16,.47),(s*.45,-3.06,.46)],.018,STEEL,T)
    for x in(.25,.85,1.05): rivet((s*x,-3.062,.71),T,.014); rivet((s*x,-3.062,.53),T,.014)
# welded patches with beads
def patch(c,size,face,rot=0.0):
    w,h=size; ax={"x+":((0,1,0),(1,0,0)),"x-":((0,1,0),(-1,0,0)),"y-":((1,0,0),(0,-1,0))}[face]; u=Vector(ax[0]); nrm=Vector(ax[1]); z=Vector((0,0,1)); c=Vector(c)
    q=Matrix.Rotation(rot,3,nrm); U=q@u; Z=q@z
    M=Matrix((U,Z,nrm)).transposed(); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(w,h,.012),verts=bm.verts); bmesh.ops.transform(bm,matrix=M.to_4x4(),verts=bm.verts); o=bm_obj(bm,"va",PATCH,par=T,bev=.003); o.location=c
    per=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2),(-w/2,-h/2)]
    for a,b in zip(per,per[1:]):
        L=math.dist(a,b); k=int(L/.013)
        for i in range(k):
            f=i/k; p=c+U*(a[0]+(b[0]-a[0])*f)+Z*(a[1]+(b[1]-a[1])*f)+nrm*.004; e=rivet(p,T,.010+R.uniform(-.002,.002)); e.scale=(.011,.011,.008); 
    for sx in(-1,1):
        for sz in(-1,1): rivet(c+U*sx*(w/2-.04)+Z*sz*(h/2-.04)+nrm*.008,T,.012)
patch((1.108,-2.02,1.42),(.42,.30),"x+",.06); patch((1.105,-1.62,1.02),(.30,.22),"x+",-.05); patch((-1.108,-1.8,1.40),(.60,.34),"x-",.04); patch((.62,-2.79,1.60),(.34,.17),"y-",.05); patch((-.46,-2.785,1.62),(.26,.13),"y-",-.07)
# roof: marker lamps, horns, rack
for x in(-.55,0,.55): box((x,-2.42,2.665),(.12,.09,.05),AMBER,T,.015)
for x in(-.30,.34):
    lathe([(.012,.30),(.02,.10),(.035,-.05),(.075,-.16),(.08,-.165)],CHROME,(x,-2.18,2.76),"Y",28,T); box((x,-2.06,2.70),(.03,.05,.09),DARK,T,.004)
for y in(-2.25,-1.75,-1.25): tube([(-.92,y,2.64),(-.92,y,2.80),(.92,y,2.80),(.92,y,2.64)],.014,DARK,T)
for x in(-.92,-.46,0,.46,.92): tube([(x,-2.25,2.80),(x,-1.25,2.80)],.012,DARK,T)
cyl((.45,-1.5,2.93),.33,.22,RUB,T,v=40,bev=.05); box((-.45,-1.55,2.92),(.55,.42,.20),WOOD,T,.012)
# frame, tank, stack, cargo bed
for s in(-1,1): box((s*.42,.55,.78),(.09,6.2,.20),DARK,T,.008)
cyl((.86,-.35,.72),.27,.95,PATCH,T,rot=(math.pi/2,0,0),v=36,bev=.03)
for y in(-.62,-.08): lathe([(.275,-.02),(.285,-.02),(.285,.02),(.275,.02)],STEEL,(.86,y,.72),"Y",36,T)
lathe([(.06,.7),(.06,2.95),(.05,2.95),(.05,.8)],STEEL,(.80,-.88,0),"Z",24,T); lathe([(.095,1.3),(.10,1.3),(.10,2.45),(.095,2.45)],CHROME,(.80,-.88,0),"Z",24,T)
box((0,1.35,1.02),(2.30,4.2,.09),DARK,T,.01)
for i in range(16): box((-1.08+i*.144,1.35,1.09),(.134,4.2,.04),WOOD,T,.005)
for s in(-1,1):
    for k in range(4): box((s*1.15,1.35,1.22+k*.19),(.035,4.18,.175),WOOD,T,.006,rot=(R.uniform(-.004,.004),0,0))
    for y in np.linspace(-.65,3.35,6): box((s*1.18,y,1.45),(.04,.07,.86),STEEL,T,.006); rivet((s*1.205,y,1.30),T,.014); rivet((s*1.205,y,1.68),T,.014)
for k in range(5): box((0,-.76,1.22+k*.19),(2.30,.035,.175),WOOD,T,.006)
# wheels
def wheel(x,y,s,dual=False):
    c=(x,y,.48); w=.145
    lathe([(.27,-w*.8),(.33,-w),(.43,-w*1.02),(.468,-w*.86),(.475,-w*.6),(.475,w*.6),(.468,w*.86),(.43,w*1.02),(.33,w),(.27,w*.8)],RUB,c,"X",56,W,"lop")
    for i in range(30):
        a=2*math.pi*i/30
        for q in(-1,1): box((x+q*w*.52,y+.478*math.cos(a+q*.05),.48+.478*math.sin(a+q*.05)),(w*.86,.062,.022),RUB,W,.004,rot=(a+math.pi/2+0,0,0))
    lathe([(.0,s*.085),(.07,s*.085),(.085,s*.05),(.16,s*.045),(.20,s*-.01),(.245,s*.0),(.262,s*.11),(.285,s*.128),(.285,-s*.12)],PATCH,c,"X",48,W,"vanh")
    for i in range(8): a=2*math.pi*i/8; cyl((x+s*.06,y+.122*math.cos(a),.48+.122*math.sin(a)),.017,.035,STEEL,W,rot=(0,math.pi/2,0),v=6,bev=.002)
for s in(-1,1): wheel(s*.98,-1.9,s); wheel(s*1.0,1.75,s); wheel(s*.68,1.75,s)
# ---------- garage 13 x 17 m
def plane(c,s,mat,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=.5); bmesh.ops.scale(bm,vec=(s[0],s[1],1),verts=bm.verts); o=bm_obj(bm,"mat_phang",mat); o.location=c; o.rotation_euler=rot; return o
plane((0,-1,0),(16,26,1),FLOOR); plane((0,7.5,2.6),(14,5.4,1),BRX,(math.pi/2,0,0)); plane((-6.2,-2,2.6),(24,5.4,1),BRY,(math.pi/2,0,math.pi/2)); 
NIGHT=emis('troi_dem',(.20,.32,.62),.5); plane((8.2,0,3.3),(26,5,1),NIGHT,(math.pi/2,0,math.pi/2))
# right wall with 3 high windows
for y0,y1 in((-14,-4.4),(-2.9,-.9),(.6,2.6),(4.1,7.5)): plane((6.2,(y0+y1)/2,2.6),(y1-y0,5.4,1),BRY,(math.pi/2,0,math.pi/2))
for y in(-3.65,-.15,3.35):
    plane((6.2,y,1.2),(1.5,2.4,1),BRY,(math.pi/2,0,math.pi/2)); plane((6.2,y,4.75),(1.5,1.1,1),BRY,(math.pi/2,0,math.pi/2))
    for k in(-.37,0,.37): box((6.19,y+k,3.3),(.04,.03,1.8),DARK,None,0)
    for z in(2.85,3.3,3.75): box((6.19,y,z),(.04,1.5,.03),DARK,None,0)
# roof tin + trusses
bm=bmesh.new(); nx=160
vs=[[bm.verts.new((-6.4+12.8*i/nx,y,5.15+.035*math.sin(i*1.2))) for y in(-13,8)] for i in range(nx+1)]
for a,b in zip(vs,vs[1:]): bm.faces.new((a[0],b[0],b[1],a[1]))
bm_obj(bm,"mai_ton",TIN,smooth=80)
for y in(-7,-4,-1,2,5):
    box((0,y,4.55),(12.4,.10,.14),DARK,None,.01); box((0,y,5.0),(12.4,.08,.10),DARK,None,.01)
    for i in range(-5,6): box((i*1.1,y,4.77),(.05,.05,.55),DARK,None,0,rot=(0,.6 if i%2 else -.6,0))
    for s in(-1,1): box((s*6.05,y,2.4),(.16,.20,4.8),DARK,None,.01)
# roll-up door at the back with light gap under it
for i in range(34): box((1.9,7.38,.42+i*.105),(4.0,.05,.092),TIN,None,.012)
for x in(-.15,3.95): box((x,7.36,2.1),(.12,.14,4.2),DARK,None,.01)
# sign
t=bpy.data.curves.new("b","FONT"); t.body="CẤM LỬA"; t.size=.52; t.align_x="CENTER"; t.extrude=.002
try: t.font=bpy.data.fonts.load(FONT)
except Exception: pass
o=bpy.data.objects.new("bien",t); COL.objects.link(o); o.location=(-3.5,7.47,3.05); o.rotation_euler=(math.pi/2,0,0); t.materials.append(painted("chu_do",(.42,.03,.02),.95,.7,0,5,0,9))
# workbench left, shelves, clutter
box((-5.35,-1.2,.92),(1.0,3.6,.08),WOOD,None,.012)
for y in(-2.9,.5):
    for x in(-5.75,-4.95): box((x,y,.45),(.09,.09,.9),STEEL,None,.006)
box((-5.35,-1.2,.30),(.95,3.5,.04),STEEL,None,.006); box((-6.12,-1.2,1.95),(.04,3.4,1.3),WOOD,None,.006)
for i in range(16):
    y=-2.75+i*.2; L=R.uniform(.22,.5); box((-6.06,y,2.35-L/2),(.02,.03,L),STEEL,None,.006); cyl((-6.06,y,2.35-L),R.uniform(.03,.05),.02,STEEL,None,rot=(0,math.pi/2,0),v=16)
box((-5.0,-2.6,1.06),(.22,.34,.2),DARK,None,.03); box((-4.95,-2.6,1.20),(.10,.42,.09),STEEL,None,.015); cyl((-4.80,-2.6,1.12),.015,.38,STEEL,None,rot=(0,math.pi/2,.3))
for i in range(12): box((-5.4+R.uniform(-.35,.35),-1.9+i*.2,1.0+R.uniform(0,.05)),(R.uniform(.08,.3),R.uniform(.05,.2),R.uniform(.05,.18)),R.choice([PATCH,DARK,STEEL,WOOD,PAINT]),None,.01,rot=(0,0,R.uniform(0,3)))
BLUE=painted("phuy_xanh",(.03,.10,.17),.8,.45,.2,3,0,.9); REDB=painted("phuy_do",(.26,.035,.02),.8,.45,.2,3,0,.9)
def drum(x,y,m,tilt=None):
    pts=[(0,0),(.27,0),(.285,.01),(.285,.03)]
    for k in(.28,.58): pts+=[(.28,k-.03),(.292,k),(.28,k+.03)]
    pts+=[(.28,.84),(.287,.87),(.27,.875),(.265,.855),(0,.855)]; return lathe(pts,m,(x,y,0),"Z",40,None,"phuy")
for x,y,m in((4.9,1.6,BLUE),(5.5,1.9,REDB),(5.1,2.35,BLUE),(-4.7,2.9,REDB),(-5.3,3.2,BLUE),(4.4,-3.1,REDB)): drum(x,y,m)
def tyre(x,y,z): lathe([(.26,-.12),(.33,-.14),(.44,-.14),(.475,-.10),(.475,.10),(.44,.14),(.33,.14),(.26,.12),(.26,-.12)],RUB,(x,y,z),"Z",44,None,"lop_cu")
for k in range(5): tyre(4.75+R.uniform(-.05,.05),-.9+R.uniform(-.05,.05),.14+k*.285)
for k in range(3): tyre(-4.6+R.uniform(-.05,.05),4.4+R.uniform(-.05,.05),.14+k*.285)
for z in(.5,1.2,1.9,2.6): box((-2.8,7.1,z),(3.2,.55,.04),STEEL,None,.005)
for x in(-4.3,-1.3): box((x,7.1,1.4),(.06,.5,2.8),DARK,None,.005)
for z in(.52,1.22,1.92):
    for i in range(9): h=R.uniform(.15,.5); box((-4.1+i*.34,7.05,z+h/2),(R.uniform(.18,.3),.4,h),R.choice([WOOD,PATCH,DARK,BLUE,REDB]),None,.01)
box((3.95,-3.7,.40),(.62,.42,.72),REDB,None,.02); 
for k in range(4): box((3.95,-3.92,.16+k*.16),(.54,.015,.13),PATCH,None,.006); box((3.95,-3.935,.16+k*.16),(.22,.02,.018),CHROME,None,.004)
tube([(2.2,-6.2,.02),(1.6,-5.4,.02),(2.3,-4.9,.02),(1.7,-4.3,.02),(1.5,-3.6,.02),(-1.2,-3.4,.02),(-2.3,-1.4,.02),(-2.1,.3,.02)],.014,RUB)
for i in range(26): box((R.uniform(-3.5,4),R.uniform(-6.5,-3.2),.012),(R.uniform(.02,.09),R.uniform(.02,.06),.018),R.choice([STEEL,PATCH,DARK]),None,.002,rot=(0,0,R.uniform(0,3)))
WP=Vector((-1.46,-2.62,.86))
YEL=painted("son_vang",(.55,.33,.03),.35,.45,.2,4,0,3)
def seg(a,b,r,mat,r2=None):
    a=Vector(a); b=Vector(b); d=b-a; o=cyl((a+b)/2,r,d.length,mat,None,v=20,bev=.008,r2=r2); o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); return o
J0=(-3.0,-2.45,.0); J1=(-3.0,-2.45,.62); J2=(-3.42,-2.12,1.62); J3=(-2.36,-2.44,1.70); J4=(-1.82,-2.56,1.28)
seg(J0,(-3.0,-2.45,.10),.34,DARK); seg((-3.0,-2.45,.10),(-3.0,-2.45,.50),.20,YEL,.17); seg(J1,J2,.095,YEL,.075); seg(J2,J3,.075,YEL,.055); seg(J3,J4,.045,STEEL,.036); seg(J4,WP+Vector((-.035,.03,.05)),.018,DARK,.010)
for j,r in((J1,.17),(J2,.135),(J3,.085),(J4,.055)): seg(Vector(j)+Vector((-.10,-.11,0))*(r/.12),Vector(j)+Vector((.10,.11,0))*(r/.12),r,DARK)
tube([(-3.0,-2.25,.45),(-3.55,-1.85,1.1),(-3.45,-2.0,1.85),(-2.7,-2.25,1.92),(-1.95,-2.5,1.44)],.014,RUB); tube([(-2.97,-2.25,.42),(-3.65,-1.75,1.0),(-3.55,-1.95,1.9),(-2.65,-2.3,1.86),(-1.95,-2.51,1.42)],.009,CHROME)
# hanging chains and lamp
def chain(x,y,z0,z1):
    e=bpy.data.objects.new("xich",None); COL.objects.link(e); e.location=(x,y,z0); me=None; z=0
    for i in range(int((z0-z1)/.062)):
        if me is None:
            bpy.ops.mesh.primitive_torus_add(major_segments=14,minor_segments=6,major_radius=.03,minor_radius=.008); q=bpy.context.object; me=q.data; me.materials.append(STEEL); bpy.data.objects.remove(q)
            for v in me.vertices: v.co.y*=1.5
            for p in me.polygons: p.use_smooth=True
        o=bpy.data.objects.new("mat_xich",me); COL.objects.link(o); o.parent=e; o.location=(0,0,-z); o.rotation_euler=(math.pi/2,0,0 if i%2 else math.pi/2); z+=.062
    return e
CH=[chain(-2.3,-2.6,4.5,1.7),chain(-2.55,-2.6,4.5,2.3),chain(2.5,.6,4.5,1.9)]
tube([(0,0,0),(0,0,-.12),(.06,0,-.2),(.02,0,-.28),(-.05,0,-.22)],.02,STEEL,CH[0]).location=(0,0,-2.8)
LE=bpy.data.objects.new("den_treo",None); COL.objects.link(LE); LE.location=(-3.2,-.6,4.5); tube([(0,0,0),(0,0,-1.3)],.006,DARK,LE); lathe([(.03,0),(.05,-.05),(.20,-.17),(.21,-.17),(.055,-.03)],DARK,(0,0,-1.3),"Z",32,LE); lathe([(0,-.20),(.03,-.19),(.035,-.15),(.02,-.10)],BULB,(0,0,-1.3),"Z",16,LE)
# ---------- lights
def light(t,loc,e,col,par=None,**k):
    d=bpy.data.lights.new("L",t); d.energy=e; d.color=col
    for a,v in k.items(): setattr(d,a,v)
    o=bpy.data.objects.new("L_"+t,d); COL.objects.link(o); o.location=loc; o.parent=par; return o
def aim(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
for y in(-3.65,-.15,3.35): q=light("AREA",(6.9,y,3.9),330,(.42,.60,1.0),shape="RECTANGLE",size=1.5,size_y=1.8); aim(q,(1.0,y-1.2,.6))
q=light("AREA",(1.9,7.2,.22),70,(.50,.66,1.0),shape="RECTANGLE",size=3.8,size_y=.3); q.rotation_euler=(math.pi/2,0,0); 
q=light("AREA",(0,6.3,4.3),260,(.45,.62,1.0),shape="RECTANGLE",size=5,size_y=.5); aim(q,(0,0,2.2))
light("POINT",(0,0,-1.52),120,(1,.58,.28),LE,shadow_soft_size=.05)
fill=light("AREA",(-2.5,-9.5,3.6),75,(.55,.68,1.0),shape="RECTANGLE",size=4,size_y=2.4); aim(fill,(0,-2.5,1.2))
WELD=light("POINT",WP,0,(.62,.80,1.0),shadow_soft_size=.03)
HL=[]
for s in(-1,1):
    q=light("SPOT",(s*.80,-2.90,1.10),0,(1,.70,.38),T,spot_size=math.radians(62),spot_blend=.75,shadow_soft_size=.07); q.rotation_euler=(math.radians(-82),0,s*-.03); HL.append(q)
CABL=light("POINT",(0,-2.2,1.75),0,(1,.5,.18),T,shadow_soft_size=.2)
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.010,.014,.024,1); w.node_tree.nodes["Background"].inputs[1].default_value=.5
for n_ in("lanh","am","han","pha"): sc.view_layers[0].lightgroups.add(name=n_)
for o in bpy.data.objects:
    if o.type=="LIGHT": o.lightgroup="lanh"
    elif any(ms.material in(LAMP,AMBER) for ms in o.material_slots): o.lightgroup="pha"
    elif any(ms.material is BULB for ms in o.material_slots): o.lightgroup="am"
    if o.type!="LIGHT" and (o.parent is T or o.parent is W): o.pass_index=1 if o.parent is T else 2
for o in LE.children:
    if o.type=="LIGHT": o.lightgroup="am"
WELD.lightgroup="han"; CABL.lightgroup="pha"; w.lightgroup="lanh"
for q in HL: q.lightgroup="pha"
# ---------- animation state per frame (shared with post and audio through state.json)
F=240; S1,S2=84,150
rr=np.random.default_rng(5); weld=np.zeros(F+1); on=[(4,25),(33,47),(53,66)]
for a,b in on:
    for f in range(a,b): weld[f]=.86+.10*math.sin(f*1.9)*math.sin(f*.7)+rr.uniform(-.05,.05)
head=np.zeros(F+1); shake=np.zeros(F+1)
def bump(f,a,b,v): return v if a<=f<b else 0
for f in range(1,F+1):
    for a in(91,100,109,118):   # starter strokes
        d=f-a
        if 0<=d<5: head[f]=max(head[f],[.07,.12,.09,.05,.02][d]*(1.0+.5*(a>105))); shake[f]=max(shake[f],[1,.7,.5,.3,.2][d]*.9)
    if f>=128: x=(f-128)/5; head[f]=min(1,[.22,.50,.74,.90,.97,1][min(5,f-128)]); shake[f]=1.7*math.exp(-(f-128)/9)+.42
    if 196<=f<=222: k=math.sin((f-196)/26*math.pi); head[f]=1+.28*k; shake[f]=.42+.75*k
state=dict(weld=weld.tolist(),head=head.tolist(),shake=shake.tolist(),cam=[],F=F,S1=S1,S2=S2)
cam=bpy.data.objects.new("CAM",bpy.data.cameras.new("CAM")); COL.objects.link(cam); sc.camera=cam; cam.data.sensor_width=36; cam.data.dof.use_dof=True
REST=False
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def setcam(f):
    if f<=S1:
        u=smooth((f-1)/(S1-1))*.85+.15*(f-1)/(S1-1); p=Vector((4.05-1.0*u,-7.3+.95*u,.62+.10*u)); a=Vector((-.10,-1.2,1.33)); L=26; foc=(p-Vector((.9,-2.7,1.2))).length; fs=4.0
    elif f<=S2:
        u=(f-S1-1)/(S2-S1-1); p=Vector((1.95-.20*u,-4.75+.12*u,1.02+.02*u)); a=Vector((.50,-2.75,1.20)); L=48; foc=(p-Vector((.80,-2.85,1.10))).length; fs=2.2
    else:
        u=smooth((f-S2-1)/(F-S2-1)); p=Vector((-.95+.55*u,-6.6-1.15*u,.34+.05*u)); a=Vector((-.02,-2.6,1.24)); L=25; foc=(p-Vector((0,-2.85,1.2))).length; fs=4.0
    j=shake[f]; h=Vector((noise.noise((f*.06,0,0)),noise.noise((f*.06,9,0)),noise.noise((f*.06,0,9))))*.012
    if f>=128: h+=Vector((noise.noise((f*.9,3,0)),0,noise.noise((f*.9,0,5))))*.006*j
    if REST: h=Vector((0,0,0))
    cam.location=p+h; cam.rotation_euler=(a+h*.5-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=L; cam.data.dof.focus_distance=foc; cam.data.dof.aperture_fstop=fs
def setframe(f):
    global REST
    REST=True; setcam(f); REST=False; j=0
    T.location=(noise.noise((f*1.7,0,0))*.007*j,noise.noise((f*1.3,4,0))*.004*j,noise.noise((f*1.9,0,7))*.012*j); T.rotation_euler=(noise.noise((f*1.5,2,2))*.0035*j,noise.noise((f*1.6,8,1))*.008*j,0)
    WELD.data.energy=420 if f<=S1 else 0; pass
    for q in HL: q.data.energy=9000 if f>S1 else 0
    hv=1 if f>S1 else 0; LAMP.node_tree.nodes["LEVEL"].inputs[1].default_value=60*hv
    AMBER.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=7*hv; CABL.data.energy=2.5*hv
    sw=.012*math.sin(f*.12)+(.05*math.exp(-(f-128)/60)*math.sin((f-128)*.33) if f>=128 else 0)
    LE.rotation_euler=(sw*.6,sw,0)
    for i,c in enumerate(CH): c.rotation_euler=(sw*.7*(1+i*.2),-sw*(.8+i*.15),i)
    bpy.context.view_layer.update()
state["truck"]=[]
for f in range(1,F+1):
    setcam(f); j=shake[f]; T.location=(noise.noise((f*1.7,0,0))*.007*j,noise.noise((f*1.3,4,0))*.004*j,noise.noise((f*1.9,0,7))*.012*j); T.rotation_euler=(noise.noise((f*1.5,2,2))*.0035*j,noise.noise((f*1.6,8,1))*.008*j,0)
    bpy.context.view_layer.update(); state["cam"].append(dict(m=[list(r) for r in cam.matrix_world],lens=cam.data.lens)); state["truck"].append([list(r) for r in T.matrix_world])
json.dump(state,open("state.json","w"))
# ---------- render
sc.render.engine="CYCLES"; cy=sc.cycles; cy.device="CPU"; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.use_denoising=False; cy.denoiser="OPENIMAGEDENOISE"; cy.denoising_prefilter="FAST"
cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.transmission_bounces=1; cy.sample_clamp_indirect=3; cy.blur_glossy=.6; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_light_tree=True
sc.render.use_persistent_data=True; vl=sc.view_layers[0]; vl.use_pass_z=True; vl.use_pass_object_index=True; vl.use_pass_position=False; vl.cycles.denoising_store_passes=True
im=sc.render.image_settings
try: im.media_type="MULTI_LAYER_IMAGE"
except Exception: pass
im.file_format="OPEN_EXR_MULTILAYER"; im.color_depth="16"; im.exr_codec="ZIP"
def args(k,d): return sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
rw,rh=map(int,args("--res","960x402").split("x")); sc.render.resolution_x=rw; sc.render.resolution_y=rh; cy.samples=int(args("--spp","24")); out=args("--out","exr")
fr=args("--frames",""); L=[]
for p in fr.split(","):
    if "-" in p: a,b=p.split("-"); b,*st=b.split(":"); L+=list(range(int(a),int(b)+1,int(st[0]) if st else 1))
    elif p: L.append(int(p))
print("objects",len(bpy.data.objects),flush=True)
import os
for f in L:
    fn=os.path.abspath(f"{out}/f{f:04d}.exr")
    if os.path.exists(fn): continue
    t0=time.time(); setframe(f); cy.seed=f; sc.render.filepath=fn; bpy.ops.render.render(write_still=True); print("F",f,round(time.time()-t0,1),flush=True)
if "--save" in sys.argv: setframe(200); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("canh1.blend"))
