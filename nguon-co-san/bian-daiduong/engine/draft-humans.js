// Original maritime silhouettes with closed loft garments and continuous articulated sleeves. Faces stay intentionally anonymous.
// +Y up; +Z front. Poses are direct functions of time, not pose deltas.
import * as T from 'three';
const v=(x,y,z)=>new T.Vector3(x,y,z);
const geom={
 sphere:new T.SphereGeometry(1,16,10), box:new T.BoxGeometry(1,1,1), cyl:new T.CylinderGeometry(1,1,1,16),
 cone:new T.ConeGeometry(1,1,16), ring:new T.TorusGeometry(1,.12,6,24)
};
const finish=(c,r=.8,m=0)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});
const specs={
 NG001:{style:'diver',top:0x193b48,lower:0x223342,trim:0xe6b740,skin:0x344b54,water:true},
 NG002:{style:'science',top:0x719cad,lower:0x283e55,trim:0xc88637,skin:0x887969,pose:'clipboard'},
 NG003:{style:'sail',top:0xd2b989,lower:0x537795,trim:0xab4327,skin:0x76604b,pose:'heave'},
 NG004:{style:'captain',top:0x283d58,lower:0x8c846d,trim:0xd0ab62,skin:0x736158,pose:'spyglass'},
 NG005:{style:'fisher',top:0x40596e,lower:0x38445a,trim:0xc8ac71,skin:0x876f58,pose:'basket'},
 NG006:{style:'crew',top:0xc96e33,lower:0xa65f40,trim:0xe8c280,skin:0x76736d,pose:'panel'},
 NG007:{style:'archaeology',top:0x383353,lower:0x263b53,trim:0xcd9c46,skin:0x415565,water:true,pose:'survey'},
 NG008:{style:'deck',top:0x213b59,lower:0x233449,trim:0xdae1df,skin:0x887664,pose:'lookout'},
 NG009:{style:'citizen',top:0xcbbd95,lower:0xa88e6b,trim:0xaf674c,skin:0x7d6954,pose:'jar'},
 NG010:{style:'legend',top:0x437687,lower:0x316e70,trim:0x67a6a7,skin:0x697b72,water:true,pose:'tail'}
};
function group(p,x=0,y=0,z=0){const g=new T.Group();g.position.set(x,y,z);p.add(g);return g;}
function mesh(p,kind,m,at,scale,rx=0,ry=0,rz=0){
 const o=new T.Mesh(geom[kind]??kind,m);o.position.set(...at);o.scale.set(...scale);o.rotation.set(rx,ry,rz);
 o.castShadow=true;o.receiveShadow=true;p.add(o);return o;
}
const ball=(p,m,at,scale)=>mesh(p,'sphere',m,at,scale);
const box=(p,m,at,scale,rx,ry,rz)=>mesh(p,'box',m,at,scale,rx,ry,rz);
const tube=(p,m,at,scale,rx,ry,rz)=>mesh(p,'cyl',m,at,scale,rx,ry,rz);
function capsule(p,m,r,l,x=1,z=1,offset=0){
 return mesh(p,new T.CapsuleGeometry(r,Math.max(.001,l-2*r),4,8),m,[0,-l*.5+offset,0],[x,1,z]);
}
// Elliptical cloth rings, with shallow integrated crease relief instead of stacked spheres.
function garment(p,m,rings,phase=0,{split=0,folds=.018}={}){
 const sides=32,xyz=[],ndx=[];
 for(let k=0;k<rings.length;k++){
  const [y,w,d,z=0]=rings[k];
  for(let j=0;j<sides;j++){
   const t=j*Math.PI*2/sides,bend=(k===0||k===rings.length-1)?1:1+folds*Math.cos(t*13+phase+k*.8)+.011*Math.sin(t*7-k*.65);
   xyz.push(w*Math.cos(t)*bend,y,d*Math.sin(t)*bend+z);
   if(k>0){const a=(k-1)*sides+j,b=(k-1)*sides+(j+1)%sides,c=k*sides+j,d0=k*sides+(j+1)%sides;ndx.push(a,c,b,b,c,d0);}
  }
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));g.setIndex(ndx);g.computeVertexNormals();
 if(Array.isArray(m)){const count=6*sides*split;g.addGroup(0,count,0);g.addGroup(count,ndx.length-count,1);}
 return mesh(p,g,m,[0,0,0],[1,1,1]);
}
// Continuously deform one closed cloth sleeve across three joint centres. Bake no animation into stills.
function clothTube(parent,m,breath, a,b,c,d,depth, isLeg, striped=false){
 const rows=21,sides=16,buf=new Float32Array(rows*sides*3),clr=[],idx=[];
 for(let k=0;k<rows;k++)for(let j=0;j<sides;j++){
  if(k){const i=(k-1)*sides+j,n=(k-1)*sides+(j+1)%sides,iv=i+sides,nv=n+sides;idx.push(i,n,iv,n,nv,iv);}
  if(striped){const c=new T.Color((j%4===0)?0x747378:0xffffff);clr.push(c.r,c.g,c.b);}
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(buf,3));g.setIndex(idx);
 const material=striped?m.clone():m;
 if(striped){material.vertexColors=true;g.setAttribute('color',new T.Float32BufferAttribute(clr,3));}
 const o=mesh(parent,g,material,[0,0,0],[1,1,1]);o.frustumCulled=false;
 const p0=v(0,0,0),p1=v(0,0,0),p2=v(0,0,0),guide=v(1,0,0),q0=v(0,0,0),q1=v(0,0,0),q2=v(0,0,0),axis=v(0,0,0),bin=v(0,0,0),norm=v(0,0,0);
 const knots=isLeg?[.83,1.08,.98,.81,.77,.75,.77,.75,.65,.55,.53]:[.83,1.04,1.0,.92,.79,.74,.76,.69,.57,.51,.49];
 return (t)=>{
  parent.worldToLocal(a.getWorldPosition(p0));parent.worldToLocal(b.getWorldPosition(p1));parent.worldToLocal(c.getWorldPosition(p2));
  // Pull the centre out past the hip/shoulder into the torso so the root stays hidden in all tested poses.
  q0.copy(p0).addScaledVector(p1.clone().sub(p0),-.085);
  q2.copy(p2).addScaledVector(p2.clone().sub(p1),.029);
  const curve=new T.CatmullRomCurve3([q0,p1,q2],false,'centripetal');
  for(let k=0;k<rows;k++){
   const u=k/(rows-1);curve.getPoint(u,q1);curve.getTangent(u,axis);
   norm.copy(guide).addScaledVector(axis,-guide.dot(axis)).normalize();
   if(norm.lengthSq()<.001)norm.set(0,0,1).addScaledVector(axis,-axis.z).normalize();
   bin.crossVectors(axis,norm).normalize();
   const f=u*(knots.length-1),i=Math.min(knots.length-2,Math.trunc(f));
   const taper=T.MathUtils.lerp(knots[i],knots[i+1],f-i) * ((k===0||k===rows-1)?.86:1);
   const wr=d*taper*(striped?1+.84*u*u:1);
   for(let j=0;j<sides;j++){
    const th=j*Math.PI*2/sides,d0=1+breath*Math.sin(9*th+u*7)+.013*Math.cos(u*43-th*2)+.007*Math.sin(t*2+u*9);
    const a0=wr*Math.cos(th)*d0,b0=wr*Math.sin(th)*d0*depth;
    const at=3*(k*sides+j);
    buf[at]=q1.x+a0*norm.x+b0*bin.x;buf[at+1]=q1.y+a0*norm.y+b0*bin.y;buf[at+2]=q1.z+a0*norm.z+b0*bin.z;
   }
  }
  g.attributes.position.needsUpdate=true;g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 };
}
function mythTail(body,base,joints){
 const rings=31,around=24,coords=new Float32Array(rings*around*3),color=[],idx=[];
 const belly=new T.Color(0x9bccbc),back=new T.Color(0x3c6971);
 for(let k=0;k<rings;k++)for(let j=0;j<around;j++){
  const th=2*Math.PI*j/around,q=belly.clone().lerp(back,.48+.45*Math.sin(th));
  if(j%2===1&&k%5===0)q.multiplyScalar(.965);
  color.push(q.r,q.g,q.b);
  if(k){const i=(k-1)*around+j,n=(k-1)*around+(j+1)%around;idx.push(i,n,i+around,n,n+around,i+around);}
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(coords,3));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.setIndex(idx);
 const m=base.clone();m.vertexColors=true;
 const o=mesh(body,g,m,[0,0,0],[1,1,1]);o.frustumCulled=false;
 return ()=>{
   const pts=[v(0,.065,-.004),...joints.map(j=>body.worldToLocal(j.getWorldPosition(v(0,0,0))))];
   const c=new T.CatmullRomCurve3(pts);
   const at=v(0,0,0),tan=v(0,0,0),norm=v(0,0,0),bin=v(0,0,0);
   for(let k=0;k<rings;k++){
    const u=k/(rings-1),rr=.123*Math.pow(1-u,.63)+.018;
    c.getPoint(u,at);c.getTangent(u,tan);
    norm.set(1,0,0).addScaledVector(tan,-tan.x).normalize();bin.crossVectors(tan,norm).normalize();
    for(let j=0;j<around;j++){
     const th=2*Math.PI*j/around,w=rr*(1+.012*Math.sin(u*85+j*.9)),r=3*(k*around+j);
     const a=w*Math.cos(th),b=w*Math.sin(th)*.83;
     coords[r]=at.x+norm.x*a+bin.x*b;coords[r+1]=at.y+norm.y*a+bin.y*b;coords[r+2]=at.z+norm.z*a+bin.z*b;
    }
   }
   g.attributes.position.needsUpdate=true;g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 };
}
function footwear(parent,p,cfg){
 const hide=cfg.style==='citizen'?p.skin:p.dark;
 const boot=cfg.water||['crew','deck','captain'].includes(cfg.style);
 ball(parent,hide,[0,-.028,.044],[.057,.066,.080]);
 ball(parent,hide,[0,-.047,.100],[.056,.038,.078]);
 const sole=cfg.style==='sail'?finish(0x473123):cfg.water?p.low:cfg.style==='citizen'?p.low:p.metal;
 ball(parent,sole,[0,-.072,.070],[.058,.014,.105]);
 if(cfg.style==='sail'){
   box(parent,p.dark,[0,-.019,.113],[.098,.014,.042],-.22);
   box(parent,finish(0xba8958),[0,-.011,.113],[.041,.012,.027],-.22);
 }
 if(boot)ball(parent,hide,[0,.016,.013],[.059,.045,.059]);
 if(cfg.style==='citizen'){
   for(const z of [.077,.12])box(parent,p.trim,[0,-.016,z],[.105,.011,.017],-.11);
 }
}
function lathe(p,m,points,at){
 return mesh(p,new T.LatheGeometry(points.map(([x,y])=>new T.Vector2(x,y)),20),m,at,[1,1,1]);
}
function line(p,m,ps,r=.009){
 return mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(ps.map(a=>v(...a))),12,r,6,false),m,[0,0,0],[1,1,1]);
}
function wedge(p,m,points,at,rx=0){
 const s=new T.Shape();s.moveTo(...points[0]);points.slice(1).forEach(q=>s.lineTo(...q));s.closePath();
 return mesh(p,new T.ExtrudeGeometry(s,{depth:.021,bevelEnabled:false}),m,at,[1,1,1],rx);
}
function roundBrim(h,trim,dark,w=.14){
 tube(h,dark,[0,.111,0],[w,.027,w*.89]);
 tube(h,trim,[0,.140,-.009],[w*.77,.046,w*.69]);
}
function tank(r,shell,light,dark){
 const q=group(r,0,.29,-.172);
 capsule(q,shell,.074,.47,.95,1,.235);
 tube(q,dark,[0,.231,0],[.057,.018,.057]);
 tube(q,light,[0,.263,0],[.031,.039,.031]);
 for(const y of [-.12,.12])tube(q,dark,[0,y,0],[.077,.022,.077]);
}
function scuba(r,h,pal,arch){
 const {top,low,dark,trim,glass,metal}=pal;
 tank(r,metal,trim,dark);
 for(const s of [-1,1]){
   box(r,low,[s*.087,.234,.126],[.046,.363,.023],0,0,-s*.09);
   ball(r,trim,[s*.138,.093,.115],[.055,.112,.043]);
 }
 box(r,dark,[0,.05,.124],[.345,.037,.045]);
 ball(h,dark,[0,.009,.089],[.105,.049,.038]);
 ball(h,glass,[0,.013,.116],[.086,.034,.018]);
 ball(h,metal,[0,-.054,.097],[.051,.032,.021]);
 line(r,dark,[[.03,.57,-.19],[.154,.591,-.051],[.155,.541,.086],[.07,.507,.079],[0,.502,.092]],.013);
 if(arch)box(r,trim,[0,.02,.12],[.082,.061,.03]);
}
function addSmallJar(p,pal){
 const q=group(p,.001,-.021,.063);
 lathe(q,pal.trim,[[0,0],[.048,.012],[.074,.073],[.066,.111],[.029,.161],[.039,.182],[0,.19]],[0,-.102,.023]);
 for(const s of [-1,1])line(q,pal.trim,[[s*.028,.076,.03],[s*.069,.057,.03],[s*.070,.014,.03],[s*.063,.005,.03]],.009);
}
function held(r,l,pal,s,cfg){
 const {trim,metal,dark,paper}=pal;
 if(cfg.pose==='clipboard'||cfg.pose==='survey'){
   box(r,dark,[0,-.05,.051],[.146,.204,.016],-.23);
   box(r,paper,[0,-.053,.065],[.115,.168,.008],-.23);
   box(r,metal,[0,.041,.063],[.067,.023,.015],-.23);
   for(let i=0;i<4;i++)box(r,trim,[0,-.023-i*.027,.076-i*.007],[.07,.003,.004],-.23);
   if(cfg.pose==='survey'){
     box(l,trim,[0,-.028,.041],[.075,.057,.046]);
     tube(l,metal,[0,-.031,.068],[.034,.039,.034],Math.PI*.5);
     ball(l,dark,[0,-.031,.091],[.024,.023,.009]);
   }
 }else if(cfg.pose==='spyglass'){
   const q=group(r,0,-.012,.067);
   tube(q,dark,[0,0,.055],[.027,.173,.027],Math.PI*.5);
   tube(q,trim,[0,0,.144],[.041,.035,.041],Math.PI*.5);
   tube(q,trim,[0,0,-.035],[.031,.028,.031],Math.PI*.5);
 }else if(cfg.pose==='basket'){
   const q=group(r,0,-.051,.055);
   lathe(q,trim,[[0,-.12],[.07,-.12],[.12,-.083],[.13,.031],[.106,.035],[.099,-.071],[0,-.081]],[0,0,0]);
   line(q,trim,[[-.12,.027,0],[-.093,.121,0],[0,.165,0],[.093,.121,0],[.12,.027,0]],.012);
   for(let i=0;i<3;i++)tube(q,dark,[0,-.088+i*.049,0],[.101+i*.01,.004,.101+i*.01]);
 }else if(cfg.pose==='jar')addSmallJar(r,pal);
 else if(cfg.pose==='panel'){
   box(r,dark,[0,-.019,.04],[.11,.174,.028],-.2);
   box(r,trim,[0,.026,.054],[.077,.065,.012],-.2);
   for(const x of [-.028,0,.028])ball(r,metal,[x,-.064,.058],[.008,.009,.004]);
 }
}
function apparel(r,h,pal,cfg){
 const {top,low,trim,metal,dark,paper}=pal, s=cfg.style;
 if(cfg.water&&s!=='legend'){scuba(r,h,pal,s==='archaeology');return;}
 if(s==='science'){
   roundBrim(h,low,top,.121);box(h,top,[0,.109,.099],[.158,.021,.113]);
   for(const x of [-.112,.112])box(r,trim,[x,.206,.124],[.055,.302,.022],0,0,-x*.73);
   box(r,trim,[0,.105,.142],[.31,.034,.018]);
 }else if(s==='sail'){
   // Short jacket, folded neckerchief, soft cap and a broad sash.
   const band=finish(0xc79649),navy=finish(0x283b53);
   lathe(h,navy,[[0,0],[.10,0],[.159,.004],[.16,.014],[.103,.018],[.105,.065],[.091,.089],[0,.091]],[0,.087,-.002]);
   tube(h,band,[0,.115,0],[.106,.016,.106]);
   garment(r,trim,[[.035,.145,.126],[.076,.146,.125],[.108,.141,.124]],.76,{folds:.042});
   for(const sign of [-1,1]){
     line(r,navy,[[sign*.056,.445,-.067],[sign*.113,.44,.033],[sign*.08,.404,.112],[sign*.015,.338,.142]],.028);
     line(r,trim,[[sign*.085,.445,.06],[sign*.056,.387,.131],[sign*.014,.343,.15]],.014);
     line(r,trim,[[0,.34,.155],[sign*.028,.296,.159],[sign*.05,.242,.149]],.016);
     for(let j=0;j<3;j++)ball(r,band,[sign*.076,.14+.064*j,.112],[.009,.009,.009]);
   }
   ball(r,trim,[0,.338,.154],[.029,.026,.024]);
 }else if(s==='captain'){
   tube(h,dark,[0,.124,0],[.142,.023,.129]);
   for(let j=0;j<3;j++){
     const q=group(h,0,.139,0);q.rotation.y=j*Math.PI*2/3;
     ball(q,dark,[0,.003,.088],[.138,.043,.035]);
     box(q,trim,[0,.014,.117],[.189,.008,.01]);
   }
   garment(r,top,[[-.269,.008,.008],[-.267,.197,.153],[-.24,.199,.158],[-.178,.192,.15],[-.091,.182,.142],[.043,.161,.138],[.111,.134,.117],[.117,.111,.102]],1.2);
   for(const x of [-.092,.092])wedge(r,low,[[0,0],[x*.87,-.096],[x*1.34,-.084],[x*.43,.015]],[x*.25,.401,.136]);
   line(r,trim,[[-.17,-.20,-.082],[-.19,-.124,0],[-.167,-.08,.074]],.006);
   line(r,trim,[[.17,-.20,-.082],[.19,-.124,0],[.167,-.08,.074]],.006);
   for(const x of [-.144,.144])box(r,trim,[x,.425,0],[.082,.022,.121]);
   for(let j=0;j<5;j++)for(const x of [-.041,.041])ball(r,trim,[x,.33-j*.054,.146],[.014,.014,.008]);
 }else if(s==='fisher'){
   mesh(h,'cone',trim,[0,.151,0],[.202,.124,.193]);
   tube(h,dark,[0,.093,0],[.204,.007,.195]);
   box(r,trim,[0,.08,.121],[.321,.055,.021]);
   box(r,metal,[0,.383,.141],[.153,.052,.018],0,0,.23);
 }else if(s==='crew'){
   roundBrim(h,top,dark,.103);
   box(r,trim,[0,.205,.141],[.015,.345,.01]);
   for(const x of [-.082,.082])box(r,low,[x,.262,.134],[.091,.07,.022]);
 }else if(s==='deck'){
   roundBrim(h,paper,dark,.132);
   tube(h,paper,[0,.12,0],[.127,.029,.115]);
   box(r,trim,[0,.352,-.137],[.243,.161,.021]);
   for(const x of [-.072,.072])box(r,trim,[x,.358,.131],[.043,.145,.021],0,0,-x*5.2);
 }else if(s==='citizen'){
   box(r,trim,[0,.09,.133],[.298,.042,.014]);
   const sash=[[-.094,.432,.078],[-.062,.365,.125],[-.013,.296,.151],[.029,.229,.141],[.07,.163,.134],[.103,.093,.112]];
   for(let i=0;i<sash.length-1;i++){
    const [x,y,z]=sash[i],[nx,ny,nz]=sash[i+1];
    const o=box(r,trim,[(x+nx)*.5,(y+ny)*.5,(z+nz)*.5],[.068,Math.hypot(nx-x,ny-y,nz-z)+.006,.015],0,0,Math.atan2(nx-x,-(ny-y)));
    o.rotateX(Math.atan2(nz-z,Math.hypot(nx-x,ny-y)));
   }
 }else if(s==='legend'){
   ball(h,low,[0,-.038,-.058],[.111,.154,.072]);
   for(const x of [-.065,.065])ball(h,low,[x,-.112,-.021],[.044,.165,.053]);
   box(r,trim,[0,.071,.132],[.257,.043,.013]);
 }
}
// A length of rope held between the hands, with a hanging coil under the right grip.
function ropeWork(body,hands,arms,legs,head){
 const hemp=finish(0x93572c),fiber=finish(0xd5a56c);
 const bundle=group(hands[1],0,-.046,.012);
 bundle.name='hanging-coil';
 for(let j=0;j<4;j++){
   const path=[];
   for(let k=0;k<=64;k++){
     const a=k*Math.PI/32;
     path.push(v((.084+.006*j)*Math.sin(a),(.157+j*.01)*(Math.cos(a)-1),.021*(j-1.5)+.008*Math.sin(2*a)));
   }
   const loop=new T.CatmullRomCurve3(path);
   mesh(bundle,new T.TubeGeometry(loop,72,.010,8,false),hemp,[0,0,0],[1,1,1]);
   const strand=path.map((p,i)=>p.clone().add(v(.008*Math.sin(i*2.1),0,.009*Math.cos(i*2.1))));
   mesh(bundle,new T.TubeGeometry(new T.CatmullRomCurve3(strand),144,.0028,5,false),fiber,[0,0,0],[1,1,1]);
 }
 for(let k=0;k<3;k++)tube(bundle,hemp,[0,-.041-.014*k,0],[.089,.016,.052]);
 line(bundle,hemp,[[.01,-.041,.041],[.045,-.14,.065],[.06,-.215,.078],[.032,-.28,.08]],.009);
 const rope=tube(body,hemp,[0,0,0],[.012,1,.012]);
 rope.name='rope';
 const up=v(0,1,0),a=v(0,0,0),b=v(0,0,0);
 for(const [, ,foot] of legs)foot.name='shoe';
 return (t,work)=>{
   const effort=work?.5-.5*Math.cos(t*3.1):.05;
   const tilt=.045+effort*.167;
   // Offset the pelvis pivot by the rest hip depth before pitching.
   body.position.set(0,.916-.005*Math.sin(tilt),.005*(Math.cos(tilt)-1));
   body.rotation.set(tilt,0,0);
   head.rotation.set(.21-.06*effort,-.1+.069*Math.sin(t*1.7),0);
   for(let i=0;i<2;i++){
     const s=i?1:-1;
     const [shoulder,elbow]=arms[i],[hip,knee,foot]=legs[i];
     const stride=i?-.18:.18;
     // Parent's pitch is countered at the hip so the feet remain planted.
     hip.rotation.set(-tilt-stride-.16,0,s*.086);
     knee.rotation.x=.32;
     foot.quaternion.copy(hip.quaternion).premultiply(body.quaternion).multiply(knee.quaternion).invert();
     shoulder.rotation.set(-.61-.61*effort-.06*s,0,s*.04);
     elbow.rotation.set(-1.18+.85*effort,0,-s*.15);
   }
   body.updateWorldMatrix(true,true);
   bundle.quaternion.copy(hands[1].getWorldQuaternion(new T.Quaternion())).invert();
   bundle.rotateX(.07*Math.sin(3.1*t-.8));
   body.worldToLocal(hands[0].localToWorld(a.set(0,-.046,.012)));
   body.worldToLocal(hands[1].localToWorld(b.set(0,-.046,.012)));
   rope.position.lerpVectors(a,b,.5);rope.scale.y=a.distanceTo(b);
   rope.quaternion.setFromUnitVectors(up,b.sub(a).normalize());
 };
}
export function buildHumanDraft(def){
 const cfg=specs[def.id];
 if(!cfg)throw new TypeError('Unknown human draft ID: '+def.id);
 const p={
  top:finish(cfg.top),low:finish(cfg.lower),trim:finish(cfg.trim,.69),skin:finish(cfg.skin),
  dark:finish(0x223039),metal:finish(0x88a0a3,.38,.1),glass:finish(0x64bdc0,.31,.12),paper:finish(0xd2ddd7)
 };
 const root=new T.Group();root.name=def.id+' anonymous procedural silhouette';
 const body=group(root,0,.918,0),h=group(body,0,.542,0);
 const broad=cfg.style==='captain'?1.06:cfg.style==='science'?.99:cfg.style==='legend'?.91:1;
 const topRings=[[.155,.129,.112],[.222,.143,.129],[.29,.157,.137],[.351,.174,.129],[.4,.174,.111],[.439,.145,.10],[.465,.066,.061],[.479,.058,.047]].map(([y,w,d])=>[y,w*broad,d]);
 if(cfg.style==='citizen'){
   garment(body,p.top,[[-.468,.01,.011],[-.465,.181,.137],[-.425,.185,.147],[-.357,.184,.151],[-.251,.18,.149],[-.123,.166,.137],[-.011,.151,.126],[.09,.147,.125],...topRings],2.6,{folds:.032});
 }else{
   const bottom=[[-.075,.012,.016],[-.064,.093,.079],[-.032,.132,.109],[.008,.143,.12],[.055,.139,.117],[.101,.133,.113]];
   const mono=cfg.style==='crew'||cfg.style==='legend'||cfg.water;
   garment(body,mono?p.top:[p.low,p.top],[...bottom,...topRings],.89,{split:4,folds:cfg.water?.007:.018});
 }
 tube(body,p.skin,[0,.473,.003],[.055,.112,.059]);
 ball(h,p.skin,[0,.012,.002],[.099,.126,.089]); // featureless: no eyes, mouth or nose
 const arms=[], legs=[], hands=[], cloth=[];
 for(const s of [-1,1]){
   const shoulder=group(body,s*.170,.378,0), elbow=group(shoulder,0,-.275,0),hand=group(elbow,0,-.228,0);
   cloth.push(clothTube(body,p.top,cfg.water?.007:.028,shoulder,elbow,hand,.063,.88,false));
   if(cfg.style==='sail'){
     ball(shoulder,p.top,[0,-.02,0],[.067,.073,.062]);
     tube(hand,p.top,[0,.034,0],[.047,.059,.042]);
     tube(hand,p.low,[0,.012,0],[.047,.012,.042]);
     for(let j=0;j<4;j++)ball(hand,p.skin,[s*(j-1.5)*.016,-.053,.016],[.011,.022,.021]);
   }
   const glove=cfg.water?p.low:p.skin;
   ball(hand,glove,[0,-.028,0],[.032,.054,.027]);
   ball(hand,glove,[-s*.023,-.022,.016],[.012,.032,.016]);
   tube(hand,cfg.water?p.dark:p.top,[0,-.003,0],[.032,.048,.029]);
   if(['science','sail','captain','crew','deck','fisher'].includes(cfg.style))
     tube(hand,cfg.style==='captain'||cfg.style==='deck'?p.trim:p.low,[0,-.013,0],[.034,.026,.029]);
   arms.push([shoulder,elbow]);hands.push(hand);
   if(cfg.style!=='legend'){
     const hip=group(body,s*.087,0,-.005),k=group(hip,0,-.403,0),foot=group(k,0,-.384,.005);
     cloth.push(clothTube(body,p.low,cfg.water?.007:.032,hip,k,foot,.073,.91,true,cfg.style==='sail'));
     footwear(foot,p,cfg);
     if(cfg.water)wedge(foot,p.trim,[[-.041,0],[.041,0],[.076,.26],[-.072,.25]],[0,-.055,.1],Math.PI*.5);
     legs.push([hip,k,foot]);
   }
 }
 let tail=[];
 if(cfg.style==='legend'){
   let parent=body,y=-.022;
   for(const stride of [.37,.32,.27]){
     parent=group(parent,0,y,0);
     y=-stride+.046;tail.push(parent);
   }
   const f=group(parent,0,y,0);tail.push(f);
   cloth.push(mythTail(body,p.low,tail));
   for(const s of [-1,1]){
     wedge(f,p.trim,[[0,.036],[s*.079,-.011],[s*.16,-.063],[s*.23,-.194],[s*.18,-.179],[s*.108,-.167],[s*.045,-.122],[0,-.073]],[0,0,-.013]);
     for(let j=0;j<4;j++){
       const a=(j+1)/4;
       line(f,p.low,[[s*.015,-.025,-.015],[s*.061*a,-.058,-.016],[s*.108*a,-.095-.019*j,-.015],[s*.181*a,-.131-.014*j,-.015]],.003);
     }
   }
 }
 apparel(body,h,p,cfg);held(hands[1],hands[0],p,1,cfg);
 const heave=cfg.pose==='heave'?ropeWork(body,hands,arms,legs,h):null;
 const pose=(t,act='idle')=>{
   const work=act!=='idle'&&act!=='stand';
   const w=Math.sin(t*3.1),f=Math.sin(t*1.8), breathe=Math.sin(t*2.1);
   body.rotation.set(0,.025*f,.017*w);body.position.y=.918+.008*breathe;h.rotation.set(.018*breathe,.07*f,0);
   for(let i=0;i<2;i++){
     const s=i===0?-1:1,[a,e]=arms[i];
     a.rotation.set(-.045+.03*w,0,s*(.095+.021*f));e.rotation.set(-.11-.034*f,0,0);
     if(legs[i]){
       const [hip,k,foot]=legs[i];hip.rotation.set(.018*breathe,0,s*.014);k.rotation.set(.015,0,0);foot.rotation.set(0,0,0);
     }
   }
   tail.forEach((o,i)=>o.rotation.set(.12*Math.sin(t*2.6-i*.55),.12*Math.sin(t*2-i*.55),.05*f));
   if(heave)return heave(t,work);
   if(!work)return;
   if(cfg.water){
     body.rotation.x=cfg.style==='legend'?.94:1.42;body.position.y=.884+.04*breathe;
     h.rotation.x=cfg.style==='legend'?-.24:-.43;
     if(cfg.style==='legend'){
       arms[0][0].rotation.x=-1.58+.14*w;arms[1][0].rotation.x=-1.58-.14*w;
       tail.forEach((o,i)=>o.rotation.x=.39*Math.sin(t*2.8-i*.66));
     }else{
       for(let i=0;i<2;i++){
         const s=i===0?-1:1,[hip,k,foot]=legs[i];
         hip.rotation.x=s*.23*w;k.rotation.x=.29+s*.14*f;foot.rotation.x=.94+s*.10*f;
         arms[i][0].rotation.x=cfg.pose==='survey'?-1.70:-2.08+s*.24*w;
         arms[i][1].rotation.x=cfg.pose==='survey'?-.43:-.35;
       }
     }
     return;
   }
   if(cfg.pose==='clipboard'||cfg.pose==='panel'){
     body.rotation.x=.16;h.rotation.x=.19;arms[1][0].rotation.x=-.55;arms[1][1].rotation.x=-1.02;
     arms[0][0].rotation.x=-.48+.16*w;arms[0][1].rotation.x=-.71;
   }else if(cfg.pose==='spyglass'){
     body.rotation.y=.22*f;arms[1][0].rotation.set(-1.20,0,.22);arms[1][1].rotation.x=-1.02;h.rotation.y=.14*f;
   }else if(cfg.pose==='basket'||cfg.pose==='jar'){
     body.rotation.x=.19+.05*w;arms[1][0].rotation.x=-.55;arms[1][1].rotation.x=-.7;
     arms[0][0].rotation.x=-.6+.15*w;arms[0][1].rotation.x=-.64;legs[0][0].rotation.x=-.21;legs[0][1].rotation.x=.27;
   }else if(cfg.pose==='lookout'){
     body.rotation.y=.27*f;h.rotation.y=.25*f;arms[1][0].rotation.set(-.93,0,.33);arms[1][1].rotation.x=-1.23;
   }
 };
 const update=(t,act)=>{pose(t,act);body.updateWorldMatrix(true,true);cloth.forEach(deform=>deform(t));};
 update(0,'idle');
 return {group:root,update};
}
