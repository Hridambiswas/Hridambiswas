#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1000
#define H 540
static float B[H][W][3];static unsigned char O[H][W][3];
static float col[7][3]={{.42,.52,.66},{1.,.62,.20},{.90,.74,.52},{.36,.66,1.},{1.,.86,.45},{.42,.86,.55},{.62,.86,1.}};
static float cx,cy,cz,R[3],U[3],F[3],fl=930;
static int pr(const float*p,float*x,float*y,float*z){float d[3]={p[0]-cx,p[1]-cy,p[2]-cz};*z=d[0]*F[0]+d[1]*F[1]+d[2]*F[2];if(*z<.3)return 0;*x=W*.5f+fl*(d[0]*R[0]+d[1]*R[1]+d[2]*R[2])/ *z;*y=H*.54f-fl*(d[0]*U[0]+d[1]*U[1]+d[2]*U[2])/ *z;return 1;}
static void px(int x,int y,const float*c,float a){if(x<0||y<0||x>=W||y>=H)return;for(int k=0;k<3;k++)B[y][x][k]+=c[k]*a;}
static void dot(float x,float y,float r,const float*c,float a){int x0=x-r*2.6f,x1=x+r*2.6f+1;for(int j=y-r*2.6f;j<=y+r*2.6f+1;j++)for(int i=x0;i<=x1;i++){float q=((i-x)*(i-x)+(j-y)*(j-y))/(r*r);px(i,j,c,a*expf(-q*1.1f));}}
static void line(float x0,float y0,float x1,float y1,const float*c,float a){float dx=x1-x0,dy=y1-y0,L=fmaxf(fabsf(dx),fabsf(dy));int n=L+1;if(n>4000)n=4000;for(int i=0;i<=n;i++){float x=x0+dx*i/n,y=y0+dy*i/n;int X=floorf(x),Y=floorf(y);float u=x-X,v=y-Y;px(X,Y,c,a*(1-u)*(1-v));px(X+1,Y,c,a*u*(1-v));px(X,Y+1,c,a*(1-u)*v);px(X+1,Y+1,c,a*u*v);}}
static float ss(float a,float b,float t){t=(t-a)/(b-a);t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
int main(int c,char**v){int only=c>1?atoi(v[1]):-1;static float P[20000][7],E[20000];FILE*f=fopen("room.bin","rb");int n=fread(P,28,20000,f);f=fopen("err.bin","rb");fread(E,4,n,f);
 float fps=12.5,T=14;int N=T*fps;FILE*o=fopen("frames.raw","wb");static float ph[20000];srand(3);for(int i=0;i<n;i++)ph[i]=(float)rand()/RAND_MAX;
 for(int fr=0;fr<N;fr++){if(only>=0&&fr!=only)continue;float t=fr/fps;memset(B,0,sizeof B);
  float a=.42f*sinf(6.2832f*t/T)+.12f,ra=8.7f;cx=2.5f+ra*sinf(a);cy=2.1f-ra*cosf(a);cz=3.5f+.25f*cosf(6.2832f*t/T);
  float tx=2.5,ty=2.,tz=1.12;F[0]=tx-cx;F[1]=ty-cy;F[2]=tz-cz;float l=sqrtf(F[0]*F[0]+F[1]*F[1]+F[2]*F[2]);for(int k=0;k<3;k++)F[k]/=l;
  l=hypotf(F[0],F[1]);R[0]=F[1]/l;R[1]=-F[0]/l;R[2]=0;U[0]=R[1]*F[2]-R[2]*F[1];U[1]=R[2]*F[0]-R[0]*F[2];U[2]=R[0]*F[1]-R[1]*F[0];
  for(int i=0;i<n;i++){float g=ss(3.0f+ph[i]*1.1f,4.4f+ph[i]*1.1f,t);           // grow into a line
   float at=6.8f+ph[i]*2.6f,rec=ss(at,at+.45f,t),end=ss(13.1f,13.95f,t);          // attacker places a point
   const float*k=col[(int)P[i][6]];float x,y,z;float real=(1-ss(3.f+ph[i]*1.1f,3.6f+ph[i]*1.1f,t))+end;
   if(real>0&&pr(P[i],&x,&y,&z)){float s=8.5f/z;dot(x,y,1.05f*s,k,.82f*real);}
   float la=g*(1-rec)*.050f;if(la>.0005f){float len=6*g;float p[3],q[3],lo=-len,hi=len,mx[3]={5.6,4.6,3.1},mn[3]={-.6,-.6,-.4};
     for(int d=0;d<3;d++){float D=P[i][3+d];if(fabsf(D)<1e-5)continue;float u=(mn[d]-P[i][d])/D,w=(mx[d]-P[i][d])/D;if(u>w){float m=u;u=w;w=m;}if(u>lo)lo=u;if(w<hi)hi=w;}
     for(int d=0;d<3;d++){p[d]=P[i][d]+lo*P[i][3+d];q[d]=P[i][d]+hi*P[i][3+d];}float X,Y,Z;if(pr(p,&x,&y,&z)&&pr(q,&X,&Y,&Z)){float cc[3];for(int d=0;d<3;d++)cc[d]=.45f*k[d]+.55f*(d==0?.62f:d==1?.72f:.9f);line(x,y,X,Y,cc,la*(1+2.5f*(1-g)));}}
   if(rec>0&&end<1){float p[3];for(int d=0;d<3;d++)p[d]=P[i][d]+E[i]*P[i][3+d];int ok=fabsf(E[i])<.1f;static float bad[3]={.55,.18,.16};float fl2=(1-ss(at+.1f,at+1.f,t));
     if(pr(p,&x,&y,&z)){float s=8.5f/z;dot(x,y,(ok?1.05f:.75f)*s*(1+.5f*fl2),ok?k:bad,(ok?.85f:.42f)*rec*(1-end)*(1+.9f*fl2));}}
  }
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float vg=1-.25f*(powf((i-W/2)/(W*.5f),2)+powf((j-H/2)/(H*.5f),2))*.5f;static float bg[3]={13,17,23};for(int k=0;k<3;k++){float q=1-expf(-1.35f*B[j][i][k]);O[j][i][k]=bg[k]+(255-bg[k])*q*vg;}}
  fwrite(O,1,sizeof O,o);}
 printf("%d frames\n",only>=0?1:N);}
