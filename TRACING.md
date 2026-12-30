# Tracing a short gap on a CPU

Use this module when a layer crosses a CT section from left to right and both endpoints are known. Supply the two row coordinates in the cropped window. We return a proposal that can be overlaid on the original section before editing a mesh. The tool uses no trained weights.

## Example

```python
import numpy as np
from ercolano.tracing import trace

# A generated bend with known endpoints, in local pixel coordinates.
x = np.arange(256)
depth = 120 + 20 * np.sin(np.pi * x / 255)
y = np.arange(240)[:, None]
window = (90 + 45 * np.cos((y - depth) * 2 * np.pi / 27)).astype(np.uint8)
rows = trace(window, depth[0], depth[-1])
xy = np.column_stack((x, rows))
print(np.mean(abs(rows - depth)))
```

For an axial CT array indexed as `volume[z, y, x]`, extract `volume[z, y0:y1, x0:x1]` and subtract `y0` from the two absolute endpoint rows. Add `(x0, y0)` to the returned XY points to recover volume coordinates. Both endpoints refer to included columns, at `x0` and `x1 - 1`. The output is one floating-point row index per column, with zero-based coordinates and the original endpoints preserved.

Use 2D unsigned 8-bit intensities, 8 to 512 pixels per axis. The smoothing scales assume approximately isotropic spacing. Keep several pixels of margin above and below the path. The interior updates leave a border to reduce edge effects. For a vertically oriented segment transpose the window and exchange the coordinate roles.

## Method and limitations

We smooth the image at 0.9 pixels, compute gradients and attenuate high-energy contributions before averaging the local structure tensor. We use Gaussian scales of 24 rows and 34 columns. Starting from the chord, six updates integrate local slopes and distribute the endpoint mismatch preferentially over low-coherence positions. Reversing the contrast of an edge preserves its tangent.

A single-valued path cannot follow an overhang. The algorithm can lock onto a neighbouring layer, especially with misplaced anchors, compressed layers, weak contrast or sharp folds. It will even return a path on a blank image. Check the original CT, orthogonal views and neighbouring slices before accepting an edit. A path does not establish which face was written on. Tracing is separate from mesh extraction, flattening and ink detection.

## Execution

Both NumPy and SciPy are required. The default `backend="tiles"` works without a compiler. It computes the broad smoothing only for 32-row tiles requested by a path update. The vertical filter reads the full input, keeping the same reflected boundary conditions. We reuse tiles only within one window. We cache small Gaussian operators between calls. Use `clear_cache()` from the same module to release these operators.

The `full` backend computes all rows. For H rows, W columns and R output rows visited, the two dense filtering products take work proportional to R W (H + W), with R equal to H in the full implementation. The input preparation still touches H W pixels. The speed advantage depends on which rows are needed. Both versions use dense working arrays.

The tiled kernels target widths 192 and 256 and heights 128 through 448. Other dimensions use the full computation. The single-precision implementation also falls back when a short final tile risks a change of BLAS kernel. Choose `precision="single"` for float32 matrix products or `precision="mixed"` for float64 products with float32 storage between passes. Compare like precision with like precision. Floating-point rounding can vary with platform and BLAS.

For the optional `backend="native"` on Linux, build the local C++ source explicitly. The library accelerates the initial filtering, gradients and construction of Gaussian operators. Compile on the intended machine. We distribute only the source.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest -v test_tracing
python benchmark_tracing.py
g++ -std=c++17 -O3 -march=native -ffp-contract=off -fopenmp-simd -fPIC -shared ercolano/_tracing.cpp -o ercolano/_tracing.so
ERCOLANO_TEST_NATIVE=1 python -m unittest -v test_tracing
python benchmark_tracing.py --native --csv timings.csv
```

The test suite checks a known bend, endpoint preservation, invalid inputs, noncontiguous views, precision modes and fallback sizes. The benchmark reports exact agreement and maximum differences separately from timing. It uses 24 generated windows and 12 paired passes. We shuffle windows together for each pass, rotate method order, and clear operator caches before timing each batch. Compilation, loading and test-data generation are excluded.

## Single-thread measurements

We used one pinned logical CPU on an AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, OpenBLAS 0.3.30 and GCC 14.2.0. All numbers are median elapsed milliseconds per complete in-memory batch, across 12 paired passes at single precision. The ratios compare medians from the same row. The generated benchmark is reproducible with the command above. Times will vary with machine load and BLAS.

| Inputs | Full | Tiles | Native | Full / native |
|---|---:|---:|---:|---:|
| 24 generated windows | 101.69 | 59.66 | 35.24 | 2.89× |
| 95 PHerc. 800 windows together | 551.11 | 378.31 | 237.18 | 2.32× |
| 23 PHerc. 800 windows along X | 197.71 | 160.93 | 161.73 | 1.22× |
| 36 further windows along X | 262.27 | 175.22 | 130.49 | 2.01× |
| 36 windows along Y | 125.20 | 84.62 | 50.07 | 2.50× |

The last three rows are the components of the 95-window set, timed in separate runs. We added the pooled timing after seeing substantial variation between passes in the first small batch. The real-window runs also included a fourth implementation, our preceding research baseline. On the combined batch it took 652.96 ms. On the 23-window batch it took 153.49 ms, faster than the new native median. For the pooled measurement the native backend finished ahead of both full and the preceding implementation in 12 of 12 passes. The middle half of the full times spanned 479.67 to 648.62 ms and the native times 226.03 to 266.23 ms.

On these 95 windows we compared every result against the preceding implementation and the saved reference checksums. All three backends returned byte-identical coordinates (22,016 per precision mode, checked separately in single and mixed precision). The generated single-precision test likewise matched across all 24 windows. These checks cover one software and hardware configuration. They measure numerical preservation and speed of the two-endpoint tracer only. They do not measure correct sheet assignment or compare runtime with other projects.

We used the [Vesuvius Challenge CT Scans of Herculaneum Papyri](https://vesuviuschallenge.org/data), G. Angelotti et al., PHerc. 800 volume 20250521135224 at 8.64 µm, for the real-window checks. These are aggregate measurements. The real windows and endpoint data are excluded from this release. The generated benchmark accesses neither the scan nor any external service. We thank the scan providers and the [Brilliant Nodes sheetstack](https://github.com/brilliantnodes/sheetstack) contributors for the comparison data used in our underlying geometric study. The [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) data retain their terms.

## Why endpoint agreement is insufficient

We compared the tangent of an earlier Ercolano surface with [Sheetvote s2 by samvsnvsn](https://github.com/samvsnvsn/sheetvote/releases/tag/patches-v1) on 20 matched PHerc. 800 profiles. Using the local CT structure tensor halfway between curves, median profile deviations were 3.12° and 4.27°, respectively. Ercolano had lower deviation on 18 of 20 profiles. Measuring direction on the Sheetvote curve instead reduced this to 15. Matching required proximity and consistent facing, with 18 profiles in one band. A parallel shift to the wrong sheet can preserve a good tangent.

The separate two-endpoint tracer documented here improved a neighbouring-slice similarity score over the supplied Sheetvote curve in only 7 of those 20 profiles. Keep the existing curve for comparison. No surface, prediction, training data or coordinates are included. We thank the CT and Sheetvote contributors. See [credits](NOTICE.md).
