// Recover points from lines only: nearest lines vote with their closest approach, densest vote wins, then refine.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float d,t;}V;static int cd(const void*a,const void*b){float x=((V*)a)->d,y=((V*)b)->d;return(x>y)-(x<y);}
static int cf(const void*a,const void*b){float x=*(float*)a,y=*(float*)b;return(x>y)-(x<y);}
float mode(float*t,int k,float h,float*pk){float bs=-1,b=0;for(int i=0;i<k;i++){float s=0,m=0;for(int j=0;j<k;j++){float u=(t[j]-t[i])/h;if(fabsf(u)<3){float w=expf(-.5f*u*u);s+=w;m+=w*t[j];}}if(s>bs){bs=s;b=m/s;}}*pk=bs;return b;}
int main(int c,char**v){int K=atoi(v[1]);float h=atof(v[2]);FILE*f=fopen("room.bin","rb");static float R[20000][7];int n=fread(R,28,20000,f);
 // origin on each line is random so the true point is not given away
 float(*O)[3]=malloc(n*12),*E=malloc(n*4),*NE=malloc(n*4);srand(1);
 for(int i=0;i<n;i++){float s=((float)rand()/RAND_MAX-.5f)*4;for(int a=0;a<3;a++)O[i][a]=R[i][a]+s*R[i][3+a];}
 V*q=malloc(n*sizeof(V));float t[2000];int iters=0;
 for(int it=0;it<=iters;it++){
  for(int i=0;i<n;i++){float*d=R[i]+3;int m=0;
   for(int j=0;j<n;j++)if(j!=i){float*e=R[j]+3,w[3]={O[j][0]-O[i][0],O[j][1]-O[i][1],O[j][2]-O[i][2]};
     float b=d[0]*e[0]+d[1]*e[1]+d[2]*e[2],de=1-b*b;if(de<.05f)continue;
     float wd=w[0]*d[0]+w[1]*d[1]+w[2]*d[2],we=w[0]*e[0]+w[1]*e[1]+w[2]*e[2];
     if(it==0){float ti=(wd-b*we)/de,tj=(b*wd-we)/de;float s=0;int in=1;for(int a=0;a<3;a++){float x=w[a]+tj*e[a]-ti*d[a];s+=x*x;float p=O[i][a]+ti*d[a];float mx[3]={5.05,4.05,2.75};if(p<-.05f||p>mx[a])in=0;}
       if(in){q[m].d=s;q[m++].t=ti;}}
     else{ // distance from the other line's current estimate to this line
       float p[3];float td=0;for(int a=0;a<3;a++){p[a]=w[a]+E[j]*e[a];td+=p[a]*d[a];}float s=0;for(int a=0;a<3;a++){float x=p[a]-td*d[a];s+=x*x;}
       q[m].d=s;q[m++].t=td;}}
   int k=m<K?m:K;qsort(q,m,sizeof(V),cd);for(int j=0;j<k;j++)t[j]=q[j].t;float pk;NE[i]=k?mode(t,k,h,&pk):0;}
  memcpy(E,NE,n*4);float*er=malloc(n*4);int a5=0,a10=0,a25=0;for(int i=0;i<n;i++){float s=0;for(int a=0;a<3;a++){float x=O[i][a]+E[i]*R[i][3+a]-R[i][a];s+=x*x;}er[i]=sqrtf(s);a5+=er[i]<.05;a10+=er[i]<.1;a25+=er[i]<.25;}
  if(it==iters){FILE*g=fopen("err.bin","wb");for(int i=0;i<n;i++){float s=0;for(int a=0;a<3;a++)s+=(O[i][a]+E[i]*R[i][3+a]-R[i][a])*R[i][3+a];fwrite(&s,4,1,g);}fclose(g);}
  qsort(er,n,4,cf);printf("it%d median %.3f <5cm %.1f%% <10cm %.1f%% <25cm %.1f%%\n",it,er[n/2],100.*a5/n,100.*a10/n,100.*a25/n);free(er);}
}
