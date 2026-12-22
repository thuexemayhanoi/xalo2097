// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC : in-scattering ray march (window shafts, weld glow, headlight cones, exhaust plume)
#include <math.h>
#include <string.h>
static inline float h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float u=x-i,v=y-j,w=z-k;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
 float a=h3(i,j,k)*(1-u)+h3(i+1,j,k)*u,b=h3(i,j+1,k)*(1-u)+h3(i+1,j+1,k)*u,c=h3(i,j,k+1)*(1-u)+h3(i+1,j,k+1)*u,d=h3(i,j+1,k+1)*(1-u)+h3(i+1,j+1,k+1)*u;
 return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w;}
static inline int seg_box(const float*p,const float*q,const float*lo,const float*hi){float t0=0,t1=1;for(int i=0;i<3;i++){float d=q[i]-p[i];if(fabsf(d)<1e-6f){if(p[i]<lo[i]||p[i]>hi[i])return 0;continue;}float a=(lo[i]-p[i])/d,b=(hi[i]-p[i])/d;if(a>b){float t=a;a=b;b=t;}if(a>t0)t0=a;if(b<t1)t1=b;if(t0>t1)return 0;}return 1;}
// cam: 3x4 row major (cam->world); out: H*W*4 groups: ambient shafts, weld, head, transmittance
void fog(const float*cam,float lens,int W,int H,const float*depth,float time,const float*weld,int hon,float puff,float*out,int steps,int seed){
 const float lo[2][3]={{-1.1f,-2.95f,.55f},{-1.18f,-.8f,.45f}},hi[2][3]={{1.1f,-1.05f,2.62f},{1.18f,3.45f,1.95f}};
 const float wy[3]={-3.65f,-.15f,3.35f}; const float hp[2][3]={{-.80f,-2.88f,1.10f},{.80f,-2.88f,1.10f}},hd[2][3]={{-.03f,-.990f,-.139f},{.03f,-.990f,-.139f}};
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float sx=((x+.5f)/W-.5f)*36.f/lens,sy=-((y+.5f)/H-.5f)*36.f/lens*H/W; float dc[3]={sx,sy,-1},d[3],o[3];
  for(int i=0;i<3;i++){d[i]=cam[i*4]*dc[0]+cam[i*4+1]*dc[1]+cam[i*4+2]*dc[2];o[i]=cam[i*4+3];}
  float z=depth[y*W+x]; if(z>16)z=16; float len=sqrtf(sx*sx+sy*sy+1); float jit=h3(x,y,seed); float dz=z/steps,ds=dz*len; float a=0,w=0,h=0,T=1;
  for(int s=0;s<steps;s++){ float t=(s+jit)*dz; float p[3]={o[0]+d[0]*t,o[1]+d[1]*t,o[2]+d[2]*t}; if(p[2]<0||p[2]>5.2f)continue;
   float n=vn(p[0]*.9f+time*.10f,p[1]*.9f-time*.07f,p[2]*1.1f-time*.12f)*.6f+vn(p[0]*2.6f-time*.2f,p[1]*2.6f,p[2]*2.6f-time*.30f)*.4f; n=(n-.28f)*2.2f; if(n<.08f)n=.08f; float den=.045f*n*(1.15f-.12f*p[2]);
   float pl=0; if(puff>0){ // exhaust plume from the stack behind the cab, drifting forward and up
     float zz=p[2]-2.75f; if(zz>-.1f&&zz<2.6f){float r=.15f+.42f*zz; float cx=.80f+.22f*sinf(zz*2.1f-time*1.6f),cy=-.9f-.62f*zz; float dd=((p[0]-cx)*(p[0]-cx)+(p[1]-cy)*(p[1]-cy))/(r*r); float m=vn(p[0]*3.4f,p[1]*3.4f,p[2]*2.6f-time*2.6f); pl=2.6f*puff*expf(-dd)*fmaxf(0,m*1.9f-.45f)*fminf(1,fmaxf(0,puff*3.2f-zz)); } }
   float dt=den+pl; 
   // moonlight shafts: trace back towards the windows
   {float L[3]={5.9f,1.2f,3.3f}; float k=(6.2f-p[0])/L[0]; if(k>0){float yy=p[1]+L[1]*k,zz=p[2]+L[2]*k; if(zz>2.1f&&zz<4.5f)for(int i=0;i<3;i++){float e=yy-wy[i]; if(fabsf(e)<1.0f){float g1=(1.0f-fabsf(e))/.45f,g2=fminf(zz-2.1f,4.5f-zz)/.5f; g1=g1>1?1:g1; g2=g2>1?1:g2; float b=g1*g1*(3-2*g1)*g2*g2*(3-2*g2); b*=fabsf(e)<.03f||fabsf(fabsf(e)-.37f)<.03f||fabsf(zz-3.3f)<.03f||fabsf(zz-2.85f)<.03f||fabsf(zz-3.75f)<.03f?.25f:1.f; float q[3]={6.1f,yy,zz}; if(!seg_box(p,q,lo[0],hi[0])&&!seg_box(p,q,lo[1],hi[1])) a+=T*dt*ds*b*1.0f;}}}}
   a+=T*(dt*.035f+pl*.42f)*ds;
   if(weld){float q=0;for(int i=0;i<3;i++)q+=(p[i]-weld[i])*(p[i]-weld[i]); if(!seg_box(p,weld,lo[0],hi[0])&&!seg_box(p,weld,lo[1],hi[1])) w+=T*dt*ds/(q+.02f);}
   if(hon)for(int i=0;i<2;i++){float v[3]={p[0]-hp[i][0],p[1]-hp[i][1],p[2]-hp[i][2]};float r2=v[0]*v[0]+v[1]*v[1]+v[2]*v[2]+.004f,r=sqrtf(r2);float c=(v[0]*hd[i][0]+v[1]*hd[i][1]+v[2]*hd[i][2])/r; if(c>.80f){float q=(c-.80f)/.20f; q=q*q*q; h+=T*dt*ds*q*1.4f/(r2*.35f+r*.45f+.05f);}}
   T*=expf(-(dt*.30f+pl*.9f)*ds);
  }
  float*O=out+(y*W+x)*4;O[0]=a;O[1]=w;O[2]=h;O[3]=T;}
}
