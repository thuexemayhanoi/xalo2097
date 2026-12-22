"""KX-001 synthetic weld spark asset: offline Blender CPU renders only discrete stills."""
from pathlib import Path
import bpy,bmesh,sys,json,time,math,random,resource,os
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_macro_v3 import ROOT,ASSETS,configure,sha
code='KX-001'
SEED=2097031
def save_json(p,x):
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def main():
 t=time.monotonic();a=ASSETS[code];d=ROOT/a['dir'];src=d/'v2'/(code+'.blend');out=d/'v3';out.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False);s=bpy.context.scene
 assert s.unit_settings.system=='METRIC'
 effect=next(c for c in s.collection.children if c.name.endswith('HieuUng'))
 stage=next(c for c in s.collection.children if c.name.endswith('MatSanVaVatChuan'))
 lights=next(c for c in s.collection.children if c.name.endswith('DenTuongTac'))
 older=list(effect.objects);legacy=bpy.data.collections.new(code+'_V3_V2_fallback');s.collection.children.link(legacy)
 for o in older:
  effect.objects.unlink(o);legacy.objects.link(o)
 legacy.hide_render=True;legacy.hide_viewport=True
 older_lights=list(lights.objects)
 for o in older_lights:
  if 'mo_han' in o.name:o.hide_render=True;o.hide_viewport=True
 def coating(n,c,r,m=0.0):
  g=bpy.data.materials.new(code+'_V3_'+n);g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
  return g
 steel=coating('tam_thep',(.071,.084,.100),.42,.77);ground=coating('san_xuong',(.065,.069,.078),.73,.12)
 old_plate=next(o for o in stage.objects if 'tam_thep' in o.name);old_plate.data.materials[0]=steel
 next(o for o in stage.objects if 'nen' in o.name).data.materials[0]=ground
 def cyl(n,r,len_,mat,coll,faces=10):
  me=bpy.data.meshes.new(code+'_'+n);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=faces,radius1=r,radius2=r*.4,depth=len_)
  bm.to_mesh(me);bm.free();me.materials.append(mat);return me
 def puddle(n,coords,scale,m):
  o=bpy.data.objects.new(code+'_'+n,cyl(n,.009,.004,m,stage,14));stage.objects.link(o);o.location=coords;o.scale=scale;return o
 oxide=coating('vet_han_da_nguoi',(.078,.036,.020),.58,.57);ridge=coating('moi_han',(.18,.15,.11),.48,.83)
 # Scene is a material validation coupon, not an assembled film shot.
 for j in range(41):
  x=-.647+j*.015
  puddle('bead_%02d'%j,(x,.146+math.sin(j*1.67)*.0033,.362),(.83+.15*math.sin(j),1.24,.54),ridge)
  if j%3==0:puddle('heat_%02d'%j,(x,.157,.3605),(1.13,1.55,.21),oxide)
 s['V3_Cuong_do_tia']=.77;s.id_properties_ui('V3_Cuong_do_tia').update(min=.1,max=1.5,description='Hệ số sáng cho mọi vệt và nguồn sáng. Nhẹ 0,57; rõ 1,0.')
 def scale_driver(inp,element=None,mult=1.0,expr=None):
  fc=inp.driver_add('default_value' if not element else element); dr=fc.driver
  v=dr.variables.new();v.name='muc';v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path='["V3_Cuong_do_tia"]'
  dr.expression=expr or f'{mult}*muc'
 def shine(n,c,strength):
  g=bpy.data.materials.new(code+'_V3_'+n);g.use_nodes=True;nodes=g.node_tree.nodes
  b=nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1)
  b.inputs['Emission Color'].default_value=(*c,1);scale_driver(b.inputs['Emission Strength'],mult=strength)
  return g
 spark_mats=[shine('loi_vang_trang',(1,.74,.40),24),shine('vang_dong',(1,.38,.067),18),shine('tan_lua',(1,.15,.024),13)]
 geom=[cyl('tia_mesh_%d'%i,1,2,m,effect,9) for i,m in enumerate(spark_mats)]
 rng=random.Random(SEED);s.frame_start=1;s.frame_end=120;s.render.fps=24
 def origin(f):return Vector((-.22+(.27*(f-1)/119),.143,.374))
 def loc(p,f):
  a=(f-p['birth'])/24.
  if a < 0 or a > p['life']:return None
  vz=p['vz'];floor=.006;g=9.8
  st=origin(p['birth']); st.z+=p['z0']; st.y+=p['y0'];st.x+=p['x0']
  flight=(vz+math.sqrt(vz*vz+2*g*(st.z-floor)))/g
  b=a-flight
  vs=Vector((p['vx'],p['vy'],vz-g*a))
  if b<=0:
   v=Vector((st.x+p['vx']*a, st.y+p['vy']*a,st.z+vz*a-g*a*a/2))
  else:
   vx=p['vx']*.55; vy=p['vy']*.55; vb=(g*flight-vz)*p['bounce']; land=min(b,2*vb/g)
   v=Vector((st.x+p['vx']*flight+vx*b,st.y+p['vy']*flight+vy*b,floor+max(0,vb*land-g*land*land/2)))
   vs=Vector((vx,vy,vb-g*land if land==b else 0.0))
  # Art-directed arcs emerge on the camera side of the steel (negative Y).
  death=max(0.,1-a/p['life'])**.52
  return v,vs,death,b>0
 pulses=[15,41,67,93,114]
 pars=[]
 for j in range(141):
  # Tiny short-burst sparks coexist with slower, warm bouncing embers.
  mode= j%4==0;peak=pulses[j%len(pulses)]
  born=peak+rng.uniform(-1.8,5.6)
  if j%8==0:born=rng.uniform(1,112)
  p={'birth':born,'life':rng.uniform(.48,.77) if mode else rng.uniform(.23,.48),'vx':rng.uniform(-1.50,1.62),
   'vy':rng.uniform(-1.65,-.24),'vz':rng.uniform(.28,1.29) if mode else rng.uniform(.76,2.09),
   'x0':rng.uniform(-.008,.008),'y0':rng.uniform(-.008,-.002),'z0':rng.uniform(.003,.014),
   'bounce':rng.uniform(.25,.38),'width':rng.uniform(.0012,.0030) if mode else rng.uniform(.00067,.00152),
   'tail':rng.uniform(.014,.031) if mode else rng.uniform(.016,.050),'type':2 if mode else rng.choices([0,1],[.39,.61])[0]}
  pars.append(p)
 def pulse(f):
  return max(math.exp(-.5*((f-v)/4.3)**2) for v in pulses)
 hot=shine('point_contact',(1,.65,.28),24);core=bpy.data.objects.new(code+'_V3_point_contact',cyl('mesh_contact',.015,.006,hot,effect,18));effect.objects.link(core)
 pl=bpy.data.lights.new(code+'_V3_interaction','POINT');pl.color=(1,.43,.12);pl.shadow_soft_size=.087
 light=bpy.data.objects.new(pl.name,pl);lights.objects.link(light)
 key=bpy.data.lights.new(code+'_V3_rim_industriel','AREA');key.color=(.64,.75,1.0);key.energy=57;key.size=1.25
 k=bpy.data.objects.new(key.name,key);lights.objects.link(k);k.location=(.70,.58,1.25);k.rotation_euler=(Vector((-.11,.04,.35))-k.location).to_track_quat('-Z','Y').to_euler()
 for f in range(1,121):
  core.location=origin(f);core.scale=(.6+.4*pulse(f),.6+.4*pulse(f),.38);core.keyframe_insert('location',frame=f);core.keyframe_insert('scale',frame=f)
  light.location=origin(f)+Vector((0,-.051,.052));light.keyframe_insert('location',frame=f)
  # Positive keys and slow smooth modulation; peaks are never closer than 21 frames.
  pl.energy=12+67*pulse(f);pl.keyframe_insert('energy',frame=f)
 # Stage illumination differs between the two presets through the shared scene control.
 key.energy=47
 tracked=[];live=[0]*120;bo=[0]*120
 for j,p in enumerate(pars):
  o=bpy.data.objects.new(code+'_V3_tia_%03d'%j,geom[p['type']]);effect.objects.link(o);o.rotation_mode='QUATERNION'
  tracked.append(o)
  for f in range(max(1,math.floor(p['birth'])-1), min(120,math.ceil(p['birth']+p['life']*24)+1)+1):
   u=loc(p,f)
   if u:
    point,velocity,death,bounced=u; live[f-1]+=1;bo[f-1]+=int(bounced)
    if velocity.length<.001:velocity=Vector((0,0,1))
    o.location=point;o.rotation_quaternion=velocity.to_track_quat('Z','Y')
    o.scale=(p['width']*death,p['width']*death,.5*p['tail']*death*(1 if not bounced else .46))
   else:o.location=origin(f);o.scale=(0,0,0);o.rotation_quaternion=(1,0,0,0)
   o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);o.keyframe_insert('scale',frame=f)
 for p,o in zip(pars,tracked):
  act=o.animation_data.action
  for fc in act.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='LINEAR'
   fc.update()
  # At frames prior to birth and after death the first/last scale keys are zero.
  o['source']='Đường bay và nảy tính theo seed; không ghi hình hoặc dùng mẫu ngoài.'
 def mkcamera():
  data=bpy.data.cameras.new(code+'_V3_detail_lens');cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam);s.camera=cam
  cam.location=(.68,-1.79,1.01);cam.rotation_euler=(Vector((-.070,-.15,.335))-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=48.;data.clip_start=.03
 mkcamera();configure(s);s.cycles.samples=int(os.getenv("XALO_LOOK_SAMPLES","16"));s.cycles.adaptive_threshold=.12
 s.render.image_settings.color_mode='RGBA';s.render.film_transparent=False
 beauty=s.view_layers['Beauty'];alpha=s.view_layers['FX_RGBA']
 def render(filename,fr,strength,rgba):
  s['V3_Cuong_do_tia']=strength;s.render.film_transparent=rgba
  beauty.use=not rgba;alpha.use=rgba;s.frame_set(fr);s.render.filepath=str(out/filename)
  st=time.monotonic();bpy.ops.render.render(write_still=True);return round(time.monotonic()-st,3)
 fpeak=max(range(38,59),key=lambda f:live[f-1]+bo[f-1]*.6)
 flight=max(range(68,88),key=lambda f:live[f-1]+bo[f-1]*2.9)
 s['V3_Cuong_do_tia']=1.
 # Cache is sparse by active particle, complete for all frames. Native rig retains interpolation.
 save_json(out/'cache-v3-meta.json',dict(fps=24,frames=120,interval_s=5,seed=SEED,space='Blender world in meters',
    particles=[o.name for o in tracked],light_peaks=pulses,safe_max_flashes_per_s=3,dt_min_peak_s=round(min(b-a for a,b in zip(pulses,pulses[1:]))/24,4),
    peak_frame=fpeak,bounce_frame=flight,live=live,bounced=bo))
 with (out/'cache-v3.jsonl').open('w') as stream:
  for f in range(1,121):
   fr=[]
   for j,p in enumerate(pars):
    x=loc(p,f)
    if x:
     pos,velocity,opacity,bounced=x
     fr.append([j,*[round(y,6) for y in pos],*[round(y,6) for y in velocity],round(opacity,5),bounced])
   stream.write(json.dumps([f,fr],separators=(',',':'))+'\n')
 s.frame_set(fpeak);s.render.filepath='//effet_fort.png';beauty.use=True;alpha.use=False
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
 rs=[render('effet_fort.png',fpeak,1.,False),render('fx-alpha.png',fpeak,1.,True),render('effet_leger.png',flight,.57,False)]
 save_json(out/'status.json',dict(ma=code,cap='V3',trang_thai='Chờ QA độc lập',ten=a['name'],nguon=a['source'],sha256_nguon_v2=sha(src),
  giay_phep='Nguồn V2 của chủ dự án, toàn bộ vệt, lưới, đường cong và mẫu V3 tự dựng, không tài sản bên ngoài.',
  phien_ban=bpy.app.version_string,resolution=[s.render.resolution_x,s.render.resolution_y],render_s=rs,ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),
  preview_png='preview.png',media={'manh':'effet_fort.png','nhe':'effet_leger.png','alpha':'fx-alpha.png'},lua_nay_theo_khung=bo,
  cache='cache-v3.jsonl; 120 khung theo 24 fps (5 giây V3); không phải clip',
  ghi_chu='Hai preset và lớp FX_RGBA. Không kết xuất clip; ảnh tĩnh dùng kích cỡ ghi tại resolution. Còn thiếu clip 5 giây để chấm theo bảng chuẩn.',
  effect_presets={'nhe':.57,'ro':1.},source_control='V3_Cuong_do_tia',tong_s=round(time.monotonic()-t,3)))
 print('V3_LOOK',code,rs,flush=True)
if __name__=='__main__':main()
