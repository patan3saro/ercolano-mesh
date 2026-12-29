export PYTHONPATH=$PWD/libcm:${PYTHONPATH:-}
export PATH=$PWD/libcm/cmake/data/bin:$PWD/libcm/bin:$PWD/deps/usr/bin:$PATH
export D=$PWD/deps/usr L=$PWD/deps/usr/lib/x86_64-linux-gnu
export LD_LIBRARY_PATH=$L:${LD_LIBRARY_PATH:-}
export C_INCLUDE_PATH=$D/include:$D/include/x86_64-linux-gnu:$D/include/scotch
export CPLUS_INCLUDE_PATH=$C_INCLUDE_PATH
export LIBRARY_PATH=$L
export CMAKE_PREFIX_PATH=$D
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PASTIX_NUM_THREADS=2
export FC=x86_64-linux-gnu-gfortran-14
export FFLAGS="-B/usr/lib/gcc/x86_64-linux-gnu/14/ -L$D/lib/gcc/x86_64-linux-gnu/14"
export CMAKE_LIBRARY_PATH=$L CMAKE_INCLUDE_PATH=$D/include:$D/include/x86_64-linux-gnu:$D/include/scotch
