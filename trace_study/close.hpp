#pragma once
#include <cmath>
#include <cstdint>
// Apply only to off candidates absent from accepted A, after signed contrast.
// src is the full ZYX volume. The cell must have valid z,z+1,t,t+1.
namespace close148 {
struct State {double E=0, cosine=0, residual=0, pitch=0;};
template<class T>
inline bool accept(const uint8_t* src,const T& c,bool y,int W,State* out=nullptr){
    const long P=long(W)*W;
    const int I=y?W:1,J=y?1:W,h=(int(c.d[1])+c.d[3]+32)>>6;
    if(h<6 || h+6>=W) return false;
    const auto* p=src+long(c.z)*P+c.t*J+(h-6)*I;
    int g[12],last=0;
    for(int k=0;k<=12;++k,p+=I){
        int a=p[0],b=p[J],d=p[P],e=p[P+J];
        if(!(a&&b&&d&&e)) return false;
        int now=a+b+d+e;
        if(k)g[k-1]=last-now;
        last=now;
    }
    int E=0,H=0,Q=0;
    for(int i=1;i<=10;i++){
        int v=g[i-1]+g[i+1];
        E+=g[i]*g[i]; H+=g[i]*v; Q+=v*v;
    }
    if(E<640*16)return false;
    double a=0.5*H/E;
    double r=0.25*Q/E-a*a;
    if(r>0.14 || a<-.80 || a>.07)return false;
    int u=int(c.d[1])+c.d[2]-c.d[0]-c.d[3];
    int v=int(c.d[2])+c.d[3]-c.d[0]-c.d[1];
    double s=std::sqrt(1.+(double(u)*u+double(v)*v)/4096.);
    double pitch=6.283185307179586/(std::acos(a)*s);
    if(out)*out={E/16.,a,r,pitch};
    return pitch>=2.35 && pitch<=3.80;
}
}
