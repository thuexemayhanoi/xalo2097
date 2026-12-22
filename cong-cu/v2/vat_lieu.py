"""Nâng vật liệu phim 01 bằng các lớp mài mòn đúng chất liệu, không thay lưới V1."""
from pathlib import Path
import sys,time,resource,json,os
import bpy
ROOT=Path(__file__).resolve().parents[2]
# Nhóm, độ nhám sạch/bẩn, kim loại, màu lớp mòn/bẩn theo từng vật liệu.
CFG={
 '001':('can',.34,.62,.91,(.11,.087,.063)), '002':('gi',.48,.86,.71,(.20,.063,.026)),
 '004':('son',.43,.78,.46,(.18,.12,.074)), '010':('crom',.19,.57,.98,(.081,.092,.106)),
 '011':('han',.36,.72,.86,(.105,.057,.039)), '012':('gi',.47,.77,.87,(.101,.069,.049)),
 '013':('gi',.41,.74,.69,(.147,.093,.056)), '017':('cao_su',.72,.87,0,(.105,.084,.057)),
 '019':('nhua',.47,.73,0,(.12,.101,.078)), '021':('kinh',.085,.33,0,(.111,.13,.13)),
 '023':('kinh_bui',.16,.63,0,(.25,.21,.147)), '030':('gach',.78,.96,0,(.105,.086,.070)),
 '031':('san',.47,.77,0,(.058,.049,.039)), '034':('go',.66,.89,0,(.126,.064,.031)),
 '046':('dau',.13,.27,0,(.10,.078,.048)), '049':('bat',.72,.88,0,(.144,.13,.092)),
 '050':('vai',.66,.89,0,(.127,.09,.056)), '051':('da_thuoc',.43,.72,0,(.076,.043,.023)),
 '053':('da',.49,.66,0,(.32,.17,.13)), '054':('da_ban',.50,.78,0,(.102,.059,.037)),
 '055':('toc',.50,.70,0,(.074,.044,.025)), '057':('den',.18,.37,.35,(.18,.116,.051)),
 '060':('thep_nong',.42,.65,.75,(.16,.062,.034))
}
def socket(n,k,v):n.inputs[k].default_value=v
def decorate(m,key):
 fam,rough,dirty,metal,shade=CFG[key]
 m.use_nodes=True; nt=m.node_tree;n=nt.nodes;l=nt.links
 B=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
 if not B:return False
 tag='V2 • '
 def node(t,name):
  x=n.new(t);x.label=tag+name
  x.location=(-1140+((len(n)*139)%870),-630-(len(n)%7)*110)
  return x
 def wire(inp,val):
  if isinstance(val,(int,float,tuple)):inp.default_value=val
  else:l.new(val,inp)
 def v(name,default):
  q=node('ShaderNodeValue',name);q.name=name;q.outputs[0].default_value=default;return q.outputs[0]
 def math(op,a,b):
  q=node('ShaderNodeMath',op);q.operation=op;wire(q.inputs[0],a);wire(q.inputs[1],b);return q.outputs[0]
 def rng(x,a,b,lo=0,hi=1):
  q=node('ShaderNodeMapRange','Mặt nạ theo thang');wire(q.inputs['Value'],x);q.inputs['From Min'].default_value=a;q.inputs['From Max'].default_value=b;q.inputs['To Min'].default_value=lo;q.inputs['To Max'].default_value=hi;return q.outputs[0]
 def grain(vec,mult,scale,detail):
  x=node('ShaderNodeVectorMath','Hướng vân');x.operation='MULTIPLY';wire(x.inputs[0],vec);x.inputs[1].default_value=mult
  q=node('ShaderNodeTexNoise','Hạt theo mét');wire(q.inputs['Vector'],x.outputs[0]);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail
  return q.outputs['Fac']
 def mixcol(mask,a,b):
  q=node('ShaderNodeMixRGB','Lớp bề mặt');wire(q.inputs[0],mask);wire(q.inputs[1],a);wire(q.inputs[2],b);return q.outputs[0]
 def old(inp,fallback):
  return inp.links[0].from_socket if inp.is_linked else fallback
 tc=node('ShaderNodeTexCoord','Tọa độ vật thể').outputs['Object']
 objgeo=node('ShaderNodeNewGeometry','Pháp tuyến hướng mặt')
 sep=node('ShaderNodeSeparateXYZ','Chiều cao cục bộ');wire(sep.inputs[0],tc)
 nz=node('ShaderNodeSeparateXYZ','Mặt hứng bụi');wire(nz.inputs[0],objgeo.outputs['Normal'])
 wipe=grain(tc,(1.0,1.0,1.0),6.2 if fam not in ('gach','san','dau','go') else .43,3.3)
 h=grain(tc,(1,1,.22),34,2)
 surface=grain(tc,(1.0,5.0,.48) if fam in ('can','crom','go') else (1,1,1),98 if fam in ('vai','bat','da','da_ban','toc') else 53,2)
 scratchmask=rng(h,.54,.75)
 if fam in ('son','gi','gach','cao_su','han'):
  dirt=math('MULTIPLY',rng(wipe,.38,.67),rng(sep.outputs['Z'],-.14,.75,1,.22))
 elif fam in ('kinh','kinh_bui','bat','vai'):
  dirt=math('MULTIPLY',rng(wipe,.42,.7),rng(nz.outputs['Z'],-.05,.64,.32,1))
 else:dirt=rng(wipe,.48,.72)
 isdirty=m.name.endswith('_ban') or 'ban.' in m.name
 dirt=math('MULTIPLY',dirt,v('V2_Do_ban',.68 if isdirty else .16))
 scratches=math('MULTIPLY',scratchmask,v('V2_Do_xuoc',.37 if fam in ('crom','son','kinh_bui','han') and isdirty else .14))
 c=B.inputs['Base Color']; previous=old(c,tuple(c.default_value))
 tint=tuple(shade)+(1,)
 if fam in ('kinh','kinh_bui'):
  B.inputs['Transmission Weight'].default_value=.91 if fam=='kinh' else .73
  B.inputs['IOR'].default_value=1.46
  previous=(.84,.90,.89,1)
 if fam in ('san','dau'):
  B.inputs['Coat Weight'].default_value=.32 if fam=='san' else .71
  B.inputs['Coat Roughness'].default_value=.23 if fam=='san' else .16
 if fam in ('da','da_ban'):
  B.inputs['Subsurface Weight'].default_value=.17
  B.inputs['Subsurface Radius'].default_value=(1.0,.42,.24)
 if fam in ('vai','bat','toc','da_thuoc'):
  B.inputs['Sheen Weight'].default_value=.39 if fam!='da_thuoc' else .16
  B.inputs['Sheen Roughness'].default_value=.64
 if fam in ('vai','bat'):
  motifs=[]
  for axis in ('X','Z'):
   x=node('ShaderNodeTexWave','Sợi dọc/ngang');x.bands_direction=axis;wire(x.inputs['Vector'],tc);x.inputs['Scale'].default_value=45 if fam=='vai' else 28;x.inputs['Distortion'].default_value=.14
   motifs.append(x.outputs['Fac'])
  surface=math('MULTIPLY',motifs[0],motifs[1])
 if fam=='toc':surface=grain(tc,(6,6,.28),82,2)
 if fam in ('can','crom','han'):
  previous=mixcol(math('MULTIPLY',surface,.19),previous,(.44,.41,.375,1))
 if fam=='go':
  surface=grain(tc,(.21,6,4),35,2)
  previous=mixcol(math('MULTIPLY',surface,.42),previous,(.24,.133,.071,1))
 l.new(mixcol(math('MINIMUM',math('ADD',dirt,scratches),.86),previous,tint),c)
 B.inputs['Metallic'].default_value=metal
 q=B.inputs['Roughness']
 oldr=old(q,rough)
 local=rng(surface,.20,.84,max(.045,rough-.12),min(.95,rough+.12))
 rough2=math('ADD',math('MULTIPLY',oldr,.36),math('MULTIPLY',local,.64))
 rough2=math('ADD',rough2,math('MULTIPLY',dirt,max(0,dirty-rough)))
 l.new(rng(rough2,0,1,.025,.94),q)
 q=node('ShaderNodeBump','Vân nhìn rõ nhưng không thô')
 q.inputs['Distance'].default_value={'han':.0022,'gach':.009,'dan':.001,'kinh':.0007,'kinh_bui':.001,'da':.0004,'da_ban':.0006,'toc':.0006,'vai':.0016,'bat':.0021,'dau':.0008,'cao_su':.0018,'go':.0024}.get(fam,.0018)
 q.inputs['Strength'].default_value={'den':.17,'kinh':.14,'da':.24,'da_ban':.28,'gach':.46}.get(fam,.37)
 wire(q.inputs['Height'],math('ADD',math('MULTIPLY',surface,.85),math('MULTIPLY',scratches,.15)))
 if B.inputs['Normal'].is_linked:l.new(B.inputs['Normal'].links[0].from_socket,q.inputs['Normal'])
 l.new(q.outputs[0],B.inputs['Normal'])
 if fam=='den':
  B.inputs['Emission Color'].default_value=(1.0,.56,.25,1)
  drive=v('V2_Cuong_do_den',4.0)
  l.new(math('MULTIPLY',drive,rng(surface,0,1,.55,1.0)),B.inputs['Emission Strength'])
 if fam=='thep_nong':
  B.inputs['Emission Color'].default_value=(1.0,.16,.028,1)
  l.new(math('MULTIPLY',v('V2_Do_nong',1.65),rng(wipe,.35,.66,.14,1)),B.inputs['Emission Strength'])
 if not m.asset_data:m.asset_mark()
 m['v2_profile']=fam
 return True
def run(a):
 code=a['code'];t=time.monotonic(); d=ROOT/a['dir']; src=d/(code+'.blend'); out=d/'v2';out.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 s=bpy.context.scene
 assert s.unit_settings.system=='METRIC'
 obj_before={o.name:tuple(o.matrix_basis[0])+tuple(o.matrix_basis[1])+tuple(o.matrix_basis[2]) for o in s.objects}
 slots=[m for m in bpy.data.materials if m.name.startswith(code) and not m.name.endswith('_nen')]
 used=[m.name for m in slots if decorate(m,code[-3:])]
 assert len(used)>=2,(code,used)
 assert obj_before=={o.name:tuple(o.matrix_basis[0])+tuple(o.matrix_basis[1])+tuple(o.matrix_basis[2]) for o in s.objects}
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=bool(int(os.getenv('XALO_DENOISE','0')));s.cycles.adaptive_threshold=.07;s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='AgX'
 bpy.context.preferences.filepaths.save_version=0
 s.render.filepath='//preview.png'; bpy.ops.wm.save_as_mainfile(filepath=str(out/(code+'.blend')),compress=True)
 before=time.monotonic();s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True);rt=time.monotonic()-before
 j=dict(ma=code,cap='V2',trang_thai='Chờ QA độc lập',nguon=a['source'],giay_phep='Shader bổ sung tự viết; kế thừa nguồn V1.',phien_ban=bpy.app.version_string,material=used,cau_hinh=CFG[code[-3:]][0],anh=[640,360],render_s=round(rt,3),tong_s=round(time.monotonic()-t,3),rss_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),oidn=bool(s.cycles.use_denoising),bao_toan='Không đổi tên object, vị trí, tỷ lệ, gốc hoặc file V1.')
 (out/'status.json').write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');print('V2_REVIEW',code,rt,flush=True)
if __name__=='__main__':
 req=set(sys.argv[sys.argv.index('--')+1:])
 rs=json.loads((ROOT/'bao-cao/v2-phim-01/ma-tran.json').read_text())['assets']
 for a in rs:
  if a['group']=='VL' and (not req or a['code'] in req):run(a)
