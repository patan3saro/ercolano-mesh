#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${CXX:=c++}"
build() {
  "$CXX" -O3 -march=native -ffp-contract=off -std=c++17 -fPIC -shared "$@"
}
build offsets.cpp -o liboffsets.so
build factor.cpp -o factor.so
if [ "${1:-}" = test ]; then
  build -DERCO_SCALAR offsets.cpp -o libscalar.so
  build "${R3:-../r3}"/profile.cpp -o libreference.so
fi
