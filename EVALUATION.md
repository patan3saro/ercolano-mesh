# Evaluation of local surface correction

We measured how closely a corrected surface follows a reference sheet. We compared Ercolano with two settings of VC3D on the same starting surfaces. The numbers below are our measurements.

## Depth error and definition of a match

A voxel is one cell in the 3D scan. We counted a match when the trace was within five voxels of the reference along a fixed local depth axis. That distance is 43.20 micrometers on four scans and 46.81 micrometers on PHerc. 139. We also checked a stricter tolerance of two voxels.

At each site, we took guide points from an existing reference surface to simulate the operator's input. We tested the trace at other positions. If a method returned no depth or more than one possible depth, the position counted as a miss. We averaged five sets of guides at each site, then gave each site equal weight.

## Results across five scrolls

The table gives the percentage of test positions within five voxels. **Separate** means VC3D received each guide on its own. **Grouped** means it received the same guides as one ordered set. The original trace is the starting surface before correction.

| PHerc. and area | Sites | Guides | Original | Separate | Grouped | Ercolano |
|---|---:|---:|---:|---:|---:|---:|
| 306B and 1447, moderate bends | 8 | 10 | 72.46 | 85.43 | 87.06 | 88.82 |
| 306B and 1447, extreme folds | 8 | 10 | 29.84 | 26.42 | 22.93 | 34.20 |
| All sites on 306B and 1447 | 16 | 10 | 51.15 | 55.92 | 54.99 | 61.51 |
| 139 | 8 | 10 | 88.18 | 99.42 | 99.42 | 100.00 |
| 343 | 1 | 10 | 34.43 | 56.60 | 65.25 | 64.40 |
| 343, same area | 1 | 30 | 34.43 | 83.29 | 87.00 | 84.77 |
| 800 | 1 | 10 | 88.53 | 89.98 | 83.82 | 90.45 |
| 800, same area | 1 | 30 | 88.53 | 91.56 | 92.76 | 94.15 |

On PHerc. 139, all three corrections matched the reference at over 99% of positions within five voxels. At two voxels Ercolano reached 96.72%, compared with 84.10% and 85.18% for the two VC3D settings.

On PHerc. 343 with ten guides, grouped VC3D had more matches within five voxels. Ercolano had fewer errors beyond ten voxels, 5.89% against 11.56%. On PHerc. 800 with 30 guides, Ercolano had more matches within five voxels than grouped VC3D in all five trials. At two voxels, grouped VC3D averaged 70.48% and Ercolano 65.36%.

## Coverage and depth errors

**Coverage** is the share of test positions where a method returned one clear depth. **Large errors** are positions where that depth was more than ten voxels from the reference. Both rates use all test positions as the denominator, so a missing depth is a miss but does not count as a large error.

| Sites | Method | Coverage | Within 5 voxels | Within 2 voxels | Large errors |
|---|---|---:|---:|---:|---:|
| Moderate | Original | 100.00% | 72.46% | 48.09% | 15.87% |
| Moderate | VC3D separate | 97.59% | 85.43% | 69.85% | 5.99% |
| Moderate | VC3D grouped | 96.17% | 87.06% | 71.33% | 4.38% |
| Moderate | Ercolano | 100.00% | 88.82% | 78.60% | 3.67% |
| Extreme | Original | 94.23% | 29.84% | 12.92% | 43.20% |
| Extreme | VC3D separate | 62.24% | 26.42% | 15.02% | 23.76% |
| Extreme | VC3D grouped | 59.51% | 22.93% | 12.68% | 23.02% |
| Extreme | Ercolano | 94.23% | 34.20% | 16.29% | 34.85% |

Across all 16 sites, Ercolano gave one clear depth at 97.12% of the test positions, compared with 79.91% for VC3D with separate guides. The gain of 5.59 percentage points in matches came mainly from retaining coverage. Positions measurable by only one method contributed a net gain of 5.69 points. The difference on positions measurable by both was negative by 0.10 points.

On moderate bends, the gain over separate guides was 3.39 points. Positions measurable by both methods contributed 1.55 points and the rest contributed 1.84. Against grouped guides the corresponding contributions were 0.299 and 1.466 points before rounding the total. The public counts allow readers to check the totals. Repeating this breakdown requires the positions kept by each method, which are documented in the private research record.

## Variation across the eight moderate sites

Against each VC3D setting, Ercolano improved five-voxel agreement on four of the eight moderate sites, tied on three and lost on one. Only one site, m116e, accounted for the reduction in large errors. The other seven tied on that measure.

| Comparison on moderate bends | Mean gain in points | Gain after omitting one site at a time | 95% interval |
|---|---:|---:|---:|
| Against VC3D separate | +3.39 | +2.32 to +4.73 | −0.47 to +7.23 |
| Against VC3D grouped | +1.76 | +0.87 to +2.87 | −1.21 to +4.68 |

Both intervals include zero. The difference on other sites remains uncertain. For all 16 sites, the interval against separate guides was +1.53 to +9.75 points. We used 20,000 paired bootstrap samples of sites, keeping all five trials together. Sites on the same scroll may share errors.

## Comparison of correction methods

The default correction uses the spline from version 1.14. We tested an optional check that tries to predict each guide from the others. If the guides disagree, it can leave the trace unchanged. It did this in 14 of 80 trials. On the full set of 16 sites it reduced agreement and increased large errors, so it remains optional.

| Correction on the same 16 sites | Within 5 voxels | Large errors |
|---|---:|---:|
| 1.13, depth image | 60.57% | 18.65% |
| 1.15, adaptive correction | 61.62% | 20.86% |
| 1.16, fixed spline | 61.51% | 19.26% |
| 1.16, optional check | 60.53% | 21.19% |

In a second measurement, we calculated distance to the nearest valid triangle in 3D. Within five voxels, the fixed spline reached 71.04% and VC3D with separate guides reached 67.06%. A nearby triangle can belong to a different layer, so this check cannot establish sheet identity.

## Technical details

### Sites and guide points

We selected four sites in each bend category on each of PHerc. 306B and 1447. From the reference grid, we measured turning angles over two steps along both axes. At each position we took the larger angle, then the median over a central 3 × 3 neighborhood. Observed angles ranged from 10.9 to 24.2 degrees on moderate bends and 60.5 to 70.9 degrees on extreme folds. We selected PHerc. 139 sites separately by variation in the direction perpendicular to the surface. The voxel size was 9.362 µm on PHerc. 139 and 8.64 µm on the other scans.

The first guide was a randomly selected position with a clear depth. We added the point farthest from the guides already chosen, measuring distance in the local tangent plane. The five starting choices used seeds 113 through 117. On smaller sites we excluded all ten guides from the score.

The two continuous surfaces had 25 × 25 and 41 × 41 grid points. Their initial triangle areas were 17.19 mm² on PHerc. 343 and 47.76 mm² on PHerc. 800. We chose the former for its relatively regular shape. Part of the latter had been explored during development. For both, we extended each list of ten guides to 30. We excluded all 30 candidates from both tests, leaving 377 checks per trial on PHerc. 343 and 1,074 on PHerc. 800.

### Software settings

We used VC3D Projection with public M7 surface predictions to produce the initial trace. We ran VC3D GrowPatch at revision `f7756c7` with M7 normal grids, one thread, random seed 111, `resume_opt` set to `skip` and no further growth. In the grouped setting, the first point had the smallest initial depth error among the guides. We then selected the nearest unused guide in 3D. The solvers used different numbers of internal steps. The grouped comparison on the continuous fields and the 3D distances there were exploratory.

### Reproduction of numerical results

The [usage guide](USAGE.md) describes the combined command `python run.py`. Run `python verify_results.py` separately to check 460 rates in [results.csv](results.csv) from [counts.csv](counts.csv). Run `python check_bends.py` to repeat the checks that omit one site at a time. Neither command reruns VC3D.

Each counts row covers a method and a placement. In the data, `input` is the original trace, `VC` uses separate guides and `ordered` uses grouped guides. The columns `hit2`, `hit5`, `far` and `keep` count matches within two and five voxels, large errors and clear depths. Columns starting with `euclid` use the 3D distance. To compute surface area, we summed the triangle areas in each mesh and averaged the totals across trials. Blank cells indicate an unmeasured quantity.

## Limitations

1. Guides and test points come from the same reference surfaces. These tests measure agreement with the reference. They do not measure reading success or human editing time.
2. Sites share scans, and prior M7 training may overlap with this material. The intervals do not account for dependence between sites on the same scroll.
3. On tight folds a smooth trace can jump to another layer. Check nearby slices before using a correction.
