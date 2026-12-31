// Optional AVX-512 path. Gather eight bounded pairs of adjacent uint8 samples.
// Load addresses are valid even for the upper right corner of the last Z plane.
#if defined(__AVX512F__) && defined(__AVX2__) && !defined(ERCO_SCALAR)
#define ERCO_LANES 1
struct Steps {
 __m512d x,y,z;
 Steps(const Beam&r,const double*indices){
  auto t=_mm512_div_pd(_mm512_loadu_pd(indices),_mm512_set1_pd(r.len));
  x=_mm512_mul_pd(t,_mm512_set1_pd(r.n.x));
  y=_mm512_mul_pd(t,_mm512_set1_pd(r.n.y));
  z=_mm512_mul_pd(t,_mm512_set1_pd(r.n.z));
 }
};
struct Basis{
 static constexpr double first[8]={-13.,-12.,-11.,-5.,-4.,-3.,3.,4.};
 static constexpr double second[8]={5.,11.,12.,13.,-7.,-6.,-2.,-1.};
 static constexpr double third[8]={1.,2.,6.,7.,0.,0.,0.,0.};
 Steps f,g,h;
 Basis(const Beam&r):f(r,first),g(r,second),h(r,third){}
};
inline __attribute__((always_inline)) void at8(const Beam&r,const Steps&e,double*out){
 const __m512d z0=_mm512_setzero_pd(),one=_mm512_set1_pd(1.),last=_mm512_set1_pd(127.);
 __m512d x=_mm512_add_pd(_mm512_set1_pd(r.center.x),e.x);
 __m512d y=_mm512_add_pd(_mm512_set1_pd(r.center.y),e.y);
 __m512d z=_mm512_add_pd(_mm512_set1_pd(r.center.z),e.z);
 auto valid=[&](__m512d v){return _mm512_cmp_pd_mask(v,z0,_CMP_GE_OQ)&_mm512_cmp_pd_mask(v,last,_CMP_LT_OQ);};
 __mmask8 ok=valid(x)&valid(y)&valid(z);
 __m256i ix=_mm512_maskz_cvttpd_epi32(ok,x),iy=_mm512_maskz_cvttpd_epi32(ok,y),iz=_mm512_maskz_cvttpd_epi32(ok,z);
 x=_mm512_sub_pd(x,_mm512_cvtepi32_pd(ix));y=_mm512_sub_pd(y,_mm512_cvtepi32_pd(iy));z=_mm512_sub_pd(z,_mm512_cvtepi32_pd(iz));
 auto off=_mm256_add_epi32(ix,_mm256_add_epi32(_mm256_slli_epi32(iy,7),_mm256_slli_epi32(iz,14)));
 auto addr=_mm256_min_epi32(off,_mm256_set1_epi32((128*128*128)-(16384+128)-4));
 auto shift=_mm256_slli_epi32(_mm256_sub_epi32(off,addr),3);
 auto combine=[&](__m512d w,__m512d a,__m512d b){
  return _mm512_add_pd(_mm512_mul_pd(a,_mm512_sub_pd(one,w)),_mm512_mul_pd(b,w));
 };
 auto row=[&](int dy){
  __m256i v=_mm256_srlv_epi32(_mm256_i32gather_epi32(reinterpret_cast<const int*>(r.vol+dy),addr,1),shift);
  auto toD=[](__m256i u){return _mm512_cvtepi32_pd(_mm256_and_si256(u,_mm256_set1_epi32(255)));};
  return combine(x,toD(v),toD(_mm256_srli_epi32(v,8)));
 };
 __m512d a=combine(y,row(0),row(128)),b=combine(y,row(16384),row(16512));
 _mm512_storeu_pd(out,_mm512_mask_mov_pd(_mm512_set1_pd(-1.),ok,combine(z,a,b)));
}
inline void two_edges(const Beam&r,int i,int&big,int&fine,double*grad){
 alignas(64) const double coords[8]={i-12.,i-4.,i+4.,i+12.,i-6.,i-2.,i+2.,i+6.};
 alignas(64) double t[8];at8(r,Steps(r,coords),t);
 auto check=[](double*v){return min({v[0],v[1],v[2],v[3]})<=0?-1:int(margin(v[0],v[1],v[2],v[3])>0);};
 big=check(t);fine=check(t+4);if(grad&&big>=0)*grad=t[2]-t[1];
}
#else
struct Basis{Basis(const Beam&) {}};
inline void two_edges(const Beam&r,int i,int&big,int&fine,double*grad){big=r.edge(i,4,grad);fine=r.edge(i,2);}
#endif
