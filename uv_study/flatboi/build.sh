#!/bin/bash
set -euo pipefail
# All scratch files remain here, including external dependencies.
cd -- "$(dirname -- "$0")"
while read -r sha name url;do
 if [[ "$url" == locally_generated ]];then continue;fi
 mkdir -p "$(dirname "$name")"
 if [[ ! -e "$name" ]];then curl --fail --retry 2 -sSL "$url" -o "$name";fi
 echo "$sha  $name" | sha256sum --check
done <sources.tsv
dpkg-deb -x eigen.deb eigen
for f in packages/*.deb;do dpkg-deb -x "$f" deps;done
for lib in blas:3 lapack:3 hwloc:15 metis:5 gfortran:5;do
 name="lib${lib%:*}.so";path="/usr/lib/x86_64-linux-gnu/$name.${lib#*:}"
 test -f "$path"
 ln -sfT "$path" "deps/usr/lib/x86_64-linux-gnu/$name"
done
tar xzf igl.tgz
tar xzf pastix.tgz
sed -i -E '/^add_subdirectory\((tests?|examples?|wrappers|docs)\)$/d' pastix-6.4.0/{,spm/}CMakeLists.txt
sh pbuild.sh
sh harness.sh
awk '$3=="locally_generated" {print $1"  "$2}' sources.tsv |sha256sum --check
sh build2.sh
