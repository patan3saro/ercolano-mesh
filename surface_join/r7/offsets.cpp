// Ercolano. Reversible CT display offsets. BSD-3-Clause.
// No centre-line CT value is used in the choice between positive, zero and negative.
// Missing samples can only suppress a shift. Optional audit values explain the vote.
#include <cstdint>
#include <algorithm>
#include <cmath>
#include <array>
#if defined(__AVX512F__) && defined(__AVX2__)
#include <immintrin.h>
#endif
namespace {
using namespace std;
using Pixel=uint8_t;
struct V{float x,y,z;};
struct D{double x,y,z;};
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline double norm(V a){return sqrt(double(a.x)*a.x+double(a.y)*a.y+double(a.z)*a.z);}
inline V unit(V a){double f=norm(a);return {float(a.x/f),float(a.y/f),float(a.z/f)};}
inline V tangent(V n){
 double a=abs(n.x),b=abs(n.y),c=abs(n.z);
 V axis=a>=min(b,c)&&a<=max(b,c)?V{1,0,0}:b>=min(a,c)&&b<=max(a,c)?V{0,1,0}:V{0,0,1};
 return unit(cross(n,axis));
}
inline double clearance(V u){return 2.001*(fabs(double(u.x))+fabs(double(u.y))+fabs(double(u.z)));}
inline double interp(const Pixel*vol,double x,double y,double z){
 if(!(x>=0&&x<127&&y>=0&&y<127&&z>=0&&z<127))return -1;
 int a=int(x),b=int(y),c=int(z);x-=a;y-=b;z-=c;
 const Pixel* q=vol+(a+(b+c*128)*128);
 auto slice=[&](const Pixel*p){return ((1-x)*p[0]+x*p[1])*(1-y)+((1-x)*p[128]+x*p[129])*y;};
 return slice(q)*(1-z)+slice(q+16384)*z;
}
inline double margin(double a,double b,double c,double d){
 return abs(c-b)-max(5.,max(abs(a-b),abs(c-d)));
}
struct Beam{
 const Pixel* vol;D center;V n;double len;
 inline double at(int i)const{
  double f=i/len;
  return interp(vol,center.x+f*n.x,center.y+f*n.y,center.z+f*n.z);
 }
 inline Beam side(V u,double t)const{
  return {vol,{center.x+t*u.x,center.y+t*u.y,center.z+t*u.z},n,len};
 }
 inline int edge(int i,int h,double*gradient=nullptr)const{
  double a=at(i-3*h),b=at(i-h),c=at(i+h),d=at(i+3*h);
  if(min({a,b,c,d})<=0)return -1;
  if(gradient)*gradient=c-b;
  return margin(a,b,c,d)>0;
 }
};
#include "lane.hpp"
struct Vote{double m[3],fine[3],c[3];};
struct Audit{
 double reason,positive,negative,side_count,scores[2],wins[2],baseline,after,proposed,pitch;
 double each[4][9];
};
static_assert(sizeof(Audit)==48*sizeof(double));
inline double squash(double x){return x/sqrt(36.+x*x);}
inline double saturate(double x){return x/(6+abs(x));}
template<bool fast>
inline bool view(Beam z,Vote&p,const Basis&b,bool explain){
 // Re-use the four samples shared by the two scales.
 double v[27];
#ifdef ERCO_LANES
 double w[8];
 at8(z,b.f,w);
 for(int i=0;i<8;i++)if(w[i]<=0)return false;
 if((fast&&abs(w[7]-w[4])<=5)||(!explain&&abs(w[7]-w[4])<5))return false;
 v[0]=w[0];v[1]=w[1];v[2]=w[2];v[8]=w[3];v[9]=w[4];v[10]=w[5];v[16]=w[6];v[17]=w[7];
 at8(z,b.g,w);
 for(int i=0;i<(fast?4:8);i++)if(w[i]<=0)return false;
 v[18]=w[0];v[24]=w[1];v[25]=w[2];v[26]=w[3];
 if(!fast){
  v[6]=w[4];v[7]=w[5];v[11]=w[6];v[12]=w[7];
  at8(z,b.h,w);
  for(int i=0;i<4;i++)if(w[i]<=0)return false;
  v[14]=w[0];v[15]=w[1];v[19]=w[2];v[20]=w[3];
 }
#else
 v[9]=z.at(-4);v[17]=z.at(4);
 if(min(v[9],v[17])<=0)return false;
 if(fast&&abs(v[9]-v[17])<=5)return false;
 const int mandatory[10]={-3,3,-5,5,-12,12,-11,11,-13,13};
 for(int j:mandatory)if((v[13+j]=z.at(j))<=0)return false;
 if(!fast){
  const int detail[8]={-6,6,-7,7,-2,2,-1,1};
  for(int j:detail)if((v[13+j]=z.at(j))<=0)return false;
 }
#endif
 for(int i=0;i<3;i++){
  p.m[i]=margin(v[i],v[i+8],v[i+16],v[i+24]);
  p.c[i]=v[i+16]-v[i+8];
  p.fine[i]=fast?0:margin(v[i+6],v[i+10],v[i+14],v[i+18]);
 }
 return true;
}
template<bool fast>
inline int decision(const Beam&r,Audit*a){
 constexpr int want=fast?2:4,quorum=fast?2:3;
 int count=0,pos=0,neg=0;
 V u=tangent(r.n);double d=clearance(u);
 if(a)a->pitch=d;
 Vote p[want];Basis b(r);
 for(int j=0;j<want;j++){
  if(j==2){u=unit(cross(r.n,u));d=clearance(u);}
  if(view<fast>(r.side(u,j%2?-d:d),p[count],b,a!=nullptr)){
   auto &t=p[count++];pos+=t.c[1]>5;neg+=t.c[1]<-5;
   if(a)for(int k=0;k<3;k++){
    a->each[j][k]=t.c[k];a->each[j][3+k]=t.m[k];a->each[j][6+k]=t.fine[k];
   }
  }
  if(!a&&max(pos,neg)+(want-1-j)<quorum)return 0;
 }
 if(a){a->side_count=count;a->positive=pos;a->negative=neg;}
 int n=max(pos,neg);
 if(n<quorum){if(a)a->reason=count<quorum?2:3;return 0;}
 const double sign=pos>neg?1:-1;double best=0;int step=0;
 for(int i:{0,2}){
  int aligned=0,wins=0;double score=0;
  for(int k=0;k<count;k++){
   auto &t=p[k];if(t.c[1]*sign<5)continue;
   aligned+=t.c[i]*sign>5;
   if(fast) {
    double gain=abs(t.c[i])-abs(t.c[1]);
    score+=saturate(t.m[i])-saturate(t.m[1])+.12*saturate(gain);
   }else{
    double v=squash(t.m[i]),w=squash(t.m[1]);
    double f=squash(t.fine[i]),g=squash(t.fine[1]);
    double change=v-w+.25*(f-g)+.2*(v*f-w*g);
    wins+=change>0;score+=change;
   }
  }
  if(a){a->scores[i/2]=score;a->wins[i/2]=fast?aligned:wins;}
  if(aligned<n||(!fast&&wins*2<n))continue;
  if(score>best){best=score;step=i-1;}
 }
 if(a){a->proposed=step;a->reason=step?0:4;}
 return step;
}
template<bool fast> inline void read(Beam r,int8_t* result,Audit*a){
 result[0]=0;fill(result+1,result+5,-1);
 if(a)*a={};
 if(!(r.len>1.e-7&&isfinite(r.len))){if(a)a->reason=1;return;}
 int original,detail;two_edges(r,0,original,detail,a?&a->baseline:nullptr);
 result[1]=result[2]=original;result[3]=result[4]=detail;
 if(result[1]<0){if(a)a->reason=1;return;}
 if(a)a->after=a->baseline;
 int dz=decision<fast>(r,a);if(!dz)return;
 int wide,narrow;two_edges(r,dz,wide,narrow,a?&a->after:nullptr);
 if(wide<0||(result[3]>=0&&narrow<0)){if(a){a->reason=5;a->after=a->baseline;}return;}
 result[0]=dz;result[2]=wide;result[4]=narrow;
}
}
extern "C" void offsets(const Pixel* vol,const double* xyz,const float* normals,
                        int count,int fast,int8_t*out,Audit*a){
 for(int i=0;i<count;i++,xyz+=3,normals+=3,out+=5){
  V n={normals[0],normals[1],normals[2]};
  Beam r={vol,{xyz[0],xyz[1],xyz[2]},n,norm(n)};
  if(fast)read<true>(r,out,a?a+i:nullptr);
  else read<false>(r,out,a?a+i:nullptr);
 }
}
