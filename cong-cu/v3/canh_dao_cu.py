"""Xá Lộ 2097: cận cảnh gara, phố và hộp đen. Chỉ xuất ảnh PNG tĩnh."""
import bpy, bmesh, json, math, sys, time, resource
from datetime import date
from pathlib import Path
from shutil import copyfile
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SCOPES = {"CANH-001", "CANH-004", "DAOCU-048"}

class Asset:
    def __init__(self, record):
        self.c = record["code"]; self.p = self.c + "_v3_"
        self.out = ROOT / record["dir"] / "v3"; self.out.mkdir(exist_ok=True)
        self.base = self.out.parent / "v2" / (self.c + ".blend")
        bpy.ops.wm.open_mainfile(filepath=str(self.base), load_ui=False)
        self.s = bpy.context.scene
        assert self.s.unit_settings.system == "METRIC"
        assert self.base.exists()
        self.original = {o.name: (o.type, o.parent.name if o.parent else None, tuple(tuple(row) for row in o.matrix_basis)) for o in self.s.objects}
        self.coll = bpy.data.collections.new(self.p+"chi_tiet"); self.s.collection.children.link(self.coll)
        self.font=bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",check_existing=True)
        self.bench=[]
    def obj(self, n, data, v, m=None, parent=None):
        o=bpy.data.objects.new(self.p+n,data); self.coll.objects.link(o); o.parent=parent; o.location=v
        if m: data.materials.append(m)
        return o
    def mat(self,n,rgb,rough=.55,metal=.0,metric=0,amp=0,em=0):
        m=bpy.data.materials.new(self.p+n);m.use_nodes=True
        nt=m.node_tree;nd=nt.nodes;lk=nt.links;b=nd.get("Principled BSDF")
        b.inputs["Base Color"].default_value=(*rgb,1);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal
        b.inputs["Emission Color"].default_value=(*rgb,1);b.inputs["Emission Strength"].default_value=em
        if metric and amp:
            co=nd.new("ShaderNodeTexCoord");co.label="Đơn vị mét — hình học thực"
            q=nd.new("ShaderNodeTexNoise");q.inputs["Scale"].default_value=metric;q.inputs["Detail"].default_value=2.3
            lk.new(co.outputs["Object"],q.inputs["Vector"])
            n=nd.new("ShaderNodeBump");n.inputs["Strength"].default_value=.22;n.inputs["Distance"].default_value=amp
            lk.new(q.outputs["Fac"],n.inputs["Height"]);lk.new(n.outputs["Normal"],b.inputs["Normal"])
        return m
    def mesh(self,n,bm,m,v,parent,bevel):
        me=bpy.data.meshes.new(self.p+n);bm.to_mesh(me);bm.free()
        o=self.obj(n,me,v,m,parent)
        if bevel:
            b=o.modifiers.new("V3 chamfer", "BEVEL");b.width=bevel;b.segments=(1 if self.c=="DAOCU-048" else 2);b.affect="EDGES"
        return o
    def box(self,n,v,d,m,b=.006,parent=None):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=d,verts=bm.verts)
        return self.mesh(n,bm,m,v,parent,b)
    def cyl(self,n,v,r,h,m,N=16,rot=(0,0,0),parent=None,b=.0009):
        bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=N,radius1=r,radius2=r,depth=h)
        o=self.mesh(n,bm,m,v,parent,b);o.rotation_euler=rot
        for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
        return o
    def tube(self,n,pts,r,m):
        cr=bpy.data.curves.new(self.p+n,"CURVE");cr.dimensions="3D";cr.bevel_resolution=1;cr.bevel_depth=r
        q=cr.splines.new("POLY");q.points.add(len(pts)-1)
        for p,v in zip(q.points,pts):p.co=(*v,1)
        return self.obj(n,cr,(0,0,0),m)
    def chars(self,n,word,v,h,m,mode="front",parent=None):
        d=bpy.data.curves.new(self.p+n,"FONT");d.font=self.font;d.body=word;d.align_x="CENTER";d.size=h;d.extrude=h*.026
        if self.c=="DAOCU-048":d.resolution_u=5
        ob=self.obj(n,d,v,m,parent)
        if mode=="front":ob.rotation_euler.x=math.pi/2
        return ob
    def aim(self,o,target):
        o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    def area(self,n,v,target,w,color,size):
        d=bpy.data.lights.new(self.p+n,"AREA");d.energy=w;d.color=color;d.shape="DISK";d.size=size
        o=self.obj(n,d,v);self.aim(o,target);o.hide_render=True;self.bench.append(o);return o
    def cam(self,n,v,t,lens):
        d=bpy.data.cameras.new(self.p+n);d.lens=lens;d.clip_start=.012;d.clip_end=500
        o=self.obj(n,d,v);self.aim(o,t);return o

def garage(a):
    alloy=a.mat("thep_ban",(.22,.24,.27),.42,.69,125,.0011)
    oxide=a.mat("ri_mat_dich",(.19,.071,.039),.76,.21,142,.0021)
    blue=a.mat("son_tu_xanh_dau",(.025,.107,.107),.53,.25,104,.0013)
    w=a.mat("giay_cu",(.57,.44,.25),.74,0,177,.0005)
    enamel=a.mat("vang_do_kho",(.79,.401,.057),.65,.09)
    shadow=a.mat("son_den",(.027,.028,.024),.69)
    matte_oil=a.mat("vet_dau_bao_tri",(.055,.043,.024),.56,.10,335,.0007)
    wall=a.mat("be_tong_ham_am",(.105,.099,.087),.82,.035,111,.003)
    # The old pit had no end walls, exposing the world under disconnected treads.
    for y1 in (-2.975,2.975):
        a.box("vet_dong_dau_ham",(0,y1,-.738),(2.31,.11,1.31),wall,.016)
    for n in range(4):
        y1=2.9-n*.24; z=-.14-n*.24
        a.box("mat_dung_bac",(0,y1-.106,z-.106),(1.10,.025,.224),wall,.004)
    for x1 in (-.47,.47):
        beam=a.box("xuongeo_bac_ham",(x1,2.409,-.785),(.064,1.56,.12),alloy,.006)
        beam.rotation_euler.x=math.radians(45)
    for x1 in (-.65,.65):
        a.tube("noi_tay_nam_vao_gia",[(x1,1.79,-.16),(x1,1.75,-.40),(x1,1.94,-1.001)],.023,alloy)
        a.box("ban_neo_tay_nam",(x1,1.94,-1.018),(.122,.149,.032),oxide,.005)
        for dx in (-.037,.037):a.cyl("bu_long_day_tay_nam",(x1+dx,1.94,-.997),.012,.011,alloy,8)
    cool=a.mat("trang_muc",(.72,.74,.70),.71)
    # Pegboard at original bench, amber ink and hand-worn hardware around the two focal points.
    a.box("bang_treo_noi",(-5.42,.72,1.69),(.063,1.84,.89),blue,.009)
    for i in range(17):
        for j in range(8):
            if (i in range(1,6) and j in range(3,6)) or (i in range(8,13) and j in range(2,6)):continue
            a.cyl("lo_bang_treo",(-5.383,-.077+i*.101,1.32+j*.102),.011,.003,shadow,10,(0,math.pi/2,0),b=0)
    for y in (-.06,1.50):
        for z in (1.30,2.06): a.cyl("dinh_bang",(-5.372,y,z),.017,.013,alloy,8,(0,math.pi/2,0))
    # Repurposed drawer just below the worktop, with replaced pull and visible tool marks.
    a.box("hop_ngan_keo",(-4.43,.42,.697),(.92,.88,.30),blue,.016)
    for i in range(3):
        z=.61+i*.087
        a.box("mat_keo",(-3.957,.42,z),(.055,.854,.079),blue,.008)
        a.tube("quai_keo",[(-3.92,.25,z+.008),(-3.87,.25,z+.008),(-3.87,.59,z+.008),(-3.92,.59,z+.008)],.010,alloy)
        for y in (.276,.564): a.cyl("vit_quai",(-3.917,y,z+.008),.009,.006,alloy,8,(0,math.pi/2,0))
    tray=(-4.03,.46,.968)
    a.box("khay_kim_loai",tray,(.258,.40,.018),oxide,.006)
    for x in (tray[0]-.123,tray[0]+.123):a.box("vien_khay",(x,tray[1],.99),(.014,.396,.032),alloy,.003)
    for y in (tray[1]-.194,tray[1]+.194):a.box("vien_khay",(tray[0],y,.99),(.25,.012,.032),alloy,.003)
    for i,(x,y) in enumerate([(-4.086,.42),(-4.046,.606),(-4.04,.375),(-4.115,.568)]):
        a.cyl("ecu_treo_sua",(x,y,.994),.019+i*.0005,.017,alloy,6)
        a.cyl("lo_ecu",(x,y,1.003),.009,.002,shadow,14,b=0)
    # Hand-stained loose rings by the tray footprint and along the original bench's long edge.
    for i,(xx,yy,rr) in enumerate([(-4.24,.33,.094),(-4.21,.41,.052),(-3.96,.20,.034),(-4.37,.54,.032)]):
        coords=[]
        for j in range(48):
            theta=2*math.pi*j/47
            r=rr*(1+.09*math.sin(5*theta+i)+.05*math.cos(11*theta))
            coords.append((xx+r*math.sin(theta),yy+r*math.cos(theta),.9559+.0003*i))
        a.tube("vet_vong_dau_ban",coords,.0018+.0005*(i%2),matte_oil)
    for j in range(11):
        x=-3.98-.011*(j%4);y=-.14+j*.047
        q=a.box("vet_xuoc_ban",(x,y,.9556),(.051+(j%3)*.013,.004,.0011),oxide,.00045)
        q.rotation_euler.z=.31+.23*(j%4)
    paper=a.box("phieu_sua",(-4.20,-.17,.957),(.39,.295,.004),w,.001)
    a.chars("giay_tieu_de","XUONG 09",(-4.20,-.085,.96),.036,shadow,"top")
    a.chars("giay_dong_1","KIEM TRA DAU",(-4.20,-.15,.96),.020,shadow,"top")
    a.chars("giay_dong_2","TRAM  02 / 17",(-4.20,-.20,.96),.021,shadow,"top")
    for i in range(4):
        a.box("hang_kiem_tra",(-4.20,-.234-i*.012,.9605),(.248,.0015,.001),oxide,0)
    for j,y in enumerate((-2.79,-1.41,-.03,1.38,2.56)):
        for x in (-1.32,1.32):
            a.cyl("bu_long_vien_ham",(x,y,.067),.011,.014,alloy,6)
            a.box("vet_vang_ranh",(x,y+.06,.063),(.069,.026,.002),enamel,.001)
    # Grit reserved only for worn edges; line lengths 10–60 mm, not a whole-surface noise coating.
    for i in range(18):
        y=-2.03+i*.056
        a.box("tam_vet_mon",(-1.319+(.013 if i%2 else -.008),y,.0626),(.007+.002*(i%3),.016+.006*(i%5),.0012),alloy,.00035)
    # Clock turned to face the room without touching existing object's orientation.
    a.cyl("mat_dong_ho_duoi",(-3.9,8.62,3.15),.343,.026,shadow,48,(math.pi/2,0,0),b=.002)
    for i in range(12):
        v=2*math.pi*i/12;x=-3.9+.281*math.sin(v);z=3.15+.281*math.cos(v)
        q=a.box("vach_gio",(x,8.601,z),(.018,.009,.041 if i%3==0 else .024),cool,.003)
        q.rotation_euler.y=v
    for v,l,b,n in ((-.87,.15,.017,"kim_gio"),(1.34,.226,.011,"kim_phut")):
        q=a.box(n,(-3.9+.5*l*math.sin(v),8.59,3.15+.5*l*math.cos(v)),(b,.009,l),enamel,.002)
        q.rotation_euler.y=v
    a.area("QA_ban_sang",(-3.15,-.9,2.15),(-4.19,.11,.96),116,(.89,.93,1),.90)
    a.area("QA_ban_suon",(-5.25,1.28,1.84),(-4.19,.11,.96),61,(1,.66,.37),.65)
    return [(a.s.camera,"preview.png",False),(a.cam("cam_tap_khay",(-3.24,-.82,1.61),(-4.20,.115,.94),51),"goc-02-can-10mm.png",True),(a.cam("cam_vien_ham",(2.98,-1.05,1.61),(1.32,.56,.44),43),"goc-03-vien_ham.png",False)], {
        "vung_can_canh":"Bàn thợ + viền hầm + mặt đồng hồ", "kich_thuoc_chi_tiet_m":[.010,.011,.017,.026,.041],"mat_bang_gara_m":[12,18],
        "gioi_han":"Chi tiết tập trung quanh bàn và mép hầm; không áp 1 cm cho mái và nền toàn cảnh."}

def city(a):
    stone=a.mat("be_tong_vat_dau",(.136,.139,.148),.82,.03,127,.0023)
    alloy=a.mat("den_cau_cong",(.084,.093,.096),.51,.73,143,.0011)
    dirt=a.mat("vet_o_nuoc",(.026,.033,.035),.28,.10,84,.001)
    ink=a.mat("son_xuong_sang",(.73,.38,.057),.49,.03,183,.00045,em=.075)
    pale=a.mat("chu_kem",(.65,.74,.69),.61,0,em=.055)
    petrol=a.mat("ceramic_xanh",(.023,.124,.141),.38,.32,170,.0012)
    hot=a.mat("quang_xuong",(.9,.39,.08),.41,.08,em=1.85)
    cold=a.mat("quang_lanh",(.115,.46,.64),.42,.02,em=.71)
    # Cutout look created with real negative gaps against an inset dark base.
    for sign in (-1,1):
        for j in range(20):
            y=-20.85+j*.61
            a.box("vien_bo_via",(sign*4.02,y,.073),(.23,.595,.146),stone,.011)
        a.box("be_via",(sign*4.72,-15.1,.058),(1.17,12.18,.116),stone,.010)
    x=3.79;y=-12.4
    a.box("bong_khe_cong",(x,y,.021),(.44,.70,.025),dirt,.007)
    for xp in (x-.204,x+.204):a.box("khung_song",(xp,y,.047),(.027,.68,.025),alloy,.004)
    for yp in (y-.326,y+.326):a.box("khung_song",(x,yp,.049),(.42,.029,.029),alloy,.004)
    for j in range(13):
        a.box("song_thoat",(x,y-.286+j*.048,.052),(.397,.026,.025),alloy,.004)
    for xp in (x-.211,x+.211):
        for yp in (y-.299,y+.299):a.cyl("vit_nap_cong",(xp,yp,.069),.010,.010,stone,6)
    # Sole track: slight puddle just at the downhill face, not a mirror coating on street.
    for i in range(13):
        y1=-12.8-i*.083
        a.box("vet_nuoc_mep_cong",(3.88-(i%5)*.023,y1,.0104),(.137+(i%3)*.046,.11,.0017),dirt,.0004)
    for i in range(3):
        t=a.box("mui_huong_via",(3.33-i*.075,-12.60+i*.123,.011),(.025,.14,.003),ink,.001);t.rotation_euler.z=(-.7,.7,.7)[i]
    # Fictional maintenance marker on existing east gate, no real-world branding.
    p=(4.8,-10.263,1.22)
    a.box("bien_bao_tri",p,(.445,.037,.324),petrol,.015)
    for xp in (p[0]-.193,p[0]+.193):
        for z in (p[2]-.132,p[2]+.132):a.cyl("dinh_bien",(xp,-10.288,z),.010,.013,alloy,6,(math.pi/2,0,0))
    a.chars("chu_quan","QUAN 09",(4.8,-10.288,1.249),.067,pale)
    a.chars("chu_tram","TRAM THOAT 04",(4.8,-10.289,1.158),.030,ink)
    a.box("den_bien",(4.8,-10.30,1.40),(.243,.031,.028),hot,.006)
    for qn,px in [("Tay",-4.8),("Dong",4.8)]:
        for i in range(4):a.box("chi_tiet_cong_"+qn,(px-.176+i*.116,-10.261,2.29),(.044,.016,.066),cold,.005)
    a.area("QA_cong_lanh",(3.03,-12.9,1.4),(4.06,-11.9,.25),90,(.58,.79,1),.75)
    a.area("QA_cong_am",(5.27,-11.75,2.13),(3.86,-12.2,.16),124,(1,.61,.27),.94)
    return [(a.s.camera,"preview.png",False),(a.cam("cam_pho_cong",(1.10,-16.9,1.79),(3.91,-9.4,1.20),35),"goc-02-gate.png",True),(a.cam("cam_song_cong",(3.11,-13.47,.71),(3.83,-12.44,.055),49),"goc-03-can-10mm.png",True)],{
        "vung_can_canh":"Rãnh nước thật, vỉa hè, biển/trạm 04; skyline và ba quận giữ từ V2.",
        "kich_thuoc_chi_tiet_m":[.010,.011,.021,.026],"kich_thuoc_nap_cong_m":[.44,.70],
        "gioi_han":"Vùng 1 cm chỉ quanh cửa vào và rãnh; không tuyên bố chi tiết 1 cm toàn đô thị."}

def recorder(a):
    black=a.mat("np_goi_day",(.022,.029,.028),.45,.48,512,.00042)
    copper=a.mat("dong_ri",(.23,.075,.021),.48,.77,208,.00033)
    steel=a.mat("inox_vit_bac",(.269,.285,.282),.40,.68,372,.00022)
    green=a.mat("bang_chip",(.038,.112,.080),.52,.12,190,.00043)
    amber=a.mat("nguon_cam",(.82,.388,.087),.48,.12,em=.43)
    cream=a.mat("chu_cu",(.61,.67,.62),.48,.0,em=.052)
    grease=a.mat("dau_am_gan_vit",(.108,.054,.026),.73,.30,470,.00054)
    worn=a.mat("den_song_chiu_luc",(.054,.061,.056),.71,.43,261,.00059)
    silver=a.mat("bet_vet_mon_khoa",(.262,.266,.22),.65,.62,411,.00024)
    # Selective mottle to darken the inherited exterior; old transforms, object names and envelopes stay unchanged.
    face=a.s.objects[a.c+"_mat"]
    a.s.objects[a.c+"_vo"].data.materials[0]=worn
    warm=a.mat("cam_xin_xuoc",(.27,.074,.038),.59,.26,303,.00054)
    face.data.materials[0]=warm
    for xp in (-.221,.221):
        a.box("ray_bat_ngoai",(xp,.017,.027),(.042,.272,.040),worn,.005)
        for yp in (-.068,.105):
            a.cyl("vit_de",(xp,yp,.051),.014,.011,silver,8,b=.001)
    lid=a.obj("cum_nap_thao",None,(0,0,0));lid.empty_display_type="SINGLE_ARROW";lid.empty_display_size=.14
    lid["huong_thao"]="Tách cụm nắp theo +Z; không đổi phụ thuộc V2.";lid["khoang_thao_m"]=.14
    a.box("nap_thao_duoc",(0,.02,.29),(.37,.251,.016),black,.008,lid)
    for xp in (-.128,.128):
        for yp in (-.064,.104):
            a.cyl("da_dau_quanh_vit",(xp,yp,.298),.021,.003,grease,12,parent=lid,b=.0005)
            a.cyl("vit_nap_tron",(xp,yp,.301),.014,.009,steel,12,parent=lid)
            a.box("vit_ray",(xp,yp,.306),(.017,.002,.001),black,.0003,lid)
    for i in range(8):
        x=-.163+.027*i;y=-.091+.003*(i%3)
        scratch=a.box("vet_go_vit",(x,y,.2984),(.008+.002*(i%2),.004,.0013),silver,.0002,lid)
        scratch.rotation_euler.z=-.2+.17*(i%3)
    # Lip is reachable and clearly seats over a continuous compressed seal in the closed state.
    for x in (-.177,.177): a.box("moi_nap_doc",(x,.022,.281),(.009,.226,.015),black,.002,lid)
    for y in (-.091,.135): a.box("moi_nap_ngang",(0,y,.281),(.348,.009,.015),black,.002,lid)
    a.box("bang_so",(0,.035,.299),(.205,.094,.003),steel,.004,lid)
    a.chars("so_dap","TS // 048",(0,.048,.302),.039,black,"top",lid)
    a.chars("dong_dap","BỘ GHI DỮ LIỆU",(0,.008,.302),.016,black,"top",lid)
    for i in range(12):
        x=.040+i*.011
        a.box("van_lam_mat",(x,.112,.301),(.006,.031,.0018),copper,.001,lid)
    # Raised gasket and removable data tray independent of the lid; no modifications to V2 mount or housing.
    for x in (-.171,.171):a.box("gioang_doc",(x,.019,.279),(.009,.231,.011),green,.002)
    for y in (-.093,.131):a.box("gioang_ngang",(0,y,.279),(.339,.009,.011),green,.002)
    a.box("tray_bo_nho",(0,.018,.282),(.308,.206,.009),green,.004)
    a.box("chip_chinh",(-.045,.005,.290),(.117,.081,.013),black,.004)
    for i in range(10):
        x=-.093+i*.0107
        for y in (-.039,.052):a.box("chan_chip",(x,y,.289),(.004,.015,.003),copper,.0008)
    a.box("bo_socket",(.074,.018,.290),(.080,.129,.012),steel,.002)
    for i in range(5):a.box("pin_socket",(.048+i*.013,.01,.298),(.007,.077,.004),copper,.001)
    for i,(label,x) in enumerate([("NGUỒN",-.105),("GHI",0),("KHÓA",.105)]):a.chars("chu_mat_"+str(i),label,(x,-.159,.130),.016,cream)
    a.area("QA_pan_left",(-.65,-.60,.83),(0,-.03,.205),66,(1,.76,.48),.58)
    a.area("QA_pan_edge",(.52,.37,.78),(0,.03,.22),85,(.48,.68,1),.55)
    return [(a.cam("cam_hop_ngoai",(.62,-.82,.57),(0,-.01,.139),52),"preview.png",True),
            (a.cam("cam_mat_hop",(.273,-.575,.345),(.010,-.126,.168),51),"goc-02-nhan.png",True),
            (a.cam("cam_hop_mo",(.53,-.65,.58),(0,.01,.326),58),"goc-03-nap-thao.png",True)],{
        "cum_nap":lid.name,"co_canh_thao_nap_m":.14,"vo_V2_m":[.44,.30,.272],
        "gioi_han":"Chưa thử lắp trực tiếp vào Trâu Sắt trên tọa độ cảnh; giữ nguyên thân và gốc DAOCU-048."}

def add_path(a, aim):
    guide=next(o for o in a.s.objects if o.type=="CURVE" and "guong_duong_may" in o.name)
    guide.data.use_path=True
    target=a.obj("route_target",None,aim);target.empty_display_size=.16
    cam=a.cam("cam_route_kiem_tra",(0,0,0),aim,33)
    f=cam.constraints.new("FOLLOW_PATH");f.target=guide;f.use_fixed_location=True
    g=cam.constraints.new("TRACK_TO");g.target=target;g.track_axis="TRACK_NEGATIVE_Z";g.up_axis="UP_Y"
    for k,j in ((1,0.0),(49,.5),(97,1.0)):
        f.offset_factor=j;f.keyframe_insert("offset_factor",frame=k)
    samples=[]
    for frame in (1,25,49,73,97):
        a.s.frame_set(frame)
        q=cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
        samples.append({"frame":frame,"pos_m":[round(x,4) for x in q.matrix_world.translation],"nhin":[round(x,4) for x in (q.matrix_world.to_quaternion()@Vector((0,0,-1)))]})
    a.s.frame_set(1)
    dist=sum((Vector(i["pos_m"])-Vector(j["pos_m"])).length for i,j in zip(samples,samples[1:]))
    assert dist>1, samples
    return {"camera":cam.name,"guide":guide.name,"vo_tuyen_diem_m":samples,"do_dai_chan_m":round(dist,3),"timing":"chỉ kiểm transform trong Blender, không render phim"}

def measure(a):
    tri=0;bad=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in a.s.objects:
        if o.hide_render or o.type not in {"MESH","CURVE","FONT"} or o.name==a.c+"_nen":continue
        v=o.evaluated_get(dg);m=v.to_mesh()
        if not m:continue
        m.calc_loop_triangles();tri+=len(m.loop_triangles)
        if not all(math.isfinite(x) for p in m.vertices for x in p.co):bad.append(o.name)
        v.to_mesh_clear()
    assert not bad,bad
    return tri

def run(code):
    t=time.monotonic()
    record=next(r for r in json.loads((ROOT/"bao-cao/v2-phim-01/ma-tran.json").read_text())["assets"] if r["code"]==code)
    a=Asset(record);s=a.s
    views,info={"CANH-001":garage,"CANH-004":city,"DAOCU-048":recorder}[code](a)
    if code=="CANH-001":info["camera_path"]=add_path(a,(0,2.3,1.2))
    if code=="CANH-004":info["camera_path"]=add_path(a,(0,21.,8.5))
    assert all(a.original[o.name]==(o.type,o.parent.name if o.parent else None,tuple(tuple(row) for row in o.matrix_basis)) for o in s.objects if o.name in a.original)
    assert all(s.objects.get(n) for n in a.original)
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=(14 if code=="DAOCU-048" else 16);s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.085
    s.render.threads_mode="FIXED";s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360
    s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.view_settings.view_transform="AgX";s.camera=views[0][0]
    for o in a.bench:o.hide_render=not views[0][2]
    tri=measure(a);assert tri <= (20000 if code.startswith("DAOCU") else 100000),(code,tri)
    bpy.context.preferences.filepaths.save_version=0
    copyfile(Path(__file__).with_name("canh-dejavu-LICENSE.txt"),a.out/"DEJAVU-LICENSE.txt")
    s.render.filepath="//preview.png";bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out/(code+".blend")),compress=True)
    stats={}
    for cam,name,lights in views:
        s.camera=cam
        for o in a.bench:o.hide_render=not lights
        if code=="DAOCU-048":
            lid=bpy.data.objects[info["cum_nap"]]
            lid.location.z=.14 if "nap-thao" in name else 0
        s.render.filepath=str(a.out/name);st=time.monotonic()
        bpy.ops.render.render(write_still=True)
        stats[name]={"camera":cam.name,"giay":round(time.monotonic()-st,2),"QA_fill":lights}
    rss=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)
    if code.startswith("CANH"):assert rss<5120,rss
    cert={"ma":code,"cap":"V3","trang_thai":"Chờ QA độc lập","nguon":str(a.base.relative_to(ROOT)),
        "giay_phep":"Hình học, chữ/phông bố cục và shader mới tự dựng; giữ giấy phép V2; DejaVu Sans Bold do DejaVu/Bitstream cấp; đọc DEJAVU-LICENSE.txt đi kèm.",
        "anh_px":[640,360],"seed":2097,"tam_giac":tri,"so_object_V2_giu_nguyen":len(a.original),
        "render":stats,"time_total_s":round(time.monotonic()-t,2),"rss_dinh_MiB":rss,"blender":bpy.app.version_string,"cycles_CPU_OIDN":True,
        "giay_phep_font":"DEJAVU-LICENSE.txt","cap_nhat":date.today().isoformat(),
        "phien_ban_cong_cu":bpy.app.version_string+" / Cycles CPU OIDN",
        "ghi_chu":info,"khong_phim":"Chỉ ảnh PNG tĩnh. Chưa tự chấm V2/V3."}
    (a.out/"status.json").write_text(json.dumps(cert,ensure_ascii=False,indent=2)+"\n")
    print("V3_SETS_OK",code,tri,stats,rss,flush=True)

if __name__ == "__main__":
    requested=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sorted(SCOPES)
    assert set(requested)<=SCOPES
    for k in requested:run(k)
