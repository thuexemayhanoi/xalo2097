// Procedural, unreviewed visual studies. Scene scale is for inspection, not a site survey.
import { openOcean } from './asset-open-ocean.js';
import * as T from 'three';
import { sailingCoast } from './asset-coast.js';
import { rng } from './util.js';

const waveTags = new Set(['pack-ice', 'rogue-sea', 'bermuda-storm', 'biolum-surf']);
const archaeology = new Set(['thonis', 'pavlopetri', 'baiae', 'port-royal', 'dwarka', 'atlit', 'kekova', 'yonaguni', 'doggerland', 'atlantis']);

export function buildSetDraft(def) {
  const d=def.scene;
  if(!d?.profile || !d?.colors?.length) throw new Error('Missing set profile: '+def.id);
  const p=d.profile, R=rng(d.seed), root=new T.Group(), updates=[], palette=d.colors;
  root.name=def.id+' '+p; root.userData={assetId:def.id,review:'draft',notSurvey:true};
  if(p==='sailing-era')return sailingCoast(root);
  if(p==='open')return openOcean(root,d,R);
  const C={};
  function mat(c,light=false,opacity=1) {
    const k=[c,light,opacity].join('/');
    return C[k]??=(light?new T.MeshBasicMaterial({color:c,transparent:opacity<1,opacity,depthWrite:opacity===1,side:T.DoubleSide}):
      new T.MeshStandardMaterial({color:c,roughness:.80,transparent:opacity<1,opacity,depthWrite:opacity===1,side:T.DoubleSide}));
  }
  function mesh(g,c,x,y,z,sx=1,sy=1,sz=1,par=root,light=false,opacity=1) {
    const m=new T.Mesh(g,mat(c,light,opacity)); m.position.set(x,y,z);m.scale.set(sx,sy,sz);
    m.castShadow=opacity===1&&!light;m.receiveShadow=!light;par.add(m);return m;
  }
  function group(x=0,y=0,z=0,parent=root){let q=new T.Group();q.position.set(x,y,z);parent.add(q);return q;}
  const boxGeo=new T.BoxGeometry(1,1,1), rockGeo=new T.IcosahedronGeometry(1,1), sphereGeo=new T.SphereGeometry(1,10,6);
  const box=(c,x,y,z,w,h,l,g=root)=>mesh(boxGeo,c,x,y,z,w,h,l,g);
  const rock=(c,x,y,z,w,h,l,g=root)=>{const q=mesh(rockGeo,c,x,y,z,w,h,l,g);q.rotation.y=R()*6.28;return q;};
  const cyl=(c,x,y,z,h,r1,r2=r1,n=9,g=root)=>mesh(new T.CylinderGeometry(r1,r2,h,n),c,x,y,z,1,1,1,g);
  const ell=(c,x,y,z,w,h,l,g=root)=>mesh(sphereGeo,c,x,y,z,w,h,l,g);
  const tone=(i)=>palette[((i+palette.length)%palette.length)]??'#556969';
  const jitter=(v=1)=> (R()-.5)*v;
  function line(c,points,thick,g=root,light=false,opacity=1){
    const path=new T.CatmullRomCurve3(points.map(a=>new T.Vector3(...a)));
    return mesh(new T.TubeGeometry(path,Math.max(6,(points.length-1)*4),thick,5,false),c,0,0,0,1,1,1,g,light,opacity);
  }
  function plane(c,base=-.3,g=root,fn=(x,z)=>.12*Math.sin(x*.3)*Math.sin(z*.39),size=68) {
    const geo=new T.PlaneGeometry(size,size,40,40);geo.rotateX(-Math.PI/2);
    const a=geo.attributes.position;
    for(let i=0;i<a.count;i++)a.setY(i,fn(a.getX(i),a.getZ(i)));geo.computeVertexNormals();
    return mesh(geo,c,0,base,0,1,1,1,g);
  }
  function scatter(n,xz=36,kind=1,base=-.22) {
    for(let i=0;i<n;i++) {
      const x=jitter(xz),z=jitter(xz),w=(.24+R()*1.2)*kind;
      rock(tone(i),x,base+R()*.25,z,w,w*(.24+R()*.5),w*(.65+R()*.5));
    }
  }
  function dust(num=170,y=12,opacity=.52,size=.08,c='#abc3ca',spread=54) {
    const v=new Float32Array(3*num);
    for(let j=0;j<num;j++){v[3*j]=jitter(spread);v[3*j+1]=-1+R()*y;v[3*j+2]=jitter(spread);}
    const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(v,3));
    const point=new T.Points(geo,new T.PointsMaterial({color:c,size,transparent:true,opacity,depthWrite:false}));
    root.add(point);updates.push(t=>point.position.set(.7*Math.sin(t*.18),.26*Math.sin(t*.12)-.08*t,.4*Math.cos(t*.2)));
  }
  function coral(x,z,h) {
    const col=tone(1+Math.floor(R()*(palette.length-1))),g=group(x,.05,z);
    for(let i=0;i<7;i++) {
      const a=i*Math.PI*2/7, w=.25+R()*.36, k=.38+R()*.72;
      const py=[Math.cos(a)*w,h*k,Math.sin(a)*w];
      line(col,[[0,0,0],[py[0]*.45,py[1]*.55,py[2]*.4],py],.047*h,g);
      if(i%2===0)line(col,[[py[0]*.55,py[1]*.62,py[2]*.55],[py[0]*1.12,py[1]*.75,py[2]*1.1]],.027*h,g);
    }
  }
  function kelp(x,z,h,col=tone(1),width=1) {
    let g=group(x,0,z), f=R()*6.3;
    line(col,[[0,0,0],[.34,h*.36,.16],[-.21,h*.72,.2],[.36,h,.04]],.037*width,g);
    for(let j=1;j<11;j++) {
      const s=j%2?1:-1,y=h*(j+.6)/12, x0=s*(.24+R()*.37)*width;
      const leaf=ell(j%3?tone(1):tone(2),x0,y,.12,(.48+R()*.2)*width,.075*width,.18*width,g);
      leaf.rotation.z=s*(.18+R()*.40);
    }
    updates.push(t=>{g.rotation.z=.08*Math.sin(t*.37+f);g.rotation.x=.03*Math.cos(t*.28+f);});
  }
  function segment(x,y,z,length,angle,w=.72,h=.62,col=tone(1)) {
    const g=group(x,y,z);g.rotation.y=angle;
    for(let i=0;i<Math.ceil(length/.76);i++){
      const nx=Math.ceil(length/.76), s=length/nx;
      box((i%3)?col:tone(2),((i+.5)/nx-.5)*length,.27+jitter(.04),0,s*.95,h+jitter(.08),w,g);
    }
    return g;
  }
  function foundation(x,z,w,l,r=0,h=.5) {
    const g=group(x,0,z);g.rotation.y=r;
    // Four low parallel wall remnants; separate parts permit irregular edges.
    for (const [a,b,len,angle] of [[0,l/2,w,0],[0,-l/2,w,0],[-w/2,0,l,Math.PI/2],[w/2,0,l,Math.PI/2]]) {
      const n=Math.max(2,Math.ceil(len/.8));
      for(let i=0;i<n;i++){const f=(i+.5)/n-.5;box(tone(1+i%2),a+Math.cos(angle)*len*f,.28,b+Math.sin(angle)*len*f,len/n*.88,h+jitter(.13),.56,g).rotation.y=-angle;}
    }
    return g;
  }
  function column(x,z,r=.42,h=3.1,c=tone(1),type='plain'){
    box(c,x,.13,z,r*3,.25,r*3);
    const m=cyl(c,x,h/2,z,h,r*.83,r, type==='fluted'?16:9);
    cyl(tone(2),x,h+.08,z,.28,r*1.30,r*1.05,11);
    if(type==='fluted')for(let j=0;j<12;j++){const a=j*6.283/12;cyl(tone(2),x+Math.cos(a)*r*.86,h*.48,z+Math.sin(a)*r*.86,h*.84,.034,.046,5);}
    return m;
  }
  function arch(x,z,r=2,width=.63,height=1.65,color=tone(1),rotation=0){
    const g=group(x,0,z);g.rotation.y=rotation;
    for(const sign of [-1,1])for(let j=0;j<4;j++)box(color,sign*r,(j+.5)*height/4,0,width,height*.235,width,g);
    const n=11;
    for(let j=0;j<n;j++){
      const a=(j+.5)*Math.PI/n;
      box(j%3?color:tone(2),r*Math.cos(a),height+r*Math.sin(a),0,width,.95*r*Math.PI/n,width,g).rotation.z=a;
    }
    return g;
  }
  function pottery(x,z,s,orientation=0){
    const g=group(x,s*.89,z);g.rotation.z=orientation;
    const coords=[[0,-1],[.15,-.94],[.36,-.62],[.48,-.14],[.42,.14],[.28,.45],[.24,.63],[.30,.65],[.31,.75]];
    const geo=new T.LatheGeometry(coords.map(v=>new T.Vector2(...v)),12);
    mesh(geo,tone(3),0,0,0,s,s,s,g);
    for(const i of [-1,1])line(tone(3),[[i*.22*s,.53*s,0],[i*.54*s,.52*s,0],[i*.46*s,.09*s,0]],.058*s,g);
    return g;
  }
  function foam(x,z,y,width,col=tone(2),opacity=.38) {
    let pts=[];for(let j=0;j<12;j++)pts.push([x+(j-5.5)*width/11,y+Math.sin(j*.7)*.07,z+Math.sin(j*.55)*.38]);
    const g=group();line(col,pts,.037,g,true,opacity);
    updates.push(t=>{g.position.z=Math.sin(t*.5+x*.12)*.42;g.position.y=.13*Math.sin(t*.8+z*.31);});
  }
  function waves(waveAmp=1,col=tone(0),crest=tone(2),rogue=false) {
    const detail=['rogue-sea','bermuda-storm','biolum-surf','sargasso'].includes(p);
    const seg=detail?105:55,geo=new T.PlaneGeometry(88,88,seg,seg);geo.rotateX(-Math.PI/2);
    const a=geo.attributes.position;
    const c=new T.Color(),s=new T.Color(col),h=new T.Color(crest),vertices=new Float32Array(a.count*3);
    const ocean=mesh(geo,col,0,-.2,0);ocean.material=new T.MeshStandardMaterial({color:'#ffffff',vertexColors:true,roughness:detail?.38:.49,metalness:.08,side:T.DoubleSide});
    const paint=t=>{
      for(let i=0;i<a.count;i++){
        let x=a.getX(i),z=a.getZ(i),y=waveAmp*(.48*Math.sin(z*.49+t*.68+x*.08)+.20*Math.cos(x*.48-z*.28-t*.43)+.11*Math.sin(x*.88+z*.92+t*.37));
        if(rogue) y+=waveAmp*1.65*Math.exp(-((z+4-t*.42)**2)*.26)*Math.exp(-x*x*.0036);
        const ripple=detail?.047*Math.sin(x*2.1+z*2.9-t*1.88)+.039*Math.cos(x*.72-z*3.15+t*1.39):0;
        a.setY(i,y+ripple);
        const curve=detail?(p==='biolum-surf'?.11:p==='rogue-sea'?.48:.40):.67;
        const q=Math.min(.83,Math.max(0,(y/waveAmp-(detail?.32:.21))*curve));
        c.copy(s).lerp(h,detail?Math.max(0,q+.033*Math.sin(x*1.5-z*1.01)):Math.min(.91,Math.max(0,(y/waveAmp-.21)*.67)));c.toArray(vertices,3*i);
      }
      a.needsUpdate=true;
      if(!geo.attributes.color)geo.setAttribute('color',new T.BufferAttribute(vertices,3));
      geo.attributes.color.needsUpdate=true;geo.computeVertexNormals();
    };
    paint(0);updates.push(paint);
  }
  function seabedRing(radius,width,c,drop=0,depth=.55,base=.2,steps=40){
    const g=group();
    for(let i=0;i<steps;i++){
      const a=i*2*Math.PI/steps,rr=radius+jitter(.14),s=.8+R()*.38;
      rock(c,Math.cos(a)*rr,base+jitter(.09)+drop,Math.sin(a)*rr,width*s,depth*s,2*Math.PI*radius/steps*.65,g).rotation.y=-a;
    }
    return g;
  }

  if(archaeology.has(p)){
    const geoVariation=['thonis','pavlopetri','baiae','port-royal','dwarka'].includes(p);
    const sediment=plane(tone(0),-.37,root,geoVariation?(x,z)=>.075*Math.sin(.42*z+.27*x)+.022*Math.sin(1.1*z)*Math.cos(.77*x):undefined);
    if(geoVariation){
      const a=sediment.geometry.attributes.position,rgb=new Float32Array(a.count*3);
      const low=new T.Color(tone(0)).multiplyScalar(.70),hi=new T.Color(tone(0)).lerp(new T.Color('#bfba9a'),.23), ink=new T.Color();
      for(let i=0;i<a.count;i++){
        const x=a.getX(i),z=a.getZ(i);
        const f=.42+.12*Math.sin(.58*x+z*.14)+.16*Math.sin(.49*z-.1*x)*Math.cos(.48*x)+.094*Math.sin(2.4*x+z*1.7);
        ink.copy(low).lerp(hi,Math.max(.04,Math.min(.94,f))).toArray(rgb,i*3);
      }
      sediment.geometry.setAttribute('color',new T.BufferAttribute(rgb,3));
      sediment.material=new T.MeshStandardMaterial({color:'#ffffff',vertexColors:true, roughness:.98});
      for(let j=0;j<36;j++){
        const x=jitter(20),z=jitter(18),s=.10+R()*.26,c=j%3===0?'#777a72':'#807a66';
        if(Math.abs(x)<3&&Math.abs(z)<3)continue;
        rock(c,x,-.28+R()*.12,z,.83*s,.35*s,1.17*s);
      }
    }else scatter(25,33,.53,-.14);
    if(p==='thonis'){
      // BC008: reveal fragments instead of presenting a complete, asserted sanctuary plan.
      const masonry=['#7f734f','#776f61','#a28761','#877654','#9d906c'];
      for(let z=0;z<9;z++)for(let x=0;x<13;x++){
        const px=(x-6)*.89,pz=(z-5)*.77;
        if((x<2&&z>5)||(x>9&&z===0)||R()<.15)continue;
        const B=box(masonry[Math.floor(R()*masonry.length)],px,.055+jitter(.05),pz,.84,.144,.72);B.rotation.y=jitter(.067);
      }
      for(const [x,z,h] of [[-4.3,-3,2.7],[-1.85,-2.7,1.14],[.76,-3.7,.64],[3.05,-3.7,2.32]]){
        const r=.41+R()*.055, c=masonry[2];box(masonry[0],x,.16,z,r*3,.28,r*3);
        const kCount=Math.floor(h/.36);
        for(let k=0;k<kCount;k++)cyl(k%2?masonry[2]:masonry[3],x+jitter(.045),.30+(k+.5)*.36,z+jitter(.04),.35,r*(1-k*.013),r*(1-k*.013),13);
        if(h>2)for(let k=0;k<2;k++)cyl(masonry[2+k],x,.34+kCount*.36+k*.18,z,.191,.50+k*.11,.48+k*.086,11);
      }
      function statue(x,z,pose,ss){
        const g=group(x,.25,z);g.rotation.set(pose*-.4,.22+R()*.6,pose*.62);g.scale.setScalar(ss);
        const c='#857966',shadow='#696054',accent='#a29073';
        box(shadow,0,.09,0,1.15,.21,.86,g);
        // CGI generic carved stone, not a real person's likeness or copy of a catalog statue.
        for(const q of [-1,1]){
          ell(c,q*.16,.66,-.014,.13,.47,.135,g);
          box(shadow,q*.15,.232,.074,.26,.15,.34,g);
        }
        ell(c,0,1.17,-.021,.31,.44,.22,g);ell(accent,0,1.54,0,.35,.42,.23,g);
        ell(c,0,1.94,.004,.133,.21,.135,g);ell(c,0,2.144,.035,.18,.238,.16,g);
        ell(shadow,0,2.304,-.026,.214,.168,.203,g);
        for(const q of [-1,1]){
          const band=box(shadow,q*.174,2.157,-.021,.13,.385,.29,g);band.rotation.z=q*-.04;
          ell(accent,q*.11,2.045,.171,.111,.088,.034,g);
        }
        for(const q of [-1,1]){
          line(c,[[q*.38,1.64,.02],[q*.39,1.25,.05],[q*.28,.96,.116]],.106,g);
          for(let i=0;i<3;i++)line(shadow,[[q*(.075+i*.07),1.20,.239],[q*(.067+i*.064),.79,.186],[q*(.062+i*.062),.48,.153]],.013,g);
        }
      }
      statue(-4.2,.25,.25,1.32);statue(3.8,-.20,-.63,.84);
      for(let i=0;i<9;i++)pottery(jitter(10),jitter(7)+.72,.20+R()*.20,jitter(1.5));
      for(let i=0;i<29;i++){const x=jitter(13),z=jitter(12),r=.12+R()*.38;rock(masonry[i%5],x,.11,z,r,.11+R()*.14,r*.65);}
    }
    if(p==='pavlopetri'){
      const shades=['#9e9675','#86866c','#a4a089','#999277'];
      const footprints=[[-5,-4,5.8,4.2,.082],[3,-5,5.6,4.6,.05],[-5.8,3,4.4,5,.14],[4.1,3,5.5,4.0,.09],[1.6,8.1,3.4,3.3,.17]];
      function wall(x,z,len,a,g,omit){
        const n=Math.ceil(len/.74), d0=len/n;
        for(let i=0;i<n;i++){
          if((omit&&Math.abs((i+.5)/n-.5)<.157)||R()<.07)continue;
          const d=((i+.5)/n-.5)*len, h=.19+R()*.16;
          for(let k=0;k<2;k++){
            const ofs=(k-.5)*.21;
            const xx=x+d*Math.cos(a)-ofs*Math.sin(a)+jitter(.12),yy=h*.34+jitter(.06),zz=z+d*Math.sin(a)+ofs*Math.cos(a)+jitter(.102), w=d0*(.49+R()*.111), depth=.182+R()*.083;
            const deb=(i+k*3)%5===0?box(shades[(i+k)%shades.length],xx,yy,zz,w*1.48,h*1.24,depth*1.54,g):rock(shades[(i+k)%shades.length],xx,yy,zz,w,h*.77,depth,g);
            deb.rotation.set(jitter(.092),a+jitter(.22),jitter(.135));
          }
        }
      }
      for(const [x,z,w,l,a] of footprints){
        const g=group(x,.016,z);g.rotation.y=a;
        wall(0,-l*.5,w,0,g,false);wall(0,l*.5,w,0,g,true);wall(-w*.5,0,l,Math.PI*.5,g,false);wall(w*.5,0,l,Math.PI*.5,g,false);
        if(x>0)wall(0,.15,w*.97,0,g,true);
      }
      for(let i=0;i<48;i++){const d=-13+i*.5;rock(shades[i%4],Math.sin(d*.23)*.46+jitter(1.05),-.014,d,.11+R()*.27,.043+R()*.055,.19+R()*.22);}
    }
    if(p==='baiae'){
      // BC010: generic geometric tessellation, chipped border; not the surviving Baiae mosaic pattern.
      const xdim=9.7,zdim=9.0, B=['#cdbb9b','#aea794','#736c66','#574d48','#ae896b'];
      const tiles=[], co=new T.Color(), tmp=new T.Object3D();
      for(let iz=0;iz<51;iz++)for(let ix=0;ix<53;ix++){
        const x=(ix-26)*.182,z=(iz-25)*.176;
        if((ix>44&&iz>42)||((ix-8)**2+(iz-6)**2<29)||R()<.035)continue;
        const edge=Math.min(26-Math.abs(ix-26),25-Math.abs(iz-25)),r=Math.hypot(x,z);
        const angle=Math.atan2(z,x), d=Math.abs(Math.sin(6*angle)), odd=(Math.floor((x+5)/.77)+Math.floor((z+5)/.77))%2;
        const j=edge<2?3:edge===3?4:edge<5?2:r<.89?3:r<2.5&&(d<.28||r>2.25)?2:r<2.52?1:r<3.06?3:odd?1:0;
        tiles.push([x,z,j,.84+.24*R(),.05+jitter(.013),jitter(.045)]);
      }
      // A thin irregular ground lip hides the clean platform thickness.
      box('#817966',0,-.107,0,xdim,.186,zdim);
      for(let k=0;k<21;k++){
        const sa=k%2?1:-1,z=-4.7+k*.467;
        rock('#978b77',sa*(4.72+R()*.3),-.127,z,.17+R()*.21,.105+R()*.072,.14+R()*.22);
      }
      const tile=new T.InstancedMesh(boxGeo, new T.MeshStandardMaterial({color:'#ffffff',roughness:.83}),tiles.length);
      for(let i=0;i<tiles.length;i++){
        const [x,z,j,r,y,r0]=tiles[i];tmp.position.set(x,y,z);tmp.scale.set(.166,.029,.161);tmp.rotation.set(0,r0,0);tmp.updateMatrix();tile.setMatrixAt(i,tmp.matrix);tile.setColorAt(i,co.set(B[j]).multiplyScalar(r));
      }
      tile.receiveShadow=true;root.add(tile);
      for(const [x,z,h] of [[-5,-4.8,2.9],[5,-4,2.6],[-4.9,3.5,.94],[4.96,4.7,3.2]])column(x,z,.28,h,'#a99e91','fluted');
      arch(0,-4.6,2.02,.73,1.3,'#a39a86');
      for(let i=0;i<22;i++){const x=jitter(13),z=jitter(13);if(Math.abs(x)<4.7&&Math.abs(z)<4.4)continue;rock(B[i%B.length],x,.07,z,.11+R()*.30,.07+R()*.17,.16+R()*.31);}
    }
    if(p==='port-royal'){
      const brick=['#805648','#875b51','#79564d','#68544b'];
      function masonry(x,z,w,len,levels,rot){
        const g=group(x,0,z);g.rotation.y=rot;
        for(const [x0,z0,l,a] of [[0,-len*.5,w,0],[-w*.5,0,len,Math.PI*.5],[w*.5,0,len,Math.PI*.5],[0,len*.5,w,0]]){
          const gg=group(x0,0,z0,g);gg.rotation.y=a;
          let count=Math.ceil(l/.38), b=l/count;
          for(let k=0;k<levels;k++)for(let j=0;j<count;j++){
            if(k>0&&(R()<.10+k*.013||Math.sin(j*.51+x)>.8&&k>2))continue;
            box(brick[(j+k)%4],((j+.5)/count-.5)*l+(k%2?b*.24:0),.09+k*.155+jitter(.021),jitter(.042),b*.94,.144,.46,gg).rotation.y=jitter(.08);
          }
        }
      }
      masonry(-3.1,-3.6,7.95,5.3,5,.05);masonry(5.0,-6.3,4.83,4.5,4,-.11);
      for(let i=0;i<8;i++){
        const x=-7+i*.43;
        for(let j=0;j<8;j++){if(j===5&&i%3===0||i%3===1&&j>5)continue;box(i%3?'#665545':'#6f5d50',x,.082+jitter(.045),.8+j*.68,.37,.105,.65).rotation.y=jitter(.038);}
      }
      for(let i=0;i<14;i++){
        const x=jitter(13),z=jitter(12)+.23; if(i%3!==0)pottery(x,z,.29+R()*.43,jitter(1.33));
        else{ const B=box('#605348',x,.171,z,.48,.45,.43);B.rotation.set(jitter(.38),jitter(2),jitter(.36));}
      }
      for(let i=0;i<25;i++){
        const x=jitter(13),z=jitter(12),s=.117+R()*.31;
        const v=(i%3===0)?box(brick[i%4],x,.051,z,s,.082,.15+R()*.19):rock(brick[i%4],x,.011,z,s,.07+R()*.1,.15+R()*.19);
        v.rotation.set(jitter(.24),jitter(2.15),jitter(.1));
      }
      for(let i=0;i<7;i++){
        const v=box('#675646',-4.2+i*.65,.21+jitter(.095),-2.72+jitter(.85),.15,.24,2.2);v.rotation.set(jitter(.17),jitter(.77),jitter(.18));
      }
    }
    if(p==='dwarka'){
      // BC012: broken quay alignments plus isolated stone-anchor types, not an epic city's walls.
      const stone=['#827f6c','#aca58a','#8c876d','#a09979'];
      for(const x of [-4.8,4.6])for(let k=0;k<17;k++){
        if(k===5||k===8&&x<0||k===12&&x>0)continue;
        let z=-10.4+k*.81,h=.33+R()*.29;const u=box(stone[k%4],x+jitter(.41),.11+h*.28,z,.89,.37,.77);u.rotation.set(jitter(.16),jitter(.32),jitter(.12));
        if(k%3!==0)rock(stone[(k+2)%4],x+jitter(.19),h*.73,z,.49,.15+R()*.15,.39+R()*.12);
      }
      function anchor(x,z,a,s){
        const pts=[[0,1.14],[.29,.77],[.85,-.40],[.65,-.64],[-.67,-.67],[-.78,-.43],[-.32,.81]];
        const sh=new T.Shape();pts.forEach((j,i)=>i?sh.lineTo(...j):sh.moveTo(...j));sh.closePath();
        for(const [u,v,r] of [[0,.54,.16],[-.29,-.32,.126],[.31,-.29,.125]]){
          const slot=new T.Path();slot.absellipse(u,v,r,r*.83,0,Math.PI*2,true);sh.holes.push(slot);
        }
        const geo=new T.ExtrudeGeometry(sh,{depth:.18,steps:1,bevelEnabled:true,bevelSize:.035,bevelThickness:.025,bevelSegments:1,curveSegments:9});
        geo.rotateX(-Math.PI/2);const g=group(x,.026,z);g.rotation.y=a;g.scale.setScalar(s);
        const a0=geo.attributes.position;
        for(let i=0;i<a0.count;i++){
          const x=a0.getX(i),z=a0.getZ(i);a0.setY(i,a0.getY(i)+.022*Math.sin(4.3*x+z)*Math.sin(3*z));
        }
        geo.computeVertexNormals();mesh(geo,stone[0],0,.01,0,1,1,1,g);
      }
      for(const [x,z,a,s] of [[-.8,1.5,.34,1.15],[1.65,3.7,-.52,.84],[-2.05,5.1,1.41,.77]])anchor(x,z,a,s);
      for(let i=0;i<21;i++)rock(stone[i%4],jitter(13),.075,jitter(15)+1,.12+R()*.51,.07+R()*.18,.10+R()*.31);
    }
    // BC013–017: distinct site motifs; these forms are not surveyed plans.
    if(['atlit','kekova','yonaguni','atlantis'].includes(p)){
      const freshStone=(x,z,y,h,L,W,material,skew=.23)=>{
        const shape=new T.Shape();
        const cross=[[-.50,-.25],[-.23,-.53],[.32,-.46],[.55,-.16],[.45,.34],[.15,.52],[-.42,.42]];
        cross.forEach(([u,v],j)=>{
          const u0=(u+jitter(skew))*L,v0=(v+jitter(skew))*W;
          if(j===0)shape.moveTo(u0,v0);else shape.lineTo(u0,v0);
        });shape.closePath();
        const geo=new T.ExtrudeGeometry(shape,{depth:h,steps:1,bevelEnabled:true,bevelThickness:Math.min(.058,h*.19),bevelSize:.053,bevelSegments:1});
        geo.rotateX(-Math.PI/2);
        const p0=geo.attributes.position;
        for(let i=0;i<p0.count;i++){
          const X=p0.getX(i),Y=p0.getY(i),Z=p0.getZ(i);
          p0.setY(i,Y+.052*Math.sin(2*X+Z)+.034*Math.cos(.8*X-2*Z));
          p0.setX(i,X+.10*Y*Math.sin(.5+Z));
        }geo.computeVertexNormals();
        const tint=new T.Color(material),c=tint.clone(),rgb=new Float32Array(p0.count*3);
        for(let i=0;i<p0.count;i++){
          const X=p0.getX(i)+x,Y=p0.getY(i),Z=p0.getZ(i)+z;
          const mottling=1+.10*Math.sin(X*2.7+Z*.53)-.11*Math.cos(Z*3.35-Y*.4);
          c.copy(tint).multiplyScalar(mottling).lerp(new T.Color('#838778'),.23/(1+2.7*Y*Y));c.toArray(rgb,3*i);
        }
        geo.setAttribute('color',new T.BufferAttribute(rgb,3));
        const m=mesh(geo,material,x,y,z);m.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.91});return m;
      };
      if(p==='atlit'){
        for(let j=0;j<7;j++){
          const a=(-.67+j*.83),x=Math.cos(a)*(2.45+jitter(.26)),z=Math.sin(a)*(2.2+jitter(.28)),h=.84+R()*.85;
          const b=freshStone(x,z,-.26,h,.52+R()*.64,.37+R()*.37,tone(1+j%2),.18);
          b.rotation.set(jitter(.40),-a+jitter(.22),jitter(.31));
        }
        const inner=freshStone(-.15,.12,-.18,.14,1.34,.83,tone(2));inner.rotation.y=.6;
        for(const [x,z,dx,dz,n] of [[-6,-2.7,1,0,6],[-6,1.6,1,0,5],[3.8,-4.5,.15,.72,6],[7.1,-4.4,-.7,.05,5]]){
          for(let i=0;i<n;i++)if(i!==2)freshStone(x+dx*i,z+dz*i,-.18,.16+R()*.17,.74,.60,tone(1+i%2));
        }
        const well=group(4.7,0,4.1);
        const ring=cyl(tone(0),0,-.14,0,.095,1.0,.95,18,well);
        ring.material=new T.MeshStandardMaterial({color:'#46443b',roughness:.95});
        for(let i=0;i<21;i++){
          const a=i*6.283/21,r=1.2+jitter(.10);
          const b=freshStone(4.7+r*Math.cos(a),4.1+r*Math.sin(a),-.19,.29+R()*.17,.41,.39,tone(1+i%2));b.rotation.y=a;
        }
      }
      if(p==='kekova'){
        // One hillside with discontinuous cuts; not a free-standing stairway.
        plane(tone(2),0,root,(x,z)=>{
          const axis=x-.08*z,amp=Math.max(0,1-Math.abs(z+3.5)/14);
          return -.4+amp*3.6/(1+Math.exp(-1.4*(axis+2.0)))+.29*amp*Math.sin(.84*z+1.2*x);
        },48);
        for(let j=0;j<4;j++){
          const e=1.18+j*.56;
          for(let k=0;k<5;k++){
            const b=freshStone(e-6,(-2+k)*2.42-3.7,-.37+j*.59,1.05+j*.16,2.55+j*.14,3.65,tone(1+(j+k)%2),.15);
            b.rotation.y=.08+jitter(.14);
          }
        }
        for(let j=0;j<9;j++){
          const b=freshStone(-4.7+j*.46,3.15+.13*Math.sin(j*.67),-.22+j*.19,.35, .68,1.54+R()*.21,tone(1+j%2),.12);
          b.rotation.y=.04+jitter(.07);
        }
        for(const [x,z,dx,dz,n] of [[-.22,.2,.72,.05,8],[3.9,.3,.04,.78,7],[4.9,-3.1,.72,.12,4]]){
          for(let k=0;k<n;k++)if(k!==2&&k!==6)freshStone(x+dx*k,z+dz*k,-.18,.22+R()*.13,.74,.70,tone(1+k%2));
        }
      }
      if(p==='yonaguni'){
        // Offset bedrock shelves with a few straight fractures, not masonry/stairs.
        for(let j=0;j<7;j++){
          const y=-.39+j*.58,z=-4.4+j*.19;
          const b=freshStone(-1.55+j*.18,z,y,.73-j*.012,16.1-j*1.37,13.2-j*1.00,tone(1+j%2),.09);
          b.rotation.y=.14+j*.039;
          if(j<5)freshStone(4.7-j*.53,3.7-j*.88,y-.1,.62,3.65,3.2,tone(1+j%2),.18).rotation.y=-.31+j*.04;
        }
        for(let i=0;i<18;i++){
          const x=jitter(23),z=jitter(7)+5.3;
          freshStone(x,z,-.27,.10+R()*.32,.3+R()*1.50,.20+R()*1.24,tone(1+i%2),.29).rotation.y=jitter(1.7);
        }
      }
      if(p==='atlantis'){
        // Legend, not underwater archaeology. Leave channels between land rings.
        const ring=(r,w,h,base,n,phase,color)=>{
          for(let i=0;i<n;i++){
            const a=(i+phase)*2*Math.PI/n,ra=r+jitter(.21);
            const b=freshStone(Math.cos(a)*ra,Math.sin(a)*ra,base,h+.05*R(),w,.92*r*2*Math.PI/n,color,.075);
            b.rotation.y=-a;
          }
        };
        ring(3.55,1.13,.33,-.24,42,.25,tone(1));
        ring(6.18,1.25,.22,-.22,56,.12,tone(2));
        ring(9.2,1.45,.23,-.24,68,.52,tone(1));
        const par=group(0,-.07,0);
        cyl(tone(1),0,.20,0,.43,2.68,2.7,28,par);
        cyl(tone(2),0,.57,0,.34,2.29,2.52,28,par);
        for(let i=0;i<9;i++){
          if(i===3||i===8)continue;
          const a=i*6.283/9;
          const b=column(1.81*Math.cos(a),1.81*Math.sin(a),.24,1.7+R()*.65,tone(1),'fluted');
          if(i===6)b.rotation.z=.20;
        }
        arch(.08,-.6,.79,.34,.77,tone(2),.20);
        for(const z of [2.9,4.7,7.3])freshStone(0,z,-.07,.26,1.13,1.64,tone(2));
      }
    }
    if(p==='doggerland'){
      // A visibly incised palaeochannel, not a surveyed bathymetry or intact trees.
      const trace=x=>1.9*Math.sin(x*.14)-x*.14;
      const relief=(x,z)=>.55+.25*Math.sin(x*.12)+.13*Math.cos(z*.31)-2.10*Math.exp(-((z-trace(x))**2)/5.1)+.58*Math.exp(-((z-trace(x)-4.7)**2)/43)+.14*Math.sin(1.2*x+z)*Math.cos(.86*z);
      const terrain=plane(tone(0),-.24,root,relief,63);
      const a=terrain.geometry.attributes.position,c0=new T.Color('#645b49'),c1=new T.Color('#8d805d'),c2=new T.Color('#566355'),car=new Float32Array(a.count*3);
      for(let i=0;i<a.count;i++){
        const x=a.getX(i),z=a.getZ(i),u=.5+.15*Math.sin(.53*x+.39*z)+.2*Math.cos(.74*x-.32*z);
        c1.clone().lerp(c0,u+.055*Math.sin(2.2*x+z)).lerp(c2,.41*Math.exp(-((z-trace(x))**2)/5.4)).toArray(car,3*i);
      }
      terrain.geometry.setAttribute('color',new T.BufferAttribute(car,3));
      terrain.material=new T.MeshStandardMaterial({vertexColors:true,roughness:1,side:T.DoubleSide});
      for(let i=0;i<32;i++){
        const x=jitter(31),z=trace(x)+(R()>.5?-1:1)*(2.55+R()*4.5),y=relief(x,z)-.27,h=.18+R()*.52;
        const b=group(x,y,z);b.rotation.y=R()*6.28;
        line('#514b38',[[0,0,0],[.05,h*.6,.04],[.05,h,.11]],.027,b);
        for(let j=0;j<3;j++)line('#555542',[[0,0,0],[jitter(.33),h*.4,jitter(.23)],[jitter(.78),h*.56,jitter(.56)]],.014,b);
      }
      for(let i=0;i<31;i++){
        const x=jitter(32),z=trace(x)+jitter(9);
        rock(tone(i%3),x,relief(x,z)-.28,z,.22+R()*.77,.07+R()*.17,.19+R()*.62);
      }
    }
    dust(140,12,.34,.055);
  } else if(waveTags.has(p)) {
    const amp={ 'pack-ice':.47,'rogue-sea':2.58,'bermuda-storm':1.77,'biolum-surf':.62 }[p];
    waves(amp,tone(0),tone(2),p==='rogue-sea');
    if(p==='pack-ice'){
      // BC019: layered polygonal floes rather than isolated sphere-like ice.
      const floes=[[-7,-5,4.7],[-6,1,3.5],[-10,4,2.7],[1,0,2.8],[4,-5,3.9],[5,2.8,3.3],[-1,-11,3.6],[6,-13,5],[-10,-12,4.8],[8,8,2.4],[-5,8,2.1],[-2,5.2,1.6]];
      for(let i=0;i<35;i++)floes.push([jitter(58),-12-R()*28,.35+R()*2.4]);
      const buildIce=(g,v)=>{
        const n=7+Math.floor(R()*7), pts=[];
        for(let j=0;j<n;j++){
          const a=j*6.283/n+.19*R(),r=.50+.43*R()+.09*Math.sin(j*2.79);
          pts.push([v*r*Math.cos(a),(.66+.07*Math.sin(2*a))*v*r*Math.sin(a)]);
        }
        const shape=new T.Shape();pts.forEach((q,j)=>j?shape.lineTo(...q):shape.moveTo(...q));shape.closePath();
        const slab=new T.ExtrudeGeometry(shape,{depth:.22+v*.076,steps:1,bevelEnabled:true,bevelThickness:.054,bevelSize:.076,bevelSegments:1,material:0,extrudeMaterial:1});
        slab.rotateX(-Math.PI/2);
        const ice=new T.Mesh(slab,[mat(tone(1)),mat(tone(2))]);ice.castShadow=ice.receiveShadow=true;g.add(ice);
        for(let j=0;j<Math.ceil(v*4);j++){
          const a=R()*6.283,r=R()*v*.44,x=Math.cos(a)*r,z=Math.sin(a)*r*.61;
          rock(j%3===0?tone(2):tone(1),x,.24+v*.073,z,.13+R()*.42,.06+R()*.10,.08+R()*.26,g);
        }
        if(v>1.9){
          const h=.24+v*.076;
          line('#9aadb3',[[v*.03,h,-v*.22],[-v*.13,h,-v*.10],[-v*.035,h,v*.055],[-v*.16,h,v*.16]],.017,g);
          line('#a1b2b7',[[-v*.033,h,v*.056],[v*.108,h,v*.061],[v*.173,h,v*.165]],.014,g);
          for(let j=0;j<5;j++)ell('#91adb6',jitter(v*.73),h-.023,jitter(v*.70),.097+R()*.20,.017,.044+R()*.14,g);
        }
      };
      for(const [x,z,v] of floes){
        const g=group(x,0,z);g.rotation.y=R()*6.28;buildIce(g,v);
        updates.push(t=>{g.position.y=.13*Math.sin(t*.63+z*.43);g.rotation.z=.037*Math.sin(t*.31+x);});
      }
      for(let k=0;k<13;k++)foam(jitter(32),jitter(29),.14+R()*.16,.3+R()*2,tone(2),.43);
    }
    if(p==='rogue-sea'||p==='bermuda-storm'||p==='biolum-surf'){
      // BC020, 021, 026: fine crest particles follow the same analytic height as the sea.
      // These are illustrative wave shapes, never an estimate of a historical wave or storm.
      const mode=p==='rogue-sea'?0:p==='bermuda-storm'?1:2;
      const n=[2150,1700,3000][mode], poss=new Float32Array(3*n), origins=[],rgb=new Float32Array(3*n);
      const dark=new T.Color(mode===2?'#167a9b':'#86969f'),light=new T.Color(mode===2?'#86e0ee':'#d8e7e9'),ink=new T.Color();
      for(let i=0;i<n;i++){
        origins.push(jitter(mode===2?41:58),jitter(45),R(),R()*.8+.2);
        ink.copy(dark).lerp(light,R()*R()*.97).toArray(rgb,i*3);
      }
      const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(poss,3));g.setAttribute('color',new T.BufferAttribute(rgb,3));
      const cloud=new T.Points(g,new T.PointsMaterial({vertexColors:true,size:[.075,.11,.067][mode],transparent:true,opacity:mode===2?.9:.66,depthWrite:false,blending:mode===2?T.AdditiveBlending:T.NormalBlending}));
      cloud.frustumCulled=false;root.add(cloud);
      const Y=(x,z,t)=>-.2+amp*(.48*Math.sin(z*.49+t*.68+x*.08)+.20*Math.cos(x*.48-z*.28-t*.43)+.11*Math.sin(x*.88+z*.92+t*.37))+
                            (mode===0?amp*1.65*Math.exp(-((z+4-t*.42)**2)*.26)*Math.exp(-x*x*.0036):0);
      updates.push(t=>{
        for(let i=0;i<n;i++){
          let x=origins[4*i],z=origins[4*i+1],r=origins[4*i+2],v=origins[4*i+3];
          if(mode===0&&i<n*.53)z=-4+t*.42+(r-.5)*2.77+.28*Math.sin(.38*x);
          else{
            const band=Math.round((z*.49+x*.08-1.47)/6.283)*6.283+1.47;
            z=(band-t*.68-x*.08)/.49+(r-.5)*(mode===2?3.5:2.05)+.28*Math.sin(x*.39+t*.34);
            if(mode===2)z+=(.33*Math.sin(x*.62)+.51*Math.cos(x*.15))*v;
          }
          poss[3*i]=x+.11*Math.sin(t*.26+i*.4);poss[3*i+1]=Y(x,z,t)+.025+r*(mode===0?.24:.083);poss[3*i+2]=z;
        }
        g.attributes.position.needsUpdate=true;
      });
      if(mode===1){
        for(let i=0;i<8;i++)ell(['#5c6671','#464f60','#515969'][i%3],-22+i*6.7,8.1+jitter(1.3),-25+jitter(9),5.2+R()*4, .64+R()*.48,3.1+R()*4.2);
        const shaft=group();
        for(let i=0;i<125;i++){
          const x=jitter(40),z=-20+jitter(13),y=2.5+R()*5;
          line('#7893aa',[[x,y,z],[x-.25,y-.63,z+.08]],.012,shaft,true,.20);
        }
        updates.push(t=>{shaft.position.x=.41*Math.sin(t*.45);shaft.position.y=.65*Math.sin(t*.67);});
      }
    }
  } else {
    if(p==='reef'){
      // BC001: a clustered shallow reef shelf and a narrow open sand lane.
      const lift=(x,z)=>-.31+.055*Math.sin(x*.65+z*.4)+.48*Math.exp(-((x+5)**2/37+(z+4)**2/56));
      const reefSand=plane(tone(0),0,root,lift);
      const sandV=reefSand.geometry.attributes.position;
      const sandRgb=new Float32Array(3*sandV.count), c0=new T.Color('#7c917c'), c1=new T.Color('#e2cda9'), sc=new T.Color();
      for(let i=0;i<sandV.count;i++){
        const x=sandV.getX(i),z=sandV.getZ(i), reefShelf=.15*Math.sin(x*.17)*Math.cos(z*.35), rip=.075*Math.sin(z*.44+x*.12), mottling=.11*Math.sin(x*1.81+z*.75)*Math.cos(z*.88-x*.41);
        sc.copy(c0).lerp(c1,Math.max(.1,Math.min(.83,.51+reefShelf+rip+mottling))).toArray(sandRgb,i*3);
      }
      reefSand.geometry.setAttribute('color',new T.BufferAttribute(sandRgb,3));
      reefSand.material=new T.MeshStandardMaterial({color:'#ffffff',vertexColors:true,roughness:.96});
      const st=['#5e7174','#7a7a62','#7e9090','#81927e'];
      const co=['#d87968','#b97d62','#b29868','#a7889b','#bdad83','#aead85'];
      for(let i=0;i<43;i++){
        const x=jitter(28),z=jitter(23)-2.8;if((x>1.6&&x<4.5&&z>-5)||Math.hypot(x-2,z-5)<2.0)continue;
        const r=.55+R()*.82,y=lift(x,z),gx=group(x,y,z);gx.rotation.y=R()*6.3;
        rock(st[i%4],0,.01,0,r*1.24,r*.43,r,gx);
        if(i%3===0){
          const c=co[i%6],count=8;for(let j=0;j<count;j++){
            const a=j*6.28/count,h0=.48+R()*r,w0=.30+R()*.50;
            const base=[Math.cos(a)*w0,.20+R()*.2,Math.sin(a)*w0], tip=[Math.cos(a)*w0*.76,h0+.23,Math.sin(a)*w0*.74];
            line(c,[base,[base[0]*.81,(base[1]+tip[1])*.54,base[2]*.82],tip],r*.059,gx);
            for(let k=0;k<3;k++){
              const off=.20+k*.05;
              line(c,[[tip[0],tip[1]-.20-k*.095,tip[2]],[tip[0]+Math.cos(a+.55*k)*off,tip[1]+k*.032,tip[2]+Math.sin(a+.55*k)*off]],r*.032,gx);
            }
            ell(c,tip[0],tip[1]-.018,tip[2],r*.068,r*.081,r*.061,gx);
          }
        }else if(i%3===1){
          for(let j=0;j<11;j++){
            const a=j*2.40,q=.18+.56*(j/11), rr=r*(.22+.11*R());
            const e=rock(co[i%6],Math.cos(a)*q*r,y*.06+r*.22+(1-q)*r*.64,Math.sin(a)*q*r,rr*1.1,rr*.75,rr,gx);e.rotation.z=jitter(.3);
          }
        }else{
          for(let j=0;j<5;j++){
            const a=j*2.4,q=.24+j*.083;
            const rr=.31+r*.37;const r0=ell(co[i%6],Math.cos(a)*q*r,.35+j*.12*r,Math.sin(a)*q*r,rr,.062,rr*.78,gx);r0.rotation.z=jitter(.21);
          }
        }
      }
      for(let i=0;i<33;i++){
        const x=jitter(25),z=jitter(22), geo=new T.RingGeometry(.13+.08*R(),.24+.09*R(),17);
        geo.rotateX(-Math.PI/2);
        const q=mesh(geo,'#a9e6df',x,lift(x,z)+.026,z,.8+R(),1,.45+R(),root,true,.15);
        const phase=R()*6.28;updates.push(t=>{q.scale.x=1+.22*Math.sin(t*.63+phase);q.rotation.y=.11*Math.sin(t*.49+phase);});
      }
      dust(92,10,.36,.055);
    }
    if(p==='kelp'){
      // BC002: holdfast to fronds, tapered wavy blades, repeated in broken clusters.
      const ground=(x,z)=>-.43+.11*Math.sin(.4*x+.19*z)+.08*Math.sin(.44*z);
      plane(tone(0),0,root,ground);
      for(let j=0;j<35;j++){
        const x=jitter(32),z=jitter(34),s=.21+R()*.8;
        rock(j%2?'#60645a':'#727469',x,ground(x,z)+s*.10,z,s*1.2,s*.49,s*.66);
      }
      const blade=(L,W,color,x,y,sgn,g,phase)=>{
        const v=[], idx=[],N=17;
        for(let j=0;j<=N;j++){
          const u=j/N, ww=W*Math.max(.012,Math.sin(u*Math.PI)**.81);
          for(let k=-1;k<=1;k++){
            v.push(x+sgn*u*L,
              y+u*(.24+L*.16)+Math.sin(u*5+phase)*u*.15+k*ww*Math.sin(u*5)*.11,
              k*ww+.19*Math.sin(u*5+phase)*u);
          }
        }
        for(let j=0;j<N;j++)for(let k=0;k<2;k++){
          const i=j*3+k;idx.push(i,i+1,i+3,i+1,i+4,i+3);
        }
        const b=new T.BufferGeometry();b.setAttribute('position',new T.Float32BufferAttribute(v,3));b.setIndex(idx);b.computeVertexNormals();
        const bladeMesh=mesh(b,color,0,0,0,1,1,1,g);
        bladeMesh.material=new T.MeshStandardMaterial({color,roughness:.83,emissive:color,emissiveIntensity:.26,side:T.DoubleSide});
      };
      const clusters=[[-7,-3],[4,-7],[-5,5],[6,3],[-.3,-12]];
      for(let j=0;j<39;j++){
        const [a,b]=clusters[j%clusters.length],x=a+jitter(6),z=b+jitter(7),h=2.05+R()*6.8;
        const g=group(x,ground(x,z),z),phase=R()*6.3;
        g.rotation.y=R()*6.3;
        const f=.34+R()*.52;
        line(tone(1),[[0,0,0],[-f*.5,h*.31,0],[f*.37,h*.66,0],[f,h,.11]],.034+R()*.018,g);
        for(let k=0;k<7;k++){
          const a=k*6.28/7;line('#7a7247',[[0,.20,0],[Math.cos(a)*.22,.093,Math.sin(a)*.22],[Math.cos(a)*.44,0,Math.sin(a)*.41]],.027,g);
        }
        for(let k=1;k<12;k++){
          const u=k/12,y=u*h,sgn=k%2===0?1:-1,x0=f*(u*.85-.31*Math.sin(u*5)),col=['#788645','#9d884f','#626c3e','#555c38'][k%4];
          const len=.43+(.48+R()*.67)*Math.sin(u*Math.PI*.74);
          blade(len,.16+R()*.105,col,x0,y,sgn,g,phase);
          if(k%2===0)ell('#a49255',x0+sgn*.08,y,0,.079,.067,.063,g);
        }
        updates.push(t=>{g.rotation.z=.081*Math.sin(t*.75+phase);g.rotation.x=.044*Math.cos(t*.54+phase);});
      }
      dust(133,13,.36,.052);
    }
    if(p==='vent'){
      // BC006: irregular mineral chimneys, open apertures and a seeded effluent point field.
      const floor=(x,z)=>-.37+.10*Math.sin(x*.58)*Math.cos(z*.39)+.17*Math.sin(x*.29+z*.2);
      plane(tone(0),0,root,floor);
      for(let j=0;j<49;j++){
        const x=jitter(29),z=jitter(30),s=.12+R()*1.2;
        rock(j%4?'#404746':'#697274',x,floor(x,z),z,s*1.2,s*.43,s);
      }
      const spots=[[-4,-3,3.4],[.7,-3.7,4.5],[2.8,-3.3,2.9],[-2.2,.6,2.0],[4,-.7,2.2],[-5,3,1.45],[.5,2.3,2.35]];
      const sulf=['#53524a','#756c58','#454440','#806f5b','#6b6255'];
      for(let j=0;j<spots.length;j++){
        const [x,z,h]=spots[j],g=group(x,floor(x,z),z),rad=.28+R()*.22, bend=jitter(.58);
        const wall=new T.BufferGeometry(),v=[],tri=[],hue=[],ns=16,ny=17;
        const c=new T.Color(), warm=new T.Color('#827361'), coal=new T.Color('#3f4140');
        for(let n=0;n<=ny;n++){
          const u=n/ny,r0=rad*(1.22-.45*u)+.052*Math.sin(u*16+j);
          for(let k=0;k<ns;k++){
            const a=k*2*Math.PI/ns,r=r0*(.84+.31*R()+.17*Math.sin(3*a+j));
            v.push(bend*u+Math.cos(a)*r,h*u+.054*Math.sin(k*2.2+n*.8),Math.sin(a)*r*1.1+.043*Math.sin(u*12));
            c.copy(coal).lerp(warm,.19+.40*R()+.05*Math.sin(n*.8)).toArray(hue,hue.length);
            if(n<ny){const i=n*ns+k,b=n*ns+(k+1)%ns;tri.push(i,i+ns,b,b,i+ns,b+ns);}
          }
        }
        wall.setAttribute('position',new T.Float32BufferAttribute(v,3));wall.setAttribute('color',new T.Float32BufferAttribute(hue,3));
        wall.setIndex(tri);wall.computeVertexNormals();
        const column=new T.Mesh(wall,new T.MeshStandardMaterial({color:'#ffffff',vertexColors:true,roughness:.94,side:T.DoubleSide}));
        column.castShadow=column.receiveShadow=true;g.add(column);
        for(let k=0;k<9;k++){
          const a=R()*6.28,u=.07+R()*.84,r0=rad*(1.22-.45*u);
          rock(sulf[k%sulf.length],bend*u+Math.cos(a)*r0*.79,u*h,Math.sin(a)*r0*.82,.10+R()*.14,.07+R()*.27,.12+R()*.07,g);
        }
        // An earthen aperture and mineral rim, not a yellow painted cap.
        const rim=mesh(new T.TorusGeometry(rad*.65,.042+rad*.065,6,10),sulf[(j+1)%5],bend,h+.11,0,1,1,1,g);rim.rotation.x=-Math.PI/2;rim.rotation.z=jitter(.12);
        cyl('#262f2e',bend,h+.09,0,.054,rad*.52,rad*.54,10,g);
        const pn=j<4?480:210, rgb=[], bases=[], po=new Float32Array(pn*3);
        for(let k=0;k<pn;k++){bases.push(R(),R()*6.28,R(),R()*.8+.2);const c=new T.Color(k%4===0?'#56605d':'#343c3c');rgb.push(c.r,c.g,c.b);}
        const bg=new T.BufferGeometry();bg.setAttribute('position',new T.BufferAttribute(po,3));bg.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
        const plume=new T.Points(bg,new T.PointsMaterial({vertexColors:true,size:.128+.026*(j%2),transparent:true,opacity:.67,depthWrite:false}));
        plume.frustumCulled=false;g.add(plume);
        updates.push(t=>{
          for(let k=0;k<pn;k++){
            const [u,a,s,w]=bases.slice(4*k,4*k+4),y=((u+t*.10*w)%1+1)%1 * 4.65,r=(.045+y*.145)*s;
            po[3*k]=bend+y*.16+.19*Math.sin(y*.93+t*.21)+Math.cos(a+t*.12)*r;
            po[3*k+1]=h+.085+y;po[3*k+2]=.15*y-.19*Math.sin(y*.37)+Math.sin(a+t*.12)*r;
          }
          bg.attributes.position.needsUpdate=true;
        });
      }
      dust(137,13,.31,.068);
    }
    if(p==='wreck'){
      // BC007: cracked wooden wreck section: bilateral taper of the keel and irregular surviving ribs.
      const y0=(x,z)=>-.39+.095*Math.sin(.3*x+.32*z)+.17*Math.cos(z*.27);
      plane(tone(0),0,root,y0);
      for(let i=0;i<26;i++){const x=jitter(29),z=jitter(29),r=.19+R()*.79;rock(i%3?'#52625c':'#67716a',x,y0(x,z),z,r,r*.47,r);}
      const g=group(0,-.27,-1.62);g.rotation.set(.011,-.36,-.13);
      const timber=['#5f5446','#776554','#685546','#4e5147','#746252','#534b40'];
      const uWidth=z=>(.51+1.57*Math.pow(Math.max(0,1-(z/8.4)**2),.79));
      line('#5e5447',[[0,.08,-8],[0,.075,-3],[0,.08,3],[0,.38,7.9]],.21,g);
      for(let j=0;j<20;j++){
        const z=-7.8+j*.78, w=uWidth(z);
        for(const sign of [-1,1]){
          if((z>-.2&&z<3.8&&sign===1&&j%3!==0)||(j%5===0&&R()<.70))continue;
          const max=.93+R()*.79, x0=sign*w, y=.84+R()*.25;
          line(timber[(j+1)%6],[[sign*.18,.16,z],[x0*.50,.39,z-.007],[x0*.83,y*.73,z-.10],[x0*.98,max,z-.20]],.062+R()*.052,g);
          if(j%3!==0)for(let k=0;k<3;k++){
            if(z>2&&sign===-1&&k===2)continue;
            const B=box(timber[(j+k)%6],x0*(.53+k*.195),.45+.32*k,z+.12,.11,.22,.64+.12*R(),g);
            B.rotation.x=jitter(.13);B.rotation.z=sign*(-.26+k*.075);
          }
        }
      }
      for(let j=0;j<7;j++){
        const x=j*.44-1.33;
        for(let n=0;n<16;n++){
          const z=-6.65+n*.81;
          if(Math.abs(x)>uWidth(z)*.75||z>-.6&&z<3.8&&(j+n)%3!==0||R()< .15)continue;
          const q=box(timber[(j+n)%6],x,.69+R()*.058,z,.36,.102,.73+R()*.045,g);q.rotation.y=jitter(.047);
          if((n+j)%5===0)q.rotation.x=jitter(.15);
          if((j+n)%3===0)line(timber[(j+n+3)%6],[[x-.043,q.position.y+.054,z-.267],[x-.063,q.position.y+.056,z+.025],[x-.031,q.position.y+.054,z+.264]],.011,g);
        }
      }
      const beam=box(timber[0],-.36,.99,-2.70,.16,.18,4.63,g);beam.rotation.set(.12,-.83,-.11);
      for(let j=0;j<23;j++){
        const s=.22+R()*.89,x=jitter(10.7),z=jitter(19);
        if(Math.abs(x)<uWidth(z)+.4&&Math.abs(z)<8)continue;
        const b=box(timber[j%6],x,y0(x,z)+.1,z,.17+s*.09,.10,s*2.1);b.rotation.y=R()*6.3;
      }
      dust(188,14,.40,.074);
    }
    if(p==='hadal'){
      // BC018: sediment-dominated hadal floor, with banks receding out of the lamp cone.
      // Heights and camera distances are exhibition units, explicitly not trench bathymetry.
      const g=new T.PlaneGeometry(56,56,228,228);g.rotateX(-Math.PI/2);
      const a=g.attributes.position, rgb=new Float32Array(a.count*3);
      const normalNoise=(x,z)=>.56*Math.sin(.58*x+.25*z)+.27*Math.sin(1.42*z-.42*x)+.17*Math.sin(2.16*x+1.55*z);
      const level=(x,z)=>{
        const shift=1.6*Math.sin(z*.148)+.16*z+.28*Math.sin(z*.67);
        const edge=Math.max(0,Math.abs(x-shift)-4.51-1.2*Math.sin(z*.28)-.41*Math.cos(z*.59+x*.6));
        const pockets=.035*Math.cos(4.33*x+.25*z+1.95*Math.sin(2*z))*Math.sin(2.61*z-x*.6);
        const lowShelf=.32*Math.exp(-((x+2.34+.95*Math.cos(z*1.15))**2/.81+(z+2.93)**2/9));
        return -.29+.66*pockets+lowShelf+.028*z+.10*normalNoise(x,z)+.048*Math.sin(z*.91+x*.33)+(.153+.039*Math.cos(z*.51)+.027*normalNoise(x,z))*edge**1.22;
      };
      const dim=new T.Color(tone(0)), lit=new T.Color(tone(1)), gray=new T.Color(tone(2)), col=new T.Color();
      for(let i=0;i<a.count;i++){
        const x=a.getX(i),z=a.getZ(i),y=level(x,z);a.setY(i,y);
        const breakup=.14*(normalNoise(x+12,z-7)+1)+.06*Math.cos(3.0*z+Math.sin(x))+.04*Math.sin(5.1*x-.3*z);
        const beam=Math.exp(-((x-1.1)**2/39+(z-1.6)**2/160));
        const ridge=Math.min(.19,Math.max(0,y*.028));
        col.copy(dim).lerp(lit,Math.max(0,Math.min(.95,beam*.76+breakup*.42+ridge))).lerp(gray,.06+Math.max(0,breakup*.32));
        col.toArray(rgb,i*3);
      }
      g.setAttribute('color',new T.BufferAttribute(rgb,3));g.computeVertexNormals();
      const texN=384,grayPixels=new Uint8Array(texN*texN*4),tau=Math.PI*2;
      let state=d.seed>>>0;
      for(let z=0;z<texN;z++)for(let x=0;x<texN;x++){
        state=(Math.imul(1664525,state)+1013904223)>>>0;
        const i=4*(z*texN+x), f=x/texN*tau, q=z/texN*tau;
        const v=Math.round(171+16*Math.sin(2*f+3*q+Math.cos(f*4))+13*Math.cos(f-5*q+Math.cos(f*7))+8*Math.sin(17*q+Math.sin(3*f))+((state>>>24)-128)*.36);
        grayPixels[i]=grayPixels[i+1]=grayPixels[i+2]=v;grayPixels[i+3]=255;
      }
      const micro=new T.DataTexture(grayPixels,texN,texN,T.RGBAFormat);micro.wrapS=micro.wrapT=T.RepeatWrapping;
      micro.repeat.set(9,9);micro.magFilter=T.LinearFilter;micro.minFilter=T.LinearMipmapLinearFilter;micro.generateMipmaps=true;micro.needsUpdate=true;
      const bed=new T.Mesh(g,new T.MeshStandardMaterial({color:'#fff8ec',vertexColors:true,roughness:.97,map:micro,bumpMap:micro,bumpScale:.17}));bed.name='silt';bed.receiveShadow=bed.castShadow=true;root.add(bed);
      // Sediment protrusions only: a sparse, low-relief population softened by deposition.
      // Limit hard exposed rock to the margins instead of scattering boulders across the basin.
      const noduleCols=['#514d48','#665e54','#71685d','#736d5c','#4d4c49'];
      for(let i=0;i<97;i++){
        const x=jitter(15),z=jitter(16)-1,s=.023+.069*(R()**3.2),h=s*(.18+R()*.28);
        const v=rock(noduleCols[i%5],x,level(x,z)+h*.075,z,s,h,s*(.44+R()*.67));
        v.rotation.z=jitter(.28);v.rotation.x=jitter(.16);
      }
      for(let i=0;i<23;i++){
        const x=(i%2?1:-1)*(6.2+R()*6.9),z=-6+jitter(33),s=.29+R()*1.22,h=s*(.16+R()*.32);
        const v=rock(tone(i%7===0?0:3),x,level(x,z)+h*.14,z,s*(.78+R()),h,s*(.49+R()));
        v.rotation.z=jitter(.31);
      }
      // Eroded patches on one side only. Sink the lower edge into the fines.
      for(let j=0;j<13;j++){
        const x=-2.25+.65*Math.cos(j*.79)+jitter(.87),z=-2.8+jitter(1.54);
        const r=.037+.176*R()**1.9;
        const patch=rock(noduleCols[j%5],x,level(x,z)-.014,z,r,r*(.27+.44*R()),r*(.64+.35*R()));
        patch.rotation.x=jitter(.32);patch.rotation.z=jitter(.61);
      }
      // A constrained lamp pool hints at documentary vehicle lighting, never sunlight.
      const lamp=new T.SpotLight('#f4f7ff',218,18,Math.PI*.226,.83,1.63);
      lamp.name='inspection-light';lamp.castShadow=true;
      lamp.shadow.mapSize.set(1024,1024);lamp.shadow.bias=-.00019;
      lamp.shadow.normalBias=.007;lamp.shadow.camera.near=.2;
      lamp.position.set(-2.1,3.2,4.62);lamp.target.position.set(.72,-.4,-2.94);
      root.add(lamp,lamp.target);
      dust(440,7,.26,.025,'#a9bbc2',18);
      const motes=root.children.at(-1);
      motes.name='hadal-motes';
      motes.material.onBeforeCompile=shader=>{
        shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',
          'diffuseColor.a*=1.-smoothstep(.04,.5,length(gl_PointCoord-.5));\n#include <opaque_fragment>');
      };
      const scatterLight=new T.PointLight('#7cadd4',9,11,1.6);
      scatterLight.position.set(3.25,2.89,2.3);root.add(scatterLight);
    }
    if(p==='sargasso'){
      waves(.38,tone(0),tone(2));
      const fields=[[-9,3],[-4,2],[-1,4],[2,1],[5,-1],[9,-3],[12,-5],[6,5]];
      const frondGeo=new T.SphereGeometry(1,7,4);
      for(let i=0;i<fields.length;i++){
        const [x,z]=fields[i],g=group(x,.13,z);
        const col=['#716644','#897445','#aa8e51','#8d8253'];
        for(let j=0;j<17;j++){
          const f=j*2.399,c=.25+.59*Math.sqrt(j),a=Math.sin(f)*c,b=Math.cos(f)*c*.54,v=.5+R()*.66;
          const plant=group(a,R()*.075,b,g);plant.rotation.y=f;
          line(col[(i+j)%4],[[0,0,-.32*v],[.12,.03,0],[-.14,.08,.40*v]],.022,plant);
          for(let k=0;k<5;k++){
            const side=k%2?-1:1,zz=-.23+k*.14;
            mesh(frondGeo,col[k%4],side*.11,.064,zz,.16*v,.024,.079*v,plant).rotation.y=side*.43;
            if(k%2===0)mesh(frondGeo,col[2],side*.065,.064,zz+.06,.042,.042,.044,plant);
          }
        }
        updates.push(t=>{g.position.y=-.13+.14*Math.sin(z*.49+t*.68+x*.08)+.066*Math.cos(x*.48-z*.28-t*.43);g.rotation.x=.082*Math.sin(t*.58+z);});
      }
    }
    if(p==='bluehole'){
      // A continuous karst wall/floor, not rings of submerged pebbles.
      const radius=(a)=>7.5+.55*Math.sin(a*3+.2)+.40*Math.cos(a*7);
      const h=(x,z)=>{
        const a=Math.atan2(z,x),r=Math.hypot(x,z),R0=radius(a);
        return -10.2+10.0/(1+Math.exp(-(r-R0)*2.21))+.48*Math.sin(x*.79+z*.31)*Math.sin(z*.91)+1.2*Math.cos(4*a+r*.42)*Math.exp(-((r-R0)**2)/8);
      };
      const g=new T.PlaneGeometry(43,43,83,83);g.rotateX(-Math.PI/2);const a=g.attributes.position,colors=new Float32Array(a.count*3), low=new T.Color(tone(3)),u=new T.Color(tone(1)),b=new T.Color(tone(2)),c=new T.Color();
      for(let i=0;i<a.count;i++){
        const x=a.getX(i),z=a.getZ(i),y=h(x,z);
        a.setY(i,y);c.copy(low).lerp(u,Math.max(0,Math.min(1,(y+8.6)/8.7))).lerp(b,.10+.11*Math.sin(z*1.92-x*.31));c.toArray(colors,3*i);
      }
      g.setAttribute('color',new T.BufferAttribute(colors,3));g.computeVertexNormals();
      const m=mesh(g,tone(0),0,0,0);m.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.97,side:T.DoubleSide});
      for(let k=0;k<34;k++){
        const turn=R()*6.283,r=radius(turn)+1.1+R()*3.2,x=Math.cos(turn)*r,z=Math.sin(turn)*r,s=.19+R()*.82;
        rock(tone(1+k%2),x,h(x,z)+.06,z,s,s*.23,s*.63);
      }
      dust(145,12,.35,.066);
    }
    if(p==='brine'){
      // Mottled low beach around a highly local sharp halocline, no dry retaining wall.
      const edge=a=>1+.034*Math.sin(a*4)+.076*Math.cos(a*3+.6)+.016*Math.sin(11*a);
      const rr=(x,z)=>Math.hypot(x*.87,z*1.27),a0=(x,z)=>Math.atan2(z*1.27,x*.87);
      plane(tone(0),0,root,(x,z)=>-.36+.13*Math.exp(-((rr(x,z)-6.1*edge(a0(x,z)))**2)/.68)+.09*Math.sin(.81*x)*Math.cos(.69*z));
      const shape=new T.Shape();
      for(let k=0;k<84;k++){
        const a=k*6.283/84,r=edge(a)*6.12,u=Math.cos(a)*r/ .87,v=Math.sin(a)*r/1.27;
        if(k)shape.lineTo(u,v);else shape.moveTo(u,v);
      }shape.closePath();
      const surface=new T.ShapeGeometry(shape);surface.rotateX(-Math.PI/2);
      const m=mesh(surface,tone(3),0,-.152,0);
      m.material=new T.MeshStandardMaterial({color:'#3b5055',roughness:.29,metalness:.13});
      const prof=[];
      for(let k=0;k<=126;k++){
        const a=k*6.283185307/126,r=6.12*edge(a);
        prof.push([Math.cos(a)*r/.87,-.136+.006*Math.sin(11*a),Math.sin(a)*r/1.27]);
      }
      line('#7b938b',prof,.020,root,true,.48);
      for(let i=0;i<69;i++){
        const a=R()*6.283,r=6.13*edge(a)+R()*.33,x=Math.cos(a)*r/.87,z=Math.sin(a)*r/1.27,s=.057+R()*.166;
        const v=ell(i%3===0?'#7f8b77':'#939288',x,-.145+R()*.05,z,s,.026+R()*.046,s*.49);v.rotation.y=-a;
      }
      for(let i=0;i<24;i++){
        const x=jitter(27),z=jitter(24);
        if(rr(x,z)<7.2)continue;
        const s=.17+R()*.51;rock(tone(i%3),x,-.28,z,s,.07+R()*.12,s*.72);
      }
      dust(155,13,.35,.063);
    }
    if(p==='seamount'){
      const H=(x,z)=>{
        const a=Math.atan2(z+6,x),r=Math.hypot(x*.91,(z+6)*1.1);
        const base=8.3*Math.exp(-(((r+.64*Math.sin(5*a)+.38*Math.cos(9*a))/9)**2));
        return -.56+base+.54*Math.sin(.57*x+z*.3)*Math.sin(z*.73)+.47*Math.sin(7*a)*Math.min(.7,base*.19)+.18*Math.sin(1.7*x+.3*z)*Math.cos(1.5*z);
      };
      const g=new T.PlaneGeometry(57,57,69,69);g.rotateX(-Math.PI/2);const a=g.attributes.position, colors=new Float32Array(a.count*3), c=new T.Color(),c0=new T.Color(tone(0)),c1=new T.Color(tone(2));
      for(let i=0;i<a.count;i++){
        const x=a.getX(i),z=a.getZ(i),y=H(x,z);a.setY(i,y);
        const band=.29+.25*Math.sin(y*1.35+.21*x+z*.18)+.11*Math.sin(x+z*1.6);
        c.copy(c0).lerp(c1,band).toArray(colors,3*i);
      }g.setAttribute('color',new T.BufferAttribute(colors,3));g.computeVertexNormals();
      const m=mesh(g,tone(0),0,0,0);m.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.96,side:T.DoubleSide});
      for(let i=0;i<52;i++){
        const x=jitter(23),z=jitter(22)-5,sz=.18+R()*.69;rock(tone(i%3),x,H(x,z)-.04,z,sz,sz*.38,sz*.77);
      }
      for(let k=0;k<8;k++){
        const x=jitter(18),z=jitter(18)-4;
        const q=group(x,H(x,z),z);
        const h=.37+R()*.83;
        for(let j=0;j<5;j++)line(tone(2),[[0,0,0],[jitter(.32),h*.51,jitter(.27)],[jitter(.74),h*(.85+R()*.25),jitter(.59)]],.034,q);
      }dust(185,13,.36,.075);
    }
    if(p==='snow'){
      // Depth layers plus soft aggregate flecks, not flakes of actual ice.
      const n=1550,bases=[],pA=new Float32Array(3*n),cA=new Float32Array(3*n),color=new T.Color();
      for(let i=0;i<n;i++){
        bases.push(jitter(36),R()*13,jitter(30),R()*.45+.08);
        color.set('#c5d4d6').lerp(new T.Color('#527f97'),i%4*.22).toArray(cA,3*i);
      }
      const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(pA,3));geo.setAttribute('color',new T.BufferAttribute(cA,3));
      const pts=new T.Points(geo,new T.PointsMaterial({vertexColors:true,size:.118,sizeAttenuation:true,transparent:true,opacity:.56,depthWrite:false}));
      pts.frustumCulled=false;root.add(pts);
      updates.push(t=>{for(let i=0;i<n;i++){
        const [x,y,z,v]=bases.slice(i*4,i*4+4);
        pA[3*i]=x+.137*Math.sin(t*.33+i*.16);pA[3*i+1]=((y-t*v)%13+13)%13;pA[3*i+2]=z+.25*Math.cos(t*.13+i);
      }geo.attributes.position.needsUpdate=true;});
      for(const [x,y,z,s0] of [[-1.25,4,3.4,.19],[.6,4.9,1.5,.12],[1.6,3.4,-3.5,.15],[-.7,5.6,-4.1,.11]]){
        const g=group(x,y,z);
        for(let j=0;j<11;j++){
          const theta=j*2.399,rad=R()*s0*.49,r=.032+R()*.052;
          ell(j%3?'#a8bdbf':'#677f87',Math.cos(theta)*rad,jitter(s0*.9),Math.sin(theta)*rad,r,.45*r,r,g);
        }
        updates.push(t=>{g.rotation.y=t*.37+z;g.position.y=y-t*.11;});
      }
    }
    if(p==='overflow'){
      // Schematic density current along a slope, not a visible waterfall in real footage.
      const H=(x,z)=>4.25/(1+Math.exp((z+.5)*.51))+.27*Math.sin(x*.52)*Math.cos(z*.32)-.94*Math.exp(-x*x/23);
      const ground=plane(tone(0),-.28,root,H,49);
      const attr=ground.geometry.attributes.position,rgb=new Float32Array(3*attr.count),c0=new T.Color(tone(1)),c1=new T.Color(tone(3)),color=new T.Color();
      for(let i=0;i<attr.count;i++){
        const x=attr.getX(i),z=attr.getZ(i),shade=.62*Math.exp(-x*x/18)+.14*Math.sin(z*1.14+.5*x);
        color.copy(c0).lerp(c1,.21+shade).toArray(rgb,3*i);
      }
      ground.geometry.setAttribute('color',new T.BufferAttribute(rgb,3));
      ground.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.96,side:T.DoubleSide});
      const n=2100,bases=[],pA=new Float32Array(3*n),cA=new Float32Array(3*n),c=new T.Color();
      for(let i=0;i<n;i++){
        const v=R(),x=(R()+R()+R()-1.5)*5.3;
        bases.push(x,v,.14+R()*.72,R()*.32+.05);
        c.set('#687f87').lerp(new T.Color(tone(2)),R()*.66).toArray(cA,i*3);
      }
      const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(pA,3));geo.setAttribute('color',new T.BufferAttribute(cA,3));
      const pts=new T.Points(geo,new T.PointsMaterial({vertexColors:true,size:.104,transparent:true,opacity:.68,depthWrite:false}));pts.frustumCulled=false;root.add(pts);
      updates.push(t=>{for(let i=0;i<n;i++){
        const [x,a,y,s0]=bases.slice(i*4,i*4+4);
        const z=-12+26*(((a+t*s0*.19)%1+1)%1);
        const X=x*(1+.34*Math.tanh(z*.22))+.49*Math.sin(z*.43+i*.08);
        pA[3*i]=X;pA[3*i+1]=H(X,z)+y-.18;pA[3*i+2]=z;
      }geo.attributes.position.needsUpdate=true;});
      for(let i=0;i<36;i++){
        const x=(i%2?1:-1)*(4+R()*8),z=jitter(25),r=.32+R();
        rock(tone(i%3),x,H(x,z)-.27,z,r,r*.36,r*.89);
      }
    }
    if(p==='neogene'){
      // An illustrative shelf with a rippled sandy channel between eroded benches.
      const bed=(x,z)=>-.43+.33*Math.cos(.67*x+.13*z)+.21*Math.sin(.64*z+.36*x)
        +.045*Math.sin(6.8*z+.28*x*x)+.095*Math.cos(1.5*x-.69*z);
      const geo=new T.PlaneGeometry(42,42,212,212);
      geo.rotateX(-Math.PI/2);
      const pos=geo.attributes.position,colors=[];
      for(let i=0;i<pos.count;i++){
        const x=pos.getX(i),z=pos.getZ(i),y=bed(x,z);
        pos.setY(i,y);
        const sand=new T.Color('#b6a786').lerp(new T.Color('#556e62'),.28-.39*y+.19*Math.sin(.63*x+z)+.07*R());
        const shaft=Math.sin(.73*x+.46*z+.47*Math.sin(z))*.16;
        const wave=.77+shaft+.095*Math.sin(z*6.8+.28*x*x)+.1*Math.sin(3*x+.8*z)+.22*R();
        colors.push(...sand.multiplyScalar(wave).toArray());
      }
      geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals();
      const floor=mesh(geo,tone(0),0,0,0);
      floor.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.94});
      floor.name='shelf';
      // A continuous polygonal outcrop per bench, with ledges in the same mesh.
      function bluff(x,z,w,h,l){
        const v=[],c=[],ix=[],N=18,aspect=R()*6.28;
        const slices=[[-.55,.82],[-.11,1],[.22,.93],[.25,.84],[.29,.95],[.51,.92],[.58,.73],[.63,.85],[.84,.74],[.96,.54],[1,0]];
        for(const [i,[y,r]] of slices.entries()){
          for(let j=0;j<N;j++){
            const a=2*Math.PI*j/N,q=r*(1+.13*Math.sin(4*a+aspect)+.08*Math.sin(7*a)+.047*R());
            v.push(w*(q*Math.cos(a)-.09*y),h*(y+.06*q*Math.sin(a*3+aspect)+.024*q*R()),l*q*Math.sin(a));
            const color=new T.Color(['#555a50','#73664e','#967d59','#413d32','#77634e','#8b7c64','#4c4a3a','#87816b','#756f56','#606a46','#687553'][i]);
            c.push(...color.multiplyScalar(.69+.44*R()).toArray());
            if(!i)continue;
            const a0=(i-1)*N+j,a1=(i-1)*N+(j+1)%N;
            ix.push(a0,a0+N,a1,a1,a0+N,a1+N);
          }
        }
        const b=new T.BufferGeometry();
        b.setAttribute('position',new T.Float32BufferAttribute(v,3));b.setAttribute('color',new T.Float32BufferAttribute(c,3));
        b.setIndex(ix);b.computeVertexNormals();
        const block=mesh(b,tone(1),x,bed(x,z),z);
        block.material=floor.material;block.name='bench';
        // Blend the facet and shared normals to keep bedding legible without razor edges.
        const flat=b.toNonIndexed(),rounded=flat.attributes.normal.clone();
        flat.computeVertexNormals();
        const normals=flat.attributes.normal;
        for(let j=0;j<normals.count;j++){
          const n=new T.Vector3().fromBufferAttribute(normals,j)
            .lerp(new T.Vector3().fromBufferAttribute(rounded,j),.71).normalize();
          normals.setXYZ(j,n.x,n.y,n.z);
        }
        block.geometry=flat;
        block.rotation.z=.06*Math.sin(z);
      }
      for(const s of [-1,1])for(let j=0;j<14;j++){
        const z=6-j*1.32,x=s*(4.23+1.27*Math.cos(j*.77)+R()*2);
        bluff(x,z,.9+R()*2,.68+R()*1.95,1.35+R());
      }
      for(let j=0;j<12;j++)bluff(j*2.3-12,-13+jitter(4),2.2+R(),2.1+R()*3,2+R());
      const shell=new T.SphereGeometry(1,9,4,0,Math.PI*2,0,Math.PI*.49);
      for(let i=0;i<240;i++){
        const x=jitter(16),z=jitter(20)-2,w=.045+.24*R()**2;
        const piece=rock(tone(i%2),x,bed(x,z)-.023,z,w,.51*w,.84*w);
        piece.rotation.z=.2*Math.sin(i);
        if(i%4===0){
          const u=x+.49*Math.sin(i)+.21,k=z+.48*Math.cos(i);
          const s=mesh(shell,i%8?'#bda886':'#ddd0af',u,bed(u,k)-.01,k,.103,.043,.127);
          s.rotation.y=i*.61;
        }
      }
      const gravel=new T.IcosahedronGeometry(1,0);
      for(let i=0;i<780;i++){
        const z=jitter(12),x=jitter(4)+1.04*Math.sin(2*z),w=.012+R()**3*.055;
        const a=mesh(gravel,i%3?tone(1):'#5d5848',x,bed(x,z)-.006,z,w,w*.59,w*.76);
        a.rotation.y=i*.7;
      }
      // Small tufts rooted in the channel margin. No taxonomic attribution.
      for(let i=0;i<31;i++){
        const x=(i%2?1:-1)*(1.05+R()*1.02),z=5-R()*14;
        const tuft=group(x,bed(x,z)-.04,z);tuft.name='tuft';
        for(let j=0;j<5;j++){
          const a=1.257*j,h=.27+R()*.72;
          const blade=mesh(new T.PlaneGeometry(.067,h,1,8),j%2?'#7c9553':'#638456',0,h/2,0,1,1,1,tuft);
          const v=blade.geometry.attributes.position;
          for(let k=0;k<v.count;k++){
            const u=v.getY(k)/h+.5;
            v.setX(k,v.getX(k)*(1-u**3)+u*u*h*.48+.048*Math.sin(u*7.5+j)*u);
          }
          blade.geometry.computeVertexNormals();
          blade.rotation.y=a;
          blade.material.emissive.set('#1c3017');
        }
        updates.push(t=>tuft.rotation.z=.22*Math.sin(1.7*t+.41*z));
      }
      dust(640,7,.39,.034,'#c5d7b7',26);
    }
    if(p==='mesozoic'){
      plane(tone(0),-.40,root,(x,z)=>.22*Math.sin(x*.18)+.39*Math.cos(z*.24));
      scatter(34,42,.86);
      // BC029: generalized shelf, with extinct cephalopod silhouettes as corroborating context.
      // No index fossil/species attribution or conflation of two ages.
      for(let i=0;i<14;i++){
        const x=i<4?-2.7+i*1.6:jitter(19),z=i<4?3.9+(i%2)*1.2:jitter(18),ground=-.40+.22*Math.sin(x*.18)+.39*Math.cos(z*.24),g=group(x,ground+.081+R()*.066,z);
        g.rotation.set(1.49,jitter(.28),R()*6.28);
        const K=.60+R()*.66,n=39,pts=[];
        for(let j=0;j<n;j++){
          const u=j/(n-1),a=u*Math.PI*3.8,r=K*(.08+.61*u*u);
          pts.push([Math.sin(a)*r,Math.cos(a)*r,0]);
          if(j>16&&j%3===0)ell(tone(1),Math.sin(a)*r,Math.cos(a)*r,.02,.107*K,.1*K,.094*K,g);
        }
        line(i%2?tone(2):'#ae9874',pts,.095*K,g);
      }
      for(let i=0;i<20;i++){
        const x=jitter(24),z=-3-R()*9,s=.58+R()*.91;
        rock(tone(i%3),x,-.12+.08*R(),z,s,s*.27,s*.81);
      }
      dust(190,18,.36,.076);
    }
  }
  if(!root.children.length)throw Error('Unhandled BC template: '+p);
  if(p==='neogene'){
    const background=new T.Color('#165569');
    const cameras=[[[2.3,4.8,9],[0,.37,-2]],[[.3,1.25,4.5],[-2,.43,-2.2]],[[.1,12,4.2],[0,0,-1.8]]].map(([position,target])=>({position,target}));
    const update=t=>updates.forEach(fn=>fn(t));
    update(0);
    return {group:root,update,background,fog:new T.FogExp2(background,.067),cameras};
  }
  if(p==='hadal'){
    const background=new T.Color('#081624');
    const cameras=[[[3.4,4.35,8.11],[.46,.45,-3.4]],[[-1.84,1.03,4.41],[.11,-.37,-2.5]],
      [[-1.24,8.3,4.76],[.04,-.1,-1.73]]].map(([position,target])=>({position,target}));
    const update=t=>updates.forEach(fn=>fn(t));update(0);
    return {group:root,update,cameras,background,fog:new T.FogExp2(background,.068)};
  }
  const bg=new T.Color(d.background), depth=Number(d.fogFar||46);
  const fog=new T.Fog(bg, d.fogNear??3, depth);
  const cameras=(d.cameras??[[[11,7,15],[0,.7,0]],[[-11,3.5,15],[0,1.1,-2]],[[.9,19,11],[0,0,0]]]).map(v=>({position:v[0],target:v[1]}));
  function update(t=0){for(const fn of updates)fn(Number.isFinite(t)?t:0);}
  update(0);
  return {group:root,update,background:bg,fog,cameras};
}
