# Testing the Flatboi optimiser on fixed charts

We evaluated the SLIM optimisation routine from the [Volume Cartographer subtree of ScrollPrize/villa](https://github.com/ScrollPrize/villa/tree/c85d0ea363110571e49e7ea64eb80c5d918ec9db/volume-cartographer) on externally supplied physical vertices and initial UV coordinates. The comparison concerns flattening. It cannot establish how well a program traces a sheet, distinguishes ink, recovers writing or reconstructs missing material.

## Source and settings

We used [flatboi.cpp](https://github.com/ScrollPrize/villa/blob/c85d0ea363110571e49e7ea64eb80c5d918ec9db/volume-cartographer/libs/flatboi/flatboi.cpp#L350-L554) at commit `c85d0ea363110571e49e7ea64eb80c5d918ec9db`. Its SHA-256 is `43d52012ae2a006a6a26e166d2de83da84cf21ddab0311560f3bc3817e513067`. We isolated the includes on lines 1–28 and class members on lines 350–554 without changing these lines. A local harness passes the input matrices and writes the two returned columns directly. A no-op logger type satisfies compilation. The optimiser receives a null logger. The constructor, boundary loop, original initialisation, precomputation, iteration loop and stretch diagnostics come from that file. We matched the [command line defaults](https://github.com/ScrollPrize/villa/blob/c85d0ea363110571e49e7ea64eb80c5d918ec9db/volume-cartographer/libs/flatboi/flatboi.cpp#L1087-L1092) of symmetric Dirichlet energy, 50 iterations and convergence tolerance 0. The boundary penalty is 0. We extracted the returned UVs before rendering and applied no scale, registration or other adjustment.

We used libigl `ae8f959ea26d7059abad4c698aba8d6b7c3205e8` with the four files in the VC3D libigl overlay, Eigen 3.4.0, PaStiX 6.4.0, SCOTCH 7.0.7 and LAPACK 3.12.1. The method is based on *Scalable Locally Injective Mappings* by Rabinovich et al. We used the upstream PaStiX solver and sparse assembly cache. PaStiX was built separately without the test, wrapper, example and documentation targets. The comparison excludes VC3D file handling, surface selection, hole filling, mesh decimation, UV lifting, rasterisation and the user interface. The full VC3D application was not run.

The explicit [licence for the Volume Cartographer subtree](https://github.com/ScrollPrize/villa/blob/c85d0ea363110571e49e7ea64eb80c5d918ec9db/volume-cartographer/LICENSE) is GPLv3. libigl includes MPL 2.0 notices. The per-file manifest records upstream download locations. This kit excludes third-party sources and binaries. Keep the locally generated source, dependencies and executable out of the Ercolano distribution. The benchmark runs in a separate process.

## Inputs and comparison arms

Each case is a NumPy archive with `P` as XYZ vertices, `UV` as the original column and row positions times a stride of 20 or 80, `F` as zero-based oriented triangles, and `Q` as zero-based valid quads in raster order. Within a quad the order is upper left, upper right, lower right, lower left. Every vertex must occur in a triangle. All input positions and UVs in this run were exactly representable in float32. We passed double matrices to the core, as in the upstream implementation.

* **equal** preserves the supplied vertices, triangles and their order. The diagonal is 0–2. We use this arm to compare the same initial triangle mesh across methods.
* **native** reproduces the [meshGrid numbering and split](https://github.com/ScrollPrize/villa/blob/c85d0ea363110571e49e7ea64eb80c5d918ec9db/volume-cartographer/core/src/SurfaceMeshing.cpp#L34-L58) on the same permitted quad list. It numbers vertices in order of first encounter, visiting (0,1,3,2), and supplies the faces (3,0,1) and (3,1,2) for each quad. After solving, it restores the original vertex numbering. This arm changes the diagonal to 1–3. The list of permitted quads remains an input to the experiment. No claim is made that the full raw-grid import would select identical quads.

## Reproduction on Debian 13 x86-64

We used GCC/G++ 14.2, Python 3.12.16 and NumPy 2.3.5. We assumed standard Debian development tools, CMake prerequisites including pkg-config, zlib headers, the GNU C/C++ and Fortran runtime libraries, and the system runtimes libblas3, liblapack3, libhwloc15, libmetis5 and libgfortran5. Run the following in a fresh copy of the kit with the same case files in `../cases/`. For a cross-check against the ordinary libigl Python implementation, supply its independently computed `../uv/PHerc*_slim.npz` files with key `uv`. The latter files are optional.

```bash
python -m pip install --target libcm cmake==3.31.10 ninja==1.13.2
bash build.sh
for arm in equal native equal_repeat native_repeat
do
    python runner.py "$arm" pastix ../cases/PHerc*.npz
done
python check.py
```

The build script downloads pinned sources and local Debian packages, checks SHA-256 and builds in place. It accepts cached files with matching hashes. On a system where the original package URLs have moved, use the same hashes with the original Debian package snapshots. We used two threads for PaStiX and OpenMP in the geometry study. Its execution logs include elapsed time for operational diagnostics only. The packaged geometry evidence omits this field. We measured CPU performance separately on one logical processor. See [the four-arm study](timing/CPU.md) for all timing comparisons.

## Checks and limitations

The evidence folder contains the original manifest and measurements for each run. Input hashes cover the little-endian binary input, with two int32 counts for vertices and faces followed by float64 XYZ, float64 UV and int32 triangle matrices in column-major order. Output hashes cover just the returned float64 UV matrix, in input vertex order and row-major bytes. Parallel arithmetic varies between runs. Across the 27 patches and 93,457 vertex entries, the maximum Euclidean UV discrepancy between runs was below 1e-7 for each arm. Neither arm had a nonpositive oriented triangle among 174,996 triangles on either split on its first run. Positive local orientation cannot exclude global self-overlap.

In the check tables `uv_max` measures peak vertex discrepancy relative to the supplied ordinary libigl SLIM reference. The common-split discrepancy was below 1.3e-7. Flatboi and this reference therefore provide closely related evidence. They should not count as two independent wins. The `equal_max` column in the native table quantifies the effect of the alternative triangle construction. Energies E1 and E50 are rounded as reported by Flatboi. The measurements per patch do not establish total physical coverage or independent sampling across patches.

## Additional cohort

For the additional 15 patches in `../confirm/`, use the same binary and the following commands. We ran each arm once in this cohort. Its evidence is stored separately so that it cannot be confused with the initial comparison.

```bash
python runner.py equal2 pastix ../confirm/*.npz
python runner.py native2 pastix ../confirm/*.npz
python check.py
```

## Atlas run

For a separately prepared atlas in ../atlas/, the native split can be applied with the same executable.

```bash
python runner.py native800 pastix ../atlas/PHerc*.npz
```

The runner restores the original vertex order and writes one NPY file per case. Each folder whose name starts with native uses the 1–3 split. Keep outputs of different datasets in distinct folders. The atlas can include the same physical regions as the earlier study and must not automatically be counted as independent validation.
