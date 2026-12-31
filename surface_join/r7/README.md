# Ercolano R7 · Inspecting PHerc. 800

**14,311.85 cm² of estimated net high-confidence geometry** on [PHerc. 800](https://scrollprize.org/data_browser/PHerc0800), scan 20250521135224. We kept the complete high-confidence selection from [R3](../r3/README.md) and added 3,474,908 full cells. The overlap-adjusted gain in this tier is **386.02 cm²**. The gallery below follows the sheet into the scan.

[Go to the four sites](#follow-the-arrows) · [Run the tools](#run-the-tools) · [Check the numbers](#check-the-numbers) · [Ink evidence on PHerc. 306B](../../READING.md) · [Credits and licenses](../../NOTICE.md#r7-evidence)

## Follow the arrows

[![Site C. A new turquoise area in the top right panel has a corresponding trace in the second XY section.](figures/site-C.jpg)](figures/site-C.jpg)

Start with the unmasked surface in the upper left. The middle panel retains the R3 high-confidence selection. At right, turquoise shows added cells. Follow the two numbers down to XY slices at the indicated heights. Compare the raw CT on the left with the trace on each version. The outside charts are local references. The black gaps are deliberate. Two sections cannot establish continuity across a gap.

| Site | What to inspect | R3 → R7 full high cells | Gross change in this window |
|---|---|---:|---:|
| [A](figures/site-A.jpg) | A bend at two heights | 721 → 723 | +0.00054 cm² |
| [B](figures/site-B.jpg) | Traces that remain separate | 502 → 507 | +0.00130 cm² |
| [C](figures/site-C.jpg) | A larger change on TurnLinks w−039 | 464 → 603 | +0.04108 cm² |
| [D](figures/site-D.jpg) | A nearly unchanged window | 570 → 575 | +0.00120 cm² |

These four 28 × 28 windows revisit the [R1 landmarks](../r1/landmarks.csv). The [site table](data/sites.csv) records the source chart and the top-left array indices. Each view is a sample from the real CT. The [figures](figures) are adaptations under [CC BY-NC 4.0](../../NOTICE.md#r7-evidence). We do not interpret dark marks here as letters.

## Area and repeats

| Inventory | Gross cm² | Estimated net cm² | Net high cm² | Net high with another trace, cm² |
|---|---:|---:|---:|---:|
| R7 | 40,792.42 | **26,515.48** | **14,311.85** | 12,304.10 |
| R6, area-oriented control | **40,822.49** | 26,510.36 | 14,180.52 | 12,186.43 |
| R3 | 33,496.18 | 25,746.52 | 13,925.83 | 11,950.27 |
| Max-Unroll | 20,358.50 | 20,243.68 | 11,917.43 | 10,194.85 |
| TurnLinks | 21,387.50 | 20,785.23 | 7,450.44 | 7,126.63 |
| SheetWalk | 22,391.20 | 20,996.66 | 6,348.20 | 6,108.63 |

All rows use our own evaluation. Community reconstructions supply the input geometry. These numbers differ from their authors’ counts and do not rank prize submissions. The four columns overlap. **Do not add them.** Of the 16,029.35 cm² gross high tier, 14,311.85 cm² remain after the primary discount. A second inventory provides nearby support for 85.97% of that estimate. Shared upstream predictions can produce correlated errors.

The key change is priority for complete high-confidence cells. R7 keeps those cells, trims lower-confidence geometry where it competes with new high cells and retains separated parts of otherwise omitted boundary triangles. It leaves original XYZ positions fixed. Local checks reject ill-shaped candidates and require an axis showing more than one voxel of separation from competing protected geometry. New triangle fragments can add area only outside the high tier. Two surfaces can still describe one layer without touching.

We retain the [R1 measurement convention](../r1/README.md#check-the-numbers-and-arrows). A complete cell has four valid corners. High requires four SheetWalk scores ≥80, four TurnLinks scores ≥90 or four Max-Unroll grades of 3, as applicable. These scales have different meanings. We count the shared 143 cell columns on later strips only once. Use 8.64 µm per voxel and 0.000864² cm² per square voxel.

For the net estimate we sample rays on three axes at 56-voxel pitch and four grid phases. We weight each intersection by pitch squared times the absolute normal component along the axis. We discount a nearby hit when an earlier hit meets the distance rule and their unoriented normals agree within 25°. We apply this rule separately to all geometry and the high tier. The primary distance is 8 voxels (69.12 µm). A wider distance can suppress two genuine adjacent layers.

| Distance (voxels) | R7 net cm² | R3 net cm² | R7 net high cm² | R3 net high cm² |
|---:|---:|---:|---:|---:|
| 4 | 33,077.09 | 30,435.22 | 15,236.06 | 14,610.60 |
| **8** | **26,515.48** | **25,746.52** | **14,311.85** | **13,925.83** |
| 12 | 20,855.82 | 20,826.85 | 12,909.60 | 12,637.38 |
| 16 | 15,270.84 | 15,531.14 | 10,522.47 | 10,361.47 |

The high-tier advantage over R3 persists at all four distances. The all-level comparison reverses at 16. At 8, the gross increase of 7,296.24 cm² over R3 yields **768.95 cm² net**. About 35% of R7 gross area is discounted. R7 gives up 30.07 cm² gross relative to R6 while retaining 131.32 cm² more net high. Its 5.12 cm² net lead overall is small compared with the spread across phases (26,508.82–26,528.17 cm² for R7).

[Area at all distances](data/area.csv) · [Differences](data/deltas.csv) · [655 parts](data/parts.csv) · [24 height bands](data/bands.csv)

## How well do the locations agree?

We tested against public geometry that was not used to fit these selections. Neither comparison is an independent papyrological reading. The references and source surfaces can share upstream models and data.

| High tier | ATLAS, aligned within 6 voxels | KOLLEMA, consistent pairs | Mean CT edge support, four profiles |
|---|---:|---:|---:|
| R7 | **91.76%** | **89.62%** | 43.79% |
| R3 | 90.50% | 88.07% | 43.81% |
| Max-Unroll | 82.75% | 82.47% | **44.27%** |
| TurnLinks | 74.22% | 58.97% | 42.95% |
| SheetWalk | 65.53% | 55.12% | 43.10% |

**ATLAS-15k.** We sampled up to 9 × 9 locations with valid neighbours per patch for 163,572 locations across all 2,022 PHerc. 800 patches. We found the nearest point on a retained triangle and required distance ≤6 voxels (51.84 µm) and unoriented normals within 25°. Each patch receives equal weight. Against R3 high, 662 patches improved, 1,344 tied and 16 declined. The mean paired difference is +1.26 percentage points (95% patch bootstrap interval +1.12 to +1.40). Spatial dependence limits the interpretation of this interval. See the [patch counts](data/patches.csv), [3, 6 and 8 voxel checks](data/atlas.csv) and [paired differences](data/atlas-paired.csv).

**KOLLEMA v1.2.** On 110,383 pairs we require both endpoints within six voxels and displacement vector error within six voxels. For adjacent layers we also require at least half the separation along the reference direction. Across all levels R7 met the conditions on 109,026 pairs (98.77% vs 98.48% for R3 and 94.67% for Max-Unroll). Among adjacent pairs where both ends were covered, the separation fell below half for 81 of 40,503 (0.200%) in R7 versus 61 of 37,983 (0.161%) in Max-Unroll. The [full table](data/kollema.csv) includes the smaller denominators for high confidence. KOLLEMA and Max-Unroll both draw on WSM v3. This test cannot determine global winding identity.

**Spacing.** Across 96 heights and eight angles R7 high had 68.74 crossings per ray after the eight-voxel discount. Median spacing was 21.79 voxels (188 µm). Of 52,028 intervals, 4,960 (9.53%) exceeded 64 voxels, compared with 10.11% for R3. Crossings can include folds or repeated traces. They do not count pages. [Intervals](data/spacing.csv) · [Individual rays](data/by_ray.csv)

## Viewing depth and ink

On the same R7 high-confidence centres we compared five display settings on 512 new 128³ CT blocks. A change of viewing depth never modifies a mesh coordinate or adds area. The two newer settings consult lateral profiles and can abstain. A shift is at most one native voxel along the normal. The central line measures the outcome separately.

| Mode | Mean edge pass | Pass at both scales | Centres moved | Lost edge | Strong polarity flip |
|---|---:|---:|---:|---:|---:|
| Original | 34.62% | 14.89% | 0% | 0% | 0% |
| R3 cautious | 37.94% | 20.04% | 31.66% | 2.09% | 0.73% |
| R3 balanced | 38.66% | 20.06% | 30.39% | 1.68% | 0.55% |
| Pair | 43.21% | 20.71% | 44.63% | **1.12%** | **0.34%** |
| Four | **43.79%** | **23.87%** | 46.10% | 1.20% | 0.41% |

The edge check compares the magnitude of the central intensity change at ±4 voxels with five intensity units and both neighbouring changes out to ±12 voxels. It must exceed all three. The second scale halves the distances. The first two columns weight blocks equally. The last three pool the 514,498 eligible centres. One centre lacks the finer check. A strong reversal requires opposite signed changes of magnitude greater than five.

Against balanced, four profiles gained 5.13 percentage points (95% paired bootstrap interval +5.00 to +5.26, 10,000 resamples of blocks). The four-profile setting left 53.90% of centres unchanged. The highest four-profile CT edge pass rate among the listed sources belongs to Max-Unroll. A sharp edge can still be the wrong sheet. For the separate test of actual ink scores against a published tracing, see [the PHerc. 306B omicron](../../READING.md). No new reading is asserted here.

[Block counts](data/ct-blocks.csv) · [First 256](data/ct-first.csv) · [Second 256](data/ct-second.csv) · [Pooled study](data/ct-scores.csv) · [Paired block differences](data/ct-comparisons.csv)

## CPU comparisons

Single logical core, Intel Xeon Platinum 8573C. Ratios are medians of paired CPU time ratios. Individual medians need not yield the same ratio. CT timings exclude file access and use identical sets of 712,641 proposed locations before eligibility checks. The first pass is warm-up.

| Operation | Baseline | Variant | Speed | Faster trials |
|---|---:|---:|---:|---:|
| CT pair vs R3 balanced | 431.91 ms | 308.08 ms | **1.41×** | 12/12 |
| CT four vs R3 balanced | 431.91 ms | 490.84 ms | 0.88× | 0/12 |
| UV direct vs Ercolano Quick | 59.63 ms | 38.99 ms | **1.49×** | 246/255 |
| UV reused plan vs Ercolano Quick | 59.63 ms | 24.51 ms | **2.44×** | 253/255 |

The four-profile view trades more CPU time for the stronger two-scale result. Flattening uses 82 windows, eight iterations and one refinement, including fold and boundary safeguards. Reusing the sparse plan excludes its initial construction and requires identical grid topology. The maximum absolute UV difference from Quick was 3.43 × 10⁻⁹. Direct and reused modes beat Quick in 81 and 82 of 82 per-window medians respectively. These numbers describe individual routines. Do not combine them with a speedup from another benchmark.

[CT trials](data/ct-clocks.csv) · [Paired CT times](data/ct-speed.csv) · [UV trials](data/uv-paired.csv) · [Paired UV times](data/uv-summary.csv) · [Earlier Flatboi study](../../uv_study/flatboi/timing/CPU.md)

## Run the tools

From the repository root on Linux, with Python 3.10+, a C++17 compiler and the project dependencies installed, run the following. Build locally for your CPU. The scalar path is used on systems without the requisite AVX-512 support.

```sh
python3 -m pip install -e '.[flatten]'
cd surface_join/r7
sh build.sh test
python3 test_tools.py
python3 offsets.py block.npy geometry.npy review.npz --mode four
```

Supply your own uint8 CT block in Z,Y,X order, shape (128,128,128), and an N × 6 NumPy array with block-local X,Y,Z and normal X,Y,Z. The first column of `flags` in the output is −1, 0 or +1. Columns 2–5 are the broad check before and after, then the fine check before and after. A check of −1 means unavailable. The audit includes the vote counts, proposed direction, scores, lateral measurements and a reason code indexed by `reasons`. The two-profile option is `--mode pair`.

For repeated flattening, use the same grid and quadrilaterals as [Ercolano Quick](../../uv_study/README.md). Construct one plan per worker. Only the 3D coordinates may change between calls.

```python
from quick_uv import UV
plan = UV(grid, quads)
uv, checks = plan.flatten(xyz)
```

## Check the numbers

The CSV files report measurements. The synthetic tests exercise sign reversal, abstention, invalid inputs, scalar agreement and reusing a fixed topology after a change of XYZ. Source grids and the full volume are separate downloads under the [credited data terms](../../NOTICE.md#r7-evidence). Regenerating a full inventory from raw CT is outside the scope of these CPU utilities. No model was trained for this study.
