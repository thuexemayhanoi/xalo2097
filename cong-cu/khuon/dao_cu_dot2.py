"""Đạo cụ V1 đợt 2, mô hình ngoài nguyên bản, không cấu tạo vận hành."""
from pathlib import Path
import bpy,sys,math,time,resource,random,json
from mathutils import Vector
from math import pi,cos,sin
def build(code,where):
 out=Path(where);out.mkdir(parents=True,exist_ok=True);k=int(code[-3:]);t=time.monotonic();rnd=random.Random(2097000+k)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
 def coll(n):
  c=bpy.data.collections.new(code+'_'+n);s.collection.children.link(c);return c
 stage=coll('preview'); group=coll('asset')
 anchor=bpy.data.objects.new(code+'_root',None);group.objects.link(anchor)
 twin=51<=k<=75; off=0; parent=anchor
 def md(n,col,r=.58,met=0,bad=None,glow=0,trans=0):
  m=bpy.data.materials.new(code+'_'+n);m.diffuse_color=(*col,1);m.use_nodes=True
  N=m.node_tree.nodes;L=m.node_tree.links;a=N['Principled BSDF'];a.inputs['Base Color'].default_value=(*col,1);a.inputs['Metallic'].default_value=met;a.inputs['Roughness'].default_value=r;a.inputs['Transmission Weight'].default_value=trans
  if glow:a.inputs['Emission Color'].default_value=(*col,1);a.inputs['Emission Strength'].default_value=glow
  if bad:
   tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=7.5;no.inputs['Detail'].default_value=4;L.new(tc.outputs['Generated'],no.inputs[0]);b=N.new('ShaderNodeValToRGB');b.color_ramp.elements[0].position=.38;b.color_ramp.elements[0].color=(*col,1);b.color_ramp.elements[1].position=.73;b.color_ramp.elements[1].color=(*bad,1);L.new(no.outputs[0],b.inputs[0]);L.new(b.outputs[0],a.inputs[0])
  return m
 tire=md('cao_su',(.024,.028,.028),.85,0,(.066,.055,.039))
 steel=md('thep',(.28,.31,.32),.46,.67);dark=md('gang',(.065,.076,.079),.59,.56)
 orange=md('son_vang',(.61,.32,.056),.52,.34); cream=md('mau_chu',(.79,.67,.44),.55)
 olive=md('son_xanh',(.14,.216,.187),.54,.42);paper=md('giay',(.51,.429,.268),.78)
 ice=md('anh_tin_hieu',(.89,.208,.037),.37,.18,glow=2.0,trans=.22)
 amber=md('den_vang_nhe',(.94,.61,.23),.42,.13,glow=1.45)
 glass=md('kinh',(.82,.88,.78),.12,0,trans=.88)
 def bind(o,n,m,p=True):
  o.name=code+'_'+n
  for g in tuple(o.users_collection):g.objects.unlink(o)
  (group if p else stage).objects.link(o)
  if m:o.data.materials.append(m)
  if p:o.parent=parent
  return o
 def box(n,p,sz,m,b=.012,rotation=(0,0,0)):
  bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rotation);o=bind(bpy.context.object,n,m);o.dimensions=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if b:q=o.modifiers.new('bo canh','BEVEL');q.width=b;q.segments=1;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 def cyl(n,p,r,h,m,axis='z',N=20):
  rot=(0,pi/2,0) if axis=='x' else ((pi/2,0,0) if axis=='y' else (0,0,0))
  bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=h,location=p,rotation=rot);o=bind(bpy.context.object,n,m)
  for f in o.data.polygons:
   if len(f.vertices)==4:f.use_smooth=True
  q=o.modifiers.new('mep','BEVEL');q.width=min(r*.12,h*.18,.008);q.segments=1;o.modifiers.new('normal','WEIGHTED_NORMAL')
  return o
 def lathe(n,p,profile,m,steps=24,caps=True):
  v=[];f=[]
  for r,z in profile:
   for j in range(steps):a=j*2*pi/steps;v.append((r*cos(a),r*sin(a),z))
  for i in range(len(profile)-1):
   for j in range(steps):a=i*steps+j;b=i*steps+(j+1)%steps;f.append((a,b,b+steps,a+steps))
  if caps:f.extend([tuple(reversed(range(steps))),tuple(range(len(v)-steps,len(v)))])
  me=bpy.data.meshes.new(code+'_'+n);me.from_pydata(v,[],f);me.update();me.materials.append(m)
  for q in me.polygons:
   if len(q.vertices)==4:q.use_smooth=True
  o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent;o.location=p;return o
 def line(n,p,r,m,closed=False):
  d=bpy.data.curves.new(code+'_'+n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=0;d.resolution_u=1;d.use_fill_caps=True
  s0=d.splines.new('POLY');s0.points.add(len(p)-1)
  for z,a in zip(s0.points,p):z.co=(*a,1)
  s0.use_cyclic_u=closed
  o=bpy.data.objects.new(d.name,d);group.objects.link(o);o.parent=parent;o.data.materials.append(m);return o
 def badge(n,phrase,p,size,m=cream):
  c=bpy.data.curves.new(code+'_'+n,'FONT');c.body=phrase;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.resolution_u=3
  o=bpy.data.objects.new(c.name,c);group.objects.link(o);o.parent=parent;o.location=p;o.rotation_euler.x=pi/2;o.data.materials.append(m)
 def origin(n,x):
  o=bpy.data.objects.new(code+'_'+n,None);group.objects.link(o);o.parent=anchor;o.location.x=x;return o
 target=(0,0,.15);span=.95
 if k==28:
  s0=.526;steps=48;profile=[(.31,-.185),(.34,-.214),(.435,-.210),(.514,-.166),(.526,-.12),(.538,.037),(.521,.173),(.46,.213),(.35,.218),(.31,.17),(.31,-.185)]
  v=[(rr*cos(j*2*pi/steps),y,s0+rr*sin(j*2*pi/steps)) for rr,y in profile for j in range(steps)]
  f=[(i*steps+j,i*steps+(j+1)%steps,(i+1)*steps+(j+1)%steps,(i+1)*steps+j) for i in range(len(profile)-1) for j in range(steps)]
  me=bpy.data.meshes.new(code+'_lop_thao');me.from_pydata(v,[],f);me.materials.append(tire)
  o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=anchor
  for ff in me.polygons:ff.use_smooth=True
  for j in range(19):
   a=j*2*pi/19
   for side in (-1,1):
    aa=a+.087*side
    plate=box('gai_mon',( .529*cos(aa),side*.087,s0+.529*sin(aa) ),(.061,.126,.022),tire,.007,rotation=(0,pi/2-aa,0))
  cracks=md('nut_den',(.014,.015,.014),.84)
  for j in range(23):
   a=rnd.uniform(0,2*pi);ds=rnd.uniform(.015,.065)
   points=[((.465+x*.014)*cos(a+ds*x*.45),-.208+(x-1)*.006,s0+(.465+x*.014)*sin(a+ds*x*.45)) for x in range(3)]
   line('not_ran',points,.0029,cracks)
  target=(0,0,.53);span=2.26
 elif k==39:
  cyl('de_bat',(0,0,.042),.108,.084,dark)
  cyl('vien_kep',(0,0,.082),.103,.032,steel)
  lathe('chup_tin_hieu',(0,0,0),[(.083,.091),(.079,.192),(.070,.223),(.041,.242),(.01,.242)],ice)
  for i in range(12):
   a=i*pi/6;line('gan_kinh',[(.08*cos(a),.08*sin(a),.105),(.075*cos(a),.075*sin(a),.189),(.056*cos(a),.056*sin(a),.229)],.0027,orange)
  box('tam_chu',(0,-.107,.049),(.118,.021,.032),dark,.008)
  badge('so_thu','TÍN HIỆU',(0,-.119,.052),.021)
  target=(0,0,.124);span=.58
 elif k==49:
  box('vo_radio',(0,0,.084),(.341,.172,.168),olive,.022)
  box('mat_radio',(0,-.091,.093),(.322,.036,.139),dark,.017)
  box('kinh_tan_so',(-.061,-.113,.126),(.143,.012,.043),md('kinh_hu_cau',(.084,.18,.19),.31,.18),.006)
  badge('kenh','SÓNG 09',(-.061,-.121,.126),.021);badge('chu','TẦN SỐ',(-.06,-.117,.089),.013)
  for x in (-.118,-.044,.028,.107):
   cyl('nut',(x,-.120,.060),.018,.028,steel,'y',18)
  for z in (.089,.102,.115,.128,.141):
   box('khe_loa',(.100,-.116,z),(.092,.01,.004),steel,.002)
  line('ang_ten',[[(.126,.056,.16),(.172,.057,.249),(.224,.062,.402)][i] for i in range(3)],.006,steel)
  line('quai_radio',[(-.10,.019,.165),(-.10,.02,.212),(.099,.02,.212),(.099,.019,.165)],.013,dark)
  target=(.02,0,.182);span=.77
 else:
  sp={126: 4.29, 127: 2.5, 144: 3.73, 145: 0.73, 146: 1.54, 147: 4.76, 148: 2.57, 149: 5.92, 150: 2.85, 153: 3.83,135: 0.57, 152: 3.83,102: 0.84, 103: 1.3, 104: 0.79, 105: 0.78, 106: 1.72, 128: 5.93, 129: 2.6, 130: 6.24, 131: 0.221, 133: 1.54,54:.115,58:1.15,67:.58,68:.373,29:1.19,42:1.00,64:3.68,71:.19,74:1.05,115:1.62,132:.68,134:.52,139:1.80,151:4.30,92:1.94,136:2.46,137:1.47,138:1.27,140:4.23,141:.34,143:2.83,32:1.40,40:.55,50:.75,65:.73,66:.31,69:.27,70:.52,72:.56,89:2.63,90:2.88,51:.50,53:.64,55:.205,56:.68,57:.69,59:.43,60:.42,61:.39,62:.74,63:.96,73:.32,75:.55,76:.40,77:.83,78:.55,79:1.14,80:1.03,81:.77,82:1.19,83:.85,84:4.1,85:1.00,86:.62,87:1.10,88:.43,91:.41,93:2.86,94:2.83,95:1.01,96:3.84,97:6.76,98:.91,99:.92,100:1.97,101:2.22,107:.85,108:.47,109:.87,110:.64,111:1.20,112:.83,113:.81,114:.36,116:1.79,117:.92,118:.37,119:1.07,120:.63,121:.27,123:.37,124:.48,125:.89,142:.52}[k]
  for worn in ((0,1) if twin else (0,)):
   parent=origin('ban_da_dung' if worn else 'ban_moi',((-.52 if not worn else .52)*sp) if twin else 0)
   cm=md('vo_cu' if worn else 'vo_moi',(.52,.191,.055) if k in (51,59) else (.16,.257,.212),.54,.42,(.122,.094,.073) if worn else None)
   if k==32:
    box('khung_ket',(0,0,.242),(1.106,.115,.484),dark,.033)
    box('tam_ruot_gia',(0,-.063,.242),(1.01,.029,.387),steel,.013)
    for i in range(21):box('gan_ket_tinh',(-.461+i*.046,-.082,.242),(.018,.012,.343),dark,.003)
    for z in (.08,.404):
     box('tai_lap_tach',(0,-.005,z),(1.164,.082,.063),steel,.009)
     for x in(-.484,.481):cyl('cham_moc',(x,-.051,z),.026,.029,dark,'y',15)
    for sx in(-1,1):line('ong_ngoai_mau',[(sx*.511,.003,.315),(sx*.556,.055,.367),(sx*.557,.107,.416)],.028,steel)
   elif k==40:
    v=Path(__file__).resolve().parents[2]/'tai-san/MAY/MAY-001-trau-sat-dang-goc-xe-tai-doi-1998/MAY-001.blend'
    with bpy.data.libraries.load(str(v),link=False) as (available,target_model):
     assert 'MAY-001_lathe.004' in available.objects
     target_model.objects=['MAY-001_lathe.004']
    o=target_model.objects[0];group.objects.link(o)
    o.parent=parent;o.matrix_parent_inverse.identity();o.location=(0,0,.127);o.name=code+'_mieng_coi_cabin_noi_bo'
    box('chan_do_thao',(0,.077,.042),(.076,.125,.084),dark,.008)
    box('mat_long_moc',(0,.087,.008),(.135,.154,.016),steel,.009)
   elif k==50:
    xam=md('vi_kim_loai',(.104,.159,.173),.55,.54)
    blue=md('man_hinh_xanh',(.029,.28,.47),.39,.26,glow=1.45)
    box('khung_day',(0,0,.145),(.421,.101,.29),xam,.023)
    box('mat_so_ao',(0,-.056,.156),(.357,.029,.217),dark,.021)
    box('tam_anh_xanh',(0,-.077,.162),(.298,.012,.166),blue,.016)
    for i in range(7):box('vang_du_lieu',(-.103+i*.033,-.086,.172),(.021,.005,.035+i*.008),xam,.003)
    for si in(-1,1):box('tai_gan',(si*.177,.006,.025),(.11,.129,.045),steel,.008)
    badge('chu_loi','LÕI 09',(0,-.091,.104),.033,xam)
   elif k==65:
    f=md('vo_hop_cu' if worn else 'vo_hop_moi',(.49,.53,.42),.65,.23,(.21,.203,.137) if worn else None)
    green=md('chu_thap_hu_cau',(.066,.258,.174),.68,.12)
    box('than_hop',(0,0,.11),(.292,.182,.22),f,.028)
    box('nap_hop',(0,-.089,.114),(.277,.040,.193),f,.017)
    for si in(-1,1):box('khoa_hop',(si*.091,-.12,.191),(.033,.016,.044),dark,.006)
    line('quai_hop',[(-.087,0,.208),(-.085,0,.253),(.085,0,.253),(.088,0,.208)],.012,steel)
    box('dau_cong_ngang',(0,-.117,.127),(.118,.009,.035),green,.006)
    box('dau_cong_doc',(0,-.117,.127),(.035,.009,.115),green,.006)
    badge('nhan_hop','Y TẾ 09',(0,-.123,.052),.029,dark)
   elif k==66:
    blu=md('vo_xanh_chai',(.126,.314,.341),.56,.22,(.085,.17,.14) if worn else None)
    lathe('vo_chai_do_cu',(0,0,0),[(.085,0),(.096,.027),(.090,.061),(.092,.474),(.082,.513),(.044,.557)],blu,21)
    cyl('nap_kin_tinh',(0,0,.560),.045,.061,steel,'z',18)
    box('the_so_09',(0,-.090,.305),(.136,.016,.144),cream,.016)
    badge('nhan_hu_cau','OXY 09',(0,-.102,.308),.036,dark)
   elif k in (69,70):
    # Exaggerated, solid stage props. No bore, cartridge, firing controls, combustion or working parts.
    glow=md('anh_cam_nhat',(.75,.19,.045),.42,.14,(.27,.115,.064) if worn else None,glow=.93)
    shell=md('vo_tin_hieu_ao',(.40,.117,.055),.57,.12,(.20,.10,.065) if worn else None)
    if k==69:
     box('the_dau_tin_hieu',(0,0,.178),(.083,.106,.356),shell,.015)
     box('manh_anh_dac',(0,-.059,.247),(.062,.016,.14),glow,.011)
     box('de_day',(0,0,.038),(.118,.136,.077),dark,.016)
     badge('the_san_khau','ĐÈN 09',(0,-.059,.128),.020,cream)
    else:
     box('khoi_tin_hieu_san_khau',(0,.015,.186),(.194,.099,.178),shell,.024)
     box('chan_cam_san_khau',(-.026,.043,.079),(.095,.075,.158),dark,.020,rotation=(0,-.16,.04))
     box('mui_bit_dac',(.107,.016,.234),(.078,.095,.112),glow,.019,rotation=(0,-.34,0))
     box('tam_nhan_tin_hieu',(-.015,-.041,.193),(.143,.010,.053),glow,.010)
     badge('the_san_khau','TÍN HIỆU',(-.018,-.053,.189),.022,cream)
   elif k==72:
    mapm=md('giay_vang_cu' if worn else 'giay_nga_moi',(.67,.547,.343),.88,0,(.34,.274,.192) if worn else None)
    mapink=md('muc_xanh_ban_do',(.079,.216,.249),.79)
    W=.30 if not worn else .27
    for r in range(4):
     z=.008+(.016 if r%2 and worn else .002 if r%2 else 0)
     box('to_gap',(0,-.107+.070*r,z),(W,.073,.013),mapm,.003,rotation=(.07*(-1)**r if worn else 0,0,0))
    for j in range(4):
     z0=.019 if not worn else (.034 if j%2 else .018)
     p=[(-W*.421,-.08+j*.034,z0),(-W*.179,-.075+j*.032,z0),(0,-.048+j*.020,z0),(W*.311,-.084+j*.037,z0)]
     line('duong_hu_cau',p,.0031,mapink)
    for j in range(5):cyl('moc_quan_sat',(-.097+j*.041,-.042+.018*sin(j),.019 if not worn else .032),.013,.006,orange,'z',15)
    cu=bpy.data.curves.new(code+'_chu_ban_do','FONT');cu.body='KHU SỐ 9';cu.size=.026;cu.align_x='CENTER';cu.resolution_u=3
    o=bpy.data.objects.new(cu.name,cu);group.objects.link(o);o.parent=parent;o.location=(0,.136,.048);cu.materials.append(dark)
   elif k==89:
    base=md('chan_barie',(.478,.517,.521),.56,.57)
    blue=md('moc_barie_xanh',(.057,.275,.48),.38,.15,glow=1.1)
    box('de_barie',(0,0,.074),(.42,.38,.148),dark,.028)
    box('vo_tru',(0,0,.565),(.292,.298,.878),base,.038)
    box('mat_tru',(0,-.158,.701),(.21,.053,.335),dark,.020)
    badge('chu_barie','DỪNG', (0,-.194,.715),.055)
    root=bpy.data.objects.new(code+'_ban_le_canh',None);group.objects.link(root);root.parent=parent
    o=box('can_tao_hinh',(1.08,0,1.013),(2.17,.093,.163),base,.025)
    for i in range(1,13):box('phan_mau',(i*.160,-.049,1.014),(.071,.018,.123),blue,.003)
    root.location=(.02,0,.987)
    for o in [o for o in group.objects if o.name.startswith((code+'_can_tao_hinh',code+'_phan_mau'))]:
     P=o.location.copy();o.parent=root;o.location=P-root.location
    for f,r0 in ((1,0),(21,-1.30),(44,0)):
     root.rotation_euler.y=r0;root.keyframe_insert('rotation_euler',frame=f)
    s.frame_start=1;s.frame_end=44;s.frame_set(1)
   elif k==90:
    screen=md('mang_anh_xanh',(.147,.369,.50),.40,.16,glow=.93)
    box('de_man_hinh',(0,0,.09),(1.14,.58,.18),dark,.056)
    for si in(-1,1):box('cot_man_hinh',(si*.33,.043,.66),(.151,.177,1.15),steel,.019)
    box('khung_man_ngoai',(0,0,1.52),(2.05,.221,1.16),dark,.095)
    box('mui_treo',(0,.018,2.09),(2.18,.318,.094),steel,.027)
    box('man_hinh_2097',(0,-.122,1.52),(1.856,.047,.958),screen,.043)
    badge('chu_tuyen','TUYẾN XANH 09',(0,-.157,1.69),.175,dark)
    badge('chu_gio','2097  /  CHUYẾN TIẾP',(0,-.162,1.40),.095,dark)
   elif k==51:
    box('than_can',(0,0,.166),(.232,.111,.332),cm,.026)
    line('quai_can',[(-.092,0,.31),(-.089,0,.359),(-.052,0,.376),(.048,0,.376),(.079,0,.332)],.016,cm)
    cyl('nap_kin',(.076,0,.349),.031,.035,dark,'z',18)
    box('gan_doc',(0,-.060,.170),(.163,.013,.217),cm,.013)
    line('dan_gan',[(a,.063,z) for a,z in [(-.066,.092),(.063,.249)]],.008,steel if worn else cm)
    badge('dung_tich','5 L',(0,-.069,.166),.059)
    badge('nhan_hu_cau','KHO 09',(0,-.070,.109),.027)
   elif k==53:
    blu=md('xanh_can_nuoc',(.121,.34,.46),.51,.08,(.087,.193,.220) if worn else None)
    lathe('than_thung',(0,0,0),[(.139,0),(.157,.032),(.153,.104),(.153,.345),(.143,.409),(.081,.433),(.060,.438)],blu)
    cyl('nut_nap',(0,0,.462),.066,.052,dark)
    for x in (-1,1):line('khuyen_quai',[(x*.123,0,.356),(x*.168,0,.367),(x*.181,0,.435)],.013,steel)
    box('the_nuoc',(0,-.155,.240),(.147,.016,.112),cream,.008)
    badge('nhan','NƯỚC',(0,-.165,.25),.037,dark)
    badge('ma_nuoc','N-09',(0,-.165,.212),.019,dark)
   elif k==55:
    tin=md('ton_hop',(.48,.46,.39),.42,.58,(.19,.145,.095) if worn else None)
    lathe('than_hop',(0,0,0),[(.056,.003),(.058,.007),(.058,.123),(.056,.128)],tin)
    for z in (.008,.12):cyl('ven_day',(0,0,z),.061,.008,tin)
    # Worn label leaves a shorter wrap and reveals the steel.
    a0=.35 if worn else 0;a1=5.89 if worn else 6.27
    pts=[(.059*cos(a0+(a1-a0)*j/36),.059*sin(a0+(a1-a0)*j/36),z) for z in (.027,.105) for j in range(37)]
    me=bpy.data.meshes.new(code+'_nhan_giay');me.from_pydata(pts,[],[(i,i+1,i+38,i+37) for i in range(36)]);me.materials.append(md('nhan_cu',(.57,.386,.19),.79,0,(.21,.149,.08) if worn else None))
    o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent
    badge('ten_hop','KHO 9',(0,-.060,.076),.028,dark)
    line('khoen_nap',[(.016*cos(j*pi/12),.010*sin(j*pi/12),.133) for j in range(24)],.0036,steel,True)
   elif k==56:
    cloth=md('vai_bao',(.409,.322,.177),.88,0,(.20,.154,.078) if worn else None)
    v=[];N=30;rows=[(.02,.15,.105),(.065,.201,.146),(.28,.193,.137),(.47,.160,.112),(.515,.14,.091)]
    for k0,(z,rx,ry) in enumerate(rows):
     for j in range(N):
      a=2*pi*j/N;d=1+.07*sin(3*a+.5*k0)+.04*cos(5*a+.1*k0)
      v.append((rx*cos(a)*d,ry*sin(a)*d,z+.014*sin(7*a)*(k0/4)))
    f=[tuple(reversed(range(N))),tuple(range(4*N,5*N))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for j in range(N) for i in range(4)]
    me=bpy.data.meshes.new(code+'_bao');me.from_pydata(v,[],f);me.materials.append(cloth)
    for z in me.polygons:z.use_smooth=True
    o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent;q=o.modifiers.new('nep bao','SUBSURF');q.levels=1;q.render_levels=1
    line('mieng_khau',[(j*.018-.13,-.037+.009*sin(j*.8),.509+.009*cos(j*.6)) for j in range(15)],.0043,cream)
    box('tu_igao',(0,-.142,.294),(.153,.008,.103),paper,.009)
    badge('ten_bao','GẠO',(0,-.149,.299),.054,dark)
   elif k==57:
    box('thung_pin',(0,0,.068),(.390,.270,.135),cm,.019)
    for x in (-1,1): box('vach_thung',(x*.182,0,.15),(.035,.26,.178),cm,.009)
    for y in (-1,1): box('vach_hong',(0,y*.123,.159),(.36,.028,.171),dark,.009)
    for x in (-.112,0,.112):
     for y in (-.062,.062):
      cyl('pin_do_hoa',(x,y,.169),.039,.154,orange);cyl('hat_pin',(x,y,.249),.024,.014,dark)
    box('nap_roi',(0,.113,.264),(.386,.071,.06),cm,.016,rotation=(.57,0,0))
    box('the_pin',(0,-.142,.103),(.187,.014,.073),paper,.006)
    badge('chu_pin','PIN 09',(0,-.151,.108),.034,dark)
   elif k==59:
    cyl('than_bep',(0,0,.072),.144,.144,cm)
    cyl('vien_gang',(0,0,.161),.145,.032,dark)
    for j in range(3):
     a=2*pi*j/3
     box('chan_kieng',(.106*cos(a),.106*sin(a),.191),(.108,.028,.042),steel,.008,rotation=(0,0,a))
    cyl('mat_nau_gia',(0,0,.180),.044,.023,steel)
    cyl('nut_ben_mat',(0,-.149,.089),.023,.031,dark,'y',18)
    badge('ma_bep','BẾP 9',(0,-.148,.047),.026)
   elif k==60:
    lathe('de_lantern',(0,0,0),[(.095,0),(.106,.032),(.102,.066),(.082,.074)],cm)
    lathe('chup_kinh',(0,0,0),[(.061,.073),(.076,.145),(.081,.214),(.061,.265),(.057,.284)],glass)
    cyl('chup_den',(0,0,.291),.091,.048,steel)
    lathe('mieng_noc',(0,0,0),[(.084,.31),(.068,.334),(.047,.35),(.017,.354)],cm)
    cyl('bong_ao',(0,0,.144),.025,.10,md('mat_am',(.91,.42,.065),.50,.0,glow=.76))
    for side in (-1,1):
     line('gong_bao_ve',[(side*.082,0,.04),(side*.123,0,.128),(side*.122,0,.256),(side*.068,0,.298)],.013,steel)
    line('quai_xach',[(.101*cos(a*pi/24),0,.31+.101*sin(a*pi/24)) for a in range(25)],.008,steel)
    box('the_den',(0,-.106,.035),(.122,.014,.037),cm,.008)
    badge('ten_den','ĐÈN 9',(0,-.114,.036),.022)
    for si in (-1,1):box('neo_quai',(si*.094,0,.294),(.038,.035,.044),steel,.009)
   elif k==61:
    torch=md('vo_den_pin',(.159,.177,.188),.44,.64,(.227,.173,.105) if worn else None)
    ax=(.14 if worn else -.12)
    y=.037
    cyl('vo_tay_cam',(0,y,.047),.043,.210,torch,'x',20)
    cyl('dau_lon',(-.114,y,.048),.063,.07,dark,'x',22)
    cyl('mat_kinh',(-.157,y,.048),.049,.013,glass,'x',20)
    cyl('mat_sang',(-.168,y,.048),.032,.007,amber,'x',16)
    cyl('nut_duoi',(.103,y,.047),.041,.019,tire,'x',18)
    box('nut_bam',(0,.039,.092),(.038,.036,.016),orange,.007)
    for j in range(6):cyl('gan_tay_cam',(-.046+j*.021,y,.048),.044,.005,dark,'x',18)
   elif k==62:
    vp=Path(__file__).resolve().parents[2]/'tai-san/VL/VL-052-len-day/VL-052.blend'
    with bpy.data.libraries.load(str(vp),link=False) as (src,dst):
     dst.materials=[x for x in src.materials if x==('VL-052_mau_ban' if worn else 'VL-052_mau_sach')]
    assert len(dst.materials)==1 and dst.materials[0]
    wool=dst.materials[0]
    for z in (.018,.045,.073):
     box('lop_chan_gap',(0,0,z),(.49,.40,.029),wool,.018)
    for j in range(5):
     for x in (-1,1):
      yy=-.16+j*.08;line('nep_len',[(x*.239,yy,.027),(x*.248,yy+.023,.055),(x*.244,yy+.035,.078)],.0046,cream)
    for j in range(6):
     x=-.195+j*.075
     line('tua_len',[(x,-.200,.076),(x,-.226,.045),(x,-.25,.036+(.005 if worn and j%2 else 0))],.0049,wool)
   elif k==63:
    fabric=md('vo_tui_ngu',(.239,.217,.121) if worn else (.241,.294,.201),.72,0,(.134,.111,.069) if worn else None)
    N=20; L=[(-.66,.12,.048),(-.59,.24,.121),(-.32,.266,.166),(.035,.251,.161),(.29,.230,.162),(.67,.192,.148),(.75,.175,.091)]
    v=[];f=[]
    for y,rx,rz in L:
     for j in range(N):
      a=j*2*pi/N;v.append((rx*cos(a),y,.165+rz*sin(a)))
    for i in range(len(L)-1):
     for j in range(N):f.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    me=bpy.data.meshes.new(code+'_tui_mem');me.from_pydata(v,[],f);me.materials.append(fabric)
    for face in me.polygons:face.use_smooth=True
    o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent;o.rotation_euler.z=0
    q=o.modifiers.new('me vai san','SUBSURF');q.levels=1;q.render_levels=1
    line('khoa_keo',[(.009,-.48,.307),(.012,-.09,.335),(.013,.22,.329),(.010,.55,.327)],.009,steel if worn else dark)
    box('dau_keo_tui',(.012,.327,.338),(.029,.044,.017),steel,.004)
    hood=md('goi_dau_tui',(.106,.117,.087) if not worn else (.166,.134,.087),.86)
    # A padded collar and contrasting inner lining make the entrance readable.
    h=lathe('lot_long_tui',(0,.639,.303),[(.094,.0),(.101,.016),(.093,.03)],hood,20)
    h.scale.y=.74
    line('vien_mu_goi',[(.110*cos(a*pi/16),.639+.077*sin(a*pi/16),.343) for a in range(33)],.010,cream if worn else dark)
    for j in range(4):
     x0=.208-j*.002;y=-.33+j*.216
     line('duong_muichan',[(x0*cos(a*pi/16),y,.172+.158*sin(a*pi/16)) for a in range(17)],.0058,cream if worn else dark)
   elif k==73:
    pages=md('giay_ruot_so',(.61,.557,.409),.85,0,(.39,.319,.187) if worn else None)
    cover=md('bia_so',(.33,.109,.093) if worn else (.168,.231,.193),.60,.07,(.14,.083,.067) if worn else None)
    box('ruot_so',(0,0,.035),(.188,.244,.064),pages,.004)
    for z in (.006,.069):box('bia',(0,0,z),(.203,.262,.012),cover,.008)
    box('gay_so',(-.099,0,.036),(.018,.258,.074),cover,.007)
    for j in range(7):box('nep_giay',(0,-.123,.013+j*.007),(.172,.003,.0014),paper,0)
    topmat=md('so_giay_nhan',(.64,.49,.273),.78)
    box('the_tieu_de',(0,.061,.079),(.138,.064,.006),topmat,.005)
    txt=bpy.data.curves.new(code+'_bia_chu','FONT');txt.body='SỔ KHO';txt.align_x='CENTER';txt.align_y='CENTER';txt.size=.032;txt.resolution_u=3
    o=bpy.data.objects.new(txt.name,txt);group.objects.link(o);o.parent=parent;o.location=(0,.061,.083);o.data.materials.append(dark)
    if worn:line('dau_muc',[(.065,-.102,.077),(.080,-.063,.078),(.069,-.032,.079)],.003,dark)
   elif k==75:
    fabric=md('vai_balo',(.115,.192,.178) if not worn else (.265,.228,.144),.79,0,(.076,.083,.060) if worn else None)
    box('than_balo',(0,0,.307),(.365,.209,.595),fabric,.088)
    box('tui_phu',(0,-.123,.206),(.304,.082,.256),cm,.051)
    for x in (-1,1):
     box('tui_hong',(x*.176,-.007,.186),(.064,.164,.232),fabric,.035)
     line('quai_deo',[(x*.122,.084,.557),(x*.164,.197,.469),(x*.139,.218,.255),(x*.115,.13,.09)],.022,dark)
     box('khoa_nhanh',(x*.098,-.168,.282),(.050,.021,.039),steel,.006)
    for z in (.272,.473):line('duong_khoa',[(-.136,-.157 if z<.4 else -.111,z),(0,-.160 if z<.4 else -.119,z+.008),(.134,-.151 if z<.4 else -.112,z)],.007,steel)
    line('quai_cam',[(-.083,0,.581),(-.074,0,.638),(.073,0,.638),(.083,0,.58)],.015,dark)
   elif k==76:
    cyl('tru_tin_hieu',(0,0,1.48),.069,2.96,steel,'z',22)
    cyl('de_bat',(0,0,.058),.169,.112,dark)
    box('cum_den',(0,-.016,2.744),(.229,.235,.684),dark,.044)
    for z,rgb,g in [(2.969,(.75,.085,.054),2.5),(2.744,(.78,.447,.044),.12),(2.516,(.11,.578,.274),.10)]:
     lm=md('mau_tin_hieu',rgb,.34,.11,glow=g);cyl('kinh_tin_hieu',(0,-.151,z),.088,.081,lm,'y',20)
     line('mai_che_den',[(.115*cos(t*pi/12),-.192,z+.111*sin(t*pi/12)) for t in range(13)],.016,steel)
    badge('mo_dun','09',(0,-.130,2.404),.041)
   elif k==77:
    bx=.57;box('tru_chi_duong',(0,.022,1.09),(.093,.093,2.18),steel,.021)
    box('de_chon',(0,0,.065),(.33,.32,.127),dark,.053)
    blue2=md('bang_xanh',(.066,.190,.261),.49,.19)
    for y,z,phrase in [(-.023,1.93,'KHO SỐ 9  →'),(-.024,1.568,'←  CỬA TÂY')]:
     box('bien_hu_cau',(0,y,z),(1.41,.11,.319),blue2,.064)
     badge('chu_dan',phrase,(0,y-.061,z),.124)
    badge('so_tram','2097',(0,-.032,1.29),.095,cream)
   elif k==78:
    cyl('tru_bien',(0,0,1.12),.046,2.24,steel)
    cyl('de_bien',(0,0,.055),.143,.107,dark)
    red=md('do_phong_thu',(.582,.114,.075),.56,.20)
    cyl('vien_han_che',(0,-.037,2.07),.316,.075,red,'y',36)
    cyl('mat_trang',(0,-.085,2.07),.263,.026,cream,'y',32)
    badge('so_toc_do','40',(0,-.103,2.106),.278,dark)
    badge('don_vi','km/h',(0,-.104,1.942),.067,dark)
   elif k==79:
    for x in (-.61,.61):
     box('chan_de',(x,0,.061),(.25,.52,.111),dark,.045)
     box('tru_rao',(x,0,.51),(.083,.101,.91),steel,.022)
    for z in (.41,.78):
     box('tam_rao',(0,-.050,z),(1.46,.112,.223),orange,.027)
     for j in range(5):box('vet_phan_quang',(-.55+.27*j,-.111,z),(.093,.011,.189),dark,.005,rotation=(0,.38,0))
    box('tam_so_rao',(0,-.110,.593),(.33,.035,.182),dark,.016)
    badge('nhan_rao','SỐ 9',(0,-.130,.592),.094)
   elif k==80:
    sand=md('be_tong',(.354,.351,.314),.87,0,(.214,.222,.211))
    sec=[(-.30,0),(.30,0),(.29,.16),(.18,.39),(.15,.68),(-.15,.68),(-.18,.39),(-.29,.16)]
    v=[(y,x,z) for y in (-.93,.93) for x,z in sec]
    f=[tuple(reversed(range(8))),tuple(range(8,16))]+[(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]
    me=bpy.data.meshes.new(code+'_giai');me.from_pydata(v,[],f);me.materials.append(sand)
    o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent
    q=o.modifiers.new('vo canh','BEVEL');q.width=.033;q.segments=2
    for x in (-.60,0,.60):box('phan_quang',(x,-.171,.52),(.168,.035,.101),orange,.017)
   elif k==81:
    cyl('cot_camera',(0,0,1.49),.071,2.98,steel,'z',24)
    cyl('chan_be_tong',(0,0,.083),.164,.166,dark)
    box('hop_bao_tri',(0,-.055,1.19),(.185,.207,.379),cm,.034)
    line('tay_gia_quan_sat',[(0,0,2.98),(0,.016,3.17),(.30,.013,3.12),(.432,-.035,3.035)],.044,steel)
    box('than_vo_cam',(.46,-.078,3.023),(.235,.429,.203),dark,.052,(0,-.17,0))
    box('nap_che_cam',(.46,-.133,3.143),(.265,.532,.068),cm,.034)
    cyl('vien_ong_kinh',(.46,-.308,3.021),.079,.087,steel,'y',24)
    cyl('mat_kinh',(.46,-.365,3.021),.054,.045,glass,'y',22)
    badge('ky_hieu','C-09',(0,-.167,1.22),.059)
   elif k==82:
    lathe('chan_den',(0,0,0),[(.166,0),(.176,.081),(.113,.19),(.082,.28)],dark)
    lathe('cot_thep',(0,0,0),[(.082,.218),(.079,2.0),(.065,3.3),(.060,4.12)],steel)
    line('can_den',[(0,0,4.02),(.23,0,4.28),(.57,0,4.37),(.88,0,4.37),(1.13,0,4.34)],.056,steel)
    box('vo_den',(1.18,0,4.33),(.52,.262,.114),dark,.064)
    box('mat_den',(1.21,0,4.267),(.482,.227,.033),amber,.042)
    box('the_cot',(0,-.085,1.02),(.136,.021,.061),cm,.014);badge('so_cot','Đ-9',(0,-.100,1.02),.046)
   elif k==83:
    box('be_de',(0,0,.066),(.754,.680,.13),dark,.055)
    box('than_tram',(0,0,1.012),(.607,.463,1.92),cm,.123)
    box('mat_hien_thi',(0,-.243,1.38),(.454,.08,.463),dark,.048)
    box('man_hinh',(0,-.292,1.431),(.348,.022,.210),glass,.026)
    badge('chu_sac','TRẠM SẠC',(0,-.308,1.43),.059)
    box('dai_chi_bao',(0,-.254,1.86),(.414,.059,.101),amber,.031)
    line('day_treo_do_hoa',[(.315,-.05,1.26),(.47,-.105,1.00),(.51,-.118,.55),(.51,-.138,.34),(.58,-.257,.38),(.59,-.30,.78)],.026,dark)
    box('tay_cam_treo',(.58,-.307,.86),(.104,.109,.196),steel,.028)
    badge('tram09','09',(0,-.241,.91),.204)
   elif k==84:
    cm=md('son_tram_cu',(.215,.300,.270),.73,.40,(.136,.084,.046))
    rust=md('sat_ri_mat_tram',(.22,.111,.056),.81,.59,(.095,.071,.057))
    box('sat_nen_tram',(0,0,.07),(9.44,5.8,.14),steel,.033)
    for x in (-3.7,3.7):
     for y in (-1.78,1.78):box('cot_mai',(x,y,2.01),(.22,.243,4.0),cm,.035)
    box('mai_ban_tia',(0,0,4.06),(8.32,5.08,.252),cm,.049,rotation=(0,.014,0))
    box('trim_bong',(0,-2.5,4.008),(8.32,.24,.266),dark,.047)
    badge('ten_tram','TRẠM 09  /  NGỪNG',(0,-2.641,4.023),.209)
    for j in range(8):
     box('tam_ri_mai',(-3.54+j*.94,-2.28+.32*sin(j*1.81),4.205),(.47,.62+abs(cos(j))*.49,.043),rust,.022,rotation=(.02*sin(j),-.13*cos(j),.11*cos(j*6)))
    box('tam_mai_treo',(3.68,-2.49,3.77),(.68,.29,.19),rust,.023,rotation=(.11,.37,-.21))
    for x in (-1.42,1.45):
     box('vo_tru_cu',(x,-.15,.93),(.58,.45,1.60),cm,.08)
     box('mat_kinh_vo',(x,-.39,1.44),(.42,.075,.37),glass,.04)
     for j in range(2):line('nut_mat_ap',( (x-.15,-.437,1.57-j*.08),(x+.16,-.437,1.41-j*.09) ),.010,dark)
     box('nen_tru',(x,-.14,.167),(.92,.88,.153),steel,.041)
     box('bang_hong',(x+.15,-.41,.93),(.12,.036,.36),dark,.022)
    box('mat_thao_di',(-1.42,-.431,.84),(.42,.101,.51),rust,.026,rotation=(.13,.12,-.11))
    for j in range(6):
     box('tam_mai_da_vo',(-1.45+j*.48,-2.42,.18),(.34,.25,.09),cm,.016,rotation=(0,.12*j,.5*sin(j)))
   elif k==85:
    box('tu_phan_phoi',(0,0,1.06),(.96,.596,2.12),cm,.088)
    box('mat_truoc',(0,-.312,1.10),(.805,.099,1.70),dark,.059)
    box('panel_nhap',(.278,-.38,1.33),(.196,.062,.943),steel,.032)
    box('man_hinh',(.278,-.425,1.58),(.126,.018,.197),glass,.026)
    for j in range(6):box('nut_nho',(.269+(j%2)*.058,-.425,1.389-(j//2)*.071),(.034,.022,.038),cm,.010)
    for z in (.74,1.02,1.28,1.54):
     box('ke_tu',(-.134,-.366,z),(.438,.105,.032),steel,.009)
     for j in range(4):
      m=md('hang_'+str(j),[(.286,.17,.067),(.20,.365,.311),(.487,.343,.122),(.129,.237,.38)][j],.62)
      cyl('chai_hu_cau',(-.29+j*.10,-.413,z+.079),.034,.125,m,'z',12)
    box('lo_nhan',(-.121,-.371,.373),(.469,.109,.142),dark,.022)
    badge('ten_tu','PHÂN PHỐI 09',(0,-.371,1.926),.102)
   elif k==86:
    box('than_thung_rac',(0,0,.431),(.481,.470,.783),cm,.088)
    box('nap_thung',(0,.011,.849),(.516,.506,.102),dark,.061,rotation=(-.07,0,0))
    box('tay_cam',(0,-.247,.86),(.162,.069,.043),steel,.015)
    for xx in (-1,1):
     cyl('banh_keo',(xx*.218,.201,.084),.075,.082,dark,'x',16)
     box('goc_nhom',(xx*.209,-.236,.335),(.049,.025,.55),cm,.015)
    badge('phan_loai','RÁC',(0,-.242,.507),.117)
   elif k==87:
    for x in (-.72,.72):
     box('chan_ghe',(x,0,.247),(.157,.493,.463),steel,.043)
     box('de_bat_ghe',(x,0,.031),(.291,.471,.061),dark,.034)
     box('go_tua',(x,.222,.758),(.118,.102,.62),steel,.023)
    for i in range(4):
     box('mang_ngoi',(0,-.263+i*.136,.503),(1.94,.126,.079),cm,.024)
     box('mang_tua',(0,.262,.73+i*.091),(1.94,.075,.075),cm,.019)
    box('the_ghe',(0,.212,1.027),(.29,.046,.085),steel,.008)
    badge('so_ghe','BẾN 09',(0,.179,1.027),.056)
   elif k==88:
    o=md('cam_noi',(.73,.239,.044),.53,.16)
    box('de_non',(0,0,.035),(.386,.386,.068),dark,.041)
    lathe('non',(0,0,0),[(.144,.070),(.134,.096),(.07,.41),(.043,.590),(.027,.613),(.015,.614)],o)
    for z in (.221,.365):
     rx=.147-(z-.07)*.216;lathe('phan_quang',(0,0,0),[(rx,z),(rx-.013,z+.064)],cream)
   elif k==91:
    disc=md('gang_ho_ga',(.126,.145,.139),.61,.65,(.075,.071,.058))
    cyl('vien_be',(0,0,.036),.438,.073,steel,'z',38)
    cyl('nap_gang',(0,0,.065),.405,.055,disc,'z',48)
    for i in range(5):
     for j in range(5):
      x=(i-2)*.124;y=(j-2)*.124
      if x*x+y*y<.12 and not (-.27<y<-.10 and abs(x)<.22):box('gan_luoi',(x,y,.099),(.081,.019,.013),dark,.002,rotation=(0,0,.4))
    for si in (-1,1):box('khe_moc',(si*.27,0,.103),(.086,.033,.014),dark,.008)
    cv=bpy.data.curves.new(code+'_ten_gang','FONT');cv.body='HẠ TẦNG 09';cv.size=.055;cv.align_x='CENTER';cv.resolution_u=3
    ob=bpy.data.objects.new(cv.name,cv);group.objects.link(ob);ob.parent=parent;ob.location=(0,-.194,.107);ob.data.materials.append(steel)
   elif k==93:
    cm=md('son_gui_xe',(.21,.271,.225),.71,.41,(.173,.096,.045))
    # Retain one donor's lower body only. Draw a new aged upper shell, no operational parts.
    repo=Path(__file__).resolve().parents[2];before=set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(repo/'nguon-co-san/glb/dong_xe_con.glb'))
    new=list(set(s.objects)-before);bpy.context.view_layer.update()
    def bbo(o):
     v=[o.matrix_world@Vector(a) for a in o.bound_box]
     return [min(a[i] for a in v) for i in range(3)],[max(a[i] for a in v) for i in range(3)]
    pick=[]
    for ob in new:
     if ob.type!='MESH':continue
     lb,ub=bbo(ob)
     if 4.3<ub[1]-lb[1]<4.5 and 1.65<ub[0]-lb[0]<2.05:pick.append((ob,lb,ub))
    assert pick
    g,lb,ub=sorted(pick,key=lambda x:x[0].name)[0];me=g.data.copy();mw=g.matrix_world.copy()
    mid=Vector(tuple((lb[i]+ub[i])*.5 for i in range(3)))
    mw.translation-=mid
    for j in range(4):mw[2][j]*=.38
    mw.translation.z+=.55
    for o in new:bpy.data.objects.remove(o,do_unlink=True)
    me.materials.clear();me.materials.append(cm)
    q=bpy.data.objects.new(code+'_sanh_xe_nguon',me);group.objects.link(q);q.parent=parent;q.matrix_world=mw
    be=q.modifiers.new('vo mep than','BEVEL');be.width=.045;be.segments=2;q.modifiers.new('normal','WEIGHTED_NORMAL')
    box('nap_capo_mop',(0,-1.28,.91),(1.67,1.64,.136),cm,.081,rotation=(.17,.043,-.048))
    box('khoang_kinh',(0,.071,1.166),(1.66,1.83,.584),dark,.274,rotation=(.03,0,-.04))
    box('mui_day',(-.057,.168,1.437),(1.60,1.63,.197),cm,.118,rotation=(-.04,-.02,.03))
    for si in (-1,1):
     for yy in (-1.40,1.39):cyl('lop_xe_bo',(si*.871,yy,.304),.306,.244,tire,'x',18);cyl('mam_cu',(si*.992,yy,.304),.145,.035,steel,'x',16)
     box('vi_den_xe',(si*.55,-2.12,.69),(.29,.134,.184),amber if si>0 else dark,.040)
    box('can_sau',(0,2.16,.43),(1.75,.134,.19),dark,.047)
    box('can_xe_cong',(0,-2.18,.382),(1.86,.194,.191),steel,.047,rotation=(0,.077,.10))
    box('khe_ket_nhiet_cu',(0,-2.234,.56),(1.36,.104,.185),dark,.049)
    box('vo_den_thieu',(-.58,-2.221,.70),(.29,.092,.117),dark,.025,rotation=(.07,.1,.05))
    box('vo_den_vo_trai',(.59,-2.215,.69),(.29,.105,.148),steel,.031,rotation=(.12,-.15,-.03))
    box('mat_kinh_den_kep',(.65,-2.279,.714),(.121,.023,.070),glass,.009,rotation=(.16,.12,.08))
    for i in range(7):
     xx=-.63+i*.21; z=.522+(.012 if i%2 else 0);box('ga_gi',(xx,-2.299,z),(.079,.034,.032),cm,.009,rotation=(0,0,.14*i))
    for si in (-1,1):
     y=.18
     box('duong_rach_son',(si*.932,y,.723),(.027,.61,.086),md('mat_son',(.139,.086,.051),.73,.28),.018,rotation=(.14,0,0))
     line('vet_nut_tren_kinh',[(si*.79,-.69,1.264),(si*.736,-.81,1.232),(si*.743,-.87,1.167),(si*.60,-.906,1.131)],.006,steel)
   elif k==94:
    # Recover a different donor hull [blue Mesh_6], without the donor roof.
    before=set(s.objects)
    src=Path(__file__).resolve().parents[2]/'nguon-co-san/glb/dong_xe_con.glb'
    bpy.ops.import_scene.gltf(filepath=str(src));bpy.context.view_layer.update()
    donors=list(set(s.objects)-before)
    chosen=[]
    for o in donors:
     if o.type!='MESH':continue
     v=[o.matrix_world@Vector(x) for x in o.bound_box];lo=[min(p[j] for p in v) for j in range(3)];hi=[max(p[j] for p in v) for j in range(3)]
     if 4.2<hi[1]-lo[1]<4.6 and 1.7<hi[0]-lo[0]<2:chosen.append(((lo[1]+hi[1])/2,o,lo,hi))
    chosen.sort(key=lambda e:e[0]);assert len(chosen)>=4
    _,d,L,H=min(chosen,key=lambda q:abs(q[0]+7.689))
    me=d.data.copy();mw=d.matrix_world.copy()
    mw.translation-=Vector([(a+b)/2 for a,b in zip(L,H)])
    for j in range(4):mw[2][j]*=.38
    mw.translation.z+=.58
    for o in donors:bpy.data.objects.remove(o,do_unlink=True)
    dull=md('do_gi_vo_cu',(.285,.132,.096),.72,.36,(.115,.090,.055))
    me.materials.clear();me.materials.append(dull)
    shell=bpy.data.objects.new(code+'_gam_GL_B',me); group.objects.link(shell);shell.parent=parent;shell.matrix_world=mw
    bv=shell.modifiers.new('me_bo_vo', 'BEVEL');bv.width=.050;bv.segments=2;shell.modifiers.new('normal','WEIGHTED_NORMAL')
    box('mui_cao_hatch',(.020,.78,1.42),(1.53,2.32,.235),dull,.104,rotation=(.038,.029,.01))
    box('cabin_kinh_xam',(.015,.61,1.153),(1.66,2.35,.60),steel,.237,rotation=(.03,0,0))
    box('capo_meo',(.026,-1.36,.939),(1.73,1.51,.169),dull,.116,rotation=(-.09,-.06,.08))
    box('bit_hoc_truoc',(0,-2.15,.556),(1.53,.16,.35),dark,.045)
    box('can_hu_vat',(0,-2.252,.36),(1.82,.235,.15),steel,.04,rotation=(0,.091,.126))
    for side in (-1,1):
     for yy in (-1.42,1.40):
      p=(side*.877,yy,.316)
      cyl('lop_xe_cu',p,.318,.308,tire,'x',20)
      cyl('mam_lop_o_xit',(side*1.033,yy,.316),.178,.032,steel,'x',20)
     box('ranh_cua',(side*.93,.31,.74),(.021,.087,.45),dark,.009,rotation=(.08,0,0))
     box('ban_xuoc_lon',(side*.936,.45,.823),(.027,.596,.087),steel,.011,rotation=(.10,0,0))
     box('den_hoc',(side*.685,-2.247,.718),(.31,.081,.17),dark,.024)
    box('phan_kinh_con',(.744,-2.296,.719),(.126,.044,.092),glass,.01)
    for j in range(3):
     box('khe_vat_cong',(-.54+.48*j,-2.331,.514),(.148,.027,.062),dull,.006,rotation=(.1,0,.18*j))
   elif k==95:
    # Open basket with visible base, handle, and four casters.
    for x in (-.30,.30):
     for y in (-.38,.43):
      cyl('banh_day',(x,y,.073),.073,.045,tire,'x',14)
      box('can_banh',(x,y,.144),(.050,.057,.165),steel,.006)
    for side in (-1,1):
     line('khung_day',[(side*.30,-.42,.18),(side*.269,.45,.19),(side*.31,.37,.83),(side*.34,.48,1.02)],.019,steel)
     line('ray_gio',[(side*.265,-.40,.51),(side*.308,-.49,.93),(side*.338,.36,.95),(side*.23,.27,.52),(side*.265,-.40,.51)],.014,steel)
     for j in range(13):
      f=j/12;line('nan_gio',[(side*(.265-.034*f),-.40+.67*f,.51),(side*(.308+.030*f),-.49+.85*f,.94)],.006,steel)
     for j in range(1,5):
      f=j/5;line('nan_ngang',[(side*(.265+.042*f),-.40-.089*f,.51+.43*f),(side*(.23+.107*f),.27+.089*f,.52+.43*f)],.006,steel)
    for y,z,d in [(-.46,.90,.31),(.336,.91,.338),(-.37,.54,.258),(.273,.54,.234)]:
     line('truc_ngang',[(-d,y,z),(d,y,z)],.014,steel)
    for j in range(9):
     x=-.25+j*.063
     line('nan_day',[(x,-.40,.51),(x,.26,.52)],.007,steel)
    line('tay_day',[(-.34,.48,1.02),(.34,.48,1.02)],.033,cm)
    box('bang_cho',(0,-.493,.807),(.255,.03,.123),dark,.016)
    badge('cho09','CHỢ 09',(0,-.51,.808),.064)
   elif k in (96,97):
    # Ported CANH-002's corrugated panels, class-specific counts and ISO-scale silhouettes.
    L=6.058 if k==96 else 12.192; W=2.438; H=2.591
    paint=md('thep_mop',(.36,.135,.084) if k==96 else (.122,.236,.256),.71,.45,(.17,.103,.068))
    box('mat_day',(0,0,.08),(W,L,.16),steel,.029)
    box('tam_noc',(0,0,H-.079),(W,L,.156),paint,.060)
    for side in (-1,1):
     x=side*(W/2-.049);box('tam_hong',(x,0,H/2),(.102,L-.21,H-.24),paint,.032)
     for j in range(18 if k==96 else 36):
      n=(18 if k==96 else 36); yy=((j+.5)/n-.5)*(L-.256)
      dx=.089 if j%9 not in (3,4) else .033
      g=box('song_ton',(side*(W/2+dx*.33),yy,H/2),(.076,.18,H-.281),paint,0)
      if j%11==6:g.rotation_euler.y=side*.022
     for f in (-1,1):box('goc_tru',(side*(W/2-.078),f*(L/2-.068),H*.5),(.177,.177,H),steel,.021)
     box('cua_tai',(side*.552,-L/2-.018,H*.51),(1.078,.112,H-.286),paint,.038)
     for x in (side*.351,side*.779):
      cyl('tay_khoa',(x,-L/2-.108,H*.5),.029,H-0.38,dark,'z',12)
      for z in (.48,1.89):box('ngam_khoa',(x,-L/2-.129,z),(.137,.08,.162),steel,.014)
    box('vach_sau',(0,L/2-.046,H*.5),(W-.10,.116,H-.18),paint,.028)
    box('khe_cua',(0,-L/2-.074,H*.5),(.036,.062,H-.38),dark,.006)
    box('bang_ma_hang',(.555,-L/2-.091,H*.71),(.365,.052,.307),dark,.016)
    badge('ma_hang','KHO 09\n'+('20 FT' if k==96 else '40 FT'),(.555,-L/2-.119,H*.709),.079)
    # Replace object locations without copying the underlying object mesh in layout.
    s['kich_thuoc_danh_nghia']='20 ft' if k==96 else '40 ft';s['chieu_dai_than_m']=L
   elif k==98:
    plank=md('go_moc',(.285,.165,.074),.82,0,(.161,.095,.061))
    for x in (-.42,0,.42):
     for y in (-.42,0,.42):box('goi_pallet',(x,y,.069),(.193,.159,.132),plank,.014)
     box('thanh_day',(x,0,.025),(.19,1.03,.05),plank,.011)
    for j in range(6):
     y=-.43+j*.172;box('van_mat',(0,y,.147),(1.19,.143,.041),plank,.009,rotation=(0,0,.008*sin(j)))
     for x in (-.45,.0,.45):cyl('dinh_cu',(x,y,.171),.009,.005,steel,'z',7)
   elif k==99:
    plank=md('go_thung',(.357,.238,.118),.78,0,(.192,.118,.060))
    box('hom',(0,0,.398),(1.06,.761,.795),plank,.041)
    for j in range(5):
     z=.089+j*.146;box('me_go_ngang',(0,-.39,z),(1.038,.071,.13),plank,.023)
    for x in (-.487,.487):
     box('vien_goc',(x,-.414,.419),(.128,.062,.836),plank,.016)
     box('tay_nam',(x,0,.608),(.191,.267,.083),steel,.019)
    box('ke_T_cheo',(0,-.430,.39),(1.17,.054,.107),plank,.012,rotation=(0,-.58,0))
    box('the_lo',(0,-.46,.606),(.249,.029,.154),paper,.010)
    badge('ma_go','LÔ 09',(0,-.478,.606),.085,dark)
   elif k==100:
    # Source scene.py lines 261–262: four shelves at .5/.1.2/1.9/2.6 m, two uprights.
    painted=md('son_ke_xuong',(.184,.242,.227),.68,.36,(.073,.091,.074))
    for x in (-1.50,1.50):
     box('tru_ke_tai_go',(x,0,1.40),(.060,.50,2.80),dark,.009)
     for z in (.55,1.2,1.9,2.6):box('et_ke',(x,-.28,z),(.126,.048,.108),steel,.008)
    for z in (.5,1.2,1.9,2.6):
     box('san_ke_gara',(0,0,z),(3.2,.55,.04),painted,.007)
     box('viensat',(0,-.291,z-.025),(3.20,.046,.103),dark,.008)
     for j in range(4):
      box('gan_ke',(-1.20+j*.79,.02,z-.06),(.063,.535,.091),painted,.01)
    line('ke_cheo_sau',[(-1.43,.271,.16),(1.43,.271,2.68)],.027,dark)
    line('ke_cheo_sau',[(1.43,.270,.16),(-1.43,.270,2.68)],.027,dark)
    badge('kho09','KỆ 09',(1.28,-.325,1.855),.058)
   elif k==101:
    # Static fantasy warehouse silhouette. Rollers are separate visual objects.
    for side in (-1,1):
     x=side*.57
     box('khung_nang',(x,0,1.02),(.145,3.66,.255),cm,.037)
     for yy in (-1.45,1.45):
      box('chan_bang',(x,yy,.50),(.121,.153,1),steel,.019)
      box('de_bang',(x,yy,.05),(.30,.25,.10),dark,.029)
      line('giang_trang_tri',[(x,yy,.27),(x,yy-.31*(1 if yy>0 else -1),.87)],.027,dark)
    for j in range(17):
     y=-1.629+j*.203;cyl('con_lan',(0,y,1.114),.089,1.01,steel,'x',14)
    box('tam_chi_lo',(0,-1.87,.979),(1.24,.105,.228),cm,.038)
    badge('ban_chuyen','BĂNG 09',(0,-1.93,1.017),.114)
   elif k==107:
    rope=md('day_luoi_cu',(.230,.188,.117),.87,0,(.111,.080,.042))
    N=12
    def pos(i,j):
     x=-.63+1.26*i/N;y=-.56+1.12*j/N; z=.065+.185*math.exp(-((x+.1)**2+y*y)/.09)+.017*sin(i*.99+j*1.55)
     return x,y,z
    for i in range(N+1):
     line('soi_doc',[pos(i,j) for j in range(N+1)],.009,rope)
     line('soi_ngang',[pos(j,i) for j in range(N+1)],.009,rope)
    for v in [[(0,i) for i in range(N+1)],[(N,i) for i in range(N+1)],[(i,0) for i in range(N+1)],[(i,N) for i in range(N+1)]]:
     line('me_luoi',[pos(i,j) for i,j in v],.021,rope)
    for i,j in ((0,0),(0,N),(N,0),(N,N)):
     x,y,z=pos(i,j);si=1 if x>0 else -1
     line('dai_goi',[(x,y,z),(x+si*.069,y-.06,.058),(x+si*.168,y-.071,.042),(x+si*.222,y-.102,.042)],.017,rope)
    for j in range(5):
     x,y,z=pos(j+3,7);box('dau_moc_fake',(x,y,z+.017),(.052,.043,.030),steel,.009)
   elif k==108:
    box('nen_nhiet_ke',(0,0,.312),(.202,.104,.620),steel,.034)
    box('tam_doc',(0,-.056,.33),(.147,.023,.530),cream,.021)
    box('cot_do',(0,-.076,.306),(.028,.022,.390),orange,.010)
    cyl('bong_do',(0,-.077,.116),.049,.025,ice,'y',20)
    for j in range(9):
     z=.175+j*.042;box('vach_do',(.052,-.078,z),(.043 if j%2==0 else .028,.012,.006),dark,0)
    badge('so_thu','LẠNH',(0,-.078,.557),.051,dark)
    carapace=md('bang_kinh',(.55,.78,.865),.32,.08,trans=.25)
    ice_group=coll('bang_tat_bat');s.collection.children.unlink(ice_group);group.children.link(ice_group)
    for i in range(9):
     a=-.088+.021*i
     o=lathe('bang_nhieu',(a,-.058,.62-.006*abs(4-i)),[(.001,-.13+.011*abs(4-i)),(.012,-.076),(.020,.0),(.018,.026)],carapace,9)
     group.objects.unlink(o);ice_group.objects.link(o)
    for si in (-1,1):
     o=box('vo_bang_hong',(si*.098,-.045,.329),(.036,.064,.554),carapace,.017)
     group.objects.unlink(o);ice_group.objects.link(o)
    s['bang_xem_thu']='Ẩn collection DAOCU-108_bang_tat_bat để tắt lớp băng.'
   elif 109<=k<=114:
    icegroup=coll('bang_tat_bat')
    s.collection.children.unlink(icegroup);group.children.link(icegroup)
    frost=md('bang_mo',(.54,.75,.844),.31,.05,trans=.24)
    cloth=md('vai_lanh',(.16,.244,.294),.78,0,(.12,.151,.137))
    points=[]
    def frozen(o):
     if group in o.users_collection:group.objects.unlink(o)
     icegroup.objects.link(o);return o
    if k==109:
     blade=[(-.255,-.100,.039),(.255,-.100,.039),(.273,.075,.101),(.221,.154,.251),(-.218,.154,.251),(-.276,.076,.101)]
     f=[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
     me=bpy.data.meshes.new(code+'_long_xeng');me.from_pydata(blade+[(x,y+.016,z+.026) for x,y,z in blade],[],f);me.materials.append(steel)
     o=bpy.data.objects.new(me.name,me);group.objects.link(o);o.parent=parent
     line('can_xeng',[(0,.11,.22),(0,.27,.60),(0,.43,1.115)],.027,cm)
     line('quai_xeng',[(-.128,.427,1.105),(-.107,.451,1.214),(0,.461,1.249),(.112,.448,1.214),(.122,.427,1.11),(-.128,.427,1.105)],.025,dark,True)
     for j in range(11):
      x=-.227+.044*j;points.append((x,-.097+.010*sin(j*2),.049))
    elif k==110:
     for si in (-1,1):
      x=si*.13;y=.042*si
      box('de_day',(x,y,.051),(.195,.365,.085),dark,.046)
      box('mat_day',(x,y-.053,.117),(.186,.266,.091),cloth,.060)
      box('ong_giay',(x,y+.069,.248),(.183,.216,.318),cloth,.069,rotation=(-.04,0,0))
      box('lot_long',(x,y+.07,.408),(.197,.228,.048),cream,.024)
      for a in range(3):
       box('day_giay',(x,y-.066,.18+.035*a),(.121,.022,.018),cream,.005)
      for j in range(6):
       cyl('dau_dinh_gia',(x+(.064 if j%2 else -.064),y-.134+.110*(j//2),.020),.014,.030,steel,'z',8)
      for j in range(9):points.append((x-.072+.018*j,y-.104+.016*j,.096+.003*j))
    elif k==111:
     for x in (-.276,.276):
      line('luoi_truot',[(x,-.96,.167),(x,-.83,.060),(x,-.71,.039),(x,.92,.039)],.041,steel)
      for y in(-.54,.59):line('chan_truot',[(x,y,.086),(x,y,.32)],.031,dark)
     wood=md('van_xe_truot',(.349,.202,.081),.72,0,(.12,.097,.055))
     for j in range(5):
      x=-.257+j*.128
      box('mat_van',(x,-.008,.329),(.118,1.60,.071),wood,.018)
      points.append((x,-.70,.359));points.append((x,.69,.360))
     for y in(-.44,.55):box('thanh_ngang',(0,y,.271),(.654,.128,.08),steel,.018)
     line('tay_keo',[(-.14,-.83,.34),(0,-1.38,.70),(.10,-1.62,.905)],.030,cm)
     line('quai_xe_truot',[(-.047,-1.62,.905),(.240,-1.62,.905)],.040,dark)
    elif k==112:
     slab=lathe('khoi_bang_chinh',(0,0,0),[(.292,0),(.311,.112),(.219,.477),(.168,.829),(.108,1.223),(.064,1.471),(.006,1.776)],frost,9)
     for x,y,z,h0,tip in [(-.27,.15,0,.82,.034),(.22,.163,0,.64,.022),(.12,-.21,0,1.23,.012),(-.13,-.29,0,.49,.025)]:
      o=lathe('bang_phu',(x,y,z),[(.135,0),(.16,.100),(.065,h0*.66),(tip,h0)],frost,7);frozen(o)
     points=[(-.20,-.13,.106),(.12,.22,.17),(-.08,.24,.13),(.22,-.136,.095)]
    elif k==113:
     flag=md('thep_phuy_chay',(.324,.156,.081),.69,.49,(.096,.081,.069))
     lathe('vo_phuy_suoi',(0,0,0),[(.272,0),(.302,.049),(.3,.101),(.29,.283),(.305,.323),(.294,.370),(.30,.547),(.312,.604),(.29,.652),(.28,.778)],flag,24)
     box('o_cua_nhin_gia',(0,-.293,.410),(.265,.088,.258),dark,.034)
     box('mat_vang_cam',(0,-.343,.417),(.212,.017,.201),amber,.026)
     for x in (-.069,0,.069):box('song_gia',(x,-.361,.417),(.019,.016,.220),steel,.005)
     cyl('chup_noc',(0,0,.792),.289,.066,steel)
     cyl('ong_thoat_gia',(-.071,.055,.92),.081,.291,dark)
     cyl('chup_ong',(-.071,.055,1.077),.113,.040,steel)
     for i in range(8):points.append((.25*cos(i*pi/4),.25*sin(i*pi/4),.832))
    else:
     base=md('vien_kinh_tuyet',(.094,.136,.154),.62,.29)
     for si in (-1,1):
      x=si*.052
      box('bo_vien',(x,0,.083),(.106,.094,.104),base,.029)
      box('kinh_cac_lop',(x,-.054,.083),(.088,.027,.077),md('kinh_toi_xanh',(.097,.252,.322),.23,.37),.023)
     box('song_kinh',(0,-.009,.073),(.041,.073,.037),base,.012)
     line('day_sau',[(-.106,.036,.081),(-.126,.103,.078),(-.102,.206,.082),(0,.237,.082),(.104,.206,.083),(.126,.103,.077),(.106,.036,.081)],.017,dark)
     for j in range(8):points.append((-.101+j*.028,-.058,.123-.004*cos(j)))
    for i,p in enumerate(points):
     zlen=(.014 if k==114 else .035)*(.75+rnd.random()*.65)
     o=lathe('vo_bang_bam',p,[(.007,.0),(.019 if k!=114 else .010,zlen*.30),(.012,zlen*.65),(.002,zlen)],frost,7);frozen(o)
    s['bang_xem_thu']='Ẩn collection '+icegroup.name+' để tắt lớp băng bám.'
   elif k==116:
    wood=md('go_giuong_cu',(.323,.198,.101),.78,0,(.171,.115,.065))
    textile=md('vai_am_cu',(.196,.122,.071),.83,0,(.278,.224,.15))
    for x in (-.48,.48):
     for y in(-.93,.93):
      box('chan_giuong',(x,y,.90),(.095,.098,1.80),wood,.019)
     for z in(.39,1.25):box('vai_giuong',(x,0,z),(.094,1.91,.187),wood,.016)
    for z in(.36,1.22):
     box('van_day',(0,0,z),(.95,1.88,.095),wood,.013)
     box('nem_mong',(0,0,z+.112),(.903,1.821,.15),cream,.052)
     box('chan_cu_gap',(0,-.335,z+.194),(.902,.863,.073),textile,.035)
     box('goi_nam',(0,.606,z+.227),(.408,.361,.095),cream,.061)
    for j in range(4):box('thang_giuong',(.173,-1.02,.319+j*.304),(.308,.121,.073),wood,.012)
    for x in (.005,.340):box('tru_thang',(x,-1.029,.75),(.061,.079,1.50),wood,.009)
   elif k==117:
    wood=md('bien_go_cu',(.29,.167,.087),.75,0,(.145,.094,.052))
    for x in (-.376,.376):
     box('chan_bien',(x,0,.72),(.073,.074,1.41),wood,.013)
     box('de_chong',(x,0,.047),(.133,.393,.092),wood,.021)
    box('tam_bang',(0,-.046,1.11),(.925,.135,1.027),wood,.061)
    box('nen_gia',(0,-.122,1.141),(.793,.049,.837),dark,.038)
    for z in (.82,1.04,1.27,1.44):box('khung_duong',(0,-.152,z),(.69,.019,.017),steel,.004)
    badge('de_muc','GIÁ PHÒNG',(0,-.154,1.503),.117)
    badge('muc_1','GIƯỜNG  ·  4 THẺ',(0,-.158,1.347),.077)
    badge('muc_2','PHÒNG  ·  7 THẺ',(0,-.158,1.155),.077)
    badge('ten_nha','QUÁN TRỌ HẦM',(0,-.158,.923),.078)
   elif k==118:
    g=md('dong_vo_cu',(.413,.273,.098),.54,.68,(.182,.156,.103))
    box('vo_khoa_ghe',(0,0,.025),(.309,.192,.036),cm,.016)
    line('vong_chum',[(.048*cos(j*pi/14),.044*sin(j*pi/14),.061+.011*cos(j*pi/14)) for j in range(28)],.007,g,True)
    for j,angle in enumerate((-.87,.04,1.19)):
     xx=.046*cos(angle);yy=.039*sin(angle);d=Vector((cos(angle),sin(angle),0))
     cyl('lo_moc',(xx,yy,.060),.019,.009,g)
     p=Vector((xx,yy,.060))+d*.063
     box('than_khoa',p,(.115,.023,.012),g,.006,rotation=(0,0,angle))
     for q0 in (.042,.064):
      pp=p+d*q0+Vector((-.010*sin(angle),.01*cos(angle),0))
      box('rang_khoa_ao',pp,(.018,.022,.014),g,.004,rotation=(0,0,angle))
    box('the_phong',(0,-.087,.064),(.089,.083,.008),paper,.015)
    cv=bpy.data.curves.new(code+'_so_phong','FONT');cv.size=.039;cv.body='09';cv.align_x='CENTER'
    o=bpy.data.objects.new(cv.name,cv);group.objects.link(o);o.parent=parent;o.location=(0,-.094,.070);o.data.materials.append(dark)
   elif k==119:
    wood=md('san_ban_go',(.370,.230,.124),.80,0,(.155,.115,.068))
    box('mat_ban_gap',(0,0,.723),(1.19,.749,.074),wood,.034)
    for s0 in (-1,1):
     box('vien_mat',(s0*.602,0,.724),(.035,.759,.057),steel,.012)
     for y in (-.296,.296):
      line('chan_x',[(s0*.44,y,.06),(-s0*.38,y,.671)],.029,dark)
     line('thanh_dai_chan',[(s0*.435,-.324,.053),(s0*.435,.33,.053)],.031,steel)
    for y in (-.288,.287):cyl('ot_hinh_ban_gap',(0,y,.37),.057,.046,steel,'y',20)
    box('duong_gap_mat',(0,0,.765),(.022,.739,.006),dark,.004)
   elif k==120:
    iron=md('nhom_noi_cu',(.42,.451,.46),.53,.66,(.14,.132,.102)); enamel=md('den_nap',(.085,.10,.11),.64,.35)
    lathe('than_noi',(0,0,0),[(.227,0),(.245,.023),(.255,.075),(.258,.301),(.263,.328),(.246,.333)],iron,32)
    lathe('nap_noi',(0,0,0),[(.261,.328),(.250,.347),(.222,.353),(.173,.376),(.086,.381),(.050,.382)],iron,32)
    cyl('tay_vung',(0,0,.386),.052,.052,enamel)
    for side in (-1,1):
     x=side*.255;line('quai_noi',[(x,-.080,.260),(x+side*.098,-.080,.273),(x+side*.111,0,.285),(x+side*.093,.081,.272),(x,.081,.260)],.019,steel)
     for sy in (-1,1):cyl('tan_quai',(x+side*.005,sy*.08,.253),.020,.022,steel,'x',10)
    badge('bep_chung','BẾP CHUNG',(0,-.262,.181),.073,dark)
   elif k==121:
    enamel=md('men_trang_cu',(.65,.642,.578),.53,.25,(.34,.24,.153)); rim=md('men_vien_xanh',(.074,.209,.23),.50,.34)
    lathe('coc_men',(0,0,0),[(.049,.006),(.053,.012),(.053,.098),(.064,.126),(.063,.136),(.058,.137),(.055,.122),(.049,.100),(.047,.018),(.011,.016)],enamel,32)
    lathe('vien_men',(0,0,0),[(.063,.126),(.065,.130),(.064,.137),(.059,.139),(.057,.134),(.063,.126)],rim,28,caps=False)
    line('quai_coc',[(.056,0,.111),(.086,0,.109),(.103,0,.092),(.105,0,.064),(.092,0,.045),(.056,0,.044)],.010,rim)
    badge('logo_hu_cau','9',(0,-.061,.077),.048,rim)
   elif k==123:
    wood=md('vo_dong_ho',(.284,.156,.084),.64,0,(.109,.079,.048)); paperface=md('mat_cu',(.539,.461,.315),.73)
    box('vo_ao',(0,0,.105),(.289,.142,.211),wood,.044)
    cyl('vien_mat',(0,-.074,.117),.084,.024,steel,'y',26)
    cyl('mat_giay',(0,-.090,.117),.073,.012,paperface,'y',24)
    for j in range(12):
     a=j*pi/6; box('vach_mat',(.061*cos(a),-.100,.117+.061*sin(a)),(.013,.005,.004),dark,0,rotation=(0,-a,0))
    for j,ang in enumerate((.66,2.21)):
     length=(.055,.043)[j];line('kim_tinh',[(0,-.109,.117),(length*cos(ang),-.109,.117+length*sin(ang))],.0031,dark)
    cyl('tam_kim',(0,-.109,.117),.012,.008,steel,'y',14)
    box('chan_nut_tat',(0,.006,.218),(.087,.057,.019),dark,.007)
   elif k==124:
    book_colors=[(.164,.235,.2),(.345,.154,.108),(.301,.243,.130)]
    names=['CHUYỆN CŨ','SỔ HẦM 9','MỘT NGÀY LẠNH']
    for j in range(3):
     vv=md('bia_so_cu',book_colors[j],.84,0,(.133,.116,.076))
     rx=(-.065,.017,.042)[j];ry=(.006,-.033,.008)[j];z=.040+j*.071;a=(.03,-.16,.21)[j]
     box('trang_cu',(rx,ry,z),(.223,.284,.054),paper,.009,rotation=(0,0,a))
     for H in (-.031,.032):box('bia_sach',(rx,ry,z+H),(.245,.302,.014),vv,.010,rotation=(0,0,a))
     o=box('gay_dong',(rx+.150*sin(a),ry-.150*cos(a),z),(.249,.037,.069),vv,.012,rotation=(0,0,a))
     c=bpy.data.curves.new(code+'_ten_sach','FONT');c.body=names[j];c.size=.026 if j<2 else .018;c.align_x='CENTER';c.resolution_u=3
     g=bpy.data.objects.new(c.name,c);group.objects.link(g);g.parent=o;g.location=(0,-.023,-.010);g.rotation_euler.x=pi/2;g.data.materials.append(cream)
   elif k==125:
    old=md('trang_xam_may_cu',(.479,.449,.368),.69,.29,(.27,.216,.109)); rubber=md('gioang_toi',(.05,.06,.058),.83)
    box('than_may',(0,0,.461),(.674,.606,.902),old,.083)
    box('mat_truoc',(0,-.315,.537),(.60,.063,.64),old,.066)
    cyl('vien_cua',(0,-.360,.494),.222,.100,steel,'y',36)
    cyl('gioang_cua',(0,-.420,.494),.189,.047,rubber,'y',32)
    cyl('cua_kinh',(0,-.449,.494),.163,.022,glass,'y',30)
    cyl('nen_trong',(0,-.441,.494),.153,.041,dark,'y',28)
    box('tay_cua',(.181,-.455,.495),(.074,.064,.090),steel,.019)
    cyl('nut_chon',(.164,-.366,.793),.069,.068,dark,'y',20)
    box('hop_xa_phong',(-.153,-.355,.793),(.219,.063,.105),old,.020)
    badge('hieu','XƯỞNG 09',(-.149,-.392,.798),.041,dark)
   elif k==142:
    white=md('vo_trang_cam_bien',(.57,.646,.687),.39,.44);cyan=md('xanh_cam_bien',(.088,.482,.681),.38,.22,glow=2.7)
    box('de_het',(0,0,.035),(.398,.338,.069),steel,.037)
    box('vo_trang_thap',(0,0,.143),(.328,.297,.239),white,.076,rotation=(.11,0,0))
    box('nhan_den_xanh',(0,-.155,.17),(.257,.055,.066),cyan,.022)
    for x in(-.12,.12):
     cyl('bot_mat_san',(x,-.166,.118),.026,.025,steel,'y',18)
    for j in range(3):box('so_vach_mat_duong',(-.038+j*.038,-.169,.047),(.023,.005,.007),cyan,.002)
   elif k==92:
    paint=md('son_xe_cu',(.196,.34,.337),.55,.45,(.203,.101,.040))
    # Thin frame and collapsed front wheel, decorative only.
    for xx,zz,rz in [(-.591,.297,.285),(.606,.299,.286)]:
     pts=[(xx+rz*cos(j*pi/24),0,zz+rz*sin(j*pi/24)+(0 if xx<0 else .020*sin(j*pi/6))) for j in range(48)]
     line('vanh_o_long',pts,.021,tire,True)
     line('vanh_nhom_xe',[(xx+(rz-.027)*cos(j*pi/24),.027,zz+(rz-.027)*sin(j*pi/24)) for j in range(48)],.008,steel,True)
     for j in range(12):
      a=j*pi/6
      if xx>0 and j in (1,5,6):continue
      line('nan_bac',[(xx,0,zz),(xx+(rz-.036)*cos(a),.018,zz+(rz-.036)*sin(a))],.0049,steel)
    saddle=(-.175,0,.786);head=(.38,0,.699);rear=(-.591,0,.297);crank=(-.088,0,.329);fork=(.606,0,.299)
    for a,b in [(rear,saddle),(rear,crank),(crank,saddle),(crank,head),(saddle,head),(head,fork)]:line('khung_xe_dap',[a,b],.030,paint)
    line('ghi_dong_lech',[head,(.45,0,.848),(.51,-.149,.902),(.48,-.283,.874)],.021,dark)
    box('yen_rachat',(-.198,0,.829),(.25,.163,.062),tire,.032,rotation=(0,-.099,.071))
    cyl('vo_dia_do_cu',(-.089,0,.314),.103,.067,steel,'y',22)
    line('xich_roi',[(-.541,.058,.285),(-.324,.068,.190),(-.093,.044,.233)],.010,dark)
   elif k in (136,137,138,140,141,143):
    white=md('vo_trang_bach_giap',(.48,.58,.64),.43,.47)
    cyan=md('da_xanh_lanh',(.038,.389,.68),.39,.18,glow=1.32)
    vgray=md('den_mat_cau',(.059,.099,.115),.51,.41)
    if k==136:
     box('de_tu',(0,0,.072),(.91,.72,.144),white,.057)
     box('vo_tu_dung',(0,.005,1.08),(.789,.667,1.965),white,.083)
     box('mang_truoc',(0,-.334,1.105),(.610,.059,1.68),vgray,.048)
     for i in range(10):
      z=.341+i*.153
      box('phim_tu',(0,-.369,z),(.516,.026,.115),white,.021)
      box('net_sang',(.149,-.388,z),(.136,.006,.031),cyan,.008)
     badge('ma_tu','KHO SỐ 9',(0,-.372,1.904),.078,cyan)
    elif k==137:
     box('de_ban',(0,.02,.122),(1.22,.62,.244),white,.083)
     box('than_ban',(0,.04,.529),(1.08,.53,.91),white,.081)
     box('mat_nghieng',(0,-.012,1.025),(1.23,.753,.121),vgray,.047,rotation=(.23,0,0))
     for i in range(2):
      x=(i-.5)*.53;box('muc_du_lieu_gia',(x,-.159,1.06),(.497,.265,.019),cyan,.033,rotation=(.23,0,0))
     box('vien_truoc_chinh',(0,-.231,.746),(.89,.026,.098),cyan,.019)
     badge('nhan_dieuhanh','ĐIỀU PHỐI',(0,-.258,.585),.093,vgray)
    elif k==138:
     ROOT=Path(__file__).resolve().parents[2]
     before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'nguon-co-san/glb/phao_song_am.glb'));bpy.context.view_layer.update()
     entries=[o for o in s.objects if o not in before]
     def score(o):return o.dimensions.x*o.dimensions.y*o.dimensions.z
     chosen=max((o for o in entries if o.type=='MESH'),key=score)
     from mathutils import Matrix
     M=chosen.matrix_world.copy();vs=[M@Vector(q) for q in chosen.bound_box]
     mn=Vector(tuple(min(v[i] for v in vs) for i in range(3)));mx=Vector(tuple(max(v[i] for v in vs) for i in range(3)))
     siz=mx-mn;dst=(.58,.44,.195)
     chosen.parent=None;chosen.data=chosen.data.copy();chosen.data.materials.clear();bind(chosen,'khoi_co_so_noi_bo',white)
     chosen.matrix_world=Matrix.Translation(Vector((0,.177,.102)))@Matrix.Diagonal(tuple(dst[i]/max(.018,siz[i]) for i in range(3))+(1,))@Matrix.Translation(-(mn+mx)*.5)@M
     for a in entries:
      if a!=chosen:bpy.data.objects.remove(a,do_unlink=True)
     box('de_mat_man_hinh',(0,.064,.087),(.74,.64,.174),white,.079)
     box('nen_mat_cam_bien',(0,-.073,.447),(.83,.153,.624),white,.070)
     box('mang_cam_bien',(0,-.160,.447),(.658,.045,.438),vgray,.051)
     for i in range(5):line('duong_anh_mau',[(x,-.189,.332+.063*i+.055*sin((i+1)*x*9+i)*(.22+.16*i)) for x in [j*.023 for j in range(-11,12)]],.006,cyan)
    elif k==140:
     box('de_thap',(0,0,.155),(1.87,1.65,.31),white,.101)
     for si in (-1,1):
      line('chan_thap_loi',[(si*.55,-.43,.233),(si*.32,-.24,1.85),(si*.15,-.15,3.77)],.10,white)
      line('chan_thap_hau',[(si*.55,.43,.233),(si*.32,.24,1.85),(si*.15,.15,3.77)],.105,white)
     for j in range(9):
      z=.49+j*.344;a=.50-j*.037
      line('vanh_trang_tri',[(-a,-a,z),(a,-a,z),(a,a,z),(-a,a,z)],.052,cyan if j in (2,5,8) else white,True)
     cyl('dau_anh_tinh',(0,0,3.76),.31,.41,white,'z',21)
     cyl('nut_sang_mo_hinh',(0,0,3.99),.163,.16,cyan,'z',20)
    elif k==141:
     box('de_trung_bay_tam_the',(0,0,.018),(.189,.128,.036),white,.017)
     box('the_dung_gia_tinh',(0,-.021,.092),(.151,.017,.145),vgray,.018)
     box('mieng_anh_mat_the',(0,-.032,.096),(.122,.008,.108),cyan,.012)
     badge('the_hu_cau','DỪNG',(0,-.040,.106),.038,vgray)
     badge('chu_the','SỐ 9',(0,-.040,.075),.020,cream)
    else:
     box('de_tram',(0,0,.154),(2.52,1.62,.308),vgray,.098)
     box('vo_tram',(0,.018,.876),(2.13,1.24,1.28),white,.119)
     box('net_xanh_ngang',(0,-.623,1.08),(1.92,.073,.104),cyan,.018)
     for i in range(11):box('gan_tan_tinh',(-.894+i*.182,-.654,.728),(.067,.033,.383),vgray,.008)
     for x in(-.648,0,.648):
      lathe('su_trang_tri',(x,.048,1.48),[(.084,0),(.139,.063),(.123,.11),(.133,.15),(.084,.197),(.124,.231),(.078,.298)],white,21)
      cyl('nut_xanh_dac',(x,.048,1.795),.079,.071,cyan,'z',17)
     badge('chu_tram','TRẠM 09',(0,-.687,.398),.104,vgray)
   elif k==29:
    # Two chain rings around editable, hidden alignment proxy: legacy truck V1 wheel dimensions.
    radius=.541;zz=.550
    for side in (-1,1):
     for j in range(36):
      a=j*pi/18;p=(radius*cos(a),side*.215,.550+radius*sin(a))
      o=box('mat_xich',p,(.063,.045,.031),steel,0,rotation=(0,-a+(j%2)*.22,0))
     line('vong_xich',[(radius*cos(j*pi/36),side*.215,zz+radius*sin(j*pi/36)) for j in range(72)],.015,steel,True)
    for j in range(16):
     a=j*pi/8;line('xich_tiep_dat',[(radius*cos(a+.045*cos(x*2.3)),x*.085,zz+radius*sin(a+.045*cos(x*2.3))) for x in (-2.55,-1.9,-1,0,1,1.9,2.55)],.018,dark)
    q=cyl('moc_banh_can',(0,0,.536),.536,.345,tire,'y',36);q.hide_render=True;q.hide_viewport=True
   elif k==42:
    box('chan_ga',(0,0,.081),(.88,.46,.162),dark,.026)
    cyl('tang_toi',(0,.014,.305),.165,.49,steel,'x',28)
    for si in (-1,1):
     box('via_dau_tang',(si*.305,.03,.258),(.16,.34,.327),orange,.047)
     cyl('mat_quay_che',(si*.239,.014,.306),.189,.056,dark,'x',30)
    for j in range(14):
     x=-.217+j*.033
     line('duong_day_quan',[(x,.014+.166*cos(a*pi/24),.306+.166*sin(a*pi/24)) for a in range(48)],.0105,steel,True)
    box('nam_che',(0,-.23,.22),(.387,.105,.107),dark,.017)
   elif k==64:
    pale=md('vai_bat',(.31,.37,.30) if not worn else (.183,.224,.183),.92,0,(.29,.24,.155) if worn else None)
    for x in (-1.27,1.27):
     for y in (-1.44,1.44):cyl('cot_leu',(x,y,.882),.046,1.764,steel)
    for s0 in (-1,1):
     o=box('bat_mai',(s0*.644,0,1.86),(1.44,3.13,.054),pale,.007,rotation=(0,s0*.376,0))
     box('bat_suon',(s0*1.27,0,.8),(.05,2.96,1.61),pale,.012)
    for sx in (-1,1):line('day_neo',[(sx*1.22,-1.48,1.61),(sx*1.65,-1.91,.044),(sx*1.75,-2.05,.026)],.018,tire)
    box('bac_thu',(0,-1.49,.047),(.68,.18,.094),dark,.018)
    badge('nhan_leu','LỀU SỐ 9',(0,-1.548,1.59),.117)
   elif k==71:
    # Small display inset, calibrated only as a graphic prop.
    cyl('vo_la_ban',(0,0,.036),.081,.072,cm,'z',33)
    cyl('mat_la_ban',(0,0,.078),.063,.009,black if 'black' in locals() else dark,'z',30)
    line('kim_minh_hoa',[(.014,-.048,.086),(-.017,.041,.086)],.007,amber)
    for j in range(16):
     a=j*pi/8;line('vach_la_ban',[(.055*cos(a),.055*sin(a),.087),(.062*cos(a),.062*sin(a),.087)],.0027,cream)
    hit=__import__('pathlib').Path(__file__).resolve().parents[2]/'nguon-co-san/glb/mo_neo_la_ban.glb'
    assert hit.exists()
    before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(hit));bpy.context.view_layer.update()
    group_import=list(set(s.objects)-before);potential=[o for o in group_import if o.type=='MESH']
    if potential:
     win=min(potential,key=lambda o:abs(o.dimensions[0]-o.dimensions[1])+o.dimensions[2]*.3)
     win.parent=None;win.location=(0,.07,.029);win.rotation_euler=(0,0,0);win.dimensions=(.049,.036,.018);win.data=win.data.copy();win.data.materials.clear();bind(win,'quai_nguon_noi_bo',steel)
     for o in group_import:
      if o!=win:bpy.data.objects.remove(o,do_unlink=True)
   elif k==74:
    jute=md('soi_thung',(.405,.295,.143) if not worn else (.256,.213,.135),.94,0,(.165,.112,.057) if worn else None)
    arr=[]
    for i in range(133):
     u=i/132;a=2*pi*(3.45*u);r=.056+.274*u
     arr.append((r*cos(a),r*.80*sin(a),.026+.009*sin(a)**2))
    end=arr[-1]
    arr.extend([((end[0]+.24*q/12),end[1]-.14*sin(q*pi/18),.026+.006*sin(q*pi/12)) for q in range(1,13)])
    for ph in (0,2.094,4.188):
     line('tao_thung_soi',[(x+.009*cos(i*.72+ph),y+.009*sin(i*.72+ph),z+.008*sin(i*.72+ph)) for i,(x,y,z) in enumerate(arr)],.0083,jute)
    for x in (-.19,.17):box('dai_vai', (x,0,.046),(.055,.30,.022),cm,.008)
    cycl=cyl('dau_nut',(end[0]+.21,end[1]-.133,.029),.026,.061,jute,'x',14)
   elif k==115:
    for si in (-1,1):cyl('chan_bien',(si*.41,.03,.437),.059,.874,worn if 'worn' in locals() and not isinstance(worn,int) else steel)
    box('nen_bien',(0,0,.936),(1.21,.12,.59),dark,.044)
    blue=md('sang_tu_ben_trong',(.12,.50,.63),.29,.17,glow=2.44)
    box('mat_bien_sang',(0,-.074,.930),(1.105,.04,.49),blue,.028)
    badge('chu_song','XA LỘ SỐ 9',(0,-.106,.932),.113,dark)
    lay=origin('lop_bang_tach',0);p0=parent;parent=lay
    glass_ice=md('trang_bang',(.62,.82,.88),.26,.10,(.37,.58,.73),trans=.54)
    for i in range(15):
     x=-.546+.081*i;h=.047+.11*rnd.random()
     box('bang_bam_mep',(x,-.103,1.18-h*.27),(.089,.027,h),glass_ice,.011,rotation=(0,rnd.uniform(-.18,.21),0))
    parent=p0
   elif k==132:
    box('vo_hop_hat',(0,0,.092),(.58,.36,.184),olive,.031)
    box('mieng_nhom',(0,0,.180),(.50,.30,.040),dark,.016)
    for x in (-.167,0,.167):
     for y in (-.081,.078):
      box('o_hat_giong',(x,y,.208),(.146,.143,.053),paper,.012)
      for j in range(4):cyl('hat', (x+(.022*(j-1.5)),y+.018*cos(j),.239),.0095,.007,orange,'z',11)
    badge('chu_hop','HẠT GIỐNG',(0,-.187,.104),.058)
   elif k==134:
    soil=md('dat_bau',(.19,.114,.075),.93,0,(.086,.049,.031))
    green=md('la_xanh',(.14,.31,.078),.62,0,(.21,.39,.13))
    lathe('bau_giong',(0,0,0),[(.103,0),(.113,.017),(.137,.170),(.127,.201)],dark)
    cyl('lop_dat',(0,0,.202),.125,.030,soil)
    line('than_non',[(0,0,.21),(.009,.009,.37),(.019,.024,.55),(.016,.027,.68)],.012,green)
    for j in range(7):
     a=j*2.36;z=.36+j*.040
     co=Vector((.019,.019,z));axis=Vector((cos(a),sin(a),.36+.07*(j%3)));side=Vector((-sin(a),cos(a),0))
     v=[tuple(co),tuple(co+axis*.088+side*.035),tuple(co+axis*.143+side*.024),tuple(co+axis*.205),tuple(co+axis*.143-side*.024),tuple(co+axis*.092-side*.035),tuple(co+axis*.092+Vector((0,0,.022)))]
     me=bpy.data.meshes.new(code+'_la_non');me.from_pydata(v,[],[(i,(i+1)%6,6) for i in range(6)]);me.update()
     o=bpy.data.objects.new(me.name,me);bind(o,'la_non',green);q=o.modifiers.new('phiến lá','SOLIDIFY');q.thickness=.006
   elif k==139:
    white=md('vo_trang',(.68,.76,.80),.38,.46)
    led=md('diem_xanh',(.052,.415,.68),.32,.12,glow=1.7)
    cyl('de_anten',(0,0,.077),.302,.154,white)
    for j in range(3):
     a=j*2*pi/3+.23
     line('chan_trang',[(.21*cos(a),.21*sin(a),.16),(.53*cos(a),.53*sin(a),.034)],.063,white)
    cyl('than_keo',(0,0,.652),.085,1.22,white)
    for z,r in ((.51,.114),(.96,.102),(1.38,.154)):cyl('vong_lop',(0,0,z),r,.06,steel)
    for i in range(8):
     a=i*pi/4
     line('canh_tinh',[(.03*cos(a),.03*sin(a),1.42),(.35*cos(a),.35*sin(a),1.63)],.023,white)
    cyl('den_mui',(0,0,1.47),.078,.13,led)
   elif k==151:
    shell=md('vo_trung',(.444,.517,.521),.84,0,(.665,.688,.65))
    core=md('vo_trong',(.637,.642,.53),.78,.08)
    twinModes=('nguyen','nut','no')
    def variant(n,vis):
     c=bpy.data.collections.new(code+'_dang_'+n);group.children.link(c)
     c.hide_render=not vis;c.hide_viewport=not vis;return c
    for j,mode in enumerate(twinModes):
     a=set(group.objects)
     topN=(21 if j<2 else 15)
     rings=[(.42,.45),(.83,.78),(1.16,1.26),(1.30,1.80),(1.25,2.40),(1.06,2.96),(.74,3.46),(.36,3.78),(.065,3.89)]
     if j==2:rings=rings[:5]
     lathe('trung_'+mode,(0,0,.09),rings,shell,steps=topN,caps=j<2)
     if j>0:
      coords=[]
      for i in range(29):
       a1=i*pi/14; coords.append((1.255*cos(a1),1.255*sin(a1),2.48+.15*sin(i*.83)+.032*cos(i*1.92)))
      line('vo_ran_'+mode,coords,.026,core,True)
     var=variant(mode,j==1)
     for o in set(group.objects)-a:group.objects.unlink(o);var.objects.link(o)
    for x in (-.83,.83):
     box('ray_xe_truot',(x,0,.22),(.24,3.51,.42),steel,.047)
     line('dai_chang',[(x,-1.13,.37),(x*.83,-.819,1.66),(0,-.748,2.51),(-x*.83,-.817,1.66),(-x,-1.13,.37)],.028,orange)
   elif k==54:
    water=md('vo_chai_nuoc',(.53,.72,.75) if not worn else (.455,.545,.536),.22 if not worn else .47,trans=.61 if not worn else .37)
    cap=md('nut_xanh_nhat',(.165,.34,.39),.51,0)
    profile=[(.020,.0),(.037,.009),(.038,.039),(.037,.11),(.041,.162),(.036,.206),(.025,.228),(.022,.246),(.021,.262)]
    usable=sum(math.pi*(z1-z0)*(r0*r0+r0*r1+r1*r1)/3 for ((r0,z0),(r1,z1)) in zip(profile,profile[1:]))
    sf=(.000700/usable)**.5
    o=lathe('vo_chai_700ml',(0,0,0),[(r*sf,z) for r,z in profile],water,steps=26)
    o['dung_tich_mau_ml']=round(usable*sf*sf*1_000_000,2)
    cyl('nut_chai',(0,0,.269),.023*sf,.022,cap,'z',22)
    film=md('in_chu_nuoc',(.463,.395,.246),.73)
    lathe('vong_nhan_chai',(0,0,0),[(r*sf,z) for r,z in [(.039,.102),(.043,.144),(.042,.163)]],film,steps=24,caps=False)
    badge('nhan_hu_cau','SỐ 9 · 700 ml',(0,-.045*sf,.136),.0081,dark)
    for j in range(8):
     a=j*pi/4
     line('gan_chai',[(.036*sf*cos(a),.036*sf*sin(a),.026),(.038*sf*cos(a),.038*sf*sin(a),.084)],.0018,water)
   elif k==58:
    shade=md('o_photovoltaic_gia',(.11,.184,.277) if not worn else (.12,.157,.195),.42,.46)
    center=origin('ban_le_trung_tam',0);center.parent=parent;prev=parent
    for sgn in (-1,1):
     p=origin('canh_gap',0);p.parent=center;parent=p
     box('khung_pin_gap',(sgn*.238,0,.084),(.467,.632,.087),steel,.016)
     for j in range(5):
      for i in range(3):
       x=sgn*(.074+i*.155);y=(j-2)*.12
       box('o_pin_mat_troi',(x,y,.133),(.142,.110,.015),shade,0)
     for f,a in ((1,0),(22,sgn*.95),(41,0)):
      p.rotation_euler.y=a;p.keyframe_insert('rotation_euler',frame=f)
    parent=prev
    for j in range(4):cyl('mong_ban_le',(0,-.25+j*.17,.086),.043,.11,dark,'y',14)
    s.frame_end=41;s.frame_set(1)
   elif k==67:
    shade=md('hop_loc_hu_cau',(.14,.27,.22) if not worn else (.22,.27,.21),.53,.44,(.281,.153,.077) if worn else None)
    box('de_may_loc',(0,0,.067),(.43,.37,.134),dark,.025)
    box('than_may_loc',(0,0,.244),(.37,.31,.351),shade,.046)
    for x in (-.087,.081):
     cyl('vo_ong_boc',(x,-.15,.24),.068,.26,steel,'z',21)
     cyl('mieng_vo_xanh',(x,-.15,.380),.064,.022,olive,'z',19)
    box('hop_ten_loc',(0,-.179,.425),(.294,.037,.070),paper,.009)
    badge('nhan_may_loc','LỌC NƯỚC',(0,-.204,.424),.041,dark)
    line('ong_gia_do_hoa',[(-.141,.122,.424),(-.141,.129,.487),(.14,.122,.486),(.14,.128,.390)],.013,dark)
   elif k==68:
    body=md('vo_guong',(.123,.238,.229) if not worn else (.269,.29,.205),.56,.46)
    glass0=md('mat_guong',(.49,.54,.575),.19 if not worn else .41,.94)
    arm=md('khung_duoi',(.078,.095,.092),.57,.56)
    box('vo_guong_tin_hieu',(0,0,.158),(.247,.051,.288),body,.029)
    box('mat_phan_quang',(0,-.031,.158),(.208,.019,.244),glass0,.024)
    box('de_chong',(0,.098,.017),(.276,.223,.034),arm,.012)
    line('quai_guong',[(-.10,.068,.136),(-.10,.107,.118),(0,.125,.108),(.10,.107,.118),(.10,.068,.136)],.012,arm)
    box('goc_nhan_guong',(0,-.042,.055),(.095,.006,.033),paper,.005)
    badge('chu_guong','SỐ 9',(0,-.049,.057),.019,dark)
   elif k in (102,103,104,105,106):
    cor=md('ri_muoi',(.223,.134,.068),.78,.46,(.079,.082,.072))
    canvas=md('vai_cuu_mo',(.531,.233,.085),.78,0,(.239,.139,.078))
    white=md('day_vai_cu',(.532,.504,.353),.87)
    if k==102:
     box('de_coc_mop',(0,0,.058),(.63,.50,.116),cor,.062)
     for si in (-1,1):
      cyl('coc_buoc_tau',(si*.139,0,.267),.133,.335,cor,'z',20)
      cyl('nap_coc_tau',(si*.139,0,.424),.154,.058,steel,'z',20)
     for i in range(5):line('duong_noi_coc',[(-.23+.104*i,-.200,.128),(-.21+.104*i,-.077,.138)],.009,dark)
    elif k==103:
     hemp=md('soi_neo_cat',(.32,.25,.167),.91,0,(.18,.139,.094))
     order=[]
     for j in range(111):
      a=j*2*pi/29;r=.083+j*.0037;order.append((r*cos(a),.66*r*sin(a),.031+.018*j/110))
     for u in (0,2.09,4.18):
      line('day_neo_xoan',[(x+.014*cos(j*.705+u),y+.014*sin(j*.705+u),z+.009*sin(j*.705+u)) for j,(x,y,z) in enumerate(order)],.010,hemp)
     x0,y0,z0=order[-1];cyl('dau_bit_day_neo',(x0,y0,z0),.025,.083,cor,'x',14)
    elif k==104:
     for i in range(8):
      a0=i*pi/4
      line('vong_phao_cuu',[(.277*cos(a0+j*pi/32),.277*sin(a0+j*pi/32),.051+.009*sin(4*a0+.41*j)) for j in range(9)],.052,canvas if i%2 else white)
     for i in range(5):
      a0=2*pi*i/5
      line('day_ngoai_phao',[( (.309+.034*sin(pi*u/7))*cos(a0+u*.12),(.309+.034*sin(pi*u/7))*sin(a0+u*.12),.073+.019*sin(pi*u/7)) for u in range(8)],.010,white)
      for u in (0,7):box('dai_giu_day',(.302*cos(a0+u*.12),.302*sin(a0+u*.12),.064),(.038,.035,.031),canvas,.008,rotation=(0,0,a0+u*.12))
    elif k==105:
     mesh=bpy.data.meshes.new(code+'_manh_ao_phao')
     pts=[(-.27,-.257,.029),(.27,-.257,.029),(.287,.064,.085),(.209,.324,.119),(.099,.294,.102),(.056,.102,.061),(-.057,.102,.061),(-.084,.294,.066),(-.208,.324,.068),(-.30,.068,.048),(-.152,-.011,.082),(.152,-.011,.082)]
     mesh.from_pydata(pts,[],[(0,1,11,10),(1,2,11),(2,3,4,5,11),(5,6,10,11),(6,7,8,9,10),(9,0,10)]);mesh.update();o=bpy.data.objects.new(mesh.name,mesh);bind(o,'vo_ao_phao',canvas);q=o.modifiers.new('lop_vai_day','SOLIDIFY');q.thickness=.052
     for y in (-.16,-.033):
      box('day_ao_phao',(0,y,.091),(.45,.033,.022),white,.009)
      for si in (-1,1):line('nep_ao_co_nhau',[(si*.241,y-.037,.058),(si*.232,y+.062,.083),(si*.208,y+.15,.112)],.009,canvas)
      box('khoa_ao_phao',(0,y-.006,.117),(.09,.065,.026),cor,.007)
    else:
     hit=__import__('pathlib').Path(__file__).resolve().parents[2]/'nguon-co-san/glb/mo_neo_la_ban.glb'
     assert hit.exists();before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(hit));bpy.context.view_layer.update()
     added=list(set(s.objects)-before);parts=[o for o in added if o.type=='MESH']
     keep=max(parts,key=lambda o:o.dimensions.length);keep.parent=None;keep.rotation_euler=(0,0,-.32);keep.dimensions=(.46,.14,.28);keep.location=(0,.008,.239);keep.data=keep.data.copy();keep.data.materials.clear();bind(keep,'mieng_dau_neo_noi_bo',cor)
     for o in added:
      if o!=keep:bpy.data.objects.remove(o,do_unlink=True)
     box('than_mo_neo',(0,0,.57),(.123,.115,1.11),cor,.024)
     line('mat_khuyen_neo',[(.146*cos(i*pi/18),0,1.18+.14*sin(i*pi/18)) for i in range(36)],.028,steel,True)
     for si in (-1,1):
      line('cot_neo_cong',[(0,0,.14),(si*.37,.031,.146),(si*.68,.033,.292),(si*.770,.039,.472)],.067,cor)
      box('banh_meo_neo',(si*.736,-.028,.424),(.255,.266,.091),steel,.026,rotation=(.20,-si*.51,.13*si))
   elif k in (128,129,130):
    wood=md('go_vi_thanh',(.253,.173,.089),.86,0,(.122,.089,.049))
    track=md('thep_rai',(.34,.35,.361),.45,.68,(.159,.131,.105))
    if k==129:
     box('ta_vet_doc',(0,0,.103),(2.44,.225,.204),wood,.031)
     for si in (-1,1):
      box('tai_lap_rai',(si*.718,0,.234),(.312,.214,.061),track,.014)
      for sx in (-1,1):cyl('bu_long_tinh',(si*.718+sx*.10,0,.284),.026,.032,steel,'z',12)
    else:
     for j in range(9):
      y=-2.56+j*.64;box('ta_vet_mau',(0,y,.116),(2.48,.221,.23),wood,.022)
     for sx in (-1,1):
      for j,sz in enumerate(((.165,5.66,.07),(.079,5.66,.127),(.129,5.66,.066))):box('ray_vet',(sx*.717,0,.251+j*.071),sz,track,.013)
     if k==130:
      for si in (-1,1):
       line('ray_chuyen_hinh',[(si*.69+.95*(j/24)**1.7,-2.73+5.43*j/24,.397) for j in range(25)],.043,steel)
      box('vo_bang_chuyen',(1.63,.46,.243),(.47,.623,.473),cor if 'cor' in locals() else dark,.034)
   elif k==133:
    iceblue=md('cua_buong_bang',(.11,.41,.49),.16,.05,glow=.21,trans=.57)
    box('than_buong_ngu',(0,.36,.62),(1.25,2.10,1.23),dark,.123)
    box('chan_may_phim',(0,.365,.16),(1.17,2.14,.30),steel,.071)
    box('vet_kinh_nap_buong',(0,.31,1.255),(.92,1.61,.107),iceblue,.089)
    for y in (-.193,.375,.89):box('gan_nap_buong',(0,y,1.324),(.938,.058,.057),steel,.021)
    box('cua_kinh_buong',(0,-.706,.73),(1.05,.104,.773),iceblue,.092)
    box('man_hinh_buong',(0,-.774,.483),(.58,.031,.096),black if 'black' in locals() else dark,.022)
    badge('ct_hu_cau','BUỒNG NGỦ',(0,-.800,.480),.056)
    for x in (-.48,.48):line('nep_sang_buong',[(x,-.706,.40),(x,-.775,.46),(x,-.775,1.10)],.033,amber)
   elif k==135:
    brass=md('chan_den_dong',(.427,.267,.095),.53,.62)
    clear=md('kinh_hai_dang',(.64,.80,.82),.16,0,trans=.72)
    lathe('than_bong_den',(0,0,0),[(.085,0),(.095,.035),(.095,.115),(.082,.143)],brass,steps=26)
    lathe('vo_bong_den_kinh',(0,0,0),[(.081,.137),(.130,.178),(.145,.266),(.130,.347),(.095,.404),(.020,.436)],clear,steps=32)
    line('anh_vang_trung_tam',[(.019*cos(i*pi/11),.020*sin(i*pi/11),.171+i*.0039) for i in range(54)],.011,amber)
   elif k==152:
    # Khối mỹ thuật trừu tượng để ghép cảnh, không phải mô hình vũ khí hoặc vỏ chứa.
    stone=md('gan_phong_niem_dung_canh',(.072,.080,.088),.87,.08,(.115,.111,.119))
    cloth=md('vai_phong_cat_roi',(.324,.301,.263),.92,0,(.139,.126,.101))
    red=md('son_bieu_tuong_do',(.53,.042,.022),.74,0,glow=.91)
    box('phien_niem_phong_tuong_trung',(0,0,1.030),(8.0,.78,2.06),stone,.21)
    box('bien_bao_do_hoa',(0,-.432,1.03),(3.38,.083,.63),red,.105)
    badge('chu_chi_canh','NIÊM PHONG',(0,-.488,1.05),.383,cream)
    for j in range(7):
     a=j*pi/7;box('vai_bo_san',(2.01+.51*cos(a),.79+.29*sin(a),.046),(.41,.35,.028),cloth,.009,rotation=(.023,.026,a))
   elif k in (126,127,144,145,146,147,148,149,150,153):
    wood=md('go_su_dung_lau',(.298,.181,.087),.81,0,(.129,.085,.059))
    slate=md('da_bang_xanh',(.052,.105,.096),.86,0,(.13,.15,.112))
    linen=md('vai_cu_bui',(.444,.413,.344),.87,0,(.232,.205,.155))
    oldwhite=md('trang_bui_mat_trang',(.56,.57,.508),.55,.13,(.247,.242,.216))
    aqua=md('kinh_mu_xam_xanh',(.077,.196,.252),.19,.28,glow=.006,trans=.50)
    rock=md('vo_vu_tru_am',(.247,.285,.29),.64,.59,(.109,.119,.109))
    def mesh109(n,p,f,m):
     d=bpy.data.meshes.new(code+'_'+n);d.from_pydata(p,[],f);d.update()
     o=bpy.data.objects.new(d.name,d);return bind(o,n,m)
    if k==126:
     box('bang_da_lo_phan',(0,.011,1.43),(1.95,.093,1.19),slate,.031)
     for x in (-.984,.984):
      box('khung_go_bang',(x,0,1.43),(.086,.119,1.30),wood,.020)
      box('chan_bang',(x,.04,.561),(.082,.082,1.121),wood,.017)
      box('ke_chan_go',(x,.032,.035),(.185,.46,.070),wood,.017)
     for z in (.817,2.044):box('khung_nam_go',(0,0,z),(1.987,.114,.082),wood,.017)
     box('ray_phan',(0,-.092,.859),(1.69,.117,.037),wood,.017)
     for j in range(15):
      x=rnd.uniform(-.82,.55);z=rnd.uniform(1.14,1.97);w=rnd.uniform(.058,.25)
      line('vet_xoa_bang',[(x,-.040,z),(x+w*.31,-.040,z+rnd.uniform(-.023,.023)),(x+w,-.040,z+.022)],rnd.uniform(.0017,.0029),linen)
     badge('chu_lp','XƯỞNG 2097',(0,-.053,1.606),.211,cream)
     cyl('mau_phan_con',(.38,-.100,.894),.011,.078,linen,'x',18)
    elif k==127:
     box('mat_ban_tho',(0,.25,.783),(1.29,.63,.084),wood,.031)
     box('hop_nho_ghi_bai',(0,.442,.641),(1.18,.179,.213),wood,.029)
     for sx in (-1,1):
      for sy in (-1,1):
       box('chan_ban',(sx*.51,.25+sy*.22,.362),(.065,.079,.724),dark,.019)
     for x in (-.661,.65):
      box('ghe_go',(x*.68,-.59,.448),(.391,.375,.053),wood,.029)
      box('lung_ghe',(x*.68,-.751,.697),(.36,.061,.269),wood,.039)
      for dx in (-.137,.137):
       for dy in (-.146,.142):box('chan_ghe',(x*.68+dx,-.59+dy,.213),(.047,.059,.426),dark,.011)
     box('giay_ghi_hoen',(-.258,.176,.834),(.181,.264,.016),paper,.009,rotation=(0,0,.19))
     for j in range(5):line('vet_go_tho',[(.14,-.01+j*.08,.829),(.40,-.001+j*.08,.829)],.0018,linen)
    elif k==144:
     f=Path(__file__).resolve().parents[2]/'nguon-co-san/glb/bo_do_lan_cung.glb'
     assert f.exists();before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
     added=list(set(s.objects)-before);parts=[o for o in added if o.type=='MESH'];assert parts
     # Use only the largest textile silhouette; rebuild trim as plainly fictional costume.
     o=max(parts,key=lambda a:a.dimensions.length);o.parent=None;o.rotation_euler=(0,0,0);o.location=(0,.035,1.31);o.dimensions=(.60,.30,.73);o.data=o.data.copy();o.data.materials.clear();bind(o,'vo_ao_noi_bo',linen)
     for q in added:
      if q!=o:bpy.data.objects.remove(q,do_unlink=True)
     box('dai_vai_noi_lung',(0,.03,.935),(.53,.275,.21),linen,.079)
     for si in (-1,1):
      x=si*.148
      box('ung_muon_mau',(x,-.061,.11),(.23,.43,.22),tire,.052)
      box('ong_quan_duoi',(x,.047,.375),(.211,.296,.395),linen,.08,rotation=(0,si*.05,0))
      box('ong_quan_tren',(x*.93,.036,.749),(.253,.313,.438),linen,.092,rotation=(0,-si*.045,0))
      box('dem_goi',(x,-.106,.518),(.19,.068,.14),oldwhite,.04)
      box('tay_ao_tren',(si*.364,.047,1.46),(.218,.29,.42),linen,.075,rotation=(0,si*.39,0))
      box('tay_ao_duoi',(si*.468,.024,1.175),(.191,.258,.346),linen,.063,rotation=(0,si*.19,0))
      box('gang_tay_trung_bay',(si*.495,-.006,.986),(.163,.219,.151),rock,.064)
      box('mieng_va_vai',(si*.222,-.111,1.47),(.156,.049,.075),oldwhite,.014,rotation=(.05,.11,.14*si))
      line('nep_vai_doc',[(si*.108,-.129,.902),(si*.13,-.126,.731),(si*.14,-.107,.625)],.008,oldwhite)
     collar=cyl('co_vai_khong_cung',(0,.029,1.715),.137,.10,rock,'z',26)
     box('bieu_tuong_lo_phim',(0,-.130,1.388),(.172,.04,.095),oldwhite,.022)
     badge('chu_do_bay','09',(0,-.154,1.389),.064,slate)
    elif k==145:
     lathe('than_chup_phi_hanh_gia',(0,0,0),[(.113,0),(.119,.02),(.129,.064),(.156,.113),(.171,.188),(.152,.259),(.111,.303),(.047,.339),(.01,.343)],oldwhite,steps=48)
     o=cyl('vientrai_kinh_mu',(0,-.128,.171),.131,.104,rock,'y',42);o.scale.x=1.143
     o=cyl('kinh_xam_mu',(0,-.187,.173),.109,.049,aqua,'y',48);o.scale.x=1.143
     for si in (-1,1):line('net_xuoc_mu',[(si*.097,-.186,.242),(si*.116,-.172,.252),(si*.125,-.168,.241)],.0019,steel)
     badge('chu_do_mu','09',(0,-.124,.091),.047,olive)
    elif k==146:
     box('bang_dao_cu_tam_tinh',(0,0,.416),(.55,.057,.76),rock,.027)
     box('mat_chu_khong_dieu_khien',(0,-.037,.415),(.49,.021,.674),linen,.010)
     badge('tieu_de_kich','CẢNH 46',(0,-.051,.686),.068,slate)
     for j,n in enumerate(('ĐÈN','GÓC MÁY','ÂM THANH','ĐẠO CỤ','TRANG PHỤC')):
      z=.593-j*.076
      badge('chu_kiem_phim',n,(0,-.051,z),.038,slate)
      box('dau_chon',( .168,-.052,z),(.024,.011,.025),olive,.004)
     box('chan_bang_tinh',(0,.025,.019),(.45,.31,.037),dark,.015)
    elif k==147:
     m=md('vai_du_mau_muoi',(.565,.208,.085),.83,0,(.378,.263,.178))
     q=48;V=[(.04*(-1)**j*cos(j),.05*sin(j),2.48) for j in range(q)];F=[]
     for j in range(q):
      a=2*pi*j/q; rr=1.04+.14*sin(a*2)+.07*cos(a*8)
      V.append((rr*cos(a),rr*sin(a),1.67+.05*cos(a*8)))
     for j in range(q-1):
      if j not in (24,25,26):F.append((j,(j+1)%q,q+(j+1)%q,q+j))
     ob=mesh109('vai_du_phim_rach',V,F,m);tick=ob.modifiers.new('lop_vai_mau','SOLIDIFY');tick.thickness=.017
     for j in range(8):
      a=2*pi*j/8;line('soi_vai_phim',[(1.12*cos(a),1.05*sin(a),1.69),(.37*cos(a),.46*sin(a),.83),(0,.09,.336)],.008,linen)
     box('khoi_gia_du',(0,0,.149),(.47,.45,.298),rock,.048)
    elif k==148:
     f=Path(__file__).resolve().parents[2]/'nguon-co-san/glb/tram_vu_tru.glb';assert f.exists();before=set(s.objects)
     bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
     added=list(set(s.objects)-before);parts=[o for o in added if o.type=='MESH'];assert parts
     o=sorted(parts,key=lambda a:a.dimensions.length)[-4];o.parent=None;o.rotation_euler=(.21,-.43,-.16);o.location=(.26,.09,.39);o.dimensions=(1.25,.73,.375);o.data=o.data.copy();o.data.materials.clear();bind(o,'manh_tram_tai_bo_cuc',rock)
     for q in added:
      if q!=o:bpy.data.objects.remove(q,do_unlink=True)
     for j in range(7):
      a=j*.92;x=.57*cos(a);y=.41*sin(a)
      box('manh_vo_chi_canh',(x,y,.097+.11*j/7),(.31,.196,.095),oldwhite if j%3 else aqua,.021,rotation=(.17*j,.11*j,a))
     box('de_san_khau',(0,0,.026),(1.4,1.16,.052),dark,.017)
    elif k==149:
     cyl('de_cot_mo',(0,0,.10),.26,.20,rock)
     cyl('cot_den_mo',(0,0,1.50),.077,2.79,rock)
     line('co_den_mo',[(0,0,2.88),(0,-.23,2.96),(.0,-.49,2.94)],.067,rock)
     box('chup_den_duong_mo',(0,-.545,2.936),(.392,.364,.156),oldwhite,.088)
     box('lop_sang_duong_mo',(0,-.549,2.844),(.269,.256,.061),amber,.036)
    elif k==150:
     panel_m=md('man_chan_phim',(.073,.225,.256),.31,.26,glow=.11,trans=.42)
     v=[(-.51,0,.13),(.51,0,.13),(.65,-.03,.37),(.66,-.12,1.22),(.41,-.13,1.44),(-.41,-.13,1.44),(-.66,-.12,1.22),(-.65,-.03,.37)]
     o=mesh109('mat_chan_trang_tri',v,[tuple(range(8))],panel_m);xx=o.modifiers.new('lop_kinh_phim','SOLIDIFY');xx.thickness=.044
     line('khung_chan',v,.057,rock,True)
     for j in range(5):line('soi_quang_trang_tri',[(-.42,-.037, .33+j*.19),(.0,-.068,.44+j*.165),(.42,-.085,.39+j*.178)],.017,amber)
     box('de_chan_tinh',(0,0,.058),(1.06,.38,.116),dark,.056)
    else:
     # Abstract gallery sculpture for the fictional scene. It is not a bomb, housing, weapon or schematic.
     prop=md('gom_trang_trung_bay',(.71,.69,.63),.67,0,(.555,.526,.467))
     soft=md('hat_sang_truyen',(.146,.581,.662),.41,glow=2.9)
     lathe('de_gom_canh_phim',(0,0,0),[(.35,0),(.45,.06),(.43,.17),(.34,.34),(.18,.78),(.07,.99)],prop,steps=44)
     for si in (-1,1):
      line('cung_quang_vat_the',[ (si*.61*cos(j*pi/40),-.16*sin(j*pi/40),1.29+.54*sin(j*pi/40)) for j in range(41)],.027,soft)
     lathe('dom_sang_trung_tam',(0,0,0),[(.01,1.18),(.069,1.26),(.085,1.37),(.048,1.46),(.01,1.51)],soft,steps=24)
     badge('bang_trung_bay','HIỆN VẬT',(0,-.42,.147),.093,olive)
  highs={126: 2.05, 127: 0.82, 144: 1.89, 145: 0.345, 146: 0.8, 147: 2.48, 148: 0.56, 149: 2.94, 150: 1.46, 153: 1.83,135: 0.44, 152: 2.41,102: 0.46, 103: 0.18, 104: 0.16, 105: 0.201, 106: 1.38, 128: 0.44, 129: 0.32, 130: 0.46, 131: 0.12, 133: 1.26,54:.282,58:.36,67:.50,68:.304,29:1.10,42:.52,64:2.14,71:.13,74:.27,115:1.28,132:.24,134:.71,139:1.69,151:4.0,92:.94,136:2.07,137:1.13,138:.92,140:4.07,141:.15,143:1.85,32:.49,40:.21,50:.32,65:.27,66:.61,69:.38,70:.34,72:.10,89:1.19,90:2.18,51:.38,53:.49,55:.135,56:.54,57:.28,59:.20,60:.42,61:.13,62:.13,63:.36,73:.083,75:.65,76:3.08,77:2.24,78:2.40,79:.99,80:.68,81:3.23,82:4.44,83:2,84:4.23,85:2.13,86:.94,87:1.10,88:.614,91:.11,93:1.53,94:1.57,95:1.03,96:2.59,97:2.59,98:.16,99:.82,100:2.8,101:1.40,107:.29,108:.64,109:1.26,110:.42,111:.94,112:1.77,113:1.09,114:.145,116:1.81,117:1.69,118:.155,119:.76,120:.39,121:.132,123:.214,124:.26,125:.91,142:.32};target=(0,0,highs[k]*.47)
  span=max(sp*2.20,highs[k]*2.38,3.37 if k==63 else 0,5.80 if k==93 else 0,1.23 if k==91 else 0,13.6 if k==84 else 0, 13.7 if k==97 else 0, 3.76 if k==116 else 0, 2.4 if k==111 else 0)
 def number(o,dg):
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();n=len(m.loop_triangles);e.to_mesh_clear();return n
 normals=[o for o in group.all_objects if o.type in ('MESH','FONT','CURVE')]
 dg=bpy.context.evaluated_depsgraph_get();tri=sum(number(o,dg) for o in normals)
 if tri>3000:
  for o in list(normals):
   n=number(o,dg)
   if n<=47:continue
   if o.type in ('FONT','CURVE'):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);x=bpy.data.objects.new(o.name+'_baked',me)
    group.objects.link(x);x.parent=o.parent;x.matrix_local=o.matrix_local.copy();nm=o.name;bpy.data.objects.remove(o,do_unlink=True);x.name=nm;o=x
   d=o.modifiers.new('Gioi han luoi 3k','DECIMATE');d.ratio=max(.18,min(.72,2450/tri))
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  tri=sum(number(o,dg) for o in group.all_objects if o.type in ('MESH','FONT','CURVE'))
 assert 0<tri<=3000,(code,tri)
 floor=md('tien_canh',(.146,.155,.158),.81)
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.004));bind(bpy.context.object,'san_preview',floor,False)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 sc=max(.35,span);z=max(.08,target[2])
 for j,(p,e,c) in enumerate([((2.1,-2.9,4.2),260,(1,.84,.73)),((-2,-1.2,2.4),116,(.65,.80,1)),((.53,2.3,3.7),291,(.89,.93,1))]):
  d=bpy.data.lights.new(code+'_studio','AREA');d.energy=e*sc**2;d.color=c;d.size=2.8*sc;o=bpy.data.objects.new(d.name,d);stage.objects.link(o);o.location=Vector(p)*sc;aim(o,target)
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.30,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.location=((2.9*sc,-1.90*sc,1.69*sc) if k in (96,97) else (1.10*sc,-3.4*sc,2.19*sc));aim(cam,target)
 if k>=92 or k in (29,42,54,58,64,67,68,71,74,32,40,50,65,66,69,70,72,89,90):
  bpy.context.view_layer.update()
  allverts=[o.matrix_world@Vector(p) for o in group.all_objects if o.type in ('MESH','FONT','CURVE') for p in o.bound_box]
  view=cam.matrix_world.inverted();pts=[view@v for v in allverts]
  LX=min(p.x for p in pts);HX=max(p.x for p in pts);LY=min(p.y for p in pts);HY=max(p.y for p in pts)
  q=cam.matrix_world.to_3x3();cam.location+=q@Vector(((LX+HX)/2,(LY+HY)/2,0))
  cam.data.ortho_scale=max((HX-LX)/.88,(HY-LY)/(.88*360/640))
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
 sources={144:"Bộ trang phục đại cảnh từ khối vải ngoài GLB bo_do_lan_cung nội bộ, tái sơn và vá.",148:"Tái dùng một khối ngoài GLB tram_vu_tru của dự án để làm mảnh phim, đổi vị trí, tỷ lệ và vật liệu.",153:"Đạo cụ cảnh trừu tượng, hình tĩnh gồm đế gốm và ánh sáng; không làm mô hình bom, chi tiết hoặc công năng.",152:"Khối biểu tượng niêm phong trong phim và vải phông rời. Không phải mô hình vũ khí, không có linh kiện hoặc chức năng.",106:"Lấy một khối ngoài từ mo_neo_la_ban.glb, thêm thân và vết gỉ theo dáng riêng.",29:"Mô hình tháo rời, tỷ lệ theo bánh MAY-001 đã Đạt; có khối chuẩn căn chỉnh ẩn.",42:"Vỏ tời và dây trang trí, đúng tỷ lệ gầm xe hư cấu V1, không có cơ chế vận hành.",71:"Tạo mặt hình và dùng lại quai vỏ từ mo_neo_la_ban.glb nội bộ.",139:"Ăng-ten bối cảnh Bạch Giáp, vỏ trắng và đèn lam; không chức năng truyền nhận.",138:'Tái dùng một vỏ hình từ phao_song_am.glb nội bộ và tạo thủ công các đường phổ để dựng cảnh. Không có cơ chế cảm biến thật.',141:'Thẻ lệnh hư cấu, khối đặc chỉ có chữ và màu; không mã thật hay dữ liệu.',40:'Dùng nguyên vỏ còi từ MAY-001 đã Đạt; canh1.blend không đọc được, chiếc còi giống hệt phần dùng trong gara. Phần gá mới chỉ để trình diễn.',32:'Mặt két tách rời, tỷ lệ tham chiếu mặt trước MAY-001 V1. Chỉ có tạo hình dựng cảnh.',69:'Đèn tín hiệu điện ảnh giả, khối đặc, không chứa nhiên liệu, cơ chế cháy hay vận hành.',70:'Đạo cụ phát tín hiệu điện ảnh hoàn toàn hư cấu, khối đặc không lòng nòng, không cò, không cơ chế phóng hoặc hoạt động.',62:'Tạo hình nguyên bản; vật liệu len từ VL-052 V1 cùng repo.',
          93:'Thân dưới từ dong_xe_con.glb cùng repo; vỏ và chi tiết mới tự dựng.',
          94:'Tách donor GLB mẫu B khác DAOCU-093; tạo hình và vật liệu mới.',
          96:'Dáng container theo cấu trúc CANH-002; hình, vật liệu và lưới mới, thân 6,058 m.',
          97:'Dáng container theo cấu trúc CANH-002; hình, vật liệu và lưới mới, thân 12,192 m.',
          100:'Tái dùng kích thước và khối giá kệ từ scene.py của gara; canh1.blend báo incomplete header nên không xuất trực tiếp.'}
 minfo=dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,tam_giac=tri,nguon=sources.get(k,'Tạo hình và vật liệu thủ tục nguyên bản, chỉ dùng làm đạo cụ hình ảnh.'))
 (out/'metrics.json').write_text(json.dumps(minfo,ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
