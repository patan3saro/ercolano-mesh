set -eu
# Apply only to the local driver outside the Flatboi class. Keep the upstream class intact.
sed -e 's/^ fb.conv_tol=0.0;/ fb.conv_tol=1e-5;/' -e 's/^ if(E.size()!=51||/ if(E.size()<3||E.size()>51||/' -e 's/<<E.back()<<std::endl;/<<E.back()<<" "<<(E.size()-1)<<std::endl;/' timing/benchmark_timed.cpp >timing/benchmark_tolerance.cpp
. ./env.sh
H=$(echo libigl-*/include)
g++ -std=c++17 -DNDEBUG -DPASTIX6 -O2 -fopenmp -I"$H" -Ieigen/usr/include/eigen3 -Ipastix-install/include -c timing/benchmark_tolerance.cpp -o timing/tolerance.o
sed -e 's/flat_pastix benchmark.o/timing\/flat_tolerance timing\/tolerance.o/' link.sh |sh
