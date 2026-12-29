set -eu
. ./env.sh
g++ -std=c++17 -fopenmp -o flat_pastix benchmark.o -Lpastix-install/lib -Wl,--start-group -lpastix -lpastix_kernels -lspm -Wl,--end-group -L"$L" -lscotch -lscotcherr -lhwloc -llapacke -llapack -lblas -lgfortran -lm -pthread -lz -lrt
