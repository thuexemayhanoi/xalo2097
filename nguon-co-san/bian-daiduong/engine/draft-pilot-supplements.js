import * as T from 'three';
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.68,...o});
const mesh=(g,geo,m,p=[0,0,0],s=[1,1,1])=>{const o=new T.Mesh(geo,m);o.position.set(...p);o.scale.set(...s);o.castShadow=true;o.receiveShadow=true;g.add(o);return o;};
const rng=n=>{const v=Math.sin(n*31.344+2.72)*45721.23;return v-Math.floor(v);};
const box=(g,m,p,s)=>mesh(g,new T.BoxGeometry(...s),m,p);
const pipe=(g,m,p,r,h)=>mesh(g,new T.CylinderGeometry(r,r,h,24),m,p);
export function buildPilotSupplement(d){
 const g=new T.Group();
 if(d.builder==='fossil-tooth'){
    // Serrated crown is a curved tapered shell. Join the two root lobes below
    // the crown rather than extruding two overlapping face silhouettes.
    const crown=new T.BufferGeometry(),pos=[],ix=[],col=[];
    const rows=42,cols=18;
    const rootLine=u=>-.025-.117*(1-u*u)+.014*u;
    for(let side=0;side<2;side++){
      for(let row=0;row<=rows;row++){
        const v=row/rows, serr=row%2===0?0:.014*Math.sin(Math.PI*v)**.35;
        const width=.535*(1-v)**1.12-serr;
        for(let j=0;j<=cols;j++){
          const u=-1+2*j/cols, z=(side?-.060:.104)*(1-u*u)*Math.pow(1-v,.5)+.043*v;
          pos.push(u*Math.max(.002,width)+.062*v*v,rootLine(u)*(1-v)+.783*v,z);
          const color=new T.Color(v<.115?'#6b4e36':'#a69778');
          const grain=(rng(row*101+j)*2-1)*.085;
          color.multiplyScalar(1+grain+v*.07+side*.035);
          col.push(color.r,color.g,color.b);
        }
      }
      const base=side*(rows+1)*(cols+1);
      for(let v=0;v<rows;v++)for(let j=0;j<cols;j++){
        const i=base+v*(cols+1)+j,k=i+cols+1;
        ix.push(...(side?[i,k,i+1,k,k+1,i+1]:[i,i+1,k,k,i+1,k+1]));
      }
    }
    crown.setAttribute('position',new T.Float32BufferAttribute(pos,3));crown.setAttribute('color',new T.Float32BufferAttribute(col,3));crown.setIndex(ix);crown.computeVertexNormals();
    mesh(g,crown,mat('#ffffff',{vertexColors:true,side:T.DoubleSide,roughness:.52}));
    const root=new T.Shape();
    root.moveTo(-.531,-.03);root.quadraticCurveTo(-.558,-.218,-.444,-.355);
    root.bezierCurveTo(-.304,-.394,-.219,-.25,-.053,-.228);
    root.bezierCurveTo(.101,-.235,.257,-.381,.409,-.342);root.quadraticCurveTo(.521,-.268,.535,-.012);
    for(let j=18;j>=0;j--){const u=-1+2*j/18;root.lineTo(.535*u,rootLine(u)+.014);}
    root.closePath();
    const rootGeo=new T.ExtrudeGeometry(root,{depth:.134,steps:2,curveSegments:16,bevelEnabled:true,bevelThickness:.018,bevelSize:.013,bevelSegments:3});
    const rc=[],ra=rootGeo.attributes.position;
    for(let i=0;i<ra.count;i++){const c=new T.Color('#6b503b').multiplyScalar(.91+rng(i)*.18);rc.push(c.r,c.g,c.b);}
    rootGeo.setAttribute('color',new T.Float32BufferAttribute(rc,3));mesh(g,rootGeo,mat('#ffffff',{vertexColors:true,roughness:.9}),[0,0,-.058]);
    return {group:g,update:t=>{g.rotation.y=.09*Math.sin(t*.73);}};
 }
 if(d.builder==='temp-rock-reef'||d.builder==='temperate-rock-reef'){
    const rockColors=['#6a6860','#696f70','#555b63','#817361'];
    const floor=new T.PlaneGeometry(36,31,62,46), pos=floor.attributes.position, fc=[];
    const topo=(x,z)=>.18*Math.sin(z*.47+.18*x)+.15*Math.cos(x*.55)+.11*Math.sin(x*.66+z*.54);
    for(let j=0;j<pos.count;j++){
      const x=pos.getX(j),z=-pos.getY(j);pos.setZ(j,topo(x,z));
      const c=new T.Color('#968875').multiplyScalar(.88+rng(j)*.17);fc.push(c.r,c.g,c.b);
    }
    floor.setAttribute('color',new T.Float32BufferAttribute(fc,3));floor.computeVertexNormals();
    mesh(g,floor,mat('#ffffff',{vertexColors:true}),[0,-.5,0]).rotation.x=-Math.PI/2;
    function outcrop(x,z,sx,sy,sz,j,y=0){
      const b=new T.IcosahedronGeometry(1,2), p=b.attributes.position, cr=[];
      for(let k=0;k<p.count;k++){
        const X=p.getX(k),Y=p.getY(k),Z=p.getZ(k);
        const rough=.075*Math.sin(X*8.2+Y*3.52+Z*5.78+j)+.075*Math.cos(Z*7.5+Y*7.37+j*2);
        p.setXYZ(k,X*(1+rough),Math.round((Y+rough)*12)/12,Z*(1+rough));
        const c=new T.Color(rockColors[j%4]).multiplyScalar(.86+.075*Math.sin(Y*30.8+j)+.14*rng(Math.round((X+Y+Z)*19)+j));cr.push(c.r,c.g,c.b);
      }
      b.setAttribute('color',new T.Float32BufferAttribute(cr,3));b.computeVertexNormals();
      const m=mesh(g,b,mat('#ffffff',{vertexColors:true,roughness:.94}),[x,topo(x,z)-.37+y,z],[sx,sy,sz]);
      m.rotation.set(.1*Math.sin(j),rng(j+11)*.62-.24,.14*Math.cos(j));return m;
    }
    // Rhythmic ledges with a visible sand/rock transition, rather than random boulders filling the camera.
    for(let j=0;j<17;j++){
      const x=-9.5+(j%9)*1.82, z=-7.35+Math.floor(j/9)*2.63+1.1*Math.sin(j*.7);
      outcrop(x,z,1.55+rng(j+5)*1.06,.35+rng(j+3)*.71,.86+rng(j+137)*.74,j);
      if(j%3!==0)outcrop(x+.22,z-.24,1.22+rng(j+25)*.53,.27+rng(j+1)*.38,.68+rng(j+47)*.64,j+31,.45);
    }
    for(let j=0;j<26;j++){
      const x=16*(rng(j+101)-.5),z=13*(rng(j+911)-.5)+1.2;
      outcrop(x,z,.19+rng(j+127)*.64,.12+rng(j+43)*.25,.18+rng(j+227)*.49,j+63);
    }
    const fronds=[];
    for(let j=0;j<27;j++){
      const x=14*(rng(j+301)-.5),z=-8.6+7*rng(j+199);
      const kelp=new T.Group();kelp.position.set(x,-.40+topo(x,z),z);kelp.rotation.y=6.28*rng(j);
      g.add(kelp);
      const h=.46+rng(j+37)*1.6, stalk=new T.CatmullRomCurve3([new T.Vector3(0,0,0),new T.Vector3(-.08,h*.38,0),new T.Vector3(.12,h*.69,.10),new T.Vector3(.27,h,.08)]);
      mesh(kelp,new T.TubeGeometry(stalk,9,.014,6,false),mat('#6c6234'));
      for(let k=0;k<8;k++){
        const v=(k+2)/10,l=.25+rng(j*11+k)*.37,y=v*h,xk=.27*v*v,side=(k%2?1:-1);
        const shape=new T.Shape();shape.moveTo(0,0);shape.quadraticCurveTo(side*l*.48,.17,side*l,.19);shape.quadraticCurveTo(side*l*.62,-.09,0,0);
        const o=mesh(kelp,new T.ShapeGeometry(shape,8),mat(k%2?'#727a43':'#8c7c46',{side:T.DoubleSide}),[xk,y,.05]);o.rotation.y=side*.44;
      }
      fronds.push(kelp);
    }
    return {group:g,background:new T.Color('#245268'),fog:new T.Fog('#245268',7,32),cameras:[{position:[7.8,5.4,12],target:[-1,-.05,-3.6]},{position:[-6.8,2.5,8.8],target:[-2,.45,-4.2]},{position:[-2.6,11.4,8.2],target:[0,.1,-3.2]}],update:t=>fronds.forEach((o,i)=>{o.rotation.x=.12*Math.sin(i+t*.95);o.rotation.z=.08*Math.cos(i+t*.81);})};
 }
 const dark=mat('#2c3c45',{metalness:.21}),blue=mat('#345669'), pale=mat('#adbaae'), yellow=mat('#d6bb61'), glass=mat('#75a9ba',{roughness:.17,metalness:.27}), clip=[];
 if(d.builder==='rov-optics'){
   box(g,blue,[0,0,0],[.73,.37,.29]);
   const seam=mat('#718694',{roughness:.48,metalness:.3});
   for(const y of [-.12,.12])for(const x of [-.31,.31]){
    const screw=pipe(g,seam,[x,y,.157],.024,.022);screw.rotation.x=Math.PI/2;
   }
   box(g,dark,[0,-.156,.132],[.44,.11,.11]);
   const cam=pipe(g,dark,[0,.02,.24],.16,.35);cam.rotation.x=Math.PI/2;
   const lens=pipe(g,glass,[0,.02,.416],.12,.027);lens.rotation.x=Math.PI/2;
   mesh(g,new T.TorusGeometry(.136,.012,10,32),seam,[0,.02,.406]);
   mesh(g,new T.TorusGeometry(.153,.014,10,32),dark,[0,.02,.33]);
   for(const h of [-1,1]){
     box(g,dark,[h*.40,0,.08],[.104,.13,.42]);const lamp=pipe(g,mat('#cee3d8',{emissive:'#8dcdd3',emissiveIntensity:.47}),[h*.40,0,.31],.073,.023);lamp.rotation.x=Math.PI/2;mesh(g,new T.TorusGeometry(.077,.012,8,24),seam,[h*.4,0,.30]);clip.push(lamp);
   }
   box(g,yellow,[0,-.203,0],[.76,.04,.35]);for(const h of [-1,1])box(g,dark,[h*.34,-.261,0],[.09,.078,.33]);
 }else{
   box(g,dark,[0,-.31,0],[.84,.06,.57]);box(g,dark,[0,.31,0],[.84,.06,.57]);
   for(const x of [-.395,.395])for(const z of [-.25,.25])pipe(g,dark,[x,0,z],.017,.64);
   for(const z of [-.25,.25])for(const y of [-.20,.19])box(g,dark,[0,y,z],[.81,.03,.028]);
   for(const x of [-.29,0,.29])for(const z of [-.14,.14]){
    pipe(g,pale,[x,-.01,z],.082,.58);pipe(g,dark,[x,.30,z],.094,.058);pipe(g,blue,[x,-.29,z],.091,.044);
    for(const y of [-.184,.184]){const ring=mesh(g,new T.TorusGeometry(.083,.008,6,20),dark,[x,y,z]);ring.rotation.x=Math.PI/2;}
    const tag=box(g,yellow,[x,.07,z+.081],[.066,.08,.006]);tag.rotation.z=x*.19;
   }
 }
 return {group:g,update:t=>{g.rotation.z=.032*Math.sin(t*.84);clip.forEach(k=>k.material.emissiveIntensity=.46+.09*Math.sin(t*1.1));}};
}
