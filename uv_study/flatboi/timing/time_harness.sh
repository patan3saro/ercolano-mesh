set -eu
f=volume-cartographer/libs/flatboi/flatboi.cpp
{
sed -n '1,28p' "$f"
echo 'struct WBLogger {template<typename... T> void log_stretch(T...a){} template<typename... T> void log_energy(T...a){}};'
sed -n '350,554p' "$f"
cat <<'EOF'
};
#include <sched.h>
#include <time.h>
#include <cstdint>
static std::int64_t cpu_ns(){
  struct timespec t;
  if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t))std::abort();
  return std::int64_t(t.tv_sec)*1000000000LL+t.tv_nsec;
}
static bool pinned(int idx){
 cpu_set_t cores;
 return !sched_getaffinity(0,sizeof(cores),&cores)&&CPU_COUNT(&cores)==1&&CPU_ISSET(idx,&cores);
}
int main(int argc,char** argv){
 if(argc!=4||!pinned(std::atoi(argv[3])))return 9;
 std::ifstream in(argv[1],std::ios::binary);
 int n,m;in.read((char*)&n,4);in.read((char*)&m,4);
 if(!in || n<=0||m<=0) return 1;
 Eigen::MatrixXd V(n,3),UV(n,2);Eigen::MatrixXi F(m,3);
 in.read((char*)V.data(),n*3*8);
 in.read((char*)UV.data(),n*2*8);
 in.read((char*)F.data(),m*3*4);
 if(!in || !V.allFinite()|| !UV.allFinite()||F.minCoeff()<0||F.maxCoeff()>=n)return 2;
 std::ostringstream progress,diagnostics;
 auto *stdlog=std::cout.rdbuf(progress.rdbuf());
 auto *stderrlog=std::cerr.rdbuf(diagnostics.rdbuf());
 using Clock=std::chrono::steady_clock;
 const auto c0=cpu_ns();const auto t0=Clock::now();
 Flatboi fb(std::move(V),std::move(F),std::move(UV),50,igl::MappingEnergyType::SYMMETRIC_DIRICHLET,"");
 fb.conv_tol=0.0;
 auto [result,E]=fb.slim_run(nullptr);
 const auto t1=Clock::now();const auto c1=cpu_ns();
 std::cout.rdbuf(stdlog);std::cerr.rdbuf(stderrlog);
 if(!pinned(std::atoi(argv[3])))return 10;
 if(E.size()!=51||!result.allFinite()||!std::isfinite(E.back()))return 3;
 std::ofstream out(argv[2],std::ios::binary);
 out.write((char*)result.data(),n*2*8);
 std::cerr<<diagnostics.str();
 std::cout<<"CLOCK "<<std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count()<<" "<<c1-c0<<" "<<std::setprecision(17)<<E.back()<<std::endl;
 return !out;
}
EOF
} >timing/benchmark_timed.cpp
. ./env.sh
H=$(echo libigl-*/include)
g++ -std=c++17 -DNDEBUG -DPASTIX6 -O2 -fopenmp -I"$H" -Ieigen/usr/include/eigen3 -Ipastix-install/include -c timing/benchmark_timed.cpp -o timing/timed.o
sed -e 's/flat_pastix benchmark.o/timing\/flat_timed timing\/timed.o/' link.sh |sh
