import * as T from 'three';

// View rays intersect an animated light field near the surface. No opaque
// bottom, shafts with end caps or fixed screen overlays.
export function openOcean(root,scene,random){
 const time={value:0};
 const dome=new T.Mesh(new T.SphereGeometry(135,48,32),new T.ShaderMaterial({
   side:T.BackSide,depthWrite:false,uniforms:{time},
   vertexShader:`
     varying vec3 world;
     void main(){
       world=(modelMatrix*vec4(position,1.)).xyz;
       gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
     }`,
   fragmentShader:`
     uniform float time;
     varying vec3 world;
     float waves(vec2 u){
       float t=time*.36;
       return sin(u.x*.78+u.y*.63+t+sin(u.y*.57-t))*.34+
        sin(u.y*1.37+u.x*.18+t*.74+sin(u.x*.91))*.29+
        sin(u.y*2.2-u.x*1.49+t*1.5)*.15+
        cos(u.x*3.73-u.y*3.64-t*2.)*.09;
     }
     void main(){
       vec3 r=normalize(world-cameraPosition);
       float h=r.y;
       vec2 uv=r.xz*(26.-cameraPosition.y)/max(.19,h)+cameraPosition.xz;
       vec3 light=normalize(vec3(.26,.64,-.73));
       float sun=pow(max(0.,dot(r,light)),11.);
       vec3 c=mix(vec3(.019,.089,.156),vec3(.044,.324,.465),smoothstep(-1.,.13,h));
       c=mix(c,vec3(.2,.657,.747),smoothstep(-.09,.93,h));
       float a=atan(r.x+.12,r.z-.41);
       float b=a*29.+sin(a*18.+.19*time)+3.*h;
       float shaft=pow(.5+.5*sin(b),4.)*.52+pow(.5+.5*sin(1.71*b+.27*time),4.)*.22;
       c+=vec3(.046,.124,.127)*shaft*smoothstep(-.63,.36,h)*(.55+sun);
       vec2 drift=vec2(waves(uv*.36),waves(uv.yx*.48));
       uv+=2.56*drift;
       float n=waves(uv)+.34*waves(3.4*uv)+.31*waves(.57*uv.yx);
       float surf=smoothstep(.15,.66,h);
       c+=vec3(.18,.23,.22)*n*surf;
       c+=vec3(.49,.285,.197)*sun*(.57+.43*n);
       c+=vec3(.18,.18,.119)*surf*smoothstep(.35,.87,n);
       vec3 high=max(c-.67,vec3(0.));
       c=min(c,vec3(.67))+.31*(1.-exp(-high/.31));
       gl_FragColor=vec4(max(c,vec3(.02)),1.);
     }`
 }));
 dome.name='upperWater';dome.renderOrder=-2;root.add(dome);
 const layers=[];
 for(let i=0;i<3;i++){
   const pts=[];
   for(let j=0;j<520;j++)pts.push((random()-.5)*43,random()*26,(random()-.5)*42);
   const geo=new T.BufferGeometry();
   geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));
   const dust=new T.Points(geo,new T.PointsMaterial({color:'#b6e3de',size:.019+i*.009,
     transparent:true,opacity:.21+i*.044,depthWrite:false}));
   dust.material.onBeforeCompile=shader=>{
     shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',
       'diffuseColor.a*=1.-smoothstep(.11,.49,length(gl_PointCoord-.5));\n#include <opaque_fragment>');
   };
   root.add(dust);layers.push(dust);
 }
 function update(t){
   time.value=t;
   layers.forEach((o,i)=>o.position.set(.33*Math.sin(t*.37+i),-.67*Math.sin(.24*t+i),.15*Math.cos(.3*t+i)));
 }
 update(0);
 return {group:root,cameras:scene.cameras.map(([position,target])=>({position,target})),update,
   fog:new T.Fog(scene.background,6,32),background:new T.Color(scene.background)};
}
