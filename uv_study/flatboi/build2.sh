set -eu
. ./env.sh
cp -r volume-cartographer/libs/libigl_changes/include libigl-*/
H=$(echo libigl-*/include)
g++ -std=c++17 -DNDEBUG -DPASTIX6 -O2 -fopenmp -I"$H" -Ieigen/usr/include/eigen3 -Ipastix-install/include -c benchmark.cpp -o benchmark.o
sh link.sh
