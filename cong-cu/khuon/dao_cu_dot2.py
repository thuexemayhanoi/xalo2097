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
 def lathe(n,p,profile,m,steps=24):
  v=[];f=[]
  for r,z in profile:
   for j in range(steps):a=j*2*pi/steps;v.append((r*cos(a),r*sin(a),z))
  for i in range(len(profile)-1):
   for j in range(steps):a=i*steps+j;b=i*steps+(j+1)%steps;f.append((a,b,b+steps,a+steps))
  f.extend([tuple(reversed(range(steps))),tuple(range(len(v)-steps,len(v)))])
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
  sp={51:.50,53:.64,55:.205,56:.68,57:.69,59:.43,60:.42,61:.39,62:.74,63:.96,73:.32,75:.55,76:.40,77:.83,78:.55,79:1.14,80:1.03}[k]
  for worn in ((0,1) if twin else (0,)):
   parent=origin('ban_da_dung' if worn else 'ban_moi',((-.52 if not worn else .52)*sp) if twin else 0)
   cm=md('vo_cu' if worn else 'vo_moi',(.52,.191,.055) if k in (51,59) else (.16,.257,.212),.54,.42,(.122,.094,.073) if worn else None)
   if k==51:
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
  highs={51:.38,53:.49,55:.135,56:.54,57:.28,59:.20,60:.42,61:.13,62:.13,63:.36,73:.083,75:.65,76:3.08,77:2.24,78:2.40,79:.99,80:.68};target=(0,0,highs[k]*.47)
  span=max(sp*2.20,highs[k]*2.38,3.37 if k==63 else 0)
 def number(o,dg):
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();n=len(m.loop_triangles);e.to_mesh_clear();return n
 normals=[o for o in group.objects if o.type in ('MESH','FONT','CURVE')]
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
  tri=sum(number(o,dg) for o in group.objects if o.type in ('MESH','FONT','CURVE'))
 assert 0<tri<=3000,(code,tri)
 floor=md('tien_canh',(.146,.155,.158),.81)
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.004));bind(bpy.context.object,'san_preview',floor,False)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 sc=max(.35,span);z=max(.08,target[2])
 for j,(p,e,c) in enumerate([((2.1,-2.9,4.2),260,(1,.84,.73)),((-2,-1.2,2.4),116,(.65,.80,1)),((.53,2.3,3.7),291,(.89,.93,1))]):
  d=bpy.data.lights.new(code+'_studio','AREA');d.energy=e*sc**2;d.color=c;d.size=2.8*sc;o=bpy.data.objects.new(d.name,d);stage.objects.link(o);o.location=Vector(p)*sc;aim(o,target)
 w=bpy.data.worlds.new(code+'_world');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.30,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));stage.objects.link(cam);s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.location=(1.10*sc,-3.4*sc,2.19*sc);aim(cam,target)
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True);bpy.ops.render.render(write_still=True)
 (out/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string,tam_giac=tri,nguon='Mô hình ngoài và vật liệu nguyên bản của dự án, dấu hiệu hư cấu. Chỉ dùng làm đạo cụ hình ảnh V1.'),ensure_ascii=False)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):build(c,d)
