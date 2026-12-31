# PHerc. 800 · Following the same surface from Q+ to R1

**Ercolano R1 selects an estimated 13,899.04 cm² of high-confidence surface after discounting likely repeats.** For a first inspection, start with the stricter **Q2 core of 12,951.61 cm²**, included in R1. The wider selection gives context around the core and gaps. Its estimated net area across all confidence levels is **25,538.84 cm²**. These figures describe geometry on [scan 20250521135224](https://scrollprize.org/data_browser/PHerc0800). How much of the surface carries legible text remains unknown.

[Unmarked surface at full resolution](surface.png) · [Four local comparisons](#four-local-comparisons) · [Area and support](#area-and-support) · [Local checks](#local-checks) · [Check the numbers and arrows](#check-the-numbers-and-arrows)

[![The earlier selection leaves a gap between arrows 1 and 2. Q2 connects them on the chart. The two CT sections below show both positions at their native heights.](overview.jpg)](overview.jpg)

**Follow the two arrows.** In this window on SheetWalk w117, the two locations fall on separate patches in [Q+](../qplus/plate-d.jpg). In Q2, a path through cells sharing an edge connects them. The core grows from 431 to 557 cells. Check the yellow traces against the unmarked cuts at z = 10,426 and 10,477. Establishing that the path stays on one physical layer would require following the intervening sections.

## Four local comparisons

Each plate shows the unwrapped CT first, then the Q2 core, then R1. Grey in the R1 panel is the core. Gold lines mark its intersections with the two sections. Turquoise identifies other complete cells and pink marks retained parts of boundary cells. These colours show how geometry was selected. Some turquoise cells also meet the four-corner confidence test. Navy marks areas left out of the view. A gap in a selection need not be a tear in the papyrus.

Below each surface, compare the unmarked scan, the source trace in blue, the R1 trace and a nearby trace from a different inventory in violet. Each row uses identical XY coordinates. The white bar spans 432 µm. A violet trace can follow a neighbouring layer. An empty panel means the comparison patch does not intersect that particular window.

| Open plate | What to look for | Earlier Q+ cells | Q2 cells | R1 complete cells | R1 edge triangles |
|---|---|---:|---:|---:|---:|
| [A · A bend](plate-a.jpg) | Follow the same core patch at both heights. | 690 | 719 | 720 | 0 |
| [B · An isolated patch](plate-b.jpg) | Points 1 and 2 lie on different core patches. Point 3 shows a small retained edge in the first section. | 383 | 388 | 681 | 155 |
| [C · An interruption](plate-c.jpg) | At the white arrow the source line continues. R1 leaves that interval out. | 450 | 462 | 463 | 0 |
| [D · A connection](plate-d.jpg) | Compare the two locations above against both input charts. | 431 | 557 | 670 | 147 |

[![Plate B. Two isolated core locations and one edge triangle, with matched CT sections at z 3364 and 3430.](plate-b.jpg)](plate-b.jpg)

These are four deliberately selected windows, each 28 × 28 cells, revisiting the [earlier plates](../qplus/README.md#four-local-comparisons). A triangle at the edge represents a fraction of a cell. The [local area table](sites.csv) gives gross areas in cm². None of these illustrations establishes accuracy elsewhere in the volume.

## Area and support

Ercolano selects existing geometry for inspection. Q2 preserves the earlier Q+ cells and adds **592.69 cm² (+4.80%)** by the same net high-confidence measure. R1 retains the core and admits other complete cells under broader geometric criteria. The high-confidence estimate rises by **1,540.12 cm² (+12.46%)** over Q+. The selections overlap. Adding their areas would count the core more than once.

All areas below are in cm². We apply the same four-corner test and eight-voxel discount to every high-confidence column. “Supported” is the part of that column with another named source nearby, at any confidence. The last column compares R1 with each row using unrounded net high-confidence estimates.

| Selection | Net high confidence | Supported | Net, all levels | Gross, all levels | R1 gain in net high confidence |
|---|---:|---:|---:|---:|---:|
| **Ercolano R1** | **13,899.04** | **11,927.82** | **25,538.84** | **32,371.75** | — |
| Q2 core | 12,951.61 | 11,217.00 | 12,951.61 | 12,994.59 | +7.32% |
| Earlier Q+ | 12,358.92 | 10,666.24 | 12,358.92 | 12,400.50 | +12.46% |
| M2 coverage comparison | 9,072.59 | 7,429.76 | 25,792.88 | 29,492.71 | +53.20% |
| Earlier M+ | 8,547.81 | 7,031.78 | 25,409.88 | 28,171.95 | +62.60% |
| Max-Unroll | 11,917.43 | 10,194.85 | 20,243.68 | 20,358.50 | +16.63% |
| TurnLinks | 7,450.44 | 7,126.63 | 20,785.23 | 21,387.50 | +86.55% |
| SheetWalk | 6,348.20 | 6,108.63 | 20,996.66 | 22,391.20 | +118.94% |

**How much does a second trace support?** Another inventory has a nearby, similarly oriented trace for **85.82%** of the R1 high-confidence estimate. The sources can share predictions, methods and errors. A match can fall on a neighbouring winding. The percentage measures agreement under a spatial rule and cannot certify a layer.

**What does the comparison establish?** R1 selects **1,981.61 cm² more** high-confidence area than the largest single input in this remeasurement. It benefits from access to several existing reconstructions. The gain measures selection yield. Forrest McDonald’s own [Max-Unroll strip table](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/strips.tsv) sums to **12,666.9 cm² trusted** under different rules. See the [earlier source comparison](../coverage.md#does-anyone-report-a-larger-area) for the distinction between inventories.

**Where does coverage change?** R1 gains net high-confidence area over Q+ in 22 of [24 axial bands](bands.csv). The first and last have zero high-confidence area in both selections. The largest gain is **134.94 cm²** at z = 18,432–19,455. In this same band, total net area is **10.31 cm² below M+**. Across the volume, R1 gains 128.96 cm² (+0.51%) in total net area over M+. M2 retains the largest total net area at eight voxels, 254.04 cm² above R1.

### How much depends on overlap?

R1 discounts **6,832.91 cm² (21.11%)** of its gross area at eight voxels. Its complete cells alone give 24,889.00 cm² net. The small edge triangles contribute 2,948.79 cm² gross and increase the net estimate by **649.84 cm²**. They never enter the high-confidence result.

| Repeat distance | R1 net high confidence | Q2 net high confidence | R1 net, all levels | M+ net, all levels |
|---|---:|---:|---:|---:|
| 4 voxels | 14,579.93 | 12,993.66 | 29,622.53 | 27,429.43 |
| **8 voxels** | **13,899.04** | **12,951.61** | **25,538.84** | **25,409.88** |
| 12 voxels | 12,614.26 | 11,969.05 | 20,917.40 | 21,593.26 |
| 16 voxels | 10,343.13 | 9,946.53 | 15,702.10 | 16,612.20 |

At 12 and 16 voxels M+ leads R1 in total net area. Small tolerances can count one sheet twice, while large tolerances can collapse adjacent layers. The four grid parities at eight voxels give 25,534.50–25,545.52 cm² for R1 total net area. This range describes sampling variation only. The decimals allow arithmetic checks.

## Local checks

| High-confidence selection | Local CT edge test | Mean crossings per radial ray | Gaps over 64 voxels |
|---|---:|---:|---:|
| R1 | 34.11% | 67.03 | 10.12% |
| Q2 | 34.21% | 62.67 | 11.59% |
| Q+ | 34.27% | 59.80 | 12.82% |
| M2 | 34.00% | 46.22 | 15.11% |
| M+ | 33.88% | 44.16 | 14.73% |
| Max-Unroll | 34.37% | 57.96 | 13.60% |
| TurnLinks | 34.95% | 39.35 | 11.75% |
| SheetWalk | 33.47% | 36.46 | 9.87% |

**CT contrast.** On 325 shared blocks TurnLinks has the highest observed edge rate. R1 is 0.16 percentage points below Q+. These checks give no evidence of improved tracing precision. A strong edge can belong to the wrong sheet. The edge rate is a local signal diagnostic and cannot be multiplied by area to estimate readable papyrus.

Two further checks indicate where to be cautious. In the 167 blocks with enough newly added Q2 centres, the additions give 30.51% against 33.38% for Q+ in those blocks. Separately, across 787 matched blocks, R1 edge triangle centroids give 32.82% and complete cell centres give 33.20%. The samples and centre locations differ. We keep these checks separate from the table.

**Depth.** The high-confidence selection has more crossings per ray than Q+ and a smaller fraction of long gaps. Across all confidence levels, R1 averages 107.35 crossings with 4.44% long gaps, against 108.13 and 4.31% for M+. Folds and repeated traces can add crossings. They are unsuitable for counting pages.

## Check the numbers and arrows

From this directory, run `python check.py` with Python 3. It recalculates the tables from aggregate measurements, checks the band totals and verifies that the high-confidence result is unchanged by edge triangles. The files support arithmetic checks. Regenerating the full selection from the scan would require the original selection pipeline and inputs.

- [Area weights](area.csv) use the native 8.64 µm voxels. Complete cells contribute two 3D triangles. A high cell needs four valid corners meeting its source threshold, SheetWalk confidence ≥80, TurnLinks trust ≥90 or Max-Unroll grade 3. The scales are uncalibrated. We skip the repeated 143 cell columns on later strips. Q2 also screens for regular shape, clearance and edge-connected patches of at least 64 cells on the full chart.
- Projected rays on the three axes use a 56-voxel pitch. We weight a hit by squared pitch times the absolute normal component along the axis. We discount a hit when an earlier hit in the same selection lies within the specified distance and their unoriented normals agree within 25°. Eight voxels correspond to 69.12 µm. We run this test separately on all hits and on high hits. To obtain each net estimate, multiply the corresponding triangle total once by the ratio of summed retained to summed sampled weights across all four grid parities. Nearby support can lie in either direction.
- [Block counts](contrast.csv) use anonymous indices within each sample. Each block has equal weight. The primary check uses the same 325 native 128³ blocks as the [Q+ study](../qplus/README.md#check-the-numbers-and-arrows), with at least ten qualifying centres per selection. The absolute CT difference between −4 and +4 voxels along the normal must exceed five intensity units and both outer differences to −12 and +12 voxels. The four values must be positive and interpolable. This sample is exploratory.
- [Crossing counts](crossings.csv) use the same 768 radial rays at 96 heights and eight angles as Q+. Divide the number of long intervals by all successive retained intervals. The threshold is 64 voxels or 552.96 µm. The rays leave out the ends of the scroll.
- [Arrow coordinates](landmarks.csv) pair each surface point with an XY section. With NumPy, Pillow and the corresponding public tifxyz chart, run `python ../qplus/landmarks.py B /path/to/w015 --points landmarks.csv`. The check interpolates the nine landmarks across the four charts when run for A through D. This tests coordinate consistency only.
- The [unmarked image](surface.png) spans 180 × 100 cells on TurnLinks w+001, starting at array row 340, column 758, with rows increasing upwards and 20 pixels per cell. It shows a local CT view, with omitted areas in black. We use the [same display and comparison conventions as Q+](../qplus/README.md#check-the-numbers-and-arrows), including the 30–191 intensity window and 432 × 432 voxel XY fields. Source checksums cover [CT chunks](../qplus/ct.sha256) and [winding charts](../evidence/windings.sha256).

## Credits and terms

The overview, unmarked image and four plates are adaptations under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Scan by Giorgio Angelotti et al., Vesuvius Challenge, EduceLab and ESRF. Winding charts by [musicowololo-source](https://github.com/musicowololo-source/sheetwalk/releases/tag/scrolls-1.1.0) and [marttibot](https://github.com/marttibot/turnlinks-data/tree/89988a610acedca59e2595b2133d0a037ceed77e). We thank the M7 team and upstream contributors. The comparison with [Forrest McDonald’s Max-Unroll](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt) uses aggregate measurements. [Full credits, changes and terms](../../NOTICE.md#surface-comparisons)
