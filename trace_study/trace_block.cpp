// Local sheet proposals in a 128^3 CT crop. Input is raw ZYX uint8.
// Fixed-point depths use 32 counts per voxel. Run one process per crop.
// G. Angelotti et al., Vesuvius Challenge CT Scans of Herculaneum Papyri
// motivated this experiment. No volume or trained weights are embedded.
#ifdef NDEBUG
#error Compile with assertions enabled for bounds and file checks
#endif
#include <cstring>
#include <string>
#include <fstream>
#include <filesystem>
#include <iostream>
#include "close.hpp"
// Surface charts cut on projection conflicts. Original code for PHerc. 800.
// Shared vertices use exact fixed-point depths. No triangle extrapolation.
#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <numeric>
#include <algorithm>
#include <cmath>
#include <string>
#include <cassert>
using namespace std;
struct Raw {uint16_t d[4],t;uint8_t z,g;};
struct Cell {uint16_t d[4],t,z;uint8_t g,kind;};
static_assert(sizeof(Raw)==12&&sizeof(Cell)==14);
constexpr int W=128,N=W*W;
vector<Cell> C;
struct Node {int next,l[4],id;};
vector<Node> A;
vector<int> head(N,-1),vert(N,-1),owner(N,-1);
const int dx[4]={0,1,1,0},dz[4]={0,0,1,1},delta[4]={-W,1,W,-1};
int key(const Cell& c){return c.z*W+c.t;}
int vkey(const Cell& c,int k){return key(c)+dz[k]*W+dx[k];}
void add(const Cell& c){
 int i=C.size(),k=key(c);assert(c.z<W-1&&c.t<W-1);
 C.push_back(c);A.push_back({head[k],{-1,-1,-1,-1},-1});head[k]=i;
}
inline int du(const Cell& c){return int(c.d[1])+c.d[2]-c.d[0]-c.d[3];}
inline int dv(const Cell& c){return int(c.d[3])+c.d[2]-c.d[0]-c.d[1];}
int cost(int i,int j){
 int a=du(C[i])-du(C[j]),b=dv(C[i])-dv(C[j]);return a*a+b*b;
}
void links(){
 for(int i=0;i<int(C.size());++i){
  auto&c=C[i];int k=key(c);
  for(int m=0;m<2;m++){
   if(!m&&!c.z)continue;
   for(int j=head[k+delta[m]];j>=0;j=A[j].next){
    auto&r=C[j];
    if(c.d[m]!=r.d[(m+3)%4]||c.d[m+1]!=r.d[m+2])continue;
    assert(A[i].l[m]<0&&A[j].l[m+2]<0);
    A[i].l[m]=j;A[j].l[m+2]=i;
   }
  }
 }
}
vector<uint8_t> qual;
int threshold;
void quality(){
 qual.resize(C.size());
 for(int i=0;i<int(C.size());i++){
  int count=0;for(int m=0;m<4;m++){
   int a=A[i].l[m],b=A[i].l[(m+1)%4];
   if(a<0||b<0)continue;
   int t=A[a].l[(m+1)%4];if(t<0||t!=A[b].l[m])continue;
   if(max({cost(i,a),cost(i,b),cost(a,t),cost(b,t)})<=threshold)++count;
  }
  qual[i]=count;
 }
}
int clashes=0,pruned=0;
void divide(){
 // Grow 2-by-2 supported nuclei first. Do not propagate along one-cell necks.
 vector<int> q;
 int id=0;
 for(int level=4;level>=0;--level){
 for(int i=0;i<int(C.size());i++){
  if(A[i].id!=-1||qual[i]!=level)continue;
  q.clear();
  auto push=[&](int j){
   if(A[j].id!=-1)return;
   auto& c=C[j];
   for(int a=0;a<4;a++){int v=vert[vkey(c,a)];if(v>=0&&v!=c.d[a]){++clashes;return;}}
   assert(owner[key(c)]<0);
   owner[key(c)]=j;
   for(int a=0;a<4;a++)vert[vkey(c,a)]=c.d[a];
   A[j].id=id;q.push_back(j);
  };
  push(i);
  for(size_t u=0;u<q.size();u++){
   int j=q[u];
   for(int t:A[j].l)if(t>=0&&qual[t]&&cost(j,t)<=threshold)push(t);
  }
  // Permit only a one-cell fringe around each nucleus.
  size_t end=q.size();
  for(size_t u=0;u<end;u++){
   int j=q[u];
   for(int t:A[j].l)if(t>=0&&cost(j,t)<=threshold)push(t);
  }
  // Prevent a nonmanifold diagonal touch. Any new violation is local.
  vector<int> todo(q);
  for(size_t u=0;u<todo.size();++u){
   int j=todo[u];if(A[j].id!=id)continue;
   int k=key(C[j]);
   for(int m=0;m<4;m++){
    int a=k+delta[m],b=k+delta[(m+1)%4],t=a+b-k;
    if(t<0||t>=N||a<0||b<0||a>=N||b>=N||owner[t]<0||owner[a]>=0||owner[b]>=0)continue;
    int h=owner[t];int r=qual[j]<qual[h]||(qual[j]==qual[h]&&C[j].g<C[h].g)?j:h;
    A[r].id=-2;owner[key(C[r])]=-1;++pruned;
    for(int p:A[r].l)if(p>=0&&A[p].id==id)todo.push_back(p);
    if(r==j)break;
   }
  }
  for(int j:q){
   owner[key(C[j])]=-1;
   for(int a=0;a<4;a++)vert[vkey(C[j],a)]=-1;
  }
  id++;
 }
 }
}
using u8=unsigned char;
constexpr long P=W*W;
constexpr int Z=W;
const u8 *raw;
int strategy=1,cut=3,tilt=48;
struct Mom {
 int xx=0,yy=0,zz=0,xy=0,xz=0,yz=0;
 void add(const Mom& b){xx+=b.xx;yy+=b.yy;zz+=b.zz;xy+=b.xy;xz+=b.xz;yz+=b.yz;}
 void sub(const Mom& b){xx-=b.xx;yy-=b.yy;zz-=b.zz;xy-=b.xy;xz-=b.xz;yz-=b.yz;}
};
struct Dir {int8_t u=0,v=0;uint8_t power=0,pass=0;};
struct Peak {int d,u,v,g,co; int prev=-1,left=-1;};
using Ray=vector<Peak>;
float pull(const u8*p,int delta){int k=delta>>5;return p[k]+(delta&31)*.03125f*(int(p[k+1])-p[k]);}
struct Extract{
 int a,b;bool Y;
 vector<u8> occ;
 vector<Mom> field;
 vector<Dir> dirs;
 vector<u8> plane;
 long long all=0;
 Extract(int l,int h):a(l),b(h),occ((h-l)*P),field(P),dirs(P),plane(P*5){}
 void update(int z,bool plus){
  // Box over 5 x 5 x 5 centred gradients, with the largest gradients clipped.
  vector<Mom> col(W),row(W);
  Mom ring[5][W]{};
  for(int y=1;y<W-1;y++){
   auto p=raw+z*P+y*W;Mom m;
   for(int x=1;x<W-1;x++){
    Mom& old=ring[y%5][x];col[x].sub(old);
    int dx=p[x+1]-p[x-1],dy=p[x+W]-p[x-W],dz=p[x+P]-p[x-P];
    if(!p[x]||!p[x-1]||!p[x+1]||!p[x+W]||!p[x-W]||!p[x-P]||!p[x+P])dx=dy=dz=0;
    dx=clamp(dx,-60,60);dy=clamp(dy,-60,60);dz=clamp(dz,-60,60);
    old={dx*dx,dy*dy,dz*dz,dx*dy,dx*dz,dy*dz};
    col[x].add(old);m.add(col[x]);if(x>5)m.sub(col[x-5]);
    if(x>=5&&y>=5){
     auto& total=field[(y-2)*W+x-2];if(plus)total.add(m);else total.sub(m);
    }
   }
  }
 }
 void readplane(int z){
  auto dst=plane.data()+P*(z%5);auto p=raw+P*z;
  if(!Y){memcpy(dst,p,P);return;}
  for(int y=0;y<W;y+=24)for(int x=0;x<W;x++)for(int k=y;k<min(W,y+24);k++)dst[x*W+k]=p[k*W+x];
 }
 void orient(int z){
  for(int y=3;y<W-3;y++)for(int x=3;x<W-3;x++){
   auto &h=field[y*W+x];
   Dir& r=dirs[Y?x*W+y:y*W+x];r={};
   if(!raw[z*P+y*W+x]||h.xx+h.yy<900)continue;
   float xx=Y?h.yy:h.xx,yy=Y?h.xx:h.yy,xy=h.xy,zz=h.zz,xz=Y?h.yz:h.xz,yz=Y?h.xz:h.yz;
   // Power iteration starting from the extraction axis.
   float u=1,v=0,w=0;
   for(int k=0;k<4;k++){
    float q=xx*u+xy*v+xz*w,s=xy*u+yy*v+yz*w,t=xz*u+yz*v+zz*w;
    float scale=1.f/max({abs(q),abs(s),abs(t),1.f});u=q*scale;v=s*scale;w=t*scale;
   }
   if(abs(u)<.40f)continue;
   float i=-v/u,j=-w/u;
   float lam=(xx+yy*i*i+zz*j*j-2*i*xy-2*j*xz+2*i*j*yz)/(1+i*i+j*j);
   float co=clamp((lam*1.5f/(xx+yy+zz)-.5f),0.f,1.f);
   if(abs(i)>1.70f||abs(j)>1.45f)continue;
   r={int8_t(roundf(i*32)),int8_t(roundf(j*32)),uint8_t(roundf(co*255)),1};
  }
 }
 void peaks(Ray& r,int z,int t){
  r.clear();
  auto p=plane.data()+P*(z%5)+t*W;auto f=dirs.data()+t*W;
  const u8 *a1=plane.data()+P*((z+1)%5)+t*W,*a2=plane.data()+P*((z+2)%5)+t*W;
  const u8 *b1=plane.data()+P*((z-1)%5)+t*W,*b2=plane.data()+P*((z-2)%5)+t*W;
  float sm[W]={},g[W]={};
  for(int d=7;d<W-7;d++){
   if(!p[d])continue;
   if(!f[d].pass){sm[d]=p[d];continue;}
   int u=strategy?f[d].u:0,v=strategy?f[d].v:0;
   // Approximate a tangent-plane kernel. Reduce its radius in disordered zones.
   float c=p[d],near=pull(p+d+W,u)+pull(p+d-W,-u)+pull(a1+d,v)+pull(b1+d,-v);
   float diag=pull(a1+d+W,u+v)+pull(a1+d-W,v-u)+pull(b1+d+W,u-v)+pull(b1+d-W,-v-u);
   float far=pull(a2+d,2*v)+pull(b2+d,-2*v)+pull(p+d+2*W,2*u)+pull(p+d-2*W,-2*u);
   float mix=clamp((f[d].power-25)*.008f,.0f,1.f);
   sm[d]=(1-mix)*(4*c+near)*.125f+mix*(2*c+1.5f*near+diag+far)*.0625f;
  }
  for(int d=10;d<W-10;d++)g[d]=.25f*(sm[d-1]+2*sm[d]-2*sm[d+1]-sm[d+2]);
  for(int d=11;d<W-11;d++){
   if(g[d]<cut||g[d]<=g[d-1]||g[d]<g[d+1])continue;
   if(!p[d-3]||!p[d+4]||!p[d]||!p[d+1])continue;
   auto& m=f[d];auto& n=f[d+1];
   if(!m.pass||!n.pass)continue;
   int u=(m.u+n.u)/2,v=(m.v+n.v)/2,co=(m.power+n.power)/2;
   if(abs(u)>tilt||abs(v)>40||co<20)continue;
   float delta=.5f*(g[d+1]-g[d-1])/(2*g[d]-g[d-1]-g[d+1]);
   r.push_back({d*32+16+int(roundf(32*delta)),u,v,int(min(255.f,4*g[d])),co});
  }
 }
 int best(const Peak& p,const Ray&r,int sign,bool vertical,int& start){
  while(start<int(r.size())&&r[start].d<p.d-59)start++;
  int first=500,next=500,pos=-1;
  for(int k=start;k<int(r.size())&&r[k].d<=p.d+59;++k){
   auto& q=r[k];int du=abs(p.u-q.u),dv=abs(p.v-q.v);
   int f=vertical?p.v+q.v:p.u+q.u;
   int cost=abs(2*(q.d-p.d)-(strategy?sign*f:0))+(du+dv)/3;
   if(cost<first){next=first;first=cost;pos=k;}else next=min(next,cost);
  }
  return (first<=61&&next-first>=9)?pos:-1;
 }
 void link(Ray& now,Ray&prev,bool z){
  int i=0,j=0;
  for(int k=0;k<int(now.size());k++){
   int m=best(now[k],prev,-1,z,i);
   if(m<0)continue;
   int jj=j;int h=best(prev[m],now,1,z,jj);
   if(h!=k)continue;
   if(z)now[k].prev=m;else now[k].left=m;
  }
 }
 void extract(bool isY){
  Y=isY;fill(field.begin(),field.end(),Mom{});
  vector<Ray> v(W),w(W);
  for(int z=a-2;z<=a+2;z++){update(z,true);readplane(z);}
  for(int z=a;z<=b;z++){
   if(z>a){update(z-3,false);update(z+2,true);readplane(z+2);}
   orient(z);
   for(int t=4;t<W-4;t++){
    peaks(w[t],z,t);
    if(z>a)link(w[t],v[t],true);
    if(t>4)link(w[t],w[t-1],false);
    if(z==a||t==4)continue;
    for(auto& d:w[t]){
     if(d.prev<0||d.left<0)continue;
     auto& tr=v[t][d.prev];auto& bl=w[t-1][d.left];
     if(tr.left<0||tr.left!=bl.prev)continue;
     auto& tl=v[t-1][tr.left];if(abs(tl.d+d.d-tr.d-bl.d)>26)continue;
     Cell c{{uint16_t(tl.d),uint16_t(tr.d),uint16_t(d.d),uint16_t(bl.d)},uint16_t(t-1),uint16_t(z-1),uint8_t(min({tl.g,tr.g,d.g,bl.g})),uint8_t(min({tl.co,tr.co,d.co,bl.co}))};
     if(du(c)*du(c)+dv(c)*dv(c)>105*105)continue;
     if(abs(2*du(c)-tl.u-tr.u-d.u-bl.u)+abs(2*dv(c)-tl.v-tr.v-d.v-bl.v)>120)continue;
     if(Y){
      auto lr=minmax_element(c.d,c.d+4);bool bad=false;
      for(int y=(*lr.first-1)/32;y<=*lr.second/32;y++)if(occ[(z-1-a)*P+y*W+t-1])bad=true;
      if(bad)continue;
     }
     add(c);
    }
   }
   swap(v,w);
  }
 }
 void mark(const Cell&c){
  auto lr=minmax_element(c.d,c.d+4);
  for(int x=(*lr.first-1)/32;x<=*lr.second/32;x++)occ[(c.z-a)*P+c.t*W+x]=1;
 }
};

bool supported(const Cell& c,bool y){
 const int I=y?W:1,J=y?1:W;
 int ds=int(c.d[1])+c.d[3]-32;
 auto s=raw+long(c.z)*P+c.t*J+(ds>>6)*I;
 int v[6];int rem=ds&63;
 for(int j=0;j<6;j++){
  const auto*p=s+(j-2)*I;
  if(!p[0]||!p[J]||!p[P]||!p[P+J]||!p[I]||!p[J+I]||!p[P+I]||!p[P+J+I])return false;
  int l=p[0]+p[J]+p[P]+p[P+J],h=p[I]+p[J+I]+p[P+I]+p[P+J+I];
  v[j]=l*(64-rem)+h*rem;
 }
 int diff=v[2]-v[3];
 return diff>=2560&&diff>max(v[0]-v[1],v[4]-v[5]);
}
void save_block(Extract& ext,ostream& os){
 vector<u8>seen(C.size());vector<int>q;
 for(int i=0;i<int(C.size());i++){
  if(seen[i]||A[i].id<0)continue;
  q.clear();q.push_back(i);seen[i]=1;
  for(size_t u=0;u<q.size();u++)for(int j:A[q[u]].l)
   if(j>=0&&!seen[j]&&A[j].id==A[i].id){q.push_back(j);seen[j]=1;}
  if(q.size()<100)continue;
  for(int j:q){
   auto& c=C[j];if(!ext.Y)ext.mark(c);
   // Explicit little-endian interchange format, eight uint16 fields + four flags.
   uint16_t fields[8]={uint16_t(i&65535),uint16_t(i>>16),c.z,c.t,c.d[0],c.d[1],c.d[2],c.d[3]};
   for(auto x:fields){os.put(char(x&255));os.put(char(x>>8));}
   os.put(char(ext.Y));os.put(char(c.g));os.put(char(c.kind));
   os.put(char(int(supported(c,ext.Y))+2*int(close148::accept(raw,c,ext.Y,W))));
  }
 }
}
int main(int argc,char**argv){
 if(argc!=4||(string(argv[2])!="A"&&string(argv[2])!="base")){
  cerr<<"Usage: trace_block input.raw A|base output.bin\n";return 2;
 }
 if(std::filesystem::exists(argv[3]) && std::filesystem::equivalent(argv[1],argv[3])){cerr<<"Choose a separate output file\n";return 2;}
 vector<u8> vol(P*Z);
 ifstream f(argv[1],ios::binary);
 if(!f.read((char*)vol.data(),vol.size())||f.peek()!=EOF){cerr<<"Expected exactly 128^3 bytes\n";return 2;}
 raw=vol.data();strategy=string(argv[2])=="A";threshold=48*48;cut=3;
 ofstream out(argv[3],ios::binary);if(!out)return 2;
 Extract ext(3,Z-4);
 for(bool Y:{false,true}){
  C.clear();A.clear();fill(head.begin(),head.end(),-1);ext.extract(Y);links();quality();divide();save_block(ext,out);
 }
 out.close();return out?0:1;
}
