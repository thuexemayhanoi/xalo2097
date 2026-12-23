"""V1: vật liệu công nghiệp đợt 2, quả cầu và tấm phẳng, Cycles CPU."""
from pathlib import Path
import math, json, sys, time, resource
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
GROUP={
 56:((.64,.663,.638),(.346,.391,.403),.70,.0),
 44:((.196,.104,.050),(.048,.024,.012),.58,.0),
 45:((.023,.142,.193),(.004,.038,.079),.08,.0),
 47:((.155,.077,.032),(.062,.224,.041),.86,.0),
 16:((.32,.35,.36),(.49,.36,.22),.50,.76),
 39:((.48,.195,.095),(.182,.060,.030),.88,.0),
 40:((.58,.405,.184),(.375,.251,.107),.91,.0),
 41:((.847,.832,.735),(.51,.47,.38),.72,.0),
 42:((.398,.252,.124),(.228,.128,.065),.86,.0),
 8:((.58,.63,.64),(.11,.095,.075),.28,.95),
 35:((.87,.925,.98),(.63,.75,.85),.81,.00),
 36:((.47,.57,.63),(.19,.32,.39),.53,.00),
 37:((.61,.85,.94),(.18,.38,.51),.11,.00),
 38:((.42,.67,.78),(.88,.95,.99),.25,.00),
 3:((.266,.273,.264),(.226,.073,.025),.51,.94),
 9:((.479,.232,.101),(.066,.206,.156),.39,.91),
 14:((.233,.244,.257),(.033,.030,.031),.48,.83),
 27:((.057,.060,.068),(.022,.028,.036),.54,.00),
 59:((.069,.476,.61),(.059,.331,.46),.27,.15),
 5:((.55,.272,.019),(.14,.074,.038),.46,.55),
 6:((.69,.74,.77),(.23,.29,.31),.26,.23),
 7:((.51,.54,.56),(.15,.17,.18),.35,.94),
 15:((.34,.54,.67),(.075,.116,.147),.42,.70),
 18:((.038,.041,.044),(.083,.073,.061),.70,.02),
 20:((.49,.315,.109),(.24,.146,.070),.52,.0),
 22:((.69,.85,.88),(.24,.37,.41),.11,.0),
 24:((.59,.76,.82),(.20,.37,.47),.37,.0),
 25:((.047,.051,.055),(.122,.132,.137),.79,.0),
 26:((.078,.084,.086),(.18,.146,.108),.87,.0),
 28:((.233,.242,.241),(.111,.117,.120),.83,.0),
 29:((.183,.203,.174),(.045,.092,.046),.88,.0),
 32:((.41,.68,.79),(.12,.24,.31),.15,.0),
 33:((.40,.38,.275),(.146,.121,.091),.49,.0),
 43:((.205,.189,.165),(.075,.059,.046),.94,.0),
 52:((.225,.115,.087),(.095,.048,.035),.85,0),
 58:((.045,.49,.77),(.035,.23,.46),.39,.13),
}
def mat(code,n,c,r=.6,m=0):
 out=bpy.data.materials.new(code+'_'+n);out.diffuse_color=(*c,1);out.use_nodes=True
 bs=out.node_tree.nodes['Principled BSDF']
 bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=m
 return out
def shader(code,k,amount,paint):
 a,b,r,metal=GROUP[k]; n='mau_sach' if amount<.25 else 'mau_ban'
 if k==3:m=paint('thep_va',a,.25+.73*amount,.41,.78,3.4,.0,2.4)
 elif k in (5,6):m=paint(code+'_'+n,a,metal,r,.65,6.0,.19,.92)
 else:m=mat(code,n,a,r,metal)
 m.name=code+'_'+n
 m.asset_mark()
 N=m.node_tree.nodes; L=m.node_tree.links; p=N.get('Principled BSDF')
 def link(o,d):
  if isinstance(o,(int,float)):d.default_value=o
  else:L.new(o,d)
 def op(typ,a,b):
  node=N.new('ShaderNodeMath');node.operation=typ;link(a,node.inputs[0]);link(b,node.inputs[1]);return node.outputs[0]
 def noise(vec,scale,detail):
  q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;link(vec,q.inputs['Vector']);return q.outputs['Fac']
 def remap(v,lo,hi,mn=0,mx=1):
  q=N.new('ShaderNodeMapRange');link(v,q.inputs[0])
  for i,val in enumerate((lo,hi,mn,mx),1):q.inputs[i].default_value=val
  return q.outputs[0]
 def mix(f,A,B):
  q=N.new('ShaderNodeMixRGB');link(f,q.inputs[0]);q.inputs[1].default_value=(*A,1);q.inputs[2].default_value=(*B,1);return q.outputs[0]
 def bump(src,strength,distance):
  q=N.new('ShaderNodeBump');q.inputs['Strength'].default_value=strength;q.inputs['Distance'].default_value=distance
  link(src,q.inputs['Height']);link(q.outputs[0],p.inputs['Normal'])
 def vor(vec,scale):
  q=N.new('ShaderNodeTexVoronoi');q.feature='DISTANCE_TO_EDGE';q.inputs['Scale'].default_value=scale;link(vec,q.inputs['Vector']);return q.outputs['Distance']
 uv=N.new('ShaderNodeTexCoord').outputs['Object']
 knob=N.new('ShaderNodeValue');knob.name=code+'_do_lao_hoa';knob.label='Độ lão hóa chỉnh được (0–1)';knob.outputs[0].default_value=amount
 dirt=knob.outputs[0]; coarse=noise(uv,4.6,2.4); grain=noise(uv,115 if k in (25,26) else 47,3.3)
 coverage=op('MULTIPLY',dirt,remap(coarse,.41,.69))
 if k==3:
  # Reuse and adjust the garage thep_va shader; add independently tunable pitting height.
  pitting=op('MULTIPLY',remap(noise(uv,65.5,4),.34,.58),dirt)
  bump(op('ADD',op('MULTIPLY',pitting,.42),op('MULTIPLY',grain,.16)),.65,.017)
  # Link the shared aging control to the original color value without replacing its internal rust mask.
  kr=op('MULTIPLY',dirt,remap(noise(uv,5.1,4),.37,.66))
  original=next(x.from_socket for x in L if x.to_socket==p.inputs['Base Color'])
  mod=N.new('ShaderNodeMixRGB');link(kr,mod.inputs[0]);link(original,mod.inputs[1]);mod.inputs[2].default_value=(.191,.063,.022,1);link(mod.outputs[0],p.inputs['Base Color'])
  link(remap(kr,0,1,.41,.84),p.inputs['Roughness']);link(remap(kr,0,1,.84,.29),p.inputs['Metallic'])
 elif k==9:
  speck=op('MULTIPLY',dirt,remap(op('ADD',op('MULTIPLY',coarse,.74),op('MULTIPLY',noise(uv,12,4),.26)),.34,.63))
  q=mix(speck,a,b);link(q,p.inputs['Base Color'])
  link(remap(speck,0,1,.35,.78),p.inputs['Roughness']);link(remap(speck,0,1,.90,.28),p.inputs['Metallic'])
  bump(op('ADD',op('MULTIPLY',speck,.73),op('MULTIPLY',grain,.22)),.55,.015)
 elif k==14:
  hot=op('MULTIPLY',dirt,remap(noise(uv,3.6,5),.31,.55))
  patch=mix(remap(hot,0,.74),a,(.012,.012,.016))
  edge=op('MULTIPLY',remap(hot,.15,.39),remap(hot,.82,.56))
  q=N.new('ShaderNodeMixRGB');link(op('MULTIPLY',edge,.54),q.inputs[0]);link(patch,q.inputs[1]);q.inputs[2].default_value=(.143,.081,.118,1);link(q.outputs[0],p.inputs['Base Color'])
  link(remap(hot,.11,.74,.43,.86),p.inputs['Roughness']);link(remap(hot,0,1,.84,.44),p.inputs['Metallic'])
  bump(op('MULTIPLY',grain,op('ADD',.16,op('MULTIPLY',hot,.6))),.47,.012)
 elif k==27:
  coord=N.new('ShaderNodeTexCoord').outputs['Object']
  pebbles=remap(vor(coord,108),.006,.042)
  puddle=op('MULTIPLY',dirt,remap(noise(coord,1.12,5),.38,.64))
  link(mix(puddle,(.080,.086,.094),b),p.inputs['Base Color'])
  link(remap(puddle,0,1,.67,.13),p.inputs['Roughness']);link(remap(puddle,.2,.88,.05,.82),p.inputs['Coat Weight'])
  exposed=remap(puddle,.06,.75,.96,.38)
  bump(op('MULTIPLY',pebbles,exposed),.75,.021)
 elif k==59:
  glow=N.new('ShaderNodeValue');glow.name=code+'_cuong_do';glow.label='Độ sáng keyframe 0–6';glow.outputs[0].default_value=2.6 if amount<.25 else .90
  v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';link(uv,v.inputs[0]);v.inputs[1].default_value=(.8,1,32)
  line=N.new('ShaderNodeTexWave');line.bands_direction='Z';line.inputs['Scale'].default_value=.73;link(v.outputs[0],line.inputs['Vector'])
  stipple=op('MULTIPLY',remap(line.outputs['Fac'],.13,.83,.48,1),remap(noise(uv,18,2),.13,.77,.84,1.04))
  link(mix(op('MULTIPLY',coverage,.44),a,b),p.inputs['Base Color'])
  p.inputs['Emission Color'].default_value=(.068,.42,.63,1);link(op('MULTIPLY',glow.outputs[0],stipple),p.inputs['Emission Strength'])
  p.inputs['Coat Weight'].default_value=.42
  for f,lev in [(1,1),(25,.67),(49,1),(73,.48),(97,1)]:
   glow.outputs[0].default_value=lev*(2.6 if amount<.25 else .90);glow.outputs[0].keyframe_insert('default_value',frame=f)
 elif k==16:
  rock=remap(noise(uv,9.4,4),.47,.75)
  sand=op('MULTIPLY',dirt,remap(noise(uv,4.3,5.2),.39,.66))
  worn=op('ADD',op('MULTIPLY',sand,.87),op('MULTIPLY',rock,.19))
  link(mix(worn,a,b),p.inputs['Base Color']);link(remap(worn,0,1,.39,.91),p.inputs['Roughness'])
  link(remap(worn,0,1,.83,.05),p.inputs['Metallic'])
  bump(op('ADD',op('MULTIPLY',worn,.63),op('MULTIPLY',grain,.37)),.62,.019)
 elif k in (39,40,41,42):
  fine=remap(noise(uv,159,3.7),.28,.76)
  macro=op('MULTIPLY',remap(noise(uv,.41,4.8),.27,.71),op('ADD',.35,dirt))
  if k in (39,40):
   q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';link(uv,q.inputs[0]);q.inputs[1].default_value=((6.8,1.7,1.4) if k==39 else (1.15,7,2.1))
   ridges=remap(noise(q.outputs[0],11 if k==39 else 26,3.2),.25,.81)
   v=op('ADD',op('MULTIPLY',macro,.48),op('MULTIPLY',ridges,.48))
   link(mix(v,a,b),p.inputs['Base Color'])
   bump(op('ADD',op('MULTIPLY',ridges,.52),op('MULTIPLY',fine,.65)),.73 if k==39 else .57,.024)
  else:
   v=N.new('ShaderNodeVectorMath');v.operation='ADD';link(uv,v.inputs[0])
   hop=N.new('ShaderNodeVectorMath');hop.operation='SCALE';link(noise(uv,5.9,3.2),hop.inputs[0]);hop.inputs['Scale'].default_value=.09
   link(hop.outputs[0],v.inputs[1])
   crack=remap(vor(v.outputs[0],9.2 if k==41 else 4.1),.007,.089 if k==41 else .060,1,0)
   dst=mix(op('ADD',op('MULTIPLY',fine,.32),op('MULTIPLY',macro,.40)),a,b)
   q=N.new('ShaderNodeMixRGB');link(crack,q.inputs[0]);link(dst,q.inputs[1]);q.inputs[2].default_value=(.51,.48,.421,1) if k==41 else (.085,.043,.018,1)
   link(q.outputs[0],p.inputs['Base Color'])
   link(remap(macro,0,1,.68,.59) if k==41 else remap(crack,0,1,.88,.98),p.inputs['Roughness'])
   bump(op('SUBTRACT',fine,op('MULTIPLY',crack,1.36)),.65,.019 if k==41 else .035)
 elif k in (44,45,47):
  wet=remap(noise(uv,2.82,5.1),.27,.74)
  grit=remap(noise(uv,161,4.2),.28,.77)
  if k==44:
   water=op('MULTIPLY',op('ADD',.28,dirt),remap(wet,.29,.72))
   link(mix(op('ADD',op('MULTIPLY',grit,.24),op('MULTIPLY',water,.88)),a,b),p.inputs['Base Color'])
   link(remap(water,.16,.74,.90,.15),p.inputs['Roughness'])
   link(remap(water,.19,.72,.035,.82),p.inputs['Coat Weight'])
   bump(op('ADD',op('MULTIPLY',grit,.53),op('MULTIPLY',wet,.35)),.57,.014)
  elif k==45:
   q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';link(uv,q.inputs[0]);q.inputs[1].default_value=(.54,2.15,.66)
   wave=remap(noise(q.outputs[0],3.62,1.6),.22,.79)
   edge=op('MULTIPLY',remap(wave,.66,.89),remap(wet,.36,.64))
   link(mix(op('MAXIMUM',op('MULTIPLY',wet,.39),op('MULTIPLY',edge,.85)),a,(.411,.758,.728)),p.inputs['Base Color'])
   p.inputs['Transmission Weight'].default_value=.93;p.inputs['IOR'].default_value=1.333
   link(remap(wave,0,1,.04,.126),p.inputs['Roughness'])
   bump(op('ADD',op('MULTIPLY',wave,.76),op('MULTIPLY',grit,.02)),.42,.014)
  else:
   q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';link(uv,q.inputs[0]);q.inputs[1].default_value=(4.9,.34,.46)
   bark=remap(noise(q.outputs[0],7.1,3),.23,.75)
   ca=remap(wet,.32,.60);co=op('MULTIPLY',op('ADD',.40,op('MULTIPLY',dirt,.56)),ca)
   link(mix(op('MAXIMUM',op('MULTIPLY',bark,.26),co),a,b),p.inputs['Base Color'])
   link(remap(co,0,1,.89,.68),p.inputs['Roughness'])
   bump(op('ADD',op('MULTIPLY',bark,.74),op('MULTIPLY',grit,.30)),.82,.037)
 elif k==56:
  thread=[]
  for axis in ('X','Y'):
   q=N.new('ShaderNodeTexWave');q.bands_direction=axis;q.inputs['Scale'].default_value=8.8;q.inputs['Distortion'].default_value=.19;link(uv,q.inputs['Vector']);thread.append(q.outputs['Fac'])
  lay=op('MULTIPLY',thread[0],thread[1]);lay=remap(lay,.21,.73,.06,.94)
  holes=remap(vor(uv,88),.002,.026,1,0)
  shade=op('ADD',op('MULTIPLY',lay,.76),op('MULTIPLY',coverage,.32))
  link(mix(shade,a,b),p.inputs['Base Color'])
  p.inputs['Sheen Weight'].default_value=.34;p.inputs['Sheen Roughness'].default_value=.69
  bump(op('SUBTRACT',op('MULTIPLY',lay,.61),op('MULTIPLY',holes,.47)),.62,.014)
 elif k==8:
  q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';link(uv,q.inputs[0]);q.inputs[1].default_value=(2,105,29)
  brush=noise(q.outputs[0],6,2)
  stain=op('MULTIPLY',dirt,remap(noise(uv,9,4),.43,.79))
  link(mix(stain,a,b),p.inputs['Base Color'])
  link(remap(op('ADD',op('MULTIPLY',brush,.45),stain),0,1,.19,.61),p.inputs['Roughness'])
  link(remap(stain,.2,.9,.91,.52),p.inputs['Metallic'])
  next(x for x in p.inputs if x.name in ('Anisotropic','Anisotropic IOR Level')).default_value=.51
  bump(brush,.20,.0025)
 elif k in (35,36,37,38):
  wide=noise(uv,.31,4); mid=noise(uv,9.3,3); flakes=remap(grain,.23,.72)
  dis=N.new('ShaderNodeVectorMath');dis.operation='SCALE';link(noise(uv,4,3),dis.inputs[0]);dis.inputs['Scale'].default_value=.125
  co=N.new('ShaderNodeVectorMath');co.operation='ADD';link(uv,co.inputs[0]);link(dis.outputs[0],co.inputs[1])
  cracks=remap(vor(co.outputs[0],6.1),.012,.063,1,0)
  slush=op('MULTIPLY',remap(wide,.24,.68),op('ADD',.25,op('MULTIPLY',dirt,.72)))
  if k in (35,36):
   if k==36:
    q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';link(uv,q.inputs[0]);q.inputs[1].default_value=(.48,7.1,.82)
    sc=remap(noise(q.outputs[0],7.4,4),.28,.72)
    crust=op('ADD',slush,op('MULTIPLY',sc,.55))
    link(mix(crust,a,b),p.inputs['Base Color'])
    bump(op('ADD',op('MULTIPLY',sc,.64),op('MULTIPLY',flakes,.22)),.59,.018)
   else:
    drift=remap(noise(uv,22.4,4.5),.22,.74)
    link(mix(op('ADD',op('MULTIPLY',slush,.56),op('MULTIPLY',drift,.26)),a,b),p.inputs['Base Color'])
    bump(op('ADD',op('MULTIPLY',drift,.91),op('MULTIPLY',flakes,.53)),.71,.027)
   p.inputs['Subsurface Weight'].default_value=(.15 if k==35 else .07)
   link(remap(slush,0,1,.82,.59) if k==35 else remap(slush,0,1,.65,.32),p.inputs['Roughness'])

  else:
   if k==37:
    h=op('MULTIPLY',op('ADD',slush,op('MULTIPLY',mid,.09)),.26)
    link(mix(h,(.82,.94,.99),(.39,.62,.73)),p.inputs['Base Color'])
    link(remap(h,0,1,.995,.81),p.inputs['Transmission Weight'])
    link(remap(h,0,1,.025,.19),p.inputs['Roughness'])
    p.inputs['IOR'].default_value=1.309
    bump(grain,.12,.003)
    return m
   haze=op('ADD',op('MULTIPLY',slush,.70),op('MULTIPLY',mid,.23))
   if k==38:haze=op('MAXIMUM',op('MULTIPLY',cracks,.95),haze)
   link(mix(haze,a,b),p.inputs['Base Color'])
   link(remap(haze,0,1,.96,.24),p.inputs['Transmission Weight'])
   link(remap(haze,0,1,.062,.46),p.inputs['Roughness'])
   p.inputs['IOR'].default_value=1.309
   bump(op('SUBTRACT',op('MULTIPLY',mid,.30),op('MULTIPLY',cracks,.56 if k==38 else .05)),.46,.017)
 elif k in (5,6):
  # Preserve the garage paint base; reveal real exposed metal in worn cells.
  chips=remap(noise(uv,13.5 if k==5 else 7.5,3.7),.48,.68)
  wear=op('MULTIPLY',chips,dirt)
  link(mix(wear,a,b),p.inputs['Base Color']);link(op('ADD',r,op('MULTIPLY',wear,.24)),p.inputs['Roughness'])
  bump(op('ADD',op('MULTIPLY',wear,.8),op('MULTIPLY',grain,.13)),.37,.014 if k==5 else .006)
  p.inputs['Coat Weight'].default_value=.19 if k==5 else .68
 elif k==7:
  q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';link(uv,q.inputs[0]);q.inputs[1].default_value=(.9,260,55)
  lines=noise(q.outputs[0],3.6,2.1)
  link(mix(op('ADD',op('MULTIPLY',lines,.28),op('MULTIPLY',coverage,.6)),a,b),p.inputs['Base Color'])
  next(x for x in p.inputs if x.name in ('Anisotropic','Anisotropic IOR Level')).default_value=.72
  link(remap(lines,.2,.8,.23,.54),p.inputs['Roughness']);bump(lines,.43,.0038)
 elif k==15:
  frost=remap(noise(uv,14.3,3.8),.38,.70)
  f=op('MINIMUM',1,op('ADD',frost,coverage))
  link(mix(f,b,(.65,.79,.85)),p.inputs['Base Color'])
  link(remap(f,0,1,.84,.12),p.inputs['Metallic']);bump(op('ADD',grain,f),.52,.021)
 elif k==18:
  cracks=remap(vor(uv,7.7),.006,.043,1,0)
  crack=op('MULTIPLY',cracks,remap(coarse,.33,.7,.43,1))
  link(mix(op('ADD',coverage,op('MULTIPLY',grain,.16)),a,b),p.inputs['Base Color'])
  bump(op('SUBTRACT',grain,op('MULTIPLY',crack,.96)),.66,.024);p.inputs['Sheen Weight'].default_value=.07
 elif k==20:
  tint=op('MINIMUM',1,op('ADD',coverage,op('MULTIPLY',coarse,.30)))
  link(mix(tint,(.60,.46,.22),b),p.inputs['Base Color'])
  link(remap(tint,0,1,.35,.69),p.inputs['Roughness']);bump(grain,.24,.004)
  p.inputs['Subsurface Weight'].default_value=.035
 elif k in (22,24,32):
  p.inputs['Transmission Weight'].default_value=.92 if k in (22,32) else .72;p.inputs['IOR'].default_value=1.46
  form=remap(vor(uv,7.8),.007,.022,1,0) if k==22 else (op('MULTIPLY',coarse,.10) if k==32 else remap(noise(uv,12.5,4),.36,.68))
  link(mix(op('ADD',op('MULTIPLY',form,.56),op('MULTIPLY',coverage,.38)),a,b),p.inputs['Base Color'])
  link(remap(form,0,1,.065,.37 if k==22 else .63),p.inputs['Roughness'])
  bump(op('ADD',op('MULTIPLY',form,.66),op('MULTIPLY',grain,.34)),.39,.008 if k==22 else .021)
 elif k in (25,26):
  rocks=remap(grain,.31,.76); shift=op('ADD',op('MULTIPLY',rocks,.58),op('MULTIPLY',coverage,.24))
  link(mix(shift,a,b),p.inputs['Base Color'])
  if k==26:
   v=N.new('ShaderNodeVectorMath');v.operation='ADD';link(uv,v.inputs[0])
   dis=N.new('ShaderNodeVectorMath');dis.operation='SCALE';link(noise(uv,6,4),dis.inputs[0]);dis.inputs['Scale'].default_value=.11;link(dis.outputs[0],v.inputs[1])
   crack=remap(vor(v.outputs[0],3.6),.006,.045,1,0)
   q=N.new('ShaderNodeMixRGB');link(op('MULTIPLY',crack,.92),q.inputs[0]);link(mix(shift,a,b),q.inputs[1]);q.inputs[2].default_value=(.017,.013,.010,1)
   link(q.outputs[0],p.inputs['Base Color']);rocks=op('SUBTRACT',rocks,op('MULTIPLY',crack,1.62))
  bump(rocks,.72,.022)
 elif k in (28,29):
  fill=remap(noise(uv,147,2.8),.27,.74)
  pits=remap(vor(uv,103),.025,.10,.22,0)
  pin=op('SUBTRACT',fill,pits)
  if k==28:
   link(mix(op('ADD',op('MULTIPLY',grain,.18),op('MULTIPLY',coverage,.27)),a,b),p.inputs['Base Color']); bump(pin,.58,.020)
  else:
   mottle=op('MULTIPLY',remap(noise(uv,3.7,5),.40,.69),op('ADD',.35,dirt))
   link(mix(mottle,a,b),p.inputs['Base Color'])
   link(remap(mottle,0,1,.91,.51),p.inputs['Roughness']);bump(op('ADD',op('MULTIPLY',pin,.55),mottle),.57,.021)
 elif k==33:
  link(mix(op('MULTIPLY',remap(noise(uv,17,3.5),.49,.73),dirt),a,b),p.inputs['Base Color'])
  p.inputs['Coat Weight'].default_value=.47
  bump(op('ADD',grain,op('MULTIPLY',coarse,.34)),.28,.010)
 elif k==43:
  heights=remap(noise(uv,4,5.8),.26,.72)
  mixv=op('ADD',op('MULTIPLY',heights,.6),op('MULTIPLY',coverage,.4))
  link(mix(mixv,a,b),p.inputs['Base Color'])
  bump(op('ADD',heights,op('MULTIPLY',grain,.25)),.78,.071)
 elif k==52:
  micro=[]
  for axis in ('X','Y'):
   q=N.new('ShaderNodeTexWave');q.bands_direction=axis;q.inputs['Scale'].default_value=16;q.inputs['Distortion'].default_value=1.78;q.inputs['Detail Scale'].default_value=8;link(uv,q.inputs['Vector']);micro.append(q.outputs['Fac'])
  weave=op('MULTIPLY',micro[0],micro[1])
  link(mix(op('ADD',coverage,op('MULTIPLY',weave,.21)),a,b),p.inputs['Base Color'])
  p.inputs['Sheen Weight'].default_value=.53;p.inputs['Sheen Roughness'].default_value=.66
  bump(op('ADD',weave,op('MULTIPLY',grain,.15)),.64,.016)
 elif k==58:
  glow=N.new('ShaderNodeValue');glow.name=code+'_cuong_do';glow.label='Cường độ có thể keyframe';glow.outputs[0].default_value=4.8 if amount<.25 else 1.65
  p.inputs['Emission Color'].default_value=(*a,1);link(glow.outputs[0],p.inputs['Emission Strength'])
  link(mix(op('MULTIPLY',coverage,.28),a,b),p.inputs['Base Color'])
 return m
def make(code,dest):
 t0=time.monotonic();k=int(code[-3:])
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC'
 original=ROOT/'nguon-co-san/trau-sat-gara/scene.py'
 ex={'bpy':bpy};lib=original.read_text().split('# ---------- materials\n',1)[1].split('# ---------- geometry helpers',1)[0]
 if k in (3,5,6):exec(compile(lib,str(original),'exec'),ex)
 def box(name,xyz,dim,m,bevel=.025):
  bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=code+'_'+name;o.dimensions=dim
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
  if bevel:q=o.modifiers.new('Bo canh','BEVEL');q.width=bevel;q.segments=3;o.modifiers.new('Weighted normal','WEIGHTED_NORMAL')
  return o
 floor=mat(code,'nen',(.139,.149,.157),.79)
 box('stage',(0,0,-.055),(150,150,.10),floor,0)
 for idx,wet in enumerate((.16,.77)):
  x=(-.72,.72)[idx]; m=shader(code,k,wet,ex.get('painted'))
  r=.36; z=r
  bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=(x,.36,z));o=bpy.context.object;o.name=code+'_cau_'+str(idx);o.data.materials.append(m)
  for f in o.data.polygons:f.use_smooth=True
  if k in (22,24,32):
   slab=box('kinh_'+str(idx),(x,-.54,.155),(1.03,.67,.045),m,.013);slab.rotation_euler.x=.26
   back=[mat(code,'nen_kinh_'+str(i),c,.78) for i,c in enumerate(((.43,.36,.26),(.07,.093,.10)))]
   for j in range(7):box('nen_vach',(x+(j-3)*.133,-.53,.024),(.126,.57,.048),back[j%2],.005)
   if k==32:
    frame=mat(code,'khung_nhom',(.091,.128,.144),.49,.77)
    for sx in (-1,1):
     box('ray_doc',(x+sx*.52,-.54,.18),(.032,.70,.077),frame,.007)
    for sy in (-1,1):
     box('ray_ngang',(x,-.54+sy*.33,.18+sy*.084),(1.04,.022,.055),frame,.006)
   if k==22:
    ink=mat(code,'duong_ran',(.015,.022,.024),.51)
    for i,theta in enumerate([.17,.81,1.97,2.57,3.56,4.68,5.43]):
     cu=bpy.data.curves.new(code+'_rang_'+str(i),'CURVE');cu.dimensions='3D';cu.bevel_resolution=1;cu.bevel_depth=.0046
     poly=cu.splines.new('POLY');poly.points.add(4)
     for j,p in enumerate(poly.points):
      u=j*(.048+.012*abs(math.sin(i))); v=theta+.14*math.sin(j*3+i);dx=u*math.cos(v);dy=u*math.sin(v)
      p.co=(x+dx,-.54+dy*math.cos(.26),.183+dy*math.sin(.26),1)
     ob=bpy.data.objects.new(cu.name,cu);s.collection.objects.link(ob);cu.materials.append(ink)
  elif k in (44,45,47):
   tr=box('mat_bun_bien_reu',(x,-.58,.061),(1.09,.67,.121),m,.016);tr['qa_material_surface_m']=50.
   if k==45:
    bpy.data.objects.remove(tr,do_unlink=True)
    darker=mat(code,'nen_mat_nuoc',(.037,.135,.178),.71)
    box('nen_day_nuoc',(x,-.58,.010),(1.06,.64,.018),darker,.013)
    mesh=bpy.data.meshes.new(code+'_song_lon')
    n=31;v=[];f=[]
    for j in range(n):
     yy=(j/(n-1)-.5)*.65
     for h in range(n):
      xx=(h/(n-1)-.5)*1.08
      z=.073+.012*math.sin(yy*36+xx*8+math.sin(xx*19))+.005*math.cos(xx*21+yy*14)
      v.append((x+xx,-.58+yy,z))
    for j in range(n-1):
     for h in range(n-1):
      q=j*n+h;f.append((q,q+1,q+n+1,q+n))
    mesh.from_pydata(v,[],f);mesh.materials.append(m);mesh.update()
    surf=bpy.data.objects.new(mesh.name,mesh);s.collection.objects.link(surf)
    for q in mesh.polygons:q.use_smooth=True
    q=surf.modifiers.new('mat nuoc mong','SOLIDIFY');q.thickness=.033
   if k==47:
    for j in range(8):
     o=box('mieng_vo',(x-.44+j*.124,-.59,.131+.013*math.sin(j)),(.076,.547,.032+.015*math.sin(1.+j)),m,.009)
     o.rotation_euler.z=.11*math.sin(2.2*j)
   if idx==1:
    proxy=box('sample_50m',(0,75,.06),(50,50,.12),m,.003);proxy.hide_render=True
  elif k in (48,56):
   t=box('mat_dat_vai',(x,-.58,.042),(1.10,.67,.082),m,.015)
   if k==48 and idx==1:
    proxy=box('sample_50m',(0,75,.042),(50,50,.084),m,.003);proxy.hide_render=True
   if k==56:
    thread=mat(code,'chi_xam_tho',(.34,.37,.389),.79)
    for j in range(9):
     o=box('duong_keo_chi_vai',(x-.455+j*.111,-.75+.018*math.sin(j),.084),(.074,.021,.021),thread,.008);o.rotation_euler.z=.3*math.cos(j)
    for j in range(2):box('lop_vai_nep_gio',(x,-.59+j*.043,.069),(.98,.054,.051),m,.026)
  elif k in (39,40,41,42):
   tr=box('mat_cat_muoi',(x,-.58,.060),(1.08,.68,.120),m,.011);tr['qa_material_surface_m']=50.
   if idx==1:
    proxy=box('sample_50m',(0,75,.06),(50,50,.12),m,.003);proxy.hide_render=True
  elif k in (35,36,37,38):
   rtex=box('tam_tuyet_bang',(x,-.58,.062),(1.08,.68,.123),m,.015)
   rtex['qa_material_surface_m']=50.
   if k in (37,38):
    dark=mat(code,'lop_da_duoi_bang',(.033,.068,.088),.8)
    box('nen_bang',(x,-.58,.021),(1.06,.66,.042),dark,.002)
    for j in range(5):
     d=mat(code,'tieng_bong_'+str(j),(.59-(j%2)*.48,.43-(j%2)*.35,.20-(j%2)*.15) if k==37 else (.044+j*.008,.063+j*.012,.069+j*.018),.88)
     o=box('soi_duoi_bang',(x+(j-2)*.17,-.52+(j%2)*.11,.046),(.145,.105,.018),d,.003)
     o.rotation_euler.z=j*.48
   if idx==1:
    proxy=box('sample_50m',(0,75,.06),(50,50,.12),m,.003);proxy.hide_render=True
  elif k==27:
   road=box('nhua_20m_ban_mau',(x,-.54,.028),(1.16,.71,.055),m,.014)
   road['qa_material_surface_m']=20.
   if idx==1:
    proxy=box('nhua_kich_thuoc_20m',(0,22,0.055),(20,20,.09),m,.005);proxy.hide_render=True
  elif k==59:
   frame=mat(code,'vien_bang_loi',(.025,.037,.046),.48,.6)
   z=.248
   a=box('bo_goc_man',(x,-.38,z),(1.07,.085,.46),frame,.055)
   box('mat_man',(x,-.430,z),(.91,.016,.332),m,.024)
   mark=mat(code,'net_panel',(.011,.057,.064),.31,.18)
   for j in range(4):
    box('dong_thu',(x-.22,-.444,z+.099-j*.053),(.38-.043*j,.008,.013),mark,.004)
   box('cua_so_do',(x+.24,-.444,z-.035),(.215,.010,.127),mark,.008)
  elif k==18:
   box('lop_dem',(x,-.51,.048),(1.08,.69,.095),m,.033)
   for h in range(5):
    o=box('gai_mon',(x,-.72+h*.107,.105+(.006 if idx==0 else 0)),(.89,.075,.038),m,.014);o.rotation_euler.z=.10*(-1)**h
  elif k==33:
   grout=mat(code,'mach_vo',(.073,.070,.06),.89)
   box('nen_gach',(x,-.58,.021),(1.097,.68,.041),grout,.008)
   for row in range(3):
    for col in range(5):
     z=.051+(.002 if (row+col)%3==0 else 0)
     box('vien_gach',(x+(col-2)*.218,-.58+(row-1)*.226,z),(.211,.219,.052),m,.013 if (row+col)%3 else .022)
  elif k==43:
   piece=box('da_mat', (x,-.58,.105),(1.06,.66,.209),m,.040)
   bpy.context.view_layer.objects.active=piece
   sub=piece.modifiers.new('Chia khoi','SUBSURF');sub.subdivision_type='SIMPLE';sub.levels=3;sub.render_levels=3
   dis=piece.modifiers.new('Ghe da','DISPLACE'); tx=bpy.data.textures.new(code+'_granit','CLOUDS');tx.noise_scale=.13;dis.texture=tx;dis.strength=.11
  elif k==52:
   box('tai_len',(x,-.58,.058),(1.02,.66,.116),m,.046)
   for row in range(9):
    for col in range(13):
     pos=(x+(col-6)*.074,-.58+(row-4)*.067,.123)
     bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1,location=pos)
     yarn=bpy.context.object;yarn.name=code+'_mui_len';yarn.scale=(.014,.041,.014)
     yarn.rotation_euler.z=(-1)**(col+row)*.54
     yarn.data.materials.append(m)
     for face in yarn.data.polygons:face.use_smooth=True
  elif k==58:
   frame=mat(code,'vat_lieu_vo',(.035,.048,.052),.51,.67)
   box('vo_den',(x,-.58,.065),(1.08,.68,.13),frame,.043)
   for j in range(3):box('khe_xanh_'+str(j),(x,-.77+j*.19,.142),(.82,.055,.038),m,.019)
  else:box('tam_'+str(idx),(x,-.58,.047),(1.09,.68,.093),m,.027)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for i,(p,e,c,sz) in enumerate([((-2.5,-3.2,4.6),415,(1,.86,.72),3.4),((2.7,2.0,3.1),360,(.64,.80,1),2.2),((3,-2,2.3),95,(.85,.90,1),2.35)]):
  l=bpy.data.lights.new(code+'_den_'+str(i),'AREA');l.energy=e;l.size=sz;l.color=c; o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=p;aim(o,(0,0,.35))
 world=bpy.data.worlds.new(code+'_world');world.use_nodes=True;s.world=world
 bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.32,.32,.32,1);bg.inputs[1].default_value=.55
 cam=bpy.data.objects.new(code+'_cam',bpy.data.cameras.new(code+'_lens'));s.collection.objects.link(cam);s.camera=cam
 cam.location=(.54,-4.8,3);aim(cam,(0,-.08,.27));cam.data.type='ORTHO';cam.data.ortho_scale=3.45
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=(96 if k in (22,24,32,37,38,45) else 36);s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath='//preview.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/(code+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 (dest/'metrics.json').write_text(json.dumps(dict(giay=round(time.monotonic()-t0,2),ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),blender=bpy.app.version_string))+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 for c,d in zip(a[::2],a[1::2]):make(c,d)
