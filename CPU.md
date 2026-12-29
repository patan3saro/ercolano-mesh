# Faster guide checks on large patches

When fitting a local surface, we predict each guide from the others as a diagnostic. In the original implementation, each leave-one-out fit was evaluated at every mesh vertex. To predict the omitted guide we only use the vertices of the triangles at its four raster corners. This takes at most 12 vertices per check, even on a 65 × 65 grid with 4,225 vertices.

We added an optional CPU path for this step. It preserves the pinned seed, clipping bounds and interpolation weights. The final spline still uses all guides and is evaluated on the full mesh.

## Use

Append `--local-loo` to the [standard mesh command](USAGE.md). In Python, call `correct(nodes, targets, force_spline=True, local_loo=True)`. The original path remains the default. We restrict this option to spline mode because tiny differences in floating-point arithmetic could affect a threshold decision in guarded mode. The review report records `local_loo` when enabled. Review the proposed surface on neighboring slices as usual.

## Paired timings on synthetic patches

We measured the entire in-memory `correct` call, including triangle projection, spline fitting and guide checks. Each row summarizes 20 pairs. Times are median wall times per patch in milliseconds. Speedup is the ratio of the two medians. The last column counts pairs in which the local check was faster.

| Mesh nodes | Guides | Original (ms) | Local (ms) | Speedup | Faster pairs |
|---|---:|---:|---:|---:|---:|
| 7 × 7 | 10 | 3.69 | 3.32 | 1.11× | 10/20 |
| 17 × 17 | 10 | 5.20 | 4.51 | 1.15× | 14/20 |
| 33 × 33 | 10 | 8.12 | 6.46 | 1.26× | 15/20 |
| 33 × 33 | 30 | 30.98 | 17.24 | 1.80× | 20/20 |
| 65 × 65 | 10 | 29.70 | 17.31 | 1.72× | 18/20 |
| 65 × 65 | 30 | 120.19 | 45.22 | 2.66× | 20/20 |
| 65 × 65 | 50 | 288.10 | 44.25 | 6.51× | 20/20 |

All 140 pairs produced identical vertex arrays and the same guide agreement flags. The largest absolute difference in the 3,000 individual withheld-guide errors was below 1.2 × 10⁻¹⁰ voxel. The benchmark checks equality of vertex values, agreement flags and an absolute tolerance of 10⁻⁸ voxel on guide errors.

## Reproduction

Use the [review environment](requirements-review.txt) and run the following command at the repository root.

```sh
python benchmark_cpu.py > my_times.csv
```

We used Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 on Linux x86-64, with one logical CPU on a shared AMD EPYC 9V74 host. We used `taskset -c 8` before the command to bind the process to CPU 8. Choose an available CPU on your host if using affinity. The script sets common BLAS thread limits before importing NumPy. We used synthetic curved meshes with four-voxel spacing and fractional guide coordinates. We alternated the order of the two methods, ran two warm-up pairs for each configuration, and measured seeds 0 through 19. [Raw timings](cpu_times.csv) include wall and process CPU times.

## Limitations

The timings exclude file access, operator input, scan processing, mesh extraction and ink detection. They compare two Ercolano implementations. They do not measure VC3D speed, reading quality or whole-scroll throughput. Timings vary with host load and numerical libraries. The smallest grid showed no consistent advantage.
