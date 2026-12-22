"""Dựng rig và bộ thông số diễn xuất để kiểm thử nội bộ, không render clip."""
import bpy,sys,os,math,runpy,json,time,resource
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MAT=runpy.run_path(str(Path(__file__).with_name('vat_lieu.py')))
VAR={'NGUOI-001':(1.78,4),'NGUOI-021':(1.75,3),'NGUOI-022':(1.66,3)}
FACE={'binh_tinh':(.05,.03,0,0),'chu_y':(.12,.0,.20,.1),'met':(.04,-.04,-.28,.14),'ngac_nhien':(.72,0,.77,-.10),'lo_lang':(.22,-.22,.42,.12),'nghi_ngoi':(.0,.22,-.31,.92),'quyet_tam':(.11,-.13,-.37,.12),'mim_cuoi':(.07,.65,.04,.04),'cuoi_nhe':(.33,.80,.30,.21),'kho_chiu':(.11,-.62,-.55,.22),'canh_giac':(.10,-.17,.69,.09),'phan_lo':(.37,-.51,-.41,.10),'quen_loi':(.18,.09,.48,.14),'tham_tho':(.04,-.16,.18,.03),'nham_mat':(.0,0,.03,1.0)}
VI={'nghi':(.0,.0),'a':(.80,.23),'e':(.40,.64),'i':(.22,.73),'o':(.52,-.53),'u':(.33,-.75),'m_b_p':(.0,-.20),'f_v':(.18,.23),'l_n_t':(.20,.12),'k_g':(.33,.04)}
def build(a):
 start=time.monotonic();code=a['code'];H,N=VAR[code];d=ROOT/a['dir'];out=d/'v2';out.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(d/(code+'.blend')),load_ui=False);s=bpy.context.scene
 assert s.unit_settings.system=='METRIC'
 original={o.name:tuple(tuple(x) for x in o.matrix_basis) for o in s.objects}
 def mat(n,col,r=.52):
  m=bpy.data.materials.new(code+'_v2_'+n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=r;return m
 skin=mat('mau_da_khoa',(.315,.164,.092));MAT['decorate'](skin,'054' if code=='NGUOI-001' else '053')
 lip=mat('moi_nhe',(.172,.061,.047),.48);mouth=mat('miệng',(.038,.014,.012),.61)
 ivory=mat('long_trang',(.575,.515,.428),.32);brown=mat('mau_mat',(.060,.038,.023),.27)
 hair=mat('mai_toc',(.026,.021,.018),.55);MAT['decorate'](hair,'055')
 fabric=[]
 seedpal=[(.168,.198,.184),(.101,.176,.205),(.292,.087,.049),(.147,.200,.136)]
 for j in range(N):
  m=mat('ao_'+str(j+1),seedpal[j]);MAT['decorate'](m,'050');fabric.append(m)
 for m in tuple(bpy.data.materials):
  if m.name.startswith(code+'_vay_ao'):MAT['decorate'](m,'050')
 def sphere(n,xyz,xyz_scale,m):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=xyz);o=bpy.context.object;o.name=code+'_v2_'+n;o.scale=xyz_scale;o.data.materials.append(m)
  for p in o.data.polygons:p.use_smooth=True
  return o
 def driver(owner,prop,idx,ctrl,key,expression):
  fd=owner.driver_add(prop,idx).driver;vv=fd.variables.new();vv.name='x';vv.type='SINGLE_PROP';t=vv.targets[0];t.id=ctrl;t.data_path='["'+key+'"]';fd.expression=expression
 def dist(p,a,b):
  u=b-a;q=max(0,min(1,(p-a).dot(u)/max(1e-9,u.length_squared)));return (p-(a+q*u)).length
 specs=[]
 for k in range(N):
  x=(k-(N-1)/2)*.78; prefix=code+'_van_the_'+str(k)+'_';obs=[o for o in s.objects if o.name.startswith(prefix) and o.type=='MESH']
  pts=lambda o:[o.matrix_world@Vector(v) for v in o.bound_box]
  hc=[o for o in obs if .875*H<sum(v.z for v in pts(o))/8<.975*H and H*.10<o.dimensions.z<H*.22 and abs(o.matrix_world.translation.x-x)<.17]
  assert hc,(code,k)
  head=max(hc,key=lambda o:o.dimensions.z)
  bx=pts(head); hx=sum(v.x for v in bx)/8; hy=min(v.y for v in bx); hz=sum(v.z for v in bx)/8
  for sl in head.material_slots:sl.material=skin
  for o in obs:
   if o==head:continue
   xyz=pts(o); zz=sum(p.z for p in xyz)/8
   if zz>H*.86 and o.dimensions.z>H*.075 and abs(o.matrix_world.translation.x-x)<.15:
    for sl in o.material_slots:
     if sl.material and '_da' in sl.material.name:sl.material=skin
   for sl in o.material_slots:
    if sl.material and '_ao_' in sl.material.name:sl.material=fabric[k]
  # Hide only the overlay face placeholders of each variant, retaining every source object.
  for o in tuple(s.objects):
   if o.type=='MESH' and not o.name.startswith(code+'_v2_') and any(tag in o.name for tag in ('_mui_vol','_mat_nho','_toc_lon','_toc_sau')) and abs(o.location.x-x)<.37:o.hide_render=True;o.hide_set(True)
  rig=bpy.data.armatures.new(code+'_v2_Rig'+str(k+1));arm=bpy.data.objects.new(rig.name,rig);s.collection.objects.link(arm);arm.show_in_front=True
  bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
  def P(v):return Vector((x+H*v[0],H*v[1],H*v[2]))
  boneinfo={}
  def bone(n,a0,b0,pa=''):
   a1,b1=P(a0),P(b0);q=rig.edit_bones.new(n);q.head=a1;q.tail=b1
   if pa:q.parent=rig.edit_bones[pa]
   boneinfo[n]=(a1,b1)
  bone('goc',(0,0,.04),(0,0,.14));bone('chau',(0,0,.51),(0,0,.60),'goc');bone('lung',(0,0,.60),(0,0,.78),'chau');bone('co',(0,0,.78),(0,0,.865),'lung');bone('dau',(0,0,.865),(0,0,.967),'co')
  for sg,label in [(1,'P'),(-1,'T')]:
   bone('vai_'+label,(0,0,.775),(sg*.102,0,.76),'lung')
   bone('tay_'+label,(sg*.102,0,.76),(sg*.137,-.002,.595),'vai_'+label)
   bone('canh_tay_'+label,(sg*.137,-.002,.595),(sg*.147,-.037,.477),'tay_'+label)
   bone('ban_tay_'+label,(sg*.147,-.037,.477),(sg*.151,-.041,.423),'canh_tay_'+label)
   bone('dui_'+label,(sg*.063,0,.52),(sg*.064,.002,.29),'chau')
   bone('ong_chan_'+label,(sg*.064,.002,.29),(sg*.065,-.017,.072),'dui_'+label)
   bone('ban_chan_'+label,(sg*.065,-.017,.072),(sg*.065,-.081,.036),'ong_chan_'+label)
  bpy.ops.object.mode_set(mode='OBJECT')
  for o in obs:
   md=o.modifiers.new('Rig V2','ARMATURE');md.object=arm
   groups={n:o.vertex_groups.new(name=n) for n in boneinfo if n!='goc'}
   for vv in o.data.vertices:
    p=o.matrix_world@vv.co
    if o==head:groups['dau'].add([vv.index],1,'REPLACE');continue
    order=sorted(groups,key=lambda n:dist(p,*boneinfo[n]))[:2]
    ds=[dist(p,*boneinfo[z]) for z in order]
    if ds[1]-ds[0]>.027*H:groups[order[0]].add([vv.index],1,'REPLACE')
    else:
     weight=(ds[1]+.006*H)/(sum(ds)+.012*H)
     for n,w in zip(order,(weight,1-weight)):groups[n].add([vv.index],w,'REPLACE')
  ctrl=bpy.data.objects.new(code+'_v2_Mat_'+str(k+1),None);s.collection.objects.link(ctrl);ctrl.empty_display_size=.12
  for key,defa in [('Mo_mieng',.05),('Keo_khoe',.03),('Nang_may',0),('Chop',0)]:
   ctrl[key]=defa;ctrl.id_properties_ui(key).update(min=-1 if key in ('Keo_khoe','Nang_may') else 0,max=1)
  parts=[]
  eye_z=hz+.036*H
  for sd in (-1,1):
   xx=hx+sd*.0217*H
   white=sphere('hong_mat',(xx,hy+.007,eye_z),(.0108*H,.0049,.0040*H),ivory)
   iris=sphere('mau_mat',(xx+sd*.001,hy+.002,eye_z),(.0041*H,.002,.0039*H),brown)
   brow=sphere('may',(xx,hy+.009,eye_z+.015*H),(.0124*H,.0030,.0028*H),hair)
   for o,factor in [(white,.0040),(iris,.0039)]:driver(o,'scale',2,ctrl,'Chop',f'{factor*H}*(1-0.87*x)')
   driver(brow,'location',2,ctrl,'Nang_may',f'{eye_z+.015*H}+0.008*x')
   parts +=[white,iris,brow]
  nose=sphere('song_mui',(hx,hy-.001,hz+.007*H),(.008*H,.019,.014*H),skin);parts.append(nose)
  mz=hz-.030*H
  mp=sphere('mieng',(hx,hy+.006,mz),(.0185*H,.004,.0025*H),mouth)
  top=sphere('moi_tren',(hx,hy+.004,mz+.003),(.0187*H,.0038,.0020*H),lip)
  low=sphere('moi_duoi',(hx,hy+.004,mz-.002),(.0168*H,.0042,.0024*H),lip)
  driver(mp,'scale',2,ctrl,'Mo_mieng',f'{.0025*H}+(0.0125*x)')
  driver(mp,'scale',0,ctrl,'Keo_khoe',f'{.0185*H}*(1+0.28*x)')
  driver(low,'location',2,ctrl,'Mo_mieng',f'{mz-.002}-0.013*x')
  parts.extend([mp,top,low])
  if code!='NGUOI-001':
   for q in range(7):
    w=(q-3)*.020; z=max(v.z for v in bx)-.019+.018*math.cos(q*.56)
    o=sphere('lon_toc',(hx+w,hy+.091+(q%3)*.008,z),(.026,.069 if k!=1 else .052,.026+k*.003),hair);parts.append(o)
   if code=='NGUOI-022':
    p=sphere('toc_buoc',(hx+.008,hy+.198,hz+.006),(.041,.036,.057+k*.020),hair);parts.append(p)
  bpy.context.view_layer.update()
  # Bone-parent while retaining world positions and driver baselines; transform compensation is in matrix_parent_inverse.
  for o in parts:
   world=o.matrix_world.copy();o.parent=arm;o.parent_type='BONE';o.parent_bone='dau'
   bone_matrix=arm.matrix_world@arm.pose.bones['dau'].matrix
   bone_matrix=bone_matrix @ __import__('mathutils').Matrix.Translation((0,arm.pose.bones['dau'].bone.length,0))
   o.matrix_parent_inverse=bone_matrix.inverted()
   # Local values kept on source-object scale and independent controls.
  specs.append(dict(ban=k+1,goc_x=round(x,3),rig=arm.name,face=ctrl.name,head=head.name,mau_mat='nâu sẫm',chieu_cao_m=H,objects_deformed=len(obs)))
 # Technical pose libraries. No rendered animation and no assertion of naturalness.
 for obj in [o for o in s.objects if o.type=='ARMATURE']:
  for n,a0 in [('dau',(.22,.20,.29)),('tay_P',(.52,.56,.52)),('tay_T',(.52,.56,.52)),('dui_T',(.95,.44,.28)),('dui_P',(.95,.44,.28))]:
   p=obj.pose.bones[n];q=p.constraints.new('LIMIT_ROTATION');q.owner_space='LOCAL'
   q.use_limit_x=q.use_limit_y=q.use_limit_z=True;q.min_x=-a0[0];q.max_x=a0[0];q.min_y=-a0[1];q.max_y=a0[1];q.min_z=-a0[2];q.max_z=a0[2]
 assert all(original[k]==tuple(tuple(x) for x in bpy.data.objects[k].matrix_basis) for k in original)
 (out/'spec.json').write_text(json.dumps(dict(ma=code,nguon=a['source'],ty_le_m=H,ban=specs,cong_tac_mat=['Mo_mieng','Keo_khoe','Nang_may','Chop'],preset_bieu_cam=FACE,khau_hinh_tieng_Viet=VI,kiem='15 cấu hình mặt và 10 khẩu hình có thông số. Chưa kiểm chuyển động tự nhiên bằng đoạn phim.'),ensure_ascii=False,indent=2)+'\n')
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=17;s.cycles.use_denoising=bool(int(os.getenv('XALO_DENOISE','0')));s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='AgX';s.render.filepath='//preview.png';bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
 metrics=[]
 for n,(pos,target) in [('preview',((.85,-6.3,2.11),(0,0,H*.51))),('goc-ben',((2.2,-6.0,2.02),(0,0,H*.51)))]:
  s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(out/(n+'.png'));t=time.monotonic();bpy.ops.render.render(write_still=True);metrics.append(round(time.monotonic()-t,2))
 (out/'status.json').write_text(json.dumps(dict(ma=code,cap='V2',trang_thai='Chờ QA độc lập',nguon=a['source'],giay_phep='Ngoại hình gốc của dự án, rig và nét mặt tự dựng.',so_bien_the=N,so_bieu_cam=len(FACE),so_khau_hinh=len(VI),gioi_han='Chưa thử đi/ngồi tự nhiên hoặc lồng thoại; chưa render clip.',render_giay=metrics,ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),tong_giay=round(time.monotonic()-start,2)),ensure_ascii=False,indent=2)+'\n')
 print('V2_NGUOI',code,N,len(FACE),metrics,flush=True)
if __name__=='__main__':
 req=set(sys.argv[sys.argv.index('--')+1:])
 for a in json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']:
  if a['group']=='NGUOI' and (not req or a['code'] in req):build(a)
