# Ercolano R3 · Inspecting a sheet on PHerc. 800

**13,925.83 cm² of estimated net high-confidence geometry** on [scan 20250521135224](https://scrollprize.org/data_browser/PHerc0800). R3 retains the previous selection and extends its coverage. A separate display tool lets a reviewer sample up to one voxel on either side of the traced surface while keeping the original mesh fixed.

[Try the CT tool](#try-the-ct-tool) · [Check the numbers](#check-the-numbers) · [CPU comparisons](../../BENCHMARKS.md#cpu-time-and-gap-repair) · [Data credits and terms](../../NOTICE.md#surface-comparisons)

## How to inspect a trace

[![Earlier R1 study. The unwrapped CT and XY sections show how to locate two points on a bend.](../r1/overview.jpg)](../r1/README.md#four-local-comparisons)

The plates illustrate the **R1 regions retained in R3**. Start with the [unmarked surface](../r1/surface.png). Follow the arrows in [the bend](../r1/plate-a.jpg) or [the isolated patch](../r1/plate-b.jpg) down to the CT sections. Compare the traces at both heights and check the same place with the overlay removed. [The gap](../r1/plate-c.jpg) and [the connection](../r1/plate-d.jpg) show where the review decisions matter. The plates predate the new measurements and do not validate the extra cells.

## What changes in area?

All areas are in cm². A high cell needs four valid corners meeting its source threshold. The [R1 protocol](../r1/README.md#check-the-numbers-and-arrows) discounts nearby, similarly oriented hits separately for all cells and high cells. The primary distance remains eight native voxels (69.12 µm).

| Selection | Gross, all levels | Net, all levels | Net high confidence | High with a second trace |
|---|---:|---:|---:|---:|
| R3 | 33,496.18 | **25,746.52** | **13,925.83** | 11,950.27 |
| R1 | 32,371.75 | 25,538.84 | 13,899.04 | 11,927.82 |
| M2 | 29,492.71 | 25,792.88 | 9,072.59 | 7,429.76 |
| Max-Unroll | 20,358.50 | 20,243.68 | 11,917.43 | 10,194.85 |
| TurnLinks | 21,387.50 | 20,785.23 | 7,450.44 | 7,126.63 |
| SheetWalk | 22,391.20 | 20,996.66 | 6,348.20 | 6,108.63 |

R3 gains **207.69 cm² net overall** and **26.79 cm² net at high confidence** over R1, using unrounded estimates. M2 retains slightly more overall. R3 selects from several existing reconstructions. Its high-confidence yield is **16.85% above Max-Unroll**, the largest individual input by this rule. The gain measures selection yield. Credit for constructing the source geometry belongs to the source teams.

A second inventory has a nearby, similarly oriented trace for **85.81%** of R3's net high-confidence estimate. Shared inputs can produce shared errors. A match can also fall on a neighbouring winding. The high-confidence estimate is part of the total. These numbers cannot establish the amount of distinct readable papyrus.

| Repeat distance | R3 net, all levels | Change from R1 | R3 net high confidence | Change from R1 |
|---|---:|---:|---:|---:|
| 4 voxels | 30,435.22 | +812.69 | 14,610.60 | +30.67 |
| **8 voxels** | **25,746.52** | **+207.69** | **13,925.83** | **+26.79** |
| 12 voxels | 20,826.85 | −90.55 | 12,637.38 | +23.12 |
| 16 voxels | 15,531.14 | −170.97 | 10,361.47 | +18.33 |

A new hit can cause a previously counted hit to be discounted. Larger distances can merge neighbouring sheets. Smaller distances can retain duplicates. The high-confidence gain persists across all four distances. The total gain depends on the distance.

On 768 radial rays, 375 of 56,493 intervals between successive high-confidence hits were shorter than two voxels before discounting. After the eight-voxel discount we count 67.15 crossings per ray. Of 50,806 retained intervals, 5,138 (10.11%) exceed 64 voxels or 552.96 µm. Crossings can include folds. Counting them is different from tracking consecutive numbered windings.

## Does changing display depth help?

The display tool makes a local suggestion using neighbouring CT profiles. The central line is reserved for measurement and validity checks. **Cautious** uses eight surrounding profiles. **Balanced** uses four, requires agreement on direction and contrast sign, and requires stronger contrast in at least two supporting profiles. Either mode retains the original depth when evidence is insufficient or a required sample falls outside the acquired block.

We fixed the balanced rule before evaluating 128 additional native 128³ CT blocks, one per disjoint 512³ district outside the development sample. We selected blocks by available geometry. The first three were checked again when the full set became available. All 128 were included once. The sample covers **121,529 eligible high-confidence R3 cell centres**.

| Display depth | Edge | Both scales | Lost passes | Strong sign flips | Median CPU per batch |
|---|---:|---:|---:|---:|---:|
| Original | 34.91% | 14.93% | — | — | 33.70 ms |
| Cautious | 38.06% | **20.37%** | 2.17% | 0.73% | 132.32 ms |
| Balanced | **38.78%** | 20.25% | **1.72%** | **0.58%** | **94.41 ms** |

Compared with cautious, balanced improved four of five prespecified measures. The edge rate rose by **0.715 percentage points** (95% paired interval +0.551 to +0.881). The two-scale rate fell by 0.122 points (−0.331 to +0.071). We retain both options because the target of improving all five was missed. Exploratory controls also included a four-profile vote with no stronger-contrast requirement (38.82% edge, 2.89% losses) and a stricter vote (37.79% edge, 0.91% losses).

The balanced view beat the original edge rate in all 128 blocks. It also helped the other input geometries. On just the 206 sampled centres newly admitted at high confidence, 68 passed initially and 76 passed with the balanced display. This small count cannot establish improvement throughout the added area.

| Geometry | Original, 325 shared blocks | Balanced, 325 | Original, 128 additional blocks | Balanced, 128 |
|---|---:|---:|---:|---:|
| R3 | 34.12% | 38.56% | 34.91% | 38.78% |
| R1 | 34.11% | 38.55% | 34.90% | 38.77% |
| Q2 | 34.21% | 38.70% | 35.06% | 38.90% |
| Max-Unroll | 34.37% | 38.64% | 35.18% | **39.04%** |
| TurnLinks | **34.95%** | **39.64%** | 34.88% | 38.68% |
| SheetWalk | 33.47% | 38.08% | 33.91% | 38.06% |

A stronger local edge can belong to the wrong sheet. Results depend on the sampled regions. On the additional blocks, Max-Unroll has the highest observed edge rate. The new high-confidence cells change this rate only slightly for R3 compared with R1. Most of the gain over the original view comes from changing the display depth.

**Measurement.** Each block has equal weight in the edge rates. The absolute intensity change from −4 to +4 voxels along the normal must exceed five intensity units and both outer changes extending to ±12 voxels. The two-scale measure requires this check and the corresponding ±2/±6 check where both are valid. Losses and flips divide pooled counts by all eligible centres. A loss is an original pass that becomes a failure. A strong sign flip reverses the central difference with both magnitudes above five. The intervals use 8,000 paired district resamples and describe this sample only.

**CPU.** The balanced view gave a **1.39× median paired CPU speedup** over cautious, faster in 10 of 10 measured batches. The same centres were in memory on one logical Intel Xeon Platinum 8573C CPU. We timed the C++ depth vote and two-scale checks, with one warm-up per mode and counterbalanced order. A fixed depth costs less than either adaptive view. These timings exclude loading, geometry selection and image output. They measure a different task from [flattening the same mesh](../../BENCHMARKS.md#cpu-time-and-gap-repair).

## Try the CT tool

From this directory on Linux with Python 3, NumPy and a C++17 compiler:

```sh
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared profile.cpp -o libprofiles.so
python test_profiles.py
python read_ct.py block.npy centres.csv balanced.csv --mode balanced
python read_ct.py block.npy centres.csv cautious.csv --mode cautious
```

Pass a native 128 × 128 × 128 uint8 CT block in Z,Y,X order, with zero used as the missing-data mask. Input rows use local X,Y,Z voxel coordinates and the corresponding surface normals. For example, a centre at the middle of the block with a vertical normal is written as follows.

```csv
x,y,z,nx,ny,nz
64,64,64,0,0,1
```

The output preserves row order. Sample the display at `centre + offset_voxels * unit_normal`. Offsets are −1, 0 or +1. A check flag of −1 means unavailable, 0 means failed and 1 means passed. Use `--mode original` for the unshifted view. The tool leaves input files unchanged and refuses to overwrite an existing output. Verify the proposed location in adjacent CT sections before editing any mesh.

The public reader produced the same offsets and four flags as the measurement code for all three exposed modes on 384,577 R3 centres across the two samples. The clocks describe the in-memory study implementation. Running the command includes additional file and Python overhead.

## Check the numbers

```sh
python check.py
python check.py --intervals
```

The first command uses the standard library. The second adds NumPy for paired intervals. The checker uses [area weights](area.csv), [the earlier reference weights](../r1/area.csv), [radial counts](crossings.csv), [anonymous block counts](contrast.csv) and [clock readings](clocks.csv). Run 0 is warm-up. CPU and elapsed times are recorded in nanoseconds. The comparison chart for the separate flattening study can be regenerated with `python speed_plot.py`.

The tables allow independent arithmetic checks. Recreating the complete whole-scroll selection needs the original research pipeline and source data. The local reader can be used on your own blocks. No source scroll volumes, third-party meshes or model weights are distributed here.
