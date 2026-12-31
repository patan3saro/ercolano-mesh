# How to read the PHerc. 800 area measurements

The useful gain in the larger of the two published comparison runs is **1,000.90 cm² of candidates for review**, or 4.47% of its starting inventory. Ercolano selects existing faces, keeps their coordinates and leaves gaps open. The key question is how much of this material follows a distinct sheet continuously.

## Does anyone report a larger area?

Yes. On the same scan, [Forrest’s Max-Unroll](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt) reports the largest gross figure among the sources below. Its [28 strip records](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/strips.tsv) sum to 12,666.9 cm² trusted, 8,275.9 likely and 7,553.8 bridged. The author describes those bridges as estimates across gaps.

| Source on scan 20250521135224 | Reported area in cm² | What the number covers |
|---|---:|---|
| Max-Unroll | 28,496.6 | All three grades, including bridges |
| Max-Unroll | 20,942.8 | Trusted and likely grades only |
| [SheetWalk](https://github.com/musicowololo-source/sheetwalk/blob/13dbcbf52c8f334fbe64896526d1fe6c82d74f89/README.md) | about 22,400 | 156 windings, of which about 6,700 cm² are marked sure |
| [TurnLinks](https://github.com/marttibot/turnlinks-data/blob/66aa2d25f51fed277219d6a41d2f3eb118ae6e7b/README.md) | about 21,387 | 133 closed windings, including estimated positions |

Sources checked 31 December 2026. These are author figures using different surface definitions and extents. Our own measurements split each complete grid cell into two triangles at a voxel pitch of 8.64 µm. In particular, comparing a gross total here with someone else’s high-confidence subset would give a misleading advantage. The figures establish no record for distinct recto, readable text or competition performance.

## What changes when small patches are admitted?

| Selection | Gross inventory in cm² | Added components | Added area in cm² | Largest component in cm² |
|---|---:|---:|---:|---:|
| Published comparison | 23,392.10 | 88,303 | 1,000.90 | 3.78 |
| Exploratory search | 24,354.86 | 1,551,717 | 1,963.66 | 4.84 |

The reference is fixed across these two measurements. Components are connected by shared grid edges within a chart. The exploratory search accepts more source positions, removes the extra clearance and admits single faces. It still rejects shared spatial bins with earlier charts. Of the extra patches in that run, 857,121 consist of a single face and account for 53.67 cm². Groups of two to eight faces contribute another 107.86 cm². Several settings changed together, so fragment size alone cannot explain the difference. [Check the totals by component size](evidence/component_sizes.csv). The exploratory results are aggregate measurements. The published commands reproduce the comparison runs.

## What does the CT support?

We examined the twenty largest added components of the 23,392.10 cm² run. In each component, we chose the face nearest its grid centroid and tested centers of that component inside the corresponding native 128³ CT chunk. Three chunks were unavailable and two yielded no valid centers. All four intensity samples along the normal had to be positive and inside the chunk.

Across the remaining 15 components, 1,977 of 2,323 measurable centers passed the absolute contrast threshold of 5 between −4 and +4 voxels. Only **743 of 2,323 (31.98%)** also beat the two equal-width controls shifted by eight voxels in either direction. A high contrast value can also occur beside a trace. The sample targets large patches and weights each measured center equally. It cannot provide a whole-scroll accuracy estimate or a conversion from geometric area to confirmed area.

[Surface and XY comparisons on separate examples](README.md#what-do-the-proposals-look-like) · [Data credits and terms](../NOTICE.md#surface-comparisons) · [Official prize criteria](https://vesuviuschallenge.org/prizes)
