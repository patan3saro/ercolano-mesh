# How to read the PHerc. 800 area measurements

The controlled test now selects **1,290.64 cm² of additional candidates**, up from 1,000.90 cm² in the original comparison. Ercolano selects existing faces, keeps their coordinates and leaves gaps open. The key question is how much of this material follows a distinct sheet continuously.

For **net high-confidence area**, see the [R1 study and its Q2 core](r1/README.md#area-and-support) and [earlier Q+ measurements](qplus/README.md). These spatial estimates and the gross inventories below have different denominators.

## How far does the expansion go?

**26,633.23 cm²** was the largest gross inventory in the earlier experiment below. This includes estimated regions, potentially different traces of the same sheet and millions of fragments. The controlled comparison below isolates the change made by Ercolano.

| Setting | Input in cm² | Added in cm² | Gross cm² | Added / input |
|---|---:|---:|---:|---:|
| Original spatial bounds | 22,391.20 | 1,000.90 | 23,392.10 | +4.47% |
| Oriented bounds, same inputs and filters | 22,391.20 | 1,290.64 | **23,681.84** | **+5.76%** |
| Maximum exploratory run | 22,391.20 | 4,242.03 | **26,633.23** | +18.95% |

**Effect of changing the geometric check alone.** With the same complete donor faces, order, four-voxel bins, six-voxel clearance and minimum of nine faces, the selector retained **289.74 cm² more**. That is a **28.95% gain in selected area**, or 1.24% of the earlier gross inventory. The controlled rows use only full faces. An additional local check found 0.00479 cm² separately, too little to change the rounded total. The [single-source experiment](README.md#follow-the-tilt-of-a-patch) gives a reproducible example of the method.

**Why the exploratory number is higher.** We relaxed support requirements, retained isolated faces, changed input priority, removed the additional clearance and admitted triangles at supported borders. We still excluded bins already occupied by earlier charts. Of the 4,242.03 cm² added, 4,178.35 came from full faces on regular grids, 63.62 from boundary triangles and 0.052 from local proposals. The full faces span 3,187,723 separate components including 1,458,912 single faces. Offsets of one physical layer can occupy disjoint bins. The experiment cannot determine how much unique surface is present.

### How much depends on small pieces?

We filtered the saved additions by component size after the run. Only full grid faces are counted in this table. The starting inventory stays fixed. These thresholds do not restore the six-voxel clearance.

| Minimum connected faces | Components retained | Gross cm² |
|---:|---:|---:|
| 1 | 3,187,723 | 26,569.55 |
| 9 | 645,892 | 26,154.48 |
| 64 | 119,325 | 25,349.27 |
| 1,000 | 8,194 | 23,951.94 |

A candidate count above 25,000 cm² survives a 64-face minimum. The result falls below that level under the larger component threshold or the controlled clearance. No reading or prize eligibility follows from this threshold.

### Native CT spot check

In the subset of added strip faces near the native CT chunks already on hand, the original and oriented checks yielded 40,712 and 55,868 measurable centers. The fraction passing the contrast threshold and beating both neighboring controls was 33.02% and 33.58%, respectively. Of 15,294 measurable centers in the oriented selection absent from the original, 5,361 passed (35.05%). In the largest exploratory run, 39,501 of 121,737 measurable strip centers passed (32.45%). The samples overlap and have different coverage. These are descriptive local tests on one source of patches. Their percentages cannot be multiplied by the area of the scroll.

We publish [aggregate totals](evidence/expansion.csv) and [component counts](evidence/expansion_sizes.csv) for these experiments. The complete exploratory pipeline is not distributed. The comparison uses conservative rounding at bin boundaries in the research implementation. The standalone library follows the original tool’s half-open bin convention. The standalone examples can be run independently.

## Does anyone report a larger area?

Yes. On the same scan, [Forrest’s Max-Unroll](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt) reports the largest gross figure among the sources below. Its [28 strip records](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/strips.tsv) sum to 12,666.9 cm² trusted, 8,275.9 likely and 7,553.8 bridged. The author describes those bridges as estimates across gaps.

| Source on scan 20250521135224 | Reported area in cm² | What the number covers |
|---|---:|---|
| Max-Unroll | 28,496.6 | All three grades, including bridges |
| Max-Unroll | 20,942.8 | Trusted and likely grades only |
| [SheetWalk](https://github.com/musicowololo-source/sheetwalk/blob/13dbcbf52c8f334fbe64896526d1fe6c82d74f89/README.md) | 22,352.1 | [156 winding records](https://github.com/musicowololo-source/sheetwalk/blob/13dbcbf52c8f334fbe64896526d1fe6c82d74f89/docs/windings.csv), of which 6,703.5 cm² are marked sure |
| [TurnLinks](https://github.com/marttibot/turnlinks-data/blob/66aa2d25f51fed277219d6a41d2f3eb118ae6e7b/README.md) | about 21,387 | 133 closed windings, including estimated positions |

Sources checked 31 December 2026. These are author figures using different surface definitions and extents. Our own measurements split each complete grid cell into two triangles at a voxel pitch of 8.64 µm. In particular, comparing a gross total here with someone else’s high-confidence subset would give a misleading advantage. The figures establish no record for distinct recto, readable text or competition performance.

## Earlier experiment with axis-aligned boxes

| Selection | Gross inventory in cm² | Added components | Added area in cm² | Largest component in cm² |
|---|---:|---:|---:|---:|
| Published comparison | 23,392.10 | 88,303 | 1,000.90 | 3.78 |
| Exploratory search | 24,354.86 | 1,551,717 | 1,963.66 | 4.84 |

The reference is fixed across these two measurements. Components are connected by shared grid edges within a chart. The exploratory search accepts more source positions, removes the extra clearance and admits single faces. It still rejects shared spatial bins with earlier charts. Of the extra patches in that run, 857,121 consist of a single face and account for 53.67 cm². Groups of two to eight faces contribute another 107.86 cm². Several settings changed together, so fragment size alone cannot explain the difference. [Check the totals by component size](evidence/component_sizes.csv). The exploratory results are aggregate measurements. The published commands reproduce the comparison runs.

## CT check on the earlier comparison

We examined the twenty largest added components of the 23,392.10 cm² run. In each component, we chose the face nearest its grid centroid and tested centers of that component inside the corresponding native 128³ CT chunk. Three chunks were unavailable and two yielded no valid centers. All four intensity samples along the normal had to be positive and inside the chunk.

Across the remaining 15 components, 1,977 of 2,323 measurable centers passed the absolute contrast threshold of 5 between −4 and +4 voxels. Only **743 of 2,323 (31.98%)** also beat the two equal-width controls shifted by eight voxels in either direction. A high contrast value can also occur beside a trace. The sample targets large patches and weights each measured center equally. It cannot provide a whole-scroll accuracy estimate or a conversion from geometric area to confirmed area.

[Surface and XY comparisons on separate examples](README.md#what-do-the-proposals-look-like) · [Data credits and terms](../NOTICE.md#surface-comparisons) · [Official prize criteria](https://vesuviuschallenge.org/prizes)
