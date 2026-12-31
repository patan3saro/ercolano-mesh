# What Ercolano contributes

Which results come from changing the trace itself? We kept the original 3D area weights fixed and measured how much of the same input passed an edge test after correction. Separately, we measured patch selection, guide placement, flattening and CPU time. Each experiment has its own denominator.

[Coverage](#net-high-confidence-coverage-on-pherc-800) · [CT correction](#correction-on-the-same-input) · [Other tracers](#comparison-with-other-tracers) · [Patch selection](#surface-selected-for-review) · [Guides](#guided-correction) · [Flattening](#flattening-the-same-triangles) · [Speed](#cpu-time-and-gap-repair) · [Reader check](#a-known-letter)

## Net high-confidence coverage on PHerc. 800

Under the same eight-voxel repeat rule, R3 retains an estimated **13,925.83 cm²**, including the 12,951.61 cm² Q2 core. Area gains compare R3 with the net high-confidence area in each row. CT percentages average the share of qualifying cell centres passing the original local edge check on 325 shared blocks.

| Comparison | Net high-confidence area in cm² | R3 gain | Local CT edge rate |
|---|---:|---:|---:|
| R3 | 13,925.83 | — | 34.12% |
| R1 | 13,899.04 | +0.19% | 34.11% |
| Max-Unroll | 11,917.43 | +16.85% | 34.37% |
| TurnLinks | 7,450.44 | +86.91% | 34.95% |
| SheetWalk | 6,348.20 | +119.37% | 33.47% |

R3 selects from several existing reconstructions and leads here on high-confidence coverage. M2 retains slightly more net area overall at this distance, 25,792.88 cm² against 25,746.52 cm² for R3. TurnLinks leads on the shared original edge check. The separate experiments below measure what Ercolano changes on a fixed input.

[Latest area, CT and timing results](surface_join/r3/README.md) · [Recalculate R3](surface_join/r3/check.py) · [Earlier R1, Q+ and Q2 comparisons](surface_join/r1/README.md)

## Correction on the same input

![Three comparisons of the share of the same input passing a CT edge check before and after Ercolano correction.](surface_join/figures/correction.png)

| PHerc. 800 test | Input area | Passing before | Passing after | Difference | Relative increase |
|---|---:|---:|---:|---:|---:|
| Central edge, experimental 1.52 | 18,579.59 | 6,939.53 | 12,170.52 | +5,230.99 | **+75.38%** |
| Central edge, experimental 1.51 | 18,579.59 | 6,939.53 | 11,575.06 | +4,635.53 | +66.80% |
| Central edge, higher confidence, 1.51 | 7,935.93 | 3,616.98 | 5,641.63 | +2,024.65 | **+55.98%** |
| All five probes, higher confidence, 1.51 | 7,935.93 | 2,040.59 | 3,261.47 | +1,220.88 | **+59.83%** |

The units are cm². The starting winding geometry is credited to its authors in [the study](README.md#related-work-and-local-checks-on-pherc-800). Ercolano moves local positions, keeps turn identifiers fixed and checks cell shape. The broad test includes estimated input. Its passing share rises from 37.35% to 65.50%. The **75.38%** is the relative increase in area passing this test. The acquisition and input surface extent stay fixed. These overlapping rows cannot be summed.

**Checks against overstatement.** The method seeks the same kind of edge the test rewards. The 1.51 adjustment increased the number of short paths passing an exploratory check by 44.65% (3,749 to 5,423 of 14,357), but also accepted 33 of 2,225 constructed transitions between turns, up from zero. Area incident to contacts between consecutive turns rose from 3.09 to 216.79 cm² on the matched selection. In a separate 256-block check, the share passing at both scales rose from 47.69% to 50.13% with 1.52, while confirmation conditional on selection edged down from 78.93% to 78.81%. Local contrast cannot settle winding identity.

## Comparison with other tracers

In the [independent implementation of short traces](trace_study/README.md) both predictions were evaluated against the same target on the same CT rays. Error is measured in native voxels. Negative error changes favor Ercolano.

| Target or window | TurnLinks | Ercolano A | Relative error change | Blocks favoring A |
|---|---:|---:|---:|---:|
| Dominant edge, either direction | 3.69 | 2.71 | **−26.56%** | 71/94 |
| Falling edge | 3.79 | 2.28 | −39.84% | 78/94 |
| Rising edge | 3.46 | 7.31 | +111.27% | 3/74 |
| Bright peak | 3.05 | 4.37 | +43.28% | 24/94 |
| Shape error, 3 samples | 1.23 | 1.07 | −13.01% | 60/90 |
| Shape error, 5 samples | 1.86 | 1.49 | **−19.89%** | 63/72 |
| Shape error, 7 samples | 2.13 | 1.52 | −28.64% | 38/47 |

A targets falling edges, which made up 83% of dominant edges here. Giving both signs equal weight reverses the result, with error 4.89 versus 3.82 voxels. Shape error removes a constant offset from each short trace. The five-sample window spans 276.48 µm.

### Native scan checks

| Matched sample | Reference | Ercolano | Difference |
|---|---:|---:|---:|
| Max-Unroll, equal selected area per block, 1.65 cm² | 83.97% | 88.47% | **+4.50 percentage points** |
| SheetWalk, equal selected area per block, 0.89 cm² | 81.02% | 89.47% | **+8.45 points** |
| Max-Unroll, selection area unrestricted | 83.93% | 84.38% | +0.45 points |
| Max-Unroll, absolute contrast on 30,036 pairs, 0.4170 cm² | 91.53% | 97.62% | **+6.09 points** |

The first two rows compare native confirmation on different matched subsets of 144 blocks. The unrestricted difference has a spatial bootstrap interval of −1.28 to +2.20 points. The last row uses a different local test. Search and selection favored strong CT edges. See the [matching rules, signed results and limitations](README.md#related-work-and-local-checks-on-pherc-800). These percentages cannot be extrapolated to a whole roll.

## Surface selected for review

With unchanged input and filters, the [oriented geometry check](surface_join/README.md#follow-the-tilt-of-a-patch) increased proposed area by **55.72%** on the 82 pages and **28.95%** in the [whole-scroll comparison](surface_join/coverage.md). In the latter the gross inventory grew by 1.24%. These are relative changes from the previous selection method.

For this question Ercolano keeps measured vertices in place and selects patches from existing reconstructions. The gain is the selected area divided by the fixed reference area. An added face can represent another estimate of a previously traced sheet.

| Published comparison | Input in cm² | Added in cm² | Increase |
|---|---:|---:|---:|
| SheetStack, 82 pages, oriented bounds | 1,172.94 | 234.49 | **+19.99%** |
| SheetStack, same pages, original boxes | 1,172.94 | 150.58 | **+12.84%** |
| SheetWalk reference, four-voxel bins | 22,391.20 | 1,000.90 | **+4.47%** |
| TurnLinks reference, four-voxel bins | 21,387.50 | 1,506.81 | **+7.05%** |
| Max-Unroll reference, bridge vertices excluded | 20,652.35 | 15.61 | +0.076% |

The page results include lower-confidence faces. On a local sample, only 29.3% of proposed centers beat both translated controls and the threshold, against 35.4% of certain faces. The rows overlap. [Review the actual CT sections](surface_join/README.md#what-do-the-proposals-look-like) · [Gross area and fragment sizes](surface_join/coverage.md)

## Guided correction

On 16 sites of PHerc. 306B and 1447 with the same ten simulated guides per trial, the average five-voxel match rate was **61.51%** with Ercolano, **55.92%** with separate VC3D guides and **54.99%** with grouped guides. That is a gain of **5.59 and 6.52 percentage points** respectively. Clear depth coverage was 97.12% versus 79.91% for separate guides, a gain of 17.21 points. Retaining more positions accounts for most of the match advantage.

| Region | VC3D separate | VC3D grouped | Ercolano | Difference from grouped |
|---|---:|---:|---:|---:|
| Moderate bends, within 5 voxels | 85.43% | 87.06% | 88.82% | +1.76 points |
| Extreme folds, within 5 voxels | 26.42% | 22.93% | 34.20% | +11.27 points |
| Extreme folds, errors over 10 voxels | 23.76% | 23.02% | 34.85% | +11.83 points, worse |
| PHerc. 139, within 2 voxels | 84.10% | 85.18% | 96.72% | +11.54 points |
| PHerc. 343, 10 guides, within 5 voxels | 56.60% | 65.25% | 64.40% | −0.85 points |
| PHerc. 343, 30 guides, within 5 voxels | 83.29% | 87.00% | 84.77% | −2.23 points |
| PHerc. 800, 10 guides, within 5 voxels | 89.98% | 83.82% | 90.45% | +6.63 points |
| PHerc. 800, 30 guides, within 5 voxels | 91.56% | 92.76% | 94.15% | +1.39 points |

PHerc. 343 and 800 each contributed just one site in these trials. [Protocol, variation by site and large errors](EVALUATION.md) · [Counts](counts.csv)

## Flattening the same triangles

Each window has equal weight. The input surface is unchanged. Reductions in distortion are useful for flat maps and cannot increase the amount of traced papyrus.

| Mean error, standard Ercolano | Flatboi | Ercolano | Change vs Flatboi | Change vs libigl ARAP |
|---|---:|---:|---:|---:|
| Edge length, 82 PHerc. 800 windows | 0.26765% | 0.22651% | **−15.37%** | −15.37% |
| Local area, same windows | 0.43299% | 0.29053% | **−32.90%** | −32.91% |
| Edge length, 15 windows on five other scrolls | 0.41233% | 0.35299% | **−14.39%** | −14.40% |
| Local area, same 15 windows | 0.65969% | 0.43275% | **−34.40%** | −34.40% |

Standard Ercolano lowered both means in 81 of 82 windows on PHerc. 800. The mean within-window 95th percentile of edge error was **5.75% higher** than Flatboi on this set and 4.66% higher on the five other scrolls. Flatboi also had lower symmetric Dirichlet energy. In quick mode, mean length and area errors on the 82 windows fell by 5.11% and 29.00% relative to Flatboi. Almost all the length advantage of quick mode came from diagonal edges. [Window measurements, checks and chart 038](uv_study/README.md)

## CPU time and gap repair

We timed Ercolano quick and the Flatboi optimiser from VC3D on matching patches. Process CPU measures time the process spent on the CPU. Elapsed time measures the wait for the in-memory flattening call. Lower times and speedups above 1 favour quick.

| Sample | Clock | Quick median (ms) | Flatboi early stop (ms) | Speedup | Time saved | Faster pairs |
|---|---|---:|---:|---:|---:|---:|
| PHerc. 800, three patches | CPU | 183.63 | 367.15 | **1.85×** | 45.87% | 24/24 |
| Same patches | Elapsed | 183.69 | 370.83 | **1.87×** | 46.62% | 24/24 |
| Five other scrolls, 15 windows | CPU | 131.39 | 225.50 | **1.87×** | 46.62% | 58/60 |
| Same windows | Elapsed | 131.40 | 228.99 | **1.97×** | 49.24% | 58/60 |

For every pair, speedup is Flatboi time / quick time and time saved is 100 × (1 − quick time / Flatboi time). We take the median of each measure across pairs. Each time in milliseconds is also a separate median. Repeated timings measure machine variability on the same windows. We used one logical CPU on a virtualised AMD EPYC 9V74 host. The timings exclude file access, CT acquisition, surface extraction and rendering. [Raw runs on PHerc. 800](uv_study/flatboi/timing/evidence/runs.csv) · [Five-scroll replication](uv_study/flatboi/timing/evidence_other/runs.csv) · [Recalculate both clocks](compare_metrics.py)

![Individual CPU speedups relative to early-stopped Flatboi for 84 paired runs](surface_join/r3/speed.svg)

**How much does the baseline matter?** On PHerc. 800, switching the reference to Flatboi’s 50-step default raises the observed CPU speedup to 19.58×. Flatboi’s early stop alone is 10.19× faster than its default in this test. We lead with the faster reference. Early-stopped Flatboi beat standard Ercolano in all 24 original pairs. Different solvers and stopping criteria produce different UV coordinates. [All settings](uv_study/flatboi/timing/evidence/comparisons.csv) · [Timing protocol and limitations](uv_study/flatboi/timing/CPU.md)

**What can we compare with other CPU projects?** [HerculeX](https://github.com/adambetka2/HerculeX/tree/c1fe85f73371fb6f9c4eab254bbe1e91dc6d7f5b) reports about 15 minutes on an M1 Pro CPU for tracing a PHerc. 1545 slab. [TurnLinks](https://github.com/marttibot/turnlinks/tree/c0fe88b97f256017d932d619f5a5fb4b6b8a90a7) reports 2.2–7.6 hours on 20–24 CPU threads for most of its whole-scroll runs. Our measurements start with an existing mesh and end with planar coordinates. Neither published workload provides a matched flattening time. We make no speed claim against those two pipelines.

- **Local tracing.** The native backend took 237 instead of 551 ms on 95 windows, a **56.99%** reduction compared with our full implementation. [Tracing protocol](TRACING.md)
- **Guide checks.** On synthetic 65 × 65 meshes with 30 guides, time fell from 120.19 to 45.22 ms, a **62.38%** reduction. Small meshes did not show a consistent win. [CPU measurements](CPU.md)
- **Missing depths.** For 509 masked 7 × 7 gaps, mean error fell **22.59%** against the mean of two line estimates and **2.67%** against a squared-Laplacian fit. The corresponding reductions on 517 smaller 3 × 3 gaps were 12.29% and 1.61%. [Gap tests](GAPS.md)

## A known letter

In a [separate PHerc. 306B study](READING.md) Ercolano increased marked-pixel overlap relative to the starting surface in all six tests. With Reader V4 on the adjacent region it improved overlap by **45.93%** against the starting surface, **2.21%** against the M7 surface and **2.52%** against the published touch-up. With Reader V5 on the compact region it gained 14.23% over the input and trailed M7 by 1.43%. The regions overlap and the target was already known. [All 18 counts](reading_counts.csv)

## Check the arithmetic

Run `python3 compare_metrics.py` from the repository root. Add `--plot correction.png` with Matplotlib installed to reproduce the chart. Relative change is 100 × (after / before − 1). Subtracting two percentages gives percentage points. The script reads the published patch, timing, flattening and reader tables. Historical correction and tracing figures are reported aggregates. Recalculating their ratios does not repeat those experiments. [Authors and data terms](NOTICE.md)
