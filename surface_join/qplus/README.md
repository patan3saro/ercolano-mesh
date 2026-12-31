# PHerc. 800 · Following the surface with Ercolano Q+

[See how R1 and its Q2 core change the same four windows](../r1/README.md#four-local-comparisons)

**12,358.92 cm²** is our estimate of high-confidence surface after discounting likely repeats on [scan 20250521135224](https://scrollprize.org/data_browser/PHerc0800). Q+ selects parts of existing traces for inspection. It preserves their 3D coordinates and leaves gaps open. The estimate describes geometry. How much of it belongs to distinct recto, carries ink or can be read remains unknown.

[Full-size surface without annotations](surface.png) · [Four local comparisons](#four-local-comparisons) · [Area and support](#area-and-support) · [Local checks](#local-checks) · [Check the numbers and arrows](#check-the-numbers-and-arrows)

![A broad unwrapped CT window, the portions kept by Q+ and a detail with matching arrows on the surface and an XY slice.](overview.jpg)

**Start with the unmarked image.** Look for a run of fibres and follow it across the surface. In the middle panel, the dark background shows where Q+ leaves the view open. The box locates plate A. In the detail, arrow 1 points to the same 3D position in the surface view and the XY section. The gold curve is the intersection of the selected triangles with that section.

The [unannotated image](surface.png) covers one 100 × 180 cell window on TurnLinks w+001, with 7,963 selected cells. Open it at 2,000 × 3,600 pixels to inspect the texture. The long dimension spans about 31 mm at nominal grid spacing. Local stretching changes distances in this view. The scale bars below apply to the CT sections. All grey values come from the scan. No letters have been traced or inferred.

## Four local comparisons

Each plate pairs an unwrapped view with **two XY sections**. Read each section from left to right. First inspect the CT alone, then the source trace in cyan, the part Q+ keeps in gold, and a nearby trace from a second reconstruction in violet. The numbered arrows link the surface to specific points in those sections. The two chart windows can cover different lengths of the same cut.

### A · Follow a bend

Both arrows land on one connected patch. Compare the curve against the narrow bands in the first column as the section height changes. These two cuts show local continuity only.

[![Two cuts through the same patch on TurnLinks w+001, with SheetWalk w083 alongside.](plate-a.jpg)](plate-a.jpg)

### B · Find the isolated patch

At z = 3430, arrow 2 identifies the short lower-left trace. It belongs to a different connected patch from arrow 1, even when connectivity is checked beyond this crop. Three patches touch the window. The displayed TurnLinks window has no complete crossing at this second height. The empty overlay says nothing about the rest of that reconstruction.

[![Arrow 1 marks a longer trace. Arrow 2 locates a separate patch of SheetWalk w015 at the lower left.](plate-b.jpg)](plate-b.jpg)

### C · Check an interruption

At z = 9651, the **pink arrow** points inside an interval omitted by Q+. The cyan line continues through it. The scan remains visible so a reader can decide whether to inspect the interval further. A gap in the selection alone cannot establish damage to the papyrus.

[![The pink arrow marks a gap in Q+ where the TurnLinks w-039 source remains continuous.](plate-c.jpg)](plate-c.jpg)

### D · Keep neighbouring patches separate

On SheetWalk w117, the wider patch at left and the smaller patch at right come close. The arrows identify one on each cut. Q+ supplies no connecting surface across the dark interval. The two patches are separate on this grid. Their physical relationship is unresolved.

[![Two separate patches on SheetWalk w117 and their positions in the scan, with TurnLinks w+034 for comparison.](plate-d.jpg)](plate-d.jpg)

We chose these four sites to illustrate different decisions on one scroll. They cannot establish how common each case is. An isolated patch means a group of selected cells connected by shared edges on a single full chart. It need not be a detached piece of papyrus. The sections and the comparison layout follow the [Vesuvius Challenge guidance for virtual unwrapping](https://vesuviuschallenge.org/prizes#progress-prizes).

## Area and support

All rows use the same four-corner requirement and proximity calculation. Each source supplies its own confidence scale. The columns measure areas in cm². The last column gives the change from each source row to Q+, using unrounded values.

| Selection | Net high-confidence area | Also near a second source | Change to Q+ |
|---|---:|---:|---:|
| **Ercolano Q+** | **12,358.92** | **10,666.24** | — |
| Max-Unroll | 11,917.43 | 10,194.85 | +441.49 (+3.70%) |
| TurnLinks | 7,450.44 | 7,126.63 | +4,908.49 (+65.88%) |
| SheetWalk | 6,348.20 | 6,108.63 | +6,010.72 (+94.68%) |

**What Ercolano contributes.** Q+ screens existing surfaces for local shape, patch size and separation. It keeps **441.49 cm² more** than the largest individual input measured here. The underlying geometry comes from the credited teams. The difference measures the yield of the selection applied to several inputs. It cannot be attributed to an improvement in the accuracy of an individual tracer.

**How much has another trace nearby?** For **86.30%** of Q+ there is support from at least two of the three named source inventories, counting the source of the selected face. In **6,009.30 cm²** at least two sources also meet their respective high thresholds. These are nested subsets. Sources can share predictions and errors. A nearby trace can also belong to a different layer.

Forrest McDonald’s own [Max-Unroll strip table](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/strips.tsv) sums to **12,666.9 cm² trusted**, higher than our Q+ estimate. The author uses different accounting. The comparison above remeasures the complete faces of each input in 3D with the same rule for nearby hits. [Earlier gross inventories and published estimates](../coverage.md) answer a different question.

### Sensitivity to the distance used for repeats

| Tolerance along the ray | SheetWalk | TurnLinks | Max-Unroll | Q+ |
|---|---:|---:|---:|---:|
| 4 voxels | 6,384.90 | 7,460.31 | 11,959.98 | **12,399.62** |
| 8 voxels | 6,348.20 | 7,450.44 | 11,917.43 | **12,358.92** |
| 12 voxels | 6,138.02 | 7,256.69 | 10,947.21 | **11,431.23** |
| 16 voxels | 5,380.86 | 6,477.15 | 9,018.49 | **9,564.26** |

Q+ leads these four selections at each tested distance. The absolute estimate is sensitive to that distance. A narrow tolerance can count two traces of one sheet. A wider one can merge separate layers. At eight voxels, four sampling phases give 12,358.07–12,359.41 cm² for Q+. This small range measures sampling variation only. Decimal places allow arithmetic checks and carry no claim of physical precision.

## Local checks

| High-confidence selection | CT edge check | Mean crossings per ray | Median crossings | Intervals over 64 voxels |
|---|---:|---:|---:|---:|
| **Ercolano Q+** | 34.27% | **59.80** | **61.5** | 12.82% |
| Max-Unroll | 34.37% | 57.96 | 59 | 13.60% |
| TurnLinks | **34.95%** | 39.35 | 37 | 11.75% |
| SheetWalk | 33.47% | 36.46 | 35 | **9.87%** |

**CT check.** TurnLinks has the highest observed rate. Q+ is 0.10 percentage points below Max-Unroll. We find a coverage advantage for Q+ here, with no demonstrated advantage in local edge alignment. A strong CT edge can belong to a neighbouring sheet. Passing this check does not establish reading accuracy or rule out jumps between sheets.

**Depth coverage.** We count crossings along 768 shared radial rays, with 96 heights and eight directions. Q+ has more crossings on average. Its share of long gaps lies below Max-Unroll and above SheetWalk and TurnLinks. The interval denominator includes only gaps between successive retained hits, so a ray with fewer than two hits contributes no intervals. Crossings can repeat one winding. They cannot be read as a page count.

## Check the numbers and arrows

Run these commands from this directory. The first uses only the Python standard library. The other two use NumPy and Pillow. For the last command, supply the original TurnLinks w+001 tifxyz directory.

```sh
python check.py
python test_landmarks.py
python landmarks.py A /path/to/w+001
```

[Area samples](area.csv) · [Paired block counts](contrast.csv) · [Per-ray counts](density.csv) · [Arrow coordinates](landmarks.csv) · [Scan checksums](ct.sha256) · [Chart archive checksums](../evidence/windings.sha256)

The checks recalculate the tables from the supplied aggregate observations and map arrows back onto independently obtained charts. This release contains no complete Q+ mesh or end-to-end rerun of the selection.

<details>
<summary>Measurement details and limitations</summary>

**Surface and labels.** We use the [native CT](https://scrollprize.org/data_browser/PHerc0800) at 8.64 µm per voxel. All four vertices must be valid and meet the source threshold, SheetWalk confidence ≥80, TurnLinks trust ≥90 or Max-Unroll grade 3. These labels are uncalibrated. We skip the repeated 143 cell columns on later strips. Q+ also screens for regular cells and edge-connected patches of at least 64 cells on their full chart. The strip-specific warning exclusions concern Max-Unroll turns w030, w117 and w118. SheetWalk uses separate identifiers. A complete grid cell contributes the 3D areas of its two triangles, split between the upper right and lower left array corners. The conversion factor is 0.000864² cm² per square voxel.

**Proximity.** On each of the three axes, projected rays use a pitch of 56 voxels. Each hit contributes the squared pitch times the absolute normal component along the axis. For each selection we discount a high-labelled hit if an earlier high-labelled hit in that selection lies on the same ray within the tolerance and their unoriented normals agree within 25°. The main tolerance is eight voxels (69.12 µm). A chain of close points can lead to excess removal. The same geometry test counts nearby sources in either direction. A second source can qualify at a lower label.

**Arithmetic.** Each row of the area file represents one of four grid parities. For a method and tolerance, multiply the single repeated triangle total by the sum of sampled net weights divided by the sum of sampled high weights. The two support columns use the same denominator. For Q+ the main discount is 41.58 cm². The two-high-source column is reported only for Q+.

**Contrast.** From an existing sample of 899 native 128³ blocks, 325 have at least ten eligible centres for each of the four rows. We sample each face at −12, −4, +4 and +12 voxels along its normal. All four intensities must be positive and interpolable in that block. The absolute centre difference must exceed five intensity units and both outer differences. Strip faces must pass a shape check. Each block has equal weight. The compared centres can differ within a block. This sample is neither a blind test nor an estimate of correctness across the whole scroll.

**Density.** The rays start at the mean XY of valid SheetWalk w020 vertices within 100 voxels of each sampled height. Heights start at 2631.731 voxels with a step of 200 voxels. Directions have a 45° step. High hits use the same eight-voxel and 25° rule along each radial ray. We pool successive retained intervals and count those longer than 552.96 µm. The ends of the scroll lie outside the sample.

**Images.** We interpolate XYZ inside each triangle and sample the public level-zero CT by trilinear interpolation. The common linear display range is 30–191 on the 8-bit scan. The lossless unmarked PNG reserves zero for omitted cells and maps the display range to 1–255. The overview starts at array row 340, column 758. Rows increase upwards on the unwrapped views. In the four plates, each window spans 28 × 28 cells, with 18 display samples per SheetWalk cell or 20 per TurnLinks cell before resizing. The landmark file uses zero-based coordinates, with u and v measured from the left and top edges of this window. XY views span 432 × 432 native voxels starting at x0, y0. The comparison window uses the nearest eligible face centre on the other inventory to the central chart vertex, then shows complete cells with edges shorter than 40 voxels within 23 grid steps of that face. This convenience match can land on a neighbouring winding.

</details>

## Credits and terms

The six images are adaptations under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Scan by Giorgio Angelotti et al., Vesuvius Challenge, EduceLab and ESRF. Winding charts by [musicowololo-source](https://github.com/musicowololo-source/sheetwalk/releases/tag/scrolls-1.1.0) and [marttibot](https://github.com/marttibot/turnlinks-data/tree/89988a610acedca59e2595b2133d0a037ceed77e). We thank the M7 team and upstream contributors. We report aggregate measurements for [Forrest McDonald’s Max-Unroll](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt). [Full credits, changes and terms](../../NOTICE.md#surface-comparisons)
