// A fictional offshore view. World scale is compositional, not a survey.
import * as T from 'three';
const common=`
 varying vec3 world;
 uniform float time;
 const vec3 sun=vec3(-.218,.132,-.967);
 float hash(vec2 v){
   vec3 p=fract(vec3(v.xyx)*vec3(.1031,.11369,.13787));
   p+=dot(p,p.yzx+19.19);
   return fract((p.x+p.y)*p.z);
 }
 float noise2(vec2 v){
   vec2 i=floor(v),u=fract(v);
   u=u*u*(3.-2.*u);
   return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),u.x),u.y);
 }
 float fractal(vec2 uv){
   float val=0.;
   for(int i=0;i<5;i++){
     val+=noise2(uv)*(.5/exp2(float(i)));
     uv=mat2(1.78,.93,-.93,1.78)*uv+3.14;
   }
   return val;
 }
 vec3 sky(vec3 ray){
   float a=max(0.,dot(ray,sun));
   float g=pow(a,17.);
   vec3 base=mix(vec3(.835,.674,.535),vec3(.19,.38,.52),smoothstep(-.03,.42,ray.y));
   base+=vec3(.123,.111,.062)*g;
   base=mix(base,vec3(.96,.865,.635),pow(a,290.));
   return base;
 }
`;
const horizon=`
 void main(){
   vec3 ray=normalize(world-cameraPosition);
   vec3 light=sky(ray);
   vec2 uv=ray.xz*2.5/(.14+max(0.,ray.y));
   float density=fractal(uv+vec2(.018*time,3.5));
   float cloud=smoothstep(.43,.69,density)*smoothstep(.015,.15,ray.y);
   vec3 haze=mix(vec3(.95,.807,.673),vec3(.33,.36,.43),smoothstep(.4,.78,density));
   light=mix(light,haze,cloud*.91);
   float dist=length(ray-normalize(sun));
   light=mix(light,vec3(.978,.937,.754),1.-smoothstep(.017,.021,dist));
   gl_FragColor=vec4(min(vec3(.979),light),1.);
 }`;
const water=`
 varying vec3 slope;
 void main(){
   vec3 eye=normalize(cameraPosition-world);
   vec2 uv=world.xz*vec2(2.65,6.7);
   uv.y+=time*.85;
   float detail=fractal(uv);
   float fade=smoothstep(0.,28.,distance(cameraPosition,world));
   vec2 ripple=vec2(detail-.5,fractal(uv*.77+10.)-.5);
   vec3 n=normalize(slope+vec3(ripple.x,0.,ripple.y)*mix(.77,.09,fade));
   float fresnel=pow(1.-max(dot(n,eye),0.),3.);
   vec3 reflection=reflect(-eye,n);
   float glint=pow(max(0.,dot(reflection,sun)),200.);
   float crest=smoothstep(.21,.42,world.y);
   vec3 body=mix(vec3(.04,.16,.223),vec3(.10,.36,.4),.46+world.y);
   // Low reflected rays pick up the headlands either side of the channel.
   float coast=smoothstep(.065,.28,abs(reflection.x+.18))*(1.-smoothstep(-.02,.13,reflection.y));
   vec3 source=mix(sky(reflection),vec3(.21,.27,.32),coast*.77);
   vec3 light=mix(body,source,.16+.56*fresnel);
   light=mix(light,vec3(.98,.84,.59),glint*.93);
   float spray=noise2(uv*3.7);
   float foam=smoothstep(.58,.85,detail+crest*.165+spray*.134);
   light=mix(light,vec3(.8,.86,.81),foam*crest);
   light=mix(light,vec3(.60,.62,.62),smoothstep(15.,95.,distance(cameraPosition,world))*.74);
   gl_FragColor=vec4(light,1.);
 }`;
export function sailingCoast(root){
 const time={value:0};
 function shader(geo,frag,sea=false){
   const mesh=new T.Mesh(geo,new T.ShaderMaterial({
     uniforms:{time},side:T.DoubleSide,
     vertexShader:`varying vec3 world; varying vec3 slope;
       void main(){
         world=(modelMatrix*vec4(position,1.)).xyz;
         slope=normal;
         gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
       }`,
     fragmentShader:common+frag,
     depthWrite:sea
   }));
   root.add(mesh);return mesh;
 }
 const sky=shader(new T.SphereGeometry(190,40,20),horizon);
 sky.renderOrder=-2;
 // Three ranges fade into the haze, with a clear gap for a ship silhouette.
 for(let k=0;k<3;k++){
   const verts=[],indices=[],colors=[];
   for(let i=0;i<=320;i++){
     const x=(i-160)*.62,u=x+k*18;
     const noise=.52*Math.sin(.34*u)+.23*Math.cos(1.4*u)+.15*Math.cos(3.43*u);
     const y=(3.2+1.43*Math.sin(.172*u)+noise)*(1-.24*k)*T.MathUtils.smoothstep(Math.abs(x+10),5,19);
     const z=-69+14*k+2.7*Math.cos(.17*u);
     verts.push(x,-1,z,x,y-.2,z);
     const color=new T.Color(['#978980','#6e7176','#424f5a'][k]);
     colors.push(...color.toArray(),...color.clone().multiplyScalar(1.27+.11*Math.cos(.33*x)).toArray());
     if(i)indices.push(2*i-2,2*i-1,2*i,2*i-1,2*i+1,2*i);
   }
   const geo=new T.BufferGeometry();
   geo.setAttribute('position',new T.Float32BufferAttribute(verts,3));
   geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.setIndex(indices);
   const coast=new T.Mesh(geo,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,toneMapped:false}));
   coast.name='headland';root.add(coast);
 }
 const geo=new T.PlaneGeometry(1,1,256,272);
 const ocean=shader(geo,water,true);ocean.name='swell';
 const p=geo.attributes.position;
 for(let i=0;i<p.count;i++){
   const u=p.getX(i)*2,v=p.getY(i)+.5;
   p.setXYZ(i,u*(17+91*v**3),0,13-32*v-95*v**5);
 }
 const update=t=>{
   time.value=t;
   for(let i=0;i<p.count;i++){
     const x=p.getX(i),z=p.getZ(i);
     const a=Math.sin(z*.79+x*.27-t*1.12+.38*Math.sin(x*.91));
     const b=Math.cos(x*.95-z*.41+t*.88),c=Math.sin(z*1.93+x*.73-t*1.55);
     p.setY(i,.244*a+.136*b+.067*c+.046*Math.cos(3.6*z-.94*x-1.96*t)+.037*a*a+.027*Math.sin(4.25*x+2.38*z-t*2.04));
   }
   p.needsUpdate=true;geo.computeVertexNormals();
 };
 update(0);
 const cameras=[[[1,2.62,7],[-1,.71,-19]],[[0,1.12,3],[0,1.6,-22]],[[3,7,8],[-1,.28,-12]]]
   .map(([position,target])=>({position,target}));
 return {group:root,update,cameras,background:new T.Color('#89939c')};
}
