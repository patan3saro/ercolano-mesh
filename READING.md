# How surface placement changes agreement with a known tracing

This follow-up to the geometric tests uses one documented defect in PHerc. 306B. We ask whether moving the sampling surface changes which parts of an existing tracing receive the highest ink scores. We compare these scores at the same locations on a common flattened grid. We did not ask a papyrologist to read the outputs.

## What we measured

The reference is the 23 October 2026 tracing released by [Liam Warner and Nicola Bodill](https://github.com/SirProdigle/pherc0306b-first-letters/tree/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3). They had already identified the surface error and the letter. The CT source is Vesuvius Challenge PHerc. 306B, ESRF scan 20250521133212, at 8.64 micrometres per voxel.

We took the published starting surface and used the authors' final flattened coordinates for registration. We represented the starting depth on a local 43 by 57 node grid with a spacing of 20 voxels and a fixed central seed. We sampled an existing spiral surface (z84, winding 074) every six nodes in both directions. Of 48 planned guides, 46 were valid. We passed the depth and the two tangential coordinates to the guarded default `correct` function from version 1.16. We mapped the corrected depths back along the local normals. Neither the tracing nor the reader scores were inputs to this correction.

We compared the result with the initial trace, Warner and Bodill's final touch-up and a surface tracked from M7 predictions. We call the last one M7-based because the network predicts surface evidence and the tracker produces the surface. The alternatives have access to different information. This experiment does not compare guide budgets or replace the [paired VC3D trials](EVALUATION.md).

We used Domenico Russo's [Reader V3](https://github.com/DomRusso2/reader-v3), [Reader V4](https://github.com/DomRusso2/reader-v4) and [Reader V5](https://github.com/DomRusso2/reader-v5) with fixed weights and CPU inference. Reader V5 is distinct from the version name of the published surface edit.

| Region | Tracing rows | Tracing columns | Positions | Marked | Readers |
|---|---|---|---:|---:|---|
| Compact omicron | 647–1030 | 4024–4269 | 94,464 | 43,952 | V4, V5 |
| Full-height omicron | 554–1123 | 4024–4269 | 140,220 | 43,952 | V3, V4 |
| Adjacent region | 554–1123 | 4270–4579 | 176,700 | 52,874 | V3, V4 |

Indices are zero-based and inclusive in `papyrologist_tracing_2026-10-23.png`. We took values above 127 as marked. For the compact test we used one 384 by 384 window, kept columns 69 through 314 and used each reader's native normalization. V4 used 17 planes and V5 used 21. For the two full-height regions we used 17 planes, six overlapping windows and Hann weighting on a shared 570 by 768 field. We kept each window's normalization settings from the starting trace. Compare only within the same row of this table and the same reader. In particular, the compact view contains the same marked omicron pixels as the full-height view, with fewer surrounding pixels competing for selection.

## Paired results

We ranked the scores within each region, retaining as many positions as the tracing contained marked pixels. We broke ties in row-major order. Each entry below counts marked pixels in that selection. The final column gives the change from the starting trace to the spline.

| Region | Reader | Initial | Ercolano | Touch-up | M7-based | Net change |
|---|---|---:|---:|---:|---:|---:|
| Compact | V4 | 30,400 | **35,719** | 35,347 | 35,268 | +5,319 |
| Compact | V5 | 34,494 | 39,401 | 39,832 | **39,972** | +4,907 |
| Full | V3 | 24,162 | 36,787 | 37,141 | **37,352** | +12,625 |
| Full | V4 | 23,804 | 35,304 | **35,777** | 35,651 | +11,500 |
| Adjacent | V3 | 28,637 | **38,669** | 38,153 | 38,045 | +10,032 |
| Adjacent | V4 | 26,787 | **39,089** | 38,129 | 38,244 | +12,302 |

On the adjacent region, Ercolano recovered 12,605 marked pixels and lost 303 with V4. The gain on the full-height omicron was less uniform. It recovered 16,261 and lost 4,761. The [paired counts](reading_counts.csv) retain both directions for every comparison.

## Verify the counts or use your own maps

With Python and NumPy installed, run the following from the repository root.

```sh
python3 compare_reading.py
```

This checks all 18 rows for feasible counts, paired arithmetic and complete coverage of the planned combinations. To regenerate the aggregate figure, run `python3 plot_reading.py` with Pillow and the DejaVu Sans fonts installed.

To measure a new comparison, supply an NPZ containing 2D arrays named `tracing` (0 or 1), `before` and `after` (finite scores, higher means stronger ink response). An optional Boolean array `valid` must identify positions available to both methods. Align the maps on a common grid before scoring. Report excluded positions separately.

```sh
python3 compare_reading.py aligned_maps.npz
```

The program counts a gain when a marked pixel enters the selection and a loss when a marked pixel leaves it. It does not infer a surface or run an ink model. The public package contains aggregate measurements and scoring code. Repeating the original image analysis requires the source data, registration, guide construction and reader inference. We have not included these input arrays or a complete replay of the CT pipeline.

## Limitations

We selected this defect because the original authors had described it. Registration uses their final coordinate system. The guides are simulated and may be unavailable elsewhere. The reference size is known during scoring and cannot be assumed on an unread sheet. Unmarked material can contain ink. Adjacent pixels, the readers and the two omicron views are correlated. These numbers measure agreement on one case and provide no independent estimate of letters recovered, statistical significance or performance on another scroll.

## Sources and rights

See [NOTICE.md](NOTICE.md) for the Vesuvius Challenge dataset citation, M7 and software terms. We credit Warner and Bodill for the reference materials and earlier reading, and Domenico Russo for the readers. The [source data](https://vesuviuschallenge.org/data) and the [reference materials](https://github.com/SirProdigle/pherc0306b-first-letters/blob/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3/LICENSE-DATA) have their own licensing terms. The figure in this repository is a chart of measured counts. It contains no CT pixels or tracing images.
