# Local CT traces on PHerc. 800

**What follows the edge, and when does the comparison change?** We measured the position and shape of short traces on the same rays in PHerc. 800. The oriented filter A was closer to the strongest local intensity change on the selected sample. TurnLinks was closer to the bright ridges and rising edges. Neither test establishes which sheet the trace belongs to.

![Synthetic layer tests with known front locations, base proposals and oriented proposals](figures/demo.png)

The three rows are synthetic. Orange shows analytic front positions. Green shows proposed mesh edges at Z = 64 before contrast filtering. The cases include curvature, close spacing and a stack sampled below two voxels per period. The last row illustrates why a smooth trace alone cannot certify layer identity. The real PHerc. 800 measurements below use separate data.

## Related work

[TurnLinks](https://github.com/marttibot/turnlinks/blob/main/docs/PRIZE_SCROLLS.md) and [Sheetwalk](https://github.com/musicowololo-source/sheetwalk) address global winding assignment. Because both use an M7 surface prediction, agreement can inherit a common error. TurnLinks lists PHerc. 800 as unevaluated in its multi-scroll comparison. [HerculeX](https://github.com/adambetka2/HerculeX) also explores tracing directly from CT. Our contribution here is local. It combines direction-guided filtering, a fallback for closely spaced layers and a paired check of how traces follow the same image feature. It gives no global winding assignment. The filtering builds on prior work on [structure-oriented smoothing](https://inside.mines.edu/~dhale/papers/Hale09StructureOrientedSmoothingAndSemblance.pdf) and [coherence-enhancing diffusion](https://doi.org/10.1023/A:1008009714131).

## Local comparison

We used the 144 native 128³ CT blocks previously selected around our 1.46 surfaces. We compared the raw proposals of A from the whole reduced scan with [TurnLinks](https://github.com/marttibot/turnlinks-data/tree/816398cfa462bd7048add90a3d8d3182e4b863a2) on the same X or Y ray. We required an intersection within ten native voxels, no other winding ID within that distance, support 2 and trust at least 80 on all four TurnLinks vertices. These labels come from TurnLinks. They are selection criteria, not calibrated probabilities.

For both methods the target is the strongest local maximum of absolute intensity derivative within eight native voxels of the midpoint. We interpolate the native profile every 0.25 voxel, smooth with a Gaussian derivative of sigma 1.25 voxels and refine the extremum with a quadratic fit. Each block needs five usable pairs. Results are medians of block medians. A native voxel is 8.64 µm.

| Target | Pairs | Blocks | A error, voxels | TurnLinks error, voxels | Blocks favoring A |
|---|---:|---:|---:|---:|---:|
| Dominant edge, either direction | 9,946 | 94 | 2.71 | 3.69 | 71 |
| Dominant edge falls | 8,289 | 94 | 2.28 | 3.79 | 78 |
| Dominant edge rises | 1,602 | 74 | 7.31 | 3.46 | 3 |
| Bright intensity peak | 9,690 | 94 | 4.37 | 3.05 | 24 |

The median paired advantage for the dominant edge was 0.98 voxel. A searches for falling edges and 83% of the dominant edges fell. **Giving both edge directions equal weight reverses the result** in the 74 blocks with sufficient cases of each direction, 4.89 voxels for A versus 3.82 for TurnLinks. This sensitivity check uses the mean of the two within-block medians. Even a perfectly localized edge can belong to a different layer. These blocks were selected on earlier Ercolano output and come from the same scan used for reconstruction.

### Does the line follow the local shape?

We followed equally spaced rays along the transverse coordinate or Z with a projected step of eight native voxels. We kept the same edge sign and winding ID. An additional connectivity check required a common chart with identical shared edge vertices in A and the same or edge-adjacent quads in TurnLinks. For signed offsets from the common target, subtract each trace's mean offset and take the root mean square. This measures changes along the trace and removes a constant bias. Lower is better. The windows overlap.

| Samples | Projected span | Windows | Blocks | A RMS, voxels | TurnLinks RMS, voxels | Blocks favoring A |
|---|---:|---:|---:|---:|---:|---:|
| 3 | 138.24 µm | 7,071 | 90 | 1.07 | 1.23 | 60 |
| 5 | 276.48 µm | 3,063 | 72 | 1.49 | 1.86 | 63 |
| 7 | 414.72 µm | 1,339 | 47 | 1.52 | 2.13 | 38 |

At five samples the median fraction of windows with **all** original errors within two voxels was only 8.89% for A and 0% for TurnLinks. A zero median does not imply zero successful windows. Using a bright peak instead reduces the shape difference to 2.18 versus 2.31 voxels. These are sub-millimetre tests. They cannot establish sheet continuity over longer distances, readable area, or a higher total area of high-confidence material.

## Run locally

The study is a standalone CPU experiment. It is separate from the installable correction and flattening package. Use a C++17 compiler and Python with NumPy and SciPy. Matplotlib is only needed for plotting. Run from this directory.

```sh
g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra trace_block.cpp -o trace_block
python test_block.py
python edge_audit.py --demo
```

To regenerate the synthetic figure or run an equivalent local comparison on your own three blocks, use the commands below. Neither command accesses the network.

```sh
python preview.py --out demo.png
python preview.py --local first.raw second.raw third.raw --out comparison.png
```

For another tile, supply exactly 128 × 128 × 128 unsigned bytes in C order, indexed Z, Y, X. Zero is treated as a missing voxel. Write each result to a separate file.

```sh
./trace_block tile.raw A oriented.bin
./trace_block tile.raw base base.bin
python combine.py oriented.bin base.bin selected.npz
```

A uses a clipped gradient tensor and a local tangent-plane kernel. Base disables steering of the kernel and slope correction when linking peaks. It keeps the other geometric constraints. Both detect falling edges. Candidate quads require reciprocal correspondences, loop closure and consistent projection. Paths end at the crop boundary. This small-tile implementation has no cross-tile stitching. The public example reproduces the local operation and the illustrated tiles. Whole-volume areas and the native paired comparison require separate inputs.

Use `records.py` to read the little-endian records. The chart ID is local to one axis and one run. Each depth is stored in units of 1/32 voxel. Axis 0 means depth X, transverse Y. Axis 1 swaps X and Y. Vertices are ordered top left, top right, bottom right, bottom left in the transverse–Z grid. Flag bit 0 tests raw contrast and bit 1 tests dense spacing. Fixed-point storage does not imply subvoxel anatomical accuracy.

### Where the fallback can help

The selector keeps contrast-supported A components first. It only adds a base component in free space with a one-voxel depth guard. Its period check fits the recurrence of a local sinusoid to first differences of 13 samples. It requires a low residual and a slope-corrected spacing of 2.35 to 3.80 voxels. The contrast threshold is 10 intensity levels at ±0.5 voxel and must exceed the changes on both sides at shifts of ±2. Pinched diagonal contacts are cut and components smaller than 100 cells are discarded. The NPZ contains concatenated cells, component offsets, and source per component (0 for A, 1 for base).

On synthetic, closely spaced planes the fallback helped in two of eight new configurations. In one favorable 2.64-voxel case coverage rose from 1.61% to 68.50%. The same discrete samples can also represent a different, undersampled stack. Narrow-band noise can pass the filter. Across the 48 slabs of the real reduced PHerc. 800 scan the strict fallback added only **one** 118-cell patch, about 0.0058 cm². Treat the fallback as experimental.

For a separate local comparison on your own paired profiles, see [the edge audit](EDGE_AUDIT.md). The confirmed positions of physical sheets would require independent reference traces. We do not infer a prize result, text or new reading from these checks.
