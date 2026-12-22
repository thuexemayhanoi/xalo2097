import * as T from 'three';

// Original silhouette proxies; not plans, operating diagrams, engineering or exact scans.
const V=(x,y,z)=>new T.Vector3(x,y,z);
const mat=(color,roughness=.78,metalness=.1)=>new T.MeshStandardMaterial({color,roughness,metalness});
const baseM={iron:mat('#4d6163',.76,.35),rust:mat('#6f3b2a'),dark:mat('#263237'),gold:mat('#ba8a4e',.68,.34),glass:mat('#466971',.36,.25),bone:mat('#cfc8ad'),wood:mat('#74503a'),sail:mat('#d5c5a0',.97),bronze:mat('#54715d',.88,.34),red:mat('#a34639'),white:mat('#ded5c0')};
const sphere=new T.SphereGeometry(1,15,10);
const mesh=(g,geo,m,x=0,y=0,z=0)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;g.add(o);return o;};
const box=(g,m,x,y,z,sx,sy,sz)=>mesh(g,new T.BoxGeometry(sx,sy,sz),m,x,y,z);
const ell=(g,m,x,y,z,sx,sy,sz)=>{const o=mesh(g,sphere,m,x,y,z);o.scale.set(sx,sy,sz);return o;};
const tor=(g,m,x,y,z,r,s)=>mesh(g,new T.TorusGeometry(r,s,7,21),m,x,y,z);
function tube(g,m,[x,y,z],[X,Y,Z],r,tip=r){
 const a=V(x,y,z),b=V(X,Y,Z),d=b.clone().sub(a),c=a.clone().add(b).multiplyScalar(.5);
 if(d.length()<1e-4)return;
 const o=mesh(g,new T.CylinderGeometry(tip,r,d.length(),10),m,c.x,c.y,c.z);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o;
}
function curve(g,m,p,r=.02){return mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(p.map(v=>V(...v))),18,r,6,false),m);}
function hull(g,d,m){
 const src=d.sections;
 const points=d.finish?new T.CatmullRomCurve3(src.map(([z,w,h])=>V(z,w,h))).getPoints(44).map(p=>[p.x,Math.max(.011,p.y),p.z]):src;
 const span=d.beam, dep=d.draft, n=d.finish?28:14, v=[],ix=[],edge=[], RGB=[];
 const top=m.color.clone(), underside=new T.Color(d.finish?.keel??d.color), deckTint=new T.Color(d.finish?.deck??d.color);
 if(d.finish)m.vertexColors=true,m.color.set('#ffffff');
 points.forEach(([z,w,h])=>{for(let k=0;k<=n;k++){const a=Math.PI*k/n;v.push(Math.cos(a)*w*span,h-dep*Math.sin(a)*(.42+.58*w),z);
  if(d.finish){
   const t=Math.sin(a), c=(t>.49?underside:top).clone().multiplyScalar(.9+.12*Math.sin(z*6.2+k*.73)**2); RGB.push(c.r,c.g,c.b);
  }}edge.push([z,w*span,h]);});
 for(let j=0;j<points.length-1;j++)for(let k=0;k<n;k++){const a=j*(n+1)+k,b=a+n+1;ix.push(a,b,a+1,a+1,b,b+1);}
 if(d.finish){
  const v0=v.length/3;
  for(const [z,x,h] of edge){v.push(x,h+.001,z,-x,h+.001,z);RGB.push(deckTint.r,deckTint.g,deckTint.b,deckTint.r,deckTint.g,deckTint.b);}
  for(let j=0;j<edge.length-1;j++){const a=v0+j*2;ix.push(a,a+2,a+1,a+1,a+2,a+3);}
 }else for(let j=0;j<points.length-1;j++){const a=j*(n+1),b=a+n+1;ix.push(a,a+n,b,b,a+n,b+n);}
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setIndex(ix);if(d.finish)geo.setAttribute('color',new T.Float32BufferAttribute(RGB,3));geo.computeVertexNormals();
 const side=mesh(g,geo,m);side.material.side=T.DoubleSide;
 for(const t of [-1,1]){
  curve(g,baseM.wood,edge.map(([z,w,h])=>[t*w,h+.005,z]),d.finish?.007:.018);
  if(d.trim)curve(g,d.trim==='red'?baseM.red:baseM.gold,edge.map(([z,w,h])=>[t*w*.98,h-.09,z]),.026);
 }
 return edge;
}
function mast(g,z,y,w,design='square',sails=1,soft=false){
 tube(g,baseM.wood,[0,.04,z],[0,y,z],.034,.015);
 for(const end of [-1,1])tube(g,baseM.dark,[0,y*.84,z],[end*.45,.08,z-.35],.008);
 if(!sails)return;
 if(design==='lug'){
  const p=[[0,y*.22,z+.04],[-w*.67,y*.58,z-.07],[-w*.43,y*.92,z], [w*.68,y*.96,z], [w*.5,y*.42,z+.03]];
  sail(g,p,soft);tube(g,baseM.wood,p[2],p[3],.016);return;
 }
 if(design==='lateen'){
  const p=[[-w*.80,y*.35,z],[w*.53,y*.93,z],[w*.40,y*.24,z+.06]];sail(g,p,soft);tube(g,baseM.wood,p[0],p[1],.016);return;
 }
 for(let i=0;i<sails;i++){
  const top=y*(.92-i*.25),bot=top-y*.19, ww=w*(.59+i*.10);
  sail(g,[[-ww,top,z],[ww,top,z],[ww*.82,bot,z+.16],[0,bot-.045,z+.23],[-ww*.82,bot,z+.16]],soft);
  tube(g,baseM.wood,[-ww-.02,top,z],[ww+.02,top,z],.014);
 }
}
function sail(g,p,soft=false){
 const pos=p.flat(),m=baseM.sail; m.side=T.DoubleSide;
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));let a=[];
 if(soft){
  const pp=p.map(v=>V(...v)),center=pp.reduce((x,y)=>x.add(y),V(0,0,0)).multiplyScalar(1/pp.length);center.z+=.045;
  const positions=center.toArray(),rings=5,seg=pp.length*6;
  for(let r=1;r<=rings;r++)for(let k=0;k<seg;k++){
    const si=Math.floor(k/6),st=(k%6)/6,u=r/rings;
    const point=pp[si].clone().lerp(pp[(si+1)%pp.length],st);
    const q=center.clone().lerp(point,u);q.z+=.087*Math.sin(Math.PI*u);
    positions.push(q.x,q.y,q.z);
  }
  for(let k=0;k<seg;k++)a.push(0,1+k,1+(k+1)%seg);
  for(let r=0;r<rings-1;r++)for(let k=0;k<seg;k++){const j=1+r*seg+k,n=1+r*seg+(k+1)%seg;a.push(j,j+seg,n,n,j+seg,n+seg);}
  geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 }else for(let i=1;i<p.length-1;i++)a.push(0,i,i+1);
 geo.setIndex(a);geo.computeVertexNormals();
 mesh(g,geo,m);
 for(let i=0;i<p.length;i++)tube(g,baseM.wood,p[i],p[(i+1)%p.length],.008);
}
function detailRails(g,o,zs,ze,h,w,color,steps=13){
 const x=w*.5, step=(ze-zs)/steps;
 for(const s of [-1,1]){
   tube(g,color,[s*x,h+.052,zs],[s*x,h+.052,ze],.0045);
   tube(g,color,[s*x,h+.027,zs],[s*x,h+.027,ze],.0034);
   for(let i=0;i<=steps;i++)tube(g,color,[s*x,h,zs+i*step],[s*x,h+.053,zs+i*step],.0041);
 }
}
function shipFinish(g,d,edge){
 const o=d.shape,c=baseM, f=o.finish;
 if(!f)return;
 // Visible personal-transport details only. No firing, targeting or operational assemblies.
 for(const [zs,ze,h,w,ink,bays] of f.rails??[])detailRails(g,o,zs,ze,h,w,c[ink],bays);
 if(f.hatch)for(const [z,y,w,l] of f.hatch){
   box(g,c.dark,0,y+.018,z,w,.033,l);
   box(g,c.wood,0,y+.037,z,w*.93,.009,l*.92);
   for(const s of [-1,1])box(g,c.white,s*w*.3,y+.042,z,.009,.005,l*.91);
 }
 if(f.stays)for(const [z,y,zBow,zAft,l] of f.stays){
   tube(g,c.dark,[0,y,z],[0,l,zBow],.003);
   tube(g,c.dark,[0,y,z],[0,l,zAft],.004);
   for(const s of [-1,1])tube(g,c.dark,[0,y*.87,z],[s*o.beam*.77,l,z-.24],.004);
 }
 if(f.hullDots)for(const s of [-1,1])for(let i=0;i<f.hullDots;i++){
   const z=-1.38+i*2.78/(f.hullDots-1);
   let k=edge.findIndex(e=>e[0]>=z); if(k<1)k=1;
   const p=edge[k-1],q=edge[k],t=(z-p[0])/(q[0]-p[0]),x=p[1]+t*(q[1]-p[1]),h=p[2]+t*(q[2]-p[2]);
   const hDot=h-.068;
   const dot=ell(g,c.glass,s*x*.956,hDot,z,.013,.017,.014);
   dot.rotation.y=s*.08;
 }
 if(d.id==='PT001'){
   for(const s of [-1,1]){
    box(g,c.white,s*.181,.34,.22,.023,.053,.615);
    for(const z of [-1.135,-.87,-.61,-.35,-.09,.17,.43,.68]){
      const b=ell(g,c.bone,s*.212,.39,z,.046,.027,.111);b.rotation.x=.06;
      for(const zz of [z-.066,z+.066])tube(g,c.iron,[s*.196,.345,zz],[s*.212,.423,zz],.008);
    }
   }
   for(const z of [-1.56,1.49])for(const s of [-1,1])ell(g,c.dark,s*.058,.145,z,.024,.03,.028);
 }else if(d.id==='PT002'){
   // Spare timber strips and a manually visible wheel stand, rather than flat block-only decks.
   for(let i=-4;i<=4;i++)tube(g,c.wood,[i*.067,.098,-.39],[i*.067,.098,.25],.008);
   const wheel=tor(g,c.wood,0,.258,-1.245,.073,.012);
   for(const [x,y] of [[-.07,.258],[.07,.258],[0,.321],[0,.192]])tube(g,c.wood,[0,.258,-1.245],[x,y,-1.245],.006);
   tube(g,c.wood,[0,.124,-1.245],[0,.258,-1.245],.02);
 }else if(d.id==='PT003'){
   // Better bridge silhouette and paint contrast, retaining only a blank historical vessel exterior.
   box(g,c.iron,0,.565,.655,.292,.019,.32);
   for(let i=-3;i<=3;i++)box(g,c.glass,i*.037,.44,.887,.019,.032,.011);
   for(const s of [-1,1])box(g,c.iron,s*.128,.36,.899,.038,.020,.074);
 }else if(d.id==='PT004'){
   const panel=box(g,c.wood,0,.58,-1.77,.47,.67,.07);
   panel.rotation.x=-.08;
   for(const s of [-1,1]){
     for(const x of [.04,.125,.205])for(const y of [.39,.49,.61,.72]){
       const ornament=ell(g,c.gold,s*x,y,-1.821,.014,.031,.014);ornament.rotation.z=s*.24;
     }
     curve(g,c.gold,[[s*.225,.29,-1.811],[s*.23,.49,-1.812],[s*.215,.78,-1.805],[s*.19,.875,-1.795]],.012);
     for(const y of [.345,.545,.761,.877])tube(g,c.gold,[s*.222,y,-1.807],[0,y+.028,-1.831],.008);
   }
   const shield=ell(g,c.red,0,.69,-1.834,.055,.068,.018);
   tor(g,c.gold,0,.69,-1.853,.039,.009);
 }else if(d.id==='PT007'){
   for(const s of [-1,1]){
     for(const z of [-.44,.23,.63])box(g,c.white,s*.32,.38,z,.028,.034,.12);
     tube(g,c.gold,[s*.35,.25,-.73],[s*.35,.25,.59],.011);
   }
   for(const z of [-1.2,.48,.98])for(const x of [-.12,.12])ell(g,c.wood,x,.14,z,.021,.034,.019);
 }else if(d.id==='PT008'){
   for(const s of [-1,1]){
    box(g,c.red,s*.292,.065,-.263,.012,.032,3.09);
    box(g,c.bone,s*.291,.436,-.25,.014,.022,2.48);
    box(g,c.iron,s*.25,.43,-.93,.016,.041,.57);
   }
   for(let i=-4;i<=4;i++)box(g,c.glass,i*.045,.673,1.049,.021,.041,.012);
   for(const z of [-1.54,1.38])for(const s of [-1,1])ell(g,c.dark,s*.083,.146,z,.030,.032,.034);
 }else if(d.id==='PT009'){
   const z=-1.50;
   for(const x of [-.075,.075]){
     tor(g,c.wood,x,.33,z,.051,.008);
     tube(g,c.wood,[x,.21,z],[x,.326,z],.012);
     for(const a of [0,Math.PI/3,2*Math.PI/3,Math.PI,4*Math.PI/3,5*Math.PI/3])
       tube(g,c.wood,[x,.33,z],[x+.044*Math.cos(a),.33+.044*Math.sin(a),z],.005);
   }
   for(const s of [-1,1])curve(g,c.iron,[[s*.099,.26,1.69],[s*.235,.131,1.45],[s*.307,.075,1.15]],.014);
 }else if(d.id==='PT010'){
   for(const s of [-1,1]){
    tube(g,c.iron,[s*.24,.825,-1.59],[s*.24,.825,-1.11],.006);
    tube(g,c.dark,[s*.25,.149,-1.04],[s*.25,.162,1.49],.005);
    for(const z of [-.91,-.30,.31,.93]){
     tube(g,c.gold,[s*.26,.054,z],[s*.26,.217,z],.013);
     ell(g,c.wood,s*.26,.22,z,.027,.016,.026);
    }
   }
   for(let i=-3;i<=3;i++)box(g,c.glass,i*.042,.664,-1.098,.029,.037,.012);
 }else if(d.id==='PT014'){
   for(const s of [-1,1]){
     box(g,c.white,s*.312,.14,-1.24,.022,.175,.75);
     for(const z of [-1.54,-1.22,-.91,-.33]){
       tube(g,c.iron,[s*.33,.087,z],[s*.33,.21,z],.010);
       ell(g,c.gold,s*.333,.218,z,.015,.010,.016);
     }
     for(const z of [-.93,-.67])box(g,c.bone,s*.13,.137,z,.15,.12,.175);
     for(const z of [.17,.40,.63])box(g,c.glass,s*.269,.405,z,.010,.046,.06);
   }
   box(g,c.blue??c.iron,0,.607,.71,.41,.022,.49);
   for(let i=-3;i<=3;i++)box(g,c.glass,i*.052,.483,1.024,.032,.041,.012);
   tube(g,c.iron,[0,.873,.67],[0,.873,.49],.021);
   ell(g,c.white,0,.660,.63,.062,.042,.049);
 }else if(d.id==='PT026'){
   const paint=mat('#899599',.84,.18);
   for(const sign of [-1,1]){
     box(g,paint,sign*.205,.337,.613,.035,.035,.57);
     box(g,c.iron,sign*.170,.549,.524,.028,.030,.37);
     for(const z of [-1.64,-1.25,-.89])box(g,c.bone,sign*.238,.087,z,.027,.020,.13);
   }
   box(g,paint,0,.811,.338,.245,.023,.245);
   for(let i=-3;i<=3;i++)box(g,c.glass,i*.032,.49,.703,.024,.042,.014);
   for(const z of [-.87,-1.37])tube(g,c.iron,[0,.045,z],[0,.075,z],.056,.043);
 }else if(d.id==='PT005'){
   const wheel=tor(g,c.wood,0,.256,-1.27,.085,.009);
   tube(g,c.wood,[0,.105,-1.27],[0,.255,-1.27],.017);
   for(let i=0;i<6;i++){const a=i*Math.PI/3;tube(g,c.wood,[0,.256,-1.27],[.080*Math.cos(a),.256+.080*Math.sin(a),-1.27],.004);}
   for(const s of [-1,1])tube(g,c.dark,[s*.19,.13,-.88],[0,1.081,-.52],.004);
 }
}

// Exterior of a representative two-masted brig. All dimensions are for staging.
function periodBrig(g,d){
 const c=baseM,updates=[];
 const o={...d.shape,sections:[[-1.78,.51,.214],[-1.57,.74,.174],[-1.15,.9,.11],[-.6,.98,.069],
   [0,1,.059],[.73,.96,.085],[1.22,.75,.13],[1.59,.35,.18],[1.77,.018,.241]],
   finish:{deck:'#ad744a',keel:'#653729'},trim:null};
 const edge=hull(g,o,mat('#49302a'));
 const oak=mat('#91552c'),pine=mat('#bc874b'),rope=mat('#392924');
 for(const s of [-1,1]){
   for(const [off,color] of [[.012,pine],[.066,c.dark],[.092,c.gold],[.124,oak],[.151,c.dark]]){
     curve(g,color,edge.map(([z,w,h])=>{
       const depth=o.draft*(.42+.58*w/o.beam);
       return [s*w*Math.sqrt(Math.max(.01,1-(off/depth)**2)),h-off,z];
     }),off===.066?.021:.009);
   }
   for(let i=1;i<edge.length-1;i+=2){
     const [z,w,h]=edge[i];
     tube(g,oak,[s*w,h,z],[s*w,h+.077,z],.009);
   }
   curve(g,pine,edge.map(([z,w,h])=>[s*w,h+.077,z]),.012);
 }
 // Close the curved transom below the windows.
 const transom=new T.Shape();
 transom.moveTo(-.193,.214);
 for(let j=0;j<=32;j++){
   const a=j*Math.PI/32;
   transom.lineTo(-.194*Math.cos(a),.214-.208*Math.sin(a));
 }
 transom.closePath();
 const planks=mat('#6f4428');planks.side=T.DoubleSide;
 mesh(g,new T.ShapeGeometry(transom),planks,0,0,-1.779);
 box(g,oak,0,.157,-1.778,.372,.111,.017);
 box(g,oak,0,.187,-1.28,.47,.132,.56);
 box(g,pine,0,.263,-1.28,.49,.022,.59);
 for(let j=-2;j<=2;j++){
   box(g,c.gold,j*.075,.197,-1.796,.063,.077,.019);
   box(g,c.glass,j*.075,.197,-1.81,.049,.061,.015);
 }
 for(const z of [-.13,1.19]){
   box(g,oak,0,z<0?.095:.164,z,.32,.081,.27);
   for(let i=-3;i<=3;i++)box(g,c.dark,i*.04,z<0?.14:.21,z,.022,.008,.22);
 }
 tube(g,oak,[0,.195,1.53],[0,.61,2.31],.036,.013);
 tube(g,rope,[0,.55,2.21],[0,.06,1.64],.006);
 // A set of continuously curved cloth panels with fixed top edges.
 function canvas(top,z,width,height,phase){
   const geo=new T.PlaneGeometry(1,1,36,16),p=geo.attributes.position,colors=[];
   const textile=mat('#ffffff',.92,0);
   textile.side=T.DoubleSide;textile.vertexColors=true;
   for(let j=0;j<p.count;j++){
     const col=j%37,row=Math.floor(j/37);
     const tint=new T.Color('#d1bd8c').multiplyScalar((col%6===0||row===16?.69:1)*(.92+.05*Math.cos(col*2.1)));
     colors.push(...tint.toArray());
   }
   geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
   mesh(g,geo,textile).name='square-sail';
   const update=t=>{
     for(let j=0;j<p.count;j++){
       const u=(j%37)/18-1,v=Math.floor(j/37)/16;
       const belly=(1-u*u)*Math.sin(v*2.68);
       const flap=v*v*Math.sin(8*u-3.7*t+phase);
       const depth=.044+.073*v+belly*(.162+.027*Math.sin(3.7*t+phase))+.018*flap;
       p.setXYZ(j,width*u*(1+.053*v),top-v*height+.037*u*u*v+.011*flap,z+depth);
     }
     p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();geo.computeBoundingBox();
   };
   update(0);updates.push(update);
 }
 for(const [i,[z]] of o.masts.entries()){
   const h=i?1.78:1.97,w=i?.577:.659;
   tube(g,oak,[0,.035,z],[0,h,z],.041,.013).name='mast';
   tube(g,pine,[-.115,.63*h,z],[.115,.63*h,z],.023);
   for(const s of [-1,1]){
     for(let j=0;j<4;j++){
       tube(g,rope,[s*.31,.109,z-.39+.11*j],[s*.035,.645*h,z],.0046);
     }
     for(let j=1;j<=13;j++){
       const a=j/15,x=s*(.31-.275*a),y=.109+(.645*h-.109)*a;
       tube(g,rope,[x,y,z-.39*(1-a)],[x,y,z-.06*(1-a)],.0035);
     }
     tube(g,rope,[0,h*.93,z],[s*.28,.14,z-.68],.005);
   }
   for(let j=0;j<3;j++){
     const width=w*(1-j*.19),top=h*(.47+.223*j);
     tube(g,oak,[-width-.04,top,z+.036],[width+.04,top,z+.036],.016);
     canvas(top,z,width,h*.192,i+j*1.67);
   }
 }
 tube(g,rope,[0,1.97,-.56],[0,1.78,.6],.005);
 tube(g,rope,[0,1.78,.6],[0,.61,2.31],.006);
 // Jib is a separate triangular silhouette ahead of the square canvas.
 const jib=new T.PlaneGeometry(1,1,16,24),cloth=jib.attributes.position;
 const linen=mat('#ffffff',.93,0);linen.side=T.DoubleSide;linen.vertexColors=true;
 const dye=[];
 for(let i=0;i<cloth.count;i++){
   const col=i%17,row=Math.floor(i/17);
   const shade=(col%4===0||row===24?.65:1)*(.86+.1*Math.cos(.66*col+.08*row));
   dye.push(...new T.Color('#cdb083').multiplyScalar(shade).toArray());
 }
 jib.setAttribute('color',new T.Float32BufferAttribute(dye,3));
 mesh(g,jib,linen).name='jib';
 const corners=[0,1.545,.95],clew=[0,.428,1.02],tack=[0,.657,2.244];
 for(const side of [-1,1])tube(g,rope,clew,[side*.269,.18,.76],.004);
 tube(g,rope,corners,[0,1.78,.6],.006);
 tube(g,rope,tack,[0,.61,2.31],.007);
 const fillJib=t=>{
   for(let i=0;i<cloth.count;i++){
     const u=(i%17)/16,v=Math.floor(i/17)/24;
     const pt=V(...corners).lerp(V(...tack).lerp(V(...clew),u),v);
     pt.x+=v*Math.sin(Math.PI*u)*(.194+.032*Math.sin(3.7*t+v)+.013*Math.sin(18*u+t));
     cloth.setXYZ(i,...pt.toArray());
   }
   cloth.needsUpdate=true;jib.computeVertexNormals();jib.computeBoundingSphere();jib.computeBoundingBox();
 };
 fillJib(0);updates.push(fillJib);
 return t=>updates.forEach(f=>f(t));
}
function vessel(g,d){
 const o=d.shape,c=baseM;
 const edge=hull(g,o,mat(o.color??'#3d4a4d'));
 if(o.kind==='sail'){
  for(const [z,h,w,n,style] of o.masts)mast(g,z,h,w,style,n,o.finish?.softSail);
  for(const [z,h,w,l] of o.castles??[])box(g,c.wood,0,h/2,z,w,h,l);
  const z=-1.38;
  if(o.gallery)for(let i=0;i<o.gallery;i++)for(const x of [-.34,-.18,0,.18,.34])
    box(g,c.gold,x,.23+i*.115,z-.15-.03*i,.075,.069,.035);
  if(o.beak)tube(g,c.wood,[0,.20,1.53],[0,.56,2.25],.04,.018);
  if(o.oars)for(let j=0;j<o.oars;j++)for(const s of [-1,1]){
   const z=-1.27+j*2.40/Math.max(o.oars-1,1);
   tube(g,c.wood,[s*.16,.07,z],[s*.78,-.19,z-.28],.014);
   const b=box(g,c.wood,s*.82,-.20,z-.31,.20,.04,.085);b.rotation.y=s*.45;
  }
  shipFinish(g,d,edge);
  if(o.finish&&['PT019','PT020','PT021'].includes(d.id))historicOaredTrim(g,d);
  return;
 }
 for(const [z,y,w,h,l,color] of o.blocks??[])box(g,c[color]??c.white,0,y+h/2,z,w,h,l);
 for(const [z,y,rows,num,w,l] of o.windows??[])for(let a=0;a<rows;a++)for(let j=0;j<num;j++)for(const s of [-1,1]){
  const zz=z-l/2+l*(j+.5)/num;
  box(g,c.glass,s*(w/2+.012),y+a*.104,zz,.029,.058,Math.min(.07,l/num*.57));
 }
 for(const [z,y,h,rad,color] of o.funnels??[]){
  tube(g,c[color]??c.gold,[0,y,z],[0,y+h,z-.06],rad,rad*.95);
  tube(g,c.dark,[0,y+h-.044,z-.06],[0,y+h+.018,z-.066],rad*.98);
 }
 for(const [z,y,h] of o.masts??[]){
  tube(g,c.iron,[0,y,z],[0,h,z],.027,.010);
  tube(g,c.iron,[-.16,h*.79,z],[.16,h*.79,z],.014);
 }
 for(const [z,y,l,w] of o.hatches??[]){
  box(g,c.dark,0,y,z,w,.10,l);box(g,c.iron,0,y+.058,z,w*.89,.027,l*.87);
 }
 for(const [z,y,n] of o.boats??[])for(let j=0;j<n;j++)for(const s of [-1,1]){
  const zz=z+j*.31,x=o.finish?.tenderX??.37;ell(g,c.white,s*x,y,zz,o.finish?.054:.07,o.finish?.038:.047,o.finish?.11:.14);
  tube(g,c.iron,[s*x,y+.12,zz],[s*x,y-.06,zz],.010);
 }
 if(o.aFrame)for(const s of [-1,1])tube(g,c.gold,[s*.42,.10,-1.37],[s*.14,.87,-1.63],.048,.031);
 if(o.aFrame)tube(g,c.gold,[-.14,.87,-1.63],[.14,.87,-1.63],.042);
 if(o.sidewheels)for(const side of [-1,1]){
   // Covered side-wheel silhouettes only, with no moving parts.
   const cover=mesh(g,new T.CylinderGeometry(.29,.29,.16,20,1,false,0,Math.PI),c.white,side*.54,.09,-.10);
   cover.rotation.z=Math.PI/2;
   const lip=tor(g,c.gold,side*.628,.088,-.10,.245,.025);lip.rotation.y=Math.PI/2;
   tube(g,c.dark,[side*.627,.086,-.39],[side*.627,.086,.19],.036);
 }
 if(o.flatDeck){
  for(const s of [-1,1])box(g,c.white,s*.18,.063,-1.35,.025,.007,.73);
  box(g,c.white,0,.064,-1.10,.36,.008,.026);box(g,c.white,0,.064,-1.55,.36,.008,.026);
 }
 shipFinish(g,d,edge);
}
function divers(g,a){
 const c=baseM,heavy=a==='ads';
 const suit=heavy?c.bone:c.dark;
 ell(g,suit,0,.43,0,heavy?.34:.29,.45,.22);
 ell(g,c.dark,0,1.07,.015,heavy?.28:.18,heavy?.27:.19,heavy?.31:.19);
 ell(g,c.glass,0,1.10,.25,heavy?.20:.15,heavy?.14:.086,.07);
 if(heavy)for(const s of [-1,1]){
   curve(g,c.gold,[[s*.26,.72,0],[s*.44,.43,.02],[s*.49,.19,.18]],.115);
   ell(g,c.iron,s*.25,-.13,.02,.142,.43,.15);ell(g,c.dark,s*.25,-.49,.16,.15,.106,.25);
 }else for(const s of [-1,1]){
   tube(g,suit,[s*.22,.64,0],[s*.41,.14,.22],.085,.067);
   tube(g,suit,[s*.14,.22,0],[s*.24,-.44,-.05],.103,.074);
   const fl=ell(g,c.gold,s*.24,-.51,.14,.117,.05,.26);fl.rotation.x=.22;
   tube(g,c.gold,[s*.11,.17,-.24],[s*.11,.65,-.24],.094);
   curve(g,c.dark,[[s*.11,.65,-.24],[s*.27,.87,-.14],[s*.14,1.0,.13]],.021);
 }
}
function encrustedFragments(g){
 // Deliberately approximate suspended set of weathered fragments, not exact face scans or a restored mechanism.
 const patina=mat('#ffffff',.96,.38);patina.vertexColors=true;
 const hue=[0x465f44,0x778363,0x42695b,0x846144,0x9a967e,0x41503e].map(x=>new T.Color(x));
 const tones=hue.map(c=>mat(c,.96,.3)), dims=[[-.40,.10,.08,.63],[.43,-.32,.18,.37],[.33,.57,.02,.28],[-.54,-.58,.16,.15]];
 const f=(i)=>Math.abs(Math.sin(i*23.831+4.95)*345.324)%1;
 for(let z=0;z<dims.length;z++){
  const [x,y,t,r]=dims[z],sh=new T.Shape(),n=34;
  for(let j=0;j<n;j++){
   const a=j*Math.PI*2/n,d=r*(.71+.15*f(j*7+z)+.14*Math.sin(a*3+z)+.045*Math.sin(a*7-z));const xx=d*Math.cos(a),yy=.86*d*Math.sin(a);
   if(j===0)sh.moveTo(xx,yy);else sh.lineTo(xx,yy);
  }
  sh.closePath();
  const geo=new T.ExtrudeGeometry(sh,{depth:r*.25,bevelThickness:r*.044,bevelSize:r*.041,bevelEnabled:true,bevelSegments:1});
  const P=geo.attributes.position, colors=[];
  for(let k=0;k<P.count;k++){
   const xx=P.getX(k),yy=P.getY(k),zz=P.getZ(k);
   const col=hue[Math.floor(f(Math.floor(12*xx)*9+Math.floor(12*yy)*3+Math.floor(17*zz)+z)*hue.length)];
   colors.push(col.r,col.g,col.b);
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  const ob=mesh(g,geo,patina,x,y,t);ob.rotation.set(.08+z*.036,-.12+z*.07,z*.23);
  const gearZ=t+r*.35, gearR=.47*r;
  const ring=mesh(g,new T.TorusGeometry(gearR,.021*r,5,29,1.45*Math.PI),tones[3],x-r*.06,y+r*.08,gearZ);ring.rotation.z=z*.47;
  for(let k=0;k<24;k++){
   if((k+z*3)%18>12)continue;
   const a=k*2*Math.PI/24;
   const t0=box(g,tones[1],x-r*.06+Math.cos(a)*gearR,y+r*.08+Math.sin(a)*gearR,gearZ,.12*r,.055*r,.04*r);t0.rotation.z=a;
  }
  for(let i=0;i<24;i++){
   const a=f(i*11+z)*6.2832,r0=r*.71*f(i*5+2*z);
   ell(g,tones[(i+z)%6],x+Math.cos(a)*r0,y+.88*Math.sin(a)*r0,t+r*(.28+.075*f(i)),r*.060*f(i*4)+.018,.031,r*.05);
  }
 }
}

function antique(g,a){
 const c=baseM;
 if(a==='fragments'||a==='dial'){
  if(a==='dial'){box(g,c.wood,0,.1,0,1.47,1.9,.44);box(g,c.bronze,0,.1,.24,1.24,1.68,.09);}
  const centers=a==='dial'?[[0,.39,.30,.46],[.23,-.43,.32,.22],[-.31,-.52,.32,.17]]:[[-.36,.2,.08,.60],[.47,-.23,.19,.34],[.41,.61,.02,.22],[-.57,-.48,.18,.13]];
  centers.forEach(([x,y,z,r],i)=>{
   const dial=mesh(g,new T.CylinderGeometry(r*.94,r,.075,29),i===0?c.bronze:c.wood,x,y,z);dial.rotation.x=Math.PI/2;
   tor(g,c.gold,x,y,z+.047,r*.79,r*.018);
   for(let j=0;j<Math.ceil(r*46);j++){
    const A=j/(Math.ceil(r*46))*Math.PI*2,t=box(g,c.bronze,x+Math.cos(A)*r,y+Math.sin(A)*r,z,.092*r,.15*r,.06);t.rotation.z=A;
   }
   tube(g,c.gold,[x,y,z+.063],[x+r*.56,y+r*.34,z+.063],.012);
  });
 }else if(a==='amphora'){
   const p=[[.018,-.89],[.11,-.70],[.30,-.43],[.38,-.04],[.39,.18],[.30,.39],[.17,.61],[.14,.82],[.17,.89],[.11,.89],[.11,.72]].map(q=>new T.Vector2(...q));
   mesh(g,new T.LatheGeometry(p,24),mat('#a86c46'));
   for(const s of [-1,1])curve(g,mat('#915b3e'),[[s*.15,.66,0],[s*.44,.58,0],[s*.48,.28,0],[s*.33,.19,0]],.047);
   for(let j=0;j<4;j++){const o=tor(g,c.wood,0,.20+j*.066,0,.366-j*.023,.009);o.rotation.x=Math.PI/2;}
 }else if(a==='ruin'){
   for(const [x,z,h] of [[-.60,.14,1.52],[.70,.22,1.08],[.0,-.63,1.8]]){
    box(g,c.bone,x,.04,z,.42,.14,.42);
    tube(g,c.bone,[x,.13,z],[x,h,z],.144,.117);
    for(let i=0;i<8;i++){const A=i*Math.PI/4;const dx=Math.cos(A)*.122,dz=Math.sin(A)*.122;tube(g,c.wood,[x+dx,.22,z+dz],[x+dx,h-.07,z+dz],.012,.010);}
    box(g,c.bone,x,h,z,.33,.13,.33);
   }
   ell(g,c.bone,-.41,.34,.68,.21,.25,.17);ell(g,c.bone,-.41,.68,.72,.11,.13,.10);
   for(let j=0;j<6;j++){const b=box(g,c.iron,-.88+j*.27,.02,.57+.14*Math.sin(j),.21,.11,.25);b.rotation.y=j*.73;}
 }else{
   const y=.036;
   tor(g,c.iron,-.63,.73,.08,.118,.026);
   tube(g,c.iron,[-.63,-.38,.08],[-.63,.63,.08],.047);
   tube(g,c.iron,[-.88,.33,.08],[-.38,.33,.08],.025);
   curve(g,c.iron,[[-1.06,-.22,.08],[-.88,-.42,.08],[-.63,-.47,.08],[-.37,-.42,.08],[-.20,-.22,.08]],.043);
   for(const s of [-1,1]){const p=[-.63+s*.44,-.221,.08];tube(g,c.iron,p,[p[0]+s*.17,-.094,.08],.075,.015);}
   const compass=mesh(g,new T.CylinderGeometry(.19,.19,.10,24),c.gold,.35,y,.35);compass.rotation.z=-.26;
   mesh(g,new T.CylinderGeometry(.151,.151,.022,24),c.white,.35,y+.058,.35);tube(g,c.red,[.35,y+.076,.24],[.35,y+.076,.49],.014,.005);
   const p=[[.183,-.22],[.165,-.17],[.115,-.064],[.093,.055],[.061,.10],[.012,.11]].map(q=>new T.Vector2(...q));
   mesh(g,new T.LatheGeometry(p,26),c.gold,.77,.18,-.11);ell(g,c.gold,.77,.034,-.11,.129,.033,.129);tor(g,c.gold,.77,.323,-.11,.050,.012);
 }
}
function divePropFinish(g,d){
 const c=baseM;
 if(d.id==='PT012'){
   const lensMat=mat('#a5d2cf',.46,.16);
   box(g,c.white,0,.335,-.20,.98,.19,1.03);
   for(const s of [-1,1]){
    const x=s*.51;
    for(const y of [-.27,.19,.43])tube(g,c.gold,[x,y,-.62],[x,y,.61],.027);
    for(const z of [-.61,.62])tube(g,c.gold,[x,-.28,z],[x,.44,z],.028);
    tube(g,c.iron,[x,-.18,-.55],[x,.36,.55],.019);
    tube(g,c.dark,[x,-.31,-.80],[x,-.31,.84],.034);
    for(const [z,y] of [[.62,.19],[-.19,.35]]){tube(g,c.iron,[x*.83,y,z-.056],[x*.83,y,z+.067],.085);ell(g,lensMat,x*.83,y,z+.081,.067,.067,.02);}
    const y=.042,z=-.19,p=tor(g,c.iron,x*.91,y,z,.135,.035);p.rotation.y=Math.PI/2;
    ell(g,c.glass,x*.91,y,z,.04,.12,.12);
    curve(g,c.iron,[[s*.25,-.06,.53],[s*.35,-.12,.66],[s*.39,-.21,.74]],.034);
    ell(g,c.dark,s*.36,-.107,.633,.056,.062,.046);
    for(const a of [-1,1])tube(g,c.iron,[s*.39,-.21,.74],[s*.39+a*.026,-.25,.81],.016,.011);
   }
   for(const y of [-.26,.43])tube(g,c.gold,[-.52,y,-.61],[.52,y,-.61],.028);
   ell(g,c.dark,0,.066,.619,.141,.089,.075);
   tor(g,c.iron,0,.068,.669,.063,.014);ell(g,c.glass,0,.067,.675,.052,.049,.028);
   box(g,c.iron,0,-.269,-.16,.47,.070,.55);
 }else if(d.id==='PT013'){
   const frame=mat('#c8aed0',.55,.15), canopy=mat('#5b929f',.41,.21);
   ell(g,c.white,0,.025,-.08,.53,.45,1.02);
   ell(g,canopy,0,.028,.65,.427,.407,.45);
   tor(g,c.iron,0,.029,.652,.401,.026);
   const r=tor(g,frame,0,.029,.686,.393,.018);r.rotation.z=.06;
   for(const s of [-1,1]){
     ell(g,c.gold,s*.46,-.095,-.32,.181,.19,.665);
     tube(g,c.iron,[s*.47,-.345,-.77],[s*.47,-.344,.75],.040);
     tube(g,c.dark,[s*.42,-.29,-.48],[s*.42,-.20,.56],.023);
     ell(g,c.iron,s*.435,.18,-.44,.096,.093,.19);
     tor(g,c.dark,s*.435,.18,-.285,.079,.019);
     ell(g,c.white,s*.36,.19,.69,.054,.056,.058);
   }
   tube(g,c.iron,[0,.44,-.07],[0,.53,-.07],.135,.115);
   tube(g,c.iron,[-.21,.44,-.11],[.21,.44,-.11],.022);
   box(g,c.bone,0,-.31,.47,.53,.055,.42);
   for(const s of [-1,1])tube(g,c.dark,[s*.21,-.32,.65],[s*.21,-.32,.83],.017);
 }else if(d.id==='PT015'){
   const skin=mat('#3b4547',.95,.03), seams=mat('#52636b',.96,.04), soft=mat('#30383d',.89,.05);
   const k=mat('#447883',.35,.28);
   ell(g,skin,0,.453,0,.247,.379,.153);
   ell(g,skin,0,.169,-.006,.184,.147,.129);
   ell(g,skin,0,.936,0,.13,.155,.119);
   const mask=ell(g,soft,0,.948,.103,.139,.080,.062);
   for(const side of [-1,1]){
    ell(g,k,side*.059,.954,.147,.055,.051,.028);
    const a=[side*.21,.648,.006],b=[side*.31,.349,.013],c1=[side*.32,.142,.084];
    tube(g,skin,a,b,.061,.051);ell(g,skin,...b,.052,.055,.052);tube(g,skin,b,c1,.051,.038);ell(g,soft,...c1,.035,.051,.039);
    const q=[side*.116,.15,-.010],r=[side*.151,-.168,-.033],t=[side*.179,-.451,.006];
    tube(g,skin,q,r,.086,.066);ell(g,skin,...r,.069,.075,.067);tube(g,skin,r,t,.064,.045);
    const fin=ell(g,c.gold,side*.178,-.501,.115,.09,.025,.208);
    for(const f of [-1,1])tube(g,c.dark,[side*.179+f*.043,-.478,.067],[side*.179+f*.062,-.494,.29],.0045);
    tube(g,c.gold,[side*.095,.23,-.188],[side*.095,.68,-.182],.072,.066);
    for(const oy of [.32,.56]){const band=tor(g,seams,side*.095,oy,-.188,.069,.008);band.rotation.x=Math.PI/2;}
    curve(g,soft,[[side*.109,.64,-.124],[side*.145,.556,.066],[side*.126,.32,.145]],.014);
    curve(g,seams,[[side*.185,.51,-.035],[side*.227,.396,-.016],[side*.197,.198,-.017]],.005);
   }
   box(g,c.gold,0,.40,.154,.084,.027,.012);
   curve(g,c.dark,[[.088,.60,-.211],[.214,.748,-.147],[.156,.854,.089],[0,.855,.147]],.018);
   ell(g,c.dark,0,.861,.154,.055,.025,.037);
 }else if(d.id==='PT016'){
   const guard=mat('#536c70',.65,.4),plate=mat('#b3c3b5',.89,.12),joint=mat('#32383d',.78,.3),lens=mat('#4a8290',.40,.27);
   ell(g,plate,0,.563,0,.287,.42,.218);
   const waist=tor(g,guard,0,.275,-.005,.219,.046);waist.rotation.x=Math.PI/2;
   ell(g,plate,0,1.047,0,.234,.241,.224);
   tor(g,joint,0,1.106,.166,.155,.032);
   ell(g,lens,0,1.103,.201,.138,.130,.069);
   box(g,guard,0,.633,-.21,.428,.48,.172);
   for(const s of [-1,1]){
     ell(g,joint,s*.297,.746,0,.117,.128,.109);
     tube(g,plate,[s*.32,.721,0],[s*.461,.484,.032],.103,.090);
     const a=ell(g,joint,s*.465,.462,.038,.086,.088,.082);
     tube(g,guard,[s*.467,.455,.043],[s*.465,.225,.18],.075,.072);
     ell(g,plate,s*.463,.201,.197,.066,.075,.066);
     ell(g,joint,s*.162,.195,.00,.117,.124,.127);
     tube(g,plate,[s*.173,.163,-.005],[s*.217,-.17,.004],.111,.097);
     ell(g,joint,s*.220,-.184,.012,.097,.105,.106);
     tube(g,guard,[s*.223,-.195,.013],[s*.226,-.426,.063],.096,.094);
     const boot=box(g,plate,s*.231,-.481,.130,.206,.128,.309);
     for(const y of [.62,.57,-.286,-.330]){
      const x=y>0?s*.384:s*.222,z=y>0?.008:.03;
      const seam=tor(g,joint,x,y,z,y>0?.100:.102,.012);seam.rotation.x=Math.PI/2;
     }
   }
 }
}

function soundBuoyProps(g){
 // Generic oceanographic decor: only recognizable exterior silhouettes, no operating internals.
 const c=baseM,lamp=mat('#edc887',.46,.15), off=mat('#c8d2c0',.86,.06);
 for(const s of [-1,1]){
   const x=s*.53;const y=s>0?.05:.15;
   ell(g,s>0?c.gold:c.red,x,y,0,s>0?.239:.282,s>0?.34:.265,.239);
   for(const oy of [-.026,.058]){
     const ring=tor(g,off,x,y+oy,0,s>0?.228:.247,.019);ring.rotation.x=Math.PI/2;
   }
   tube(g,c.iron,[x,y+.22,0],[x,y+.433,0],.032,.029);
   ell(g,lamp,x,y+.468,0,.037,.047,.040);
   for(const a of [-1,1])tube(g,c.iron,[x+a*.109,y+.13,0],[x+a*.074,y+.30,0],.015);
   const shackle=tor(g,c.iron,x,y-.28,.02,.064,.012);shackle.rotation.y=s*.14;
   curve(g,c.iron,[[x,y-.33,.018],[x-.04,y-.49,.035],[x-.10,y-.68,.089]],.015);
   tube(g,c.dark,[x-.10,y-.826,.089],[x-.10,y-.68,.089],.055,.042);
   tor(g,c.gold,x-.10,y-.755,.118,.042,.008);
 }
 const b=mesh(g,new T.CylinderGeometry(.114,.139,.43,18),c.iron,0,.03,-.34);b.rotation.x=Math.PI*.50;
 for(const z of [-.53,-.16]){tor(g,c.bronze,0,.03,z,.121,.021);ell(g,c.dark,0,.029,z+.018,.104,.101,.049);}
 box(g,c.gold,0,.163,-.37,.118,.012,.139);
}
function historicOaredTrim(g,d){
 const s=d.shape,c=baseM;
 if(d.id==='PT019'){
  for(const sign of [-1,1]){
   for(let j=0;j<8;j++){const z=-1.25+j*.30;box(g,c.wood,sign*.295,.18,z,.032,.116,.077);}
   for(const y of [.30,.46,.65])curve(g,c.gold,[[sign*.27,y,-1.59],[sign*.31,y-.06,-1.45],[sign*.285,y-.10,-1.28],[sign*.21,y-.15,-1.1]],.014);
   curve(g,c.dark,[[sign*.24,.16,-1.01],[sign*.38,.131,-.37],[sign*.325,.16,.50],[sign*.188,.23,1.18]],.022);
  }
  for(const x of [-.20,-.10,0,.10,.20])ell(g,c.gold,x,.681,-1.644,.025,.038,.012);
  for(const x of [-.18,.18])tor(g,c.bone,x,.40,-1.658,.047,.012);
 }else if(d.id==='PT020'){
  // Low exterior rowing hull: no destructive beak or military mechanism.
  for(const sign of [-1,1]){
   for(let i=0;i<12;i++){
    const z=-1.03+i*.183;
    tube(g,c.bone,[sign*.13,.045,z],[sign*.28,.048,z],.012);
    box(g,c.wood,sign*.247,.033,z,.056,.027,.065);
   }
   curve(g,c.red,[[sign*.07,.153,-1.51],[sign*.216,.109,-.83],[sign*.258,.093,.37],[sign*.192,.144,.95],[sign*.03,.26,1.42]],.012);
  }
  // Ornamental curved end in the vertical ship contour, no projecting spur.
  curve(g,c.wood,[[0,.267,1.405],[0,.40,1.39],[0,.48,1.30],[0,.44,1.24]],.017);
  for(let j=0;j<12;j++)box(g,c.wood,0,.052,-1.05+j*.183,.31,.023,.057);
 }else if(d.id==='PT021'){
  for(const z of [-.97,-.51,.07,.61,1.02])box(g,c.wood,0,.109,z,.427-Math.abs(z)*.10,.032,.098);
  for(const sign of [-1,1])for(let j=0;j<2;j++){
    const y=.073-.033*j;
    curve(g,j===0?c.wood:c.iron,[[sign*.06,.14+y,-1.48],[sign*.24,y,-.87],[sign*.31,y,-.10],[sign*.232,y,.76],[sign*.029,.247+y,1.49]],.013);
  }
  curve(g,c.wood,[[-.26,.12,-.58],[-.22,.42,-.40],[-.12,.21,-.30],[.14,.20,-.28],[.22,.37,-.39],[.26,.12,-.59]],.011);
  const basket=mesh(g,new T.CylinderGeometry(.095,.068,.115,12,1,true),c.gold,-.14,.18,-.62);basket.material.side=T.DoubleSide;
  const circle=tor(g,c.wood,-.14,.241,-.62,.096,.012);circle.rotation.x=Math.PI/2;
 }
}
function restoredDialDisplay(g){
 g.scale.x=.74; // 0.18 m / 0.33 m assumed cabinet outline, not a scan.
 const c=baseM,wood=mat('#6b4c37',.86,.08), metal=mat('#547966',.76,.31), gold=mat('#af8d56',.69,.37), low=mat('#344740',.96,.24);
 box(g,wood,0,.04,0,1.50,1.97,.48);
 for(const side of [-1,1]){
  const z=side*.258;
  box(g,metal,0,.042,z,1.34,1.78,.046);
  for(const s of [-1,1]){
   box(g,wood,s*.710,.041,z,.063,1.907,.063);
   box(g,wood,0,.955*s,z,1.45,.072,.063);
   for(const y of [-.82,.88])ell(g,gold,s*.616,y,z+side*.026,.017,.017,.012);
  }
 }
 const dials=[[0,.395,.281,.482,.33,180],[0,-.477,.282,.174,0,40],[-.287,-.492,.282,.131,.1,30],[.297,-.492,.282,.131,0,30]];
 for(const [x,y,z,r,pose,marks] of dials){
   tor(g,gold,x,y,z,r,.012);
   if(r>.4){tor(g,gold,x,y,z+.003,r*.80,.006);tor(g,low,x,y,z+.006,r*.95,.013);}
   for(let j=0;j<marks;j++){
    const a=j*Math.PI*2/marks;
    tube(g,(j%5===0)?gold:low,[x+Math.cos(a)*r*.90,y+Math.sin(a)*r*.90,z],[x+Math.cos(a)*r*.971,y+Math.sin(a)*r*.971,z],j%5===0?.006:.003);
   }
   tube(g,gold,[x,y,z+.014],[x+Math.cos(pose)*r*.67,y+Math.sin(pose)*r*.67,z+.014],.013,.004);
 }
 for(const [y,k] of [[.42,5],[-.481,4]]){
  const pts=[];
  for(let i=0;i<=108;i++){
    const a=i/108*2*Math.PI*k,r=.047+i/108*.386;
    pts.push([r*Math.cos(a),y+r*Math.sin(a),-.293]);
  }
  const geo=new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(v=>V(...v))),216,.010,5,false);
  mesh(g,geo,gold);
  tor(g,low,0,y,-.291,.454,.010);
 }
}

function proceduralCeramic(g){
 const outer=[ [.026,-.893],[.063,-.789],[.125,-.658],[.215,-.482],[.304,-.266],[.365,-.08],[.387,.087],[.364,.240],[.316,.375],[.256,.470],[.185,.538],[.141,.622],[.132,.741],[.134,.805],[.157,.823],[.169,.854],[.160,.891],[.130,.902],[.113,.888],[.112,.838],[.111,.796],[.108,.71],[.119,.65],[.141,.59],[.174,.548] ];
 const profile=new T.CatmullRomCurve3(outer.map(([x,y])=>V(x,y,0))).getPoints(96).map(v=>new T.Vector2(Math.max(.018,v.x),v.y));
 const geo=new T.LatheGeometry(profile,64),p=geo.attributes.position,cols=[];
 const tr=new T.Color('#af7149'),burn=new T.Color('#6e4736'), bloom=new T.Color('#b99867');
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(x,z);
  const bump=.010*Math.sin(5*a+y*4)+.004*Math.sin(11*a-y*6);
  p.setXYZ(i,x*(1+bump),y+.004*Math.sin(a*3),z*(1+bump));
  const q=Math.sin(a*5.4+6*y)*Math.sin(a*2.1-y*9)+.27*Math.sin(a*14+y*31);
  const c=tr.clone().lerp(q>0?bloom:burn,Math.abs(q)*.27);
  cols.push(c.r,c.g,c.b);
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(cols,3));
 geo.computeVertexNormals();
 mesh(g,geo,mat('#ffffff',.92,.02)).material.vertexColors=true;
 for(const s of [-1,1]){
  const m=mat(s<0?'#a56a46':'#955d42',.92,.02);
  curve(g,m,[[s*.138,.704,0],[s*.246,.677,0],[s*.367,.572,.02],[s*.408,.405,.017],[s*.323,.325,0]],.042);
 }
 for(const [y,r] of [[.318,.340],[.282,.354],[.237,.366],[.199,.375]]){
  const ring=tor(g,mat('#885e43'),0,y,0,r,.004);ring.rotation.x=Math.PI/2;
 }
}
function submergedStoneProps(g){
 const sand=mat('#b1b094',.97,.02),dark=mat('#5d6355',.97,.01),bleached=mat('#c9bc9a',.97,.01),weather=mat('#878775',.96,.01);
 const f=(n)=>Math.abs(Math.sin(n*91.218+12.03)*13151.2)%1;
 function col(x,z,h,j){
  const o=new T.Group();g.add(o);o.position.set(x,0,z);o.rotation.z=((j-1)*.061);
  box(o,weather,0,.076,0,.43,.15,.43);
  tube(o,sand,[0,.14,0],[0,.194,0],.213,.192);
  for(let i=0;i<Math.ceil(h/.29);i++){
   const y=.20+i*.29, top=Math.min(y+.278,h);
   if(top<=y)break;
   const r=.165-i*.004, drum=tube(o,i%3===1?weather:sand,[0,y,0],[.004*Math.sin(i),top,0],r,r-.006);
   if(!drum)continue;
   for(let k=0;k<12;k++){
    const a=k*Math.PI/6+j*.07,dx=Math.cos(a)*r*.96,dz=Math.sin(a)*r*.96;
    tube(o,dark,[dx,y+.012,dz],[dx,top-.012,dz],.007,.005);
   }
  }
  if(j!==1){
   tube(o,sand,[0,h-.014,0],[0,h+.043,0],.131,.19);
   box(o,weather,0,h+.070,0,.352,.064,.35);
  }else{
   for(let i=0;i<4;i++)ell(o,weather,(f(i)-.5)*.16,h-.035,(f(i+3)-.5)*.18,.11,.060,.10);
  }
 }
 col(-.56,.08,1.53,0);col(.62,.03,1.08,1);col(.03,-.66,1.70,2);
 // Generic worn stone figure with draped cloth; not an identified portrait.
 const b=new T.Group();g.add(b);b.position.set(-.43,0,.62);
 box(b,sand,0,.095,0,.34,.13,.31);
 ell(b,bleached,0,.37,0,.133,.230,.094);
 ell(b,bleached,0,.594,.014,.102,.141,.085);
 tube(b,sand,[0,.67,.016],[0,.738,.020],.049,.045);
 ell(b,bleached,0,.81,.025,.083,.105,.072);
 ell(b,sand,0,.809,.087,.026,.022,.018);
 for(let k=-3;k<=3;k++){
  const x=k*.032;
  curve(b,k===0?sand:weather,[[x*.56,.248,.02],[x*.92,.412,.069],[x*.74,.56,.069],[x*.63,.654,.042]],.008);
 }
 curve(b,sand,[[-.076,.643,.015],[-.137,.556,.013],[-.123,.471,.066]],.036);
 for(let i=0;i<18;i++){
  const x=(f(i*2)-.5)*1.68,z=(f(i*2+1)-.5)*1.54,sz=.075+f(i*4)*.16;
  const g0=new T.DodecahedronGeometry(sz,0),o=mesh(g,g0,i%4===0?dark:weather,x,.061,z);
  o.scale.set(1.16,.54,.82);o.rotation.set(i*.119,i*.27,i*.31);
 }
}
function maritimeCurioProps(g){
 const c=baseM, stock=mat('#574a3e',.89,.08), iron=mat('#56564b',.96,.29), bronze=mat('#ad8955',.83,.31);
 const a=new T.Group();g.add(a);a.position.set(-.48,0,.05);a.rotation.y=-.23;a.rotation.z=-.13;
 tor(a,iron,0,.71,.091,.092,.021);
 tube(a,iron,[0,-.37,.065],[0,.638,.065],.045,.041);
 box(a,stock,0,.356,.071,.67,.069,.093);
 for(const s of [-1,1]){
  tube(a,iron,[s*.306,.333,.068],[s*.306,.387,.068],.052);
  curve(a,iron,[[0,-.396,.065],[s*.27,-.425,.064],[s*.43,-.255,.063]],.046);
  const fluke=new T.Shape();fluke.moveTo(0,0);fluke.lineTo(s*.156,.235);fluke.lineTo(s*.189,.057);fluke.lineTo(s*.102,-.038);fluke.closePath();
  mesh(a,new T.ExtrudeGeometry(fluke,{depth:.034,bevelEnabled:true,bevelThickness:.009,bevelSize:.01,bevelSegments:1}),iron,s*.381,-.349,.046);
 }
 const compass=new T.Group();g.add(compass);compass.position.set(.29,-.105,.40);compass.rotation.x=.53;
 const o=mesh(compass,new T.CylinderGeometry(.207,.213,.12,31),bronze);
 mesh(compass,new T.CylinderGeometry(.178,.178,.017,36),c.bone,0,.058,0);
 const ring=tor(compass,c.wood,0,.065,0,.188,.012);ring.rotation.x=Math.PI/2;
 for(let i=0;i<32;i++){
  const a=i*Math.PI/16;
  tube(compass,c.dark,[Math.cos(a)*.156,.068,Math.sin(a)*.156],[Math.cos(a)*.174,.068,Math.sin(a)*.174],i%8===0?.004:.002);
 }
 for(const s of [-1,1]){
  const p=new T.Shape();p.moveTo(-.014,0);p.lineTo(0,s*.138);p.lineTo(.014,0);
  const x=mesh(compass,new T.ShapeGeometry(p),s>0?c.red:c.glass,0,.074,0);x.rotation.x=-Math.PI/2;x.material.side=T.DoubleSide;
 }
 const p=[[.184,-.24],[.177,-.211],[.160,-.184],[.147,-.141],[.117,-.075],[.103,.008],[.075,.069],[.034,.111],[.014,.108],[.034,.089],[.066,.053],[.09,.007],[.100,-.055],[.139,-.143],[.163,-.205],[.168,-.234]].map(q=>new T.Vector2(...q));
 mesh(g,new T.LatheGeometry(p,38),bronze,.77,.143,-.156);
 for(const [y,r] of [[-.093,.180],[-.075,.174],[.139,.096],[.187,.07]]){const r0=tor(g,c.gold,.77,y,-.156,r,.008);r0.rotation.x=Math.PI/2;}
 tor(g,iron,.77,.292,-.156,.042,.011);
 ell(g,iron,.77,-.096,-.156,.028,.039,.030);
}

function systems(g,d){
 const c=baseM,kind=d.profile;
 if(d.id==='PT006'&&d.variant==='oxidized-fragments')return encrustedFragments(g);
 if(d.variant==='revised-dive-prop')return divePropFinish(g,d);
 if(d.id==='PT017'&&d.variant==='ocean-research-prop')return soundBuoyProps(g);
 if(d.id==='PT022'&&d.variant==='astronomic-display')return restoredDialDisplay(g);
 if(d.id==='PT023'&&d.variant==='wheel-clay')return proceduralCeramic(g);
 if(d.id==='PT024'&&d.variant==='weathered-stone-set')return submergedStoneProps(g);
 if(d.id==='PT025'&&d.variant==='nautical-curio-set')return maritimeCurioProps(g);
 if(kind==='trieste'){
  // Exterior vignette. Relative proportions from the Smithsonian / USNEL side view.
  // No interior geometry, mechanisms, operational controls or articulated equipment.
  g.rotation.y=Math.PI;
  const chalk=mat('#c3c2b6',.63,.11),band=mat('#333739',.78),rim=mat('#929488',.62,.23);
  const outline=[[-1.77,.275,.13],[-1.59,.312,.096],[-1.32,.36,.052],[-.97,.414,.009],
    [-.77,.429,0],[.81,.429,0],[1.13,.412,.009],[1.41,.363,.042],[1.66,.327,.062],[1.77,.31,.076]];
  const profile=z=>{
    const k=Math.max(1,outline.findIndex(v=>v[0]>=z)),a=outline[k-1],b=outline[k];
    return a.map((v,i)=>T.MathUtils.lerp(v,b[i],(z-a[0])/(b[0]-a[0])));
  };
  const marks=[-1.429,-1.23,-1.017,-.78,-.49,-.065,.29,.622,.897,1.13,1.34,1.54];
  const rings=[...new Set([...outline.map(v=>v[0]),...marks.flatMap(z=>[z-.03,z+.03])])].sort((a,b)=>a-b);
  const xyz=[],indices=[],rgb=[];
  // Duplicate edge vertices to keep the painted bands crisp without z fighting.
  const shellMat=mat('#ffffff',.67,.12);shellMat.vertexColors=true;shellMat.side=T.DoubleSide;
  for(let j=1;j<rings.length;j++){
    const start=xyz.length/3,mid=(rings[j-1]+rings[j])/2;
    const color=marks.some(x=>Math.abs(x-mid)<.03)?band.color:chalk.color;
    for(const z of [rings[j-1],rings[j]]){
      const [,r,cy]=profile(z);
      for(let k=0;k<=56;k++){
        const a=k*Math.PI/28;
        xyz.push(r*Math.cos(a),.075+cy+r*Math.sin(a),z+.08*Math.cos(a)**2*Math.exp(-24*(z+.065)**2));
        rgb.push(...color.clone().multiplyScalar(.95+.042*Math.sin(k*1.7+j*.283)).toArray());
        if(z===rings[j]&&k>0){
          const m=start+k-1;
          indices.push(m,m+1,m+57,m+1,m+58,m+57);
        }
      }
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  geo.setIndex(indices);geo.computeVertexNormals();
  mesh(g,geo,shellMat).name='float-shell';
  for(const i of [0,outline.length-1]){
    const [z,r,y]=outline[i];
    mesh(g,new T.CircleGeometry(r,56),chalk,0,y+.075,z).rotation.y=i?0:Math.PI;
    tor(g,rim,0,y+.075,z,r,.012);
  }
  const cabin=mesh(g,new T.SphereGeometry(.309,40,26),mat('#a2a49d',.66,.28),0,-.605,.093);
  cabin.name='observation-ball';
  for(const dy of [-.104,.11]){
    tor(g,rim,0,-.605+dy,.093,.291,.008).rotation.x=Math.PI/2;
  }
  tor(g,c.iron,0,-.605,-.201,.091,.018);
  ell(g,c.glass,0,-.605,-.211,.078,.078,.021);
  box(g,chalk,0,.681,.463,.235,.385,.269);
  box(g,rim,0,.879,.463,.276,.026,.302);
  box(g,rim,0,.504,.051,.27,.043,2.81);
  box(g,rim,0,-.254,1.463,.068,.361,.593).rotation.x=-.14;
  for(const z of [-1.788,1.788]){
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4;
      ell(g,rim,.24*Math.sin(a),.17+.24*Math.cos(a),z,.013,.013,.019);
    }
  }
  for(const z of [-.658,.14,.759])for(const s of [-1,1]){
    const trim=tor(g,rim,s*.388,-.106,z,.062,.007);
    trim.rotation.order='ZYX';trim.rotation.y=Math.PI/2;trim.rotation.z=-s*.44;
  }
  for(const s of [-1,1]){
    for(let i=0;i<3;i++)box(g,c.iron,s*.119,.795,.386+.077*i,.008,.054,.038);
    curve(g,rim,[[s*.118,.521,-1.368],[s*.118,.61,-1.34],[s*.118,.61,-.9],
      [s*.118,.615,.35],[s*.118,.606,1.34],[s*.118,.51,1.41]],.009);
    for(let i=0;i<10;i++)tube(g,rim,[s*.118,.514,-1.34+i*.301],[s*.118,.61,-1.34+i*.301],.006);
    for(const z of [-.929,.811])ell(g,rim,s*.097,-.34,z,.094,.101,.173);
    for(const z of [-.229,.395])tube(g,rim,[s*.128,-.285,z],[s*.123,-.571,z*.71],.023);
  }
 }else if(kind==='modernSub'){
  ell(g,c.gold,0,0,0,.55,.52,1.17);ell(g,c.glass,0,.01,.78,.42,.41,.45);
  for(const s of [-1,1]){ell(g,c.white,s*.46,.26,-.30,.17,.16,.72);tube(g,c.dark,[s*.63,-.36,-1],[s*.63,-.35,1],.051);ell(g,c.white,s*.55,.02,.14,.14,.15,.23);}
  tube(g,c.iron,[0,.35,-.45],[0,.68,-.45],.015);
 }else if(kind==='rov'){
  box(g,c.white,0,.23,0,.95,.28,1.36);box(g,c.gold,0,.48,0,1.12,.18,1.38);
  for(const s of [-1,1]){
    tube(g,c.iron,[s*.60,-.32,-.74],[s*.60,-.32,.74],.036);
    tube(g,c.gold,[s*.55,.43,-.62],[s*.59,-.34,-.67],.038);
    tube(g,c.gold,[s*.55,.43,.62],[s*.59,-.34,.67],.038);
    ell(g,c.white,s*.37,.24,.71,.112,.089,.054);
    curve(g,c.iron,[[s*.28,-.09,.44],[s*.38,-.19,.67],[s*.41,-.31,1.05]],.045);
  }
  tube(g,c.dark,[0,-.31,-.76],[0,-.31,.76],.037);
  ell(g,c.glass,0,.06,.71,.17,.13,.10);
 }else if(kind==='sonar'){
  for(const s of [-1,1]){
    ell(g,c.red,s*.52,.20,0,.32,.32,.32);
    tube(g,c.dark,[s*.52,.32,0],[s*.52,.60,0],.017);
    curve(g,c.dark,[[s*.52,-.08,0],[s*.41,-.38,.02],[s*.33,-.61,.12]],.018);
    ell(g,c.iron,s*.33,-.655,.12,.10,.15,.10);
  }
  const u=mesh(g,new T.CylinderGeometry(.22,.24,.51,14),c.gold,0,.15,-.36);u.rotation.x=Math.PI/2;
  tor(g,c.dark,0,.15,-.065,.17,.022);
 }else if(kind==='scuba'||kind==='ads')divers(g,kind);
 else antique(g,kind);
}
export function buildShipDraft(def){
 const group=new T.Group();
 const model=new T.Group();group.add(model);
 const canvas=def.id==='PT018'?periodBrig(model,def):null;
 if(def.shape&&!canvas){
   if(def.profile==='franklin-expedition-bark'){
    const a=new T.Group(),b=new T.Group();model.add(a,b);a.position.x=-.60;b.position.x=.60;
    if(def.shape.finish){a.position.x=-.54;b.position.x=.54;b.rotation.y=.11;}
    vessel(a,def);const shape={...def.shape,color:'#46504d',beam:def.shape.beam*.9,gallery:0};
    if(def.shape.finish){shape.masts=shape.masts.map(([z,h,w,n,style],j)=>[z-.07,h*.94,w*.95,j===0?1:n,style]);shape.castles=[[-1.24,.20,.50,.57],[.89,.27,.45,.52]];}
    vessel(b,{...def,shape});b.scale.set(.94,.91,def.shape.finish?.969:.93);b.position.z=def.shape.finish?.50:.13;
   }else vessel(model,def);
 }else if(!canvas)systems(model,def);
 group.userData={draft:true,assetId:def.id,displayOnly:true};
 return {group,update(t){
  // Presentational movement only. None of the modeled parts operate or simulate systems.
  if(canvas)canvas(t);
  model.rotation.z=Math.sin(t*.88)*(def.shape?.025:.014);
  model.rotation.x=Math.sin(t*.64+.21)*.016;
 }};
}
