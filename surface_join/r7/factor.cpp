// Ercolano. Sparse positive definite systems for the two UV updates.
// BSD-3-Clause. No external sparse solver. Supports one or two degrees of freedom
// per grid vertex. This is a numerical linear algebra routine for spring energies.
#include <cstdint>
#include <vector>
#include <cmath>
#include <algorithm>
#include <memory>
#include <stdexcept>
using namespace std;
namespace chartsolver {
struct Vertex {double xy[2];};
struct Input { int i,j; };
struct Prev {int column,pos;};
struct Plan {
 int n,d;
 vector<int> inverse,order,row,start;
 vector<vector<Prev>> previous;
 vector<double> values,diag,buf;
 vector<int> slots;
 vector<Input> orig;
 Plan(int count,const Vertex*grid,int m,const Input*edge,int dof):n(count*dof),d(dof),inverse(count),start(n+1),previous(n),diag(n),buf(n),orig(edge,edge+m){
  if(count<=0||count>100000||d<1||d>2||m<0)throw invalid_argument("bounds");
  vector<int> a(count);for(int i=0;i<count;i++)a[i]=i;
  order.reserve(count);nested(grid,a);
  if(order.size()!=size_t(count))throw logic_error("order");
  for(int j=0;j<count;j++)inverse[order[j]]=j;
  vector<vector<int>> next(count);
  for(auto [i,j]:orig){
   if(i<0||j<0||i>=count||j>=count||i==j)throw invalid_argument("edge");
   int u=inverse[i],v=inverse[j];if(u>v)swap(u,v);next[u].push_back(v);
  }
  for(int i=0;i<count;i++){
   auto&a=next[i];sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());
   if(!a.empty()){
    auto&b=next[a[0]];
    b.insert(b.end(),a.begin()+1,a.end());
   }
   for(int k=0;k<d;k++){
    int j=d*i+k;start[j]=row.size();
    for(int t=k+1;t<d;t++)push(j,d*i+t);
    for(int v:a)for(int t=0;t<d;t++)push(j,d*v+t);
   }
   if(row.size()>50000000)throw length_error("fill");
  }
  start[n]=row.size();values.resize(row.size());
  for(auto [i,j]:orig){
   for(int l=0;l<d;l++)for(int k=0;k<d;k++)slots.push_back(findslot(d*inverse[i]+l,d*inverse[j]+k));
  }
 }
 inline void push(int j,int r){previous[r].push_back({j,int(row.size())});row.push_back(r);}
 int findslot(int i,int j)const{
  if(i>j)swap(i,j);
  auto a=lower_bound(row.begin()+start[i],row.begin()+start[i+1],j);
  if(a==row.begin()+start[i+1]||*a!=j)throw logic_error("slot missing");
  return int(a-row.begin());
 }
 void nested(const Vertex* p,vector<int>& a){
  if(a.size()<18){order.insert(order.end(),a.begin(),a.end());return;}
  double lo[2]={1.e300,1.e300},hi[2]={-1.e300,-1.e300};
  for(int i:a)for(int k=0;k<2;k++){lo[k]=min(lo[k],p[i].xy[k]);hi[k]=max(hi[k],p[i].xy[k]);}
  int k=(hi[1]-lo[1]>hi[0]-lo[0]);double t=.5*(lo[k]+hi[k]);double delta=1.e300;
  if(lo[k]>=hi[k]){order.insert(order.end(),a.begin(),a.end());return;}
  double mid=t;
  for(int i:a){double gap=abs(p[i].xy[k]-t);if(gap<delta){delta=gap;mid=p[i].xy[k];}}
  vector<int> left,right,sep;
  for(int i:a){
   auto v=p[i].xy[k];if(v<mid)left.push_back(i);else if(v>mid)right.push_back(i);else sep.push_back(i);
  }
  if(sep.empty())throw logic_error("grid must be finite");
  nested(p,left);nested(p,right);nested(p,sep);
 }
 void laplacian(){
  if(d!=1)throw logic_error("not scalar");
  fill(diag.begin(),diag.end(),0.);fill(values.begin(),values.end(),0.);
  diag[inverse[0]]=1;
  for(size_t a=0;a<orig.size();a++){
   auto [i,j]=orig[a];diag[inverse[i]]++;diag[inverse[j]]++;values[slots[a]]-=1.;
  }
  factor();
 }
 void spring(const Vertex*g,double mu){
  if(d!=2||!(mu>0))throw invalid_argument("damping");
  fill(diag.begin(),diag.end(),mu);fill(values.begin(),values.end(),0.);
  for(size_t a=0;a<orig.size();a++){
   auto [i,j]=orig[a];double x=g[a].xy[0],y=g[a].xy[1],xx=x*x,xy=x*y,yy=y*y;
   for(int t:{2*inverse[i],2*inverse[j]}){
    diag[t]+=xx;diag[t+1]+=yy;values[start[t]]+=xy;
   }
   const int*s=&slots[4*a];values[s[0]]-=xx;values[s[1]]-=xy;values[s[2]]-=xy;values[s[3]]-=yy;
  }
  factor();
 }
 // Cholesky with a fixed elimination pattern. Numeric factorization can be
 // repeated on the same pattern for a changed patch without reusing old weights.
 void factor(){
  for(int j=0;j<n;j++){
   const int a=start[j],b=start[j+1];
   for(int t=a;t<b;t++)buf[row[t]]=values[t];
   double v=diag[j];
   for(auto [k,pos]:previous[j]){
    double q=values[pos];v-=q*q;
    const int end=start[k+1];
    for(int t=pos+1;t<end;t++)buf[row[t]]-=values[t]*q;
   }
   if(!(v>0&&isfinite(v)))throw domain_error("positive definite system required");
   double h=1./sqrt(v);diag[j]=h;
   for(int t=a;t<b;t++)values[t]=buf[row[t]]*h;
  }
 }
 void solve(double* rhs,int cols){
  int size=order.size();for(int k=0;k<cols;k++){
   for(int i=0;i<size;i++)for(int t=0;t<d;t++)buf[d*i+t]=rhs[(d*order[i]+t)*cols+k];
   for(int j=0;j<n;j++){
    double x=buf[j]*diag[j];buf[j]=x;
    for(int t=start[j];t<start[j+1];t++)buf[row[t]]-=values[t]*x;
   }
   for(int j=n-1;j>=0;j--){
    double x=buf[j];
    for(int t=start[j];t<start[j+1];t++)x-=values[t]*buf[row[t]];
    buf[j]=x*diag[j];
   }
   for(int i=0;i<size;i++)for(int t=0;t<d;t++)rhs[(d*order[i]+t)*cols+k]=buf[d*i+t];
  }
 }
};
extern "C" Plan *chart_plan(int n,const Vertex*g,int m,const Input*e,int d){
 try{return new Plan(n,g,m,e,d);}catch(...){return nullptr;}
}
extern "C" int chart_prepare(Plan* p,const Vertex*g,double mu){
 try{if(g)p->spring(g,mu);else p->laplacian();return 0;}catch(...){return -1;}
}
extern "C" void chart_solve(Plan*p,double*rhs,int cols){p->solve(rhs,cols);}
extern "C" void chart_free(Plan*p){delete p;}
}
