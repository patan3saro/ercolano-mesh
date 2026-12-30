# Ercolano

Ercolano provides tools for working with traced papyrus sheets. **Local correction** adjusts a surface between guide points in a CT volume. **Flattening** gives a traced patch new planar coordinates for rendering while keeping every selected 3D vertex fixed. The two steps can run separately. We evaluated them separately.

[Use the flattening tool](uv_study/README.md) · [Check the CPU measurements](uv_study/flatboi/timing/CPU.md) · [Correct a surface](USAGE.md) · [Sources and credit](NOTICE.md)

## How closely does a trace follow the CT edge?

The [1.48 trace study](trace_study/README.md) includes a standalone CPU tracer for 128³ crops and a paired edge audit. The correction and flattening package remains at 1.46.

On PHerc. 800, Ercolano A followed the shape of the dominant local edge more closely than TurnLinks in 63 of 72 eligible blocks over five consecutive samples. After removing a constant offset per trace, the median RMS error was 1.49 versus 1.86 native voxels over a projected 276.48 µm. **The result depends on the target.** A seeks falling edges. TurnLinks was closer to rising edges and bright peaks. Local agreement cannot establish that a trace stays on one sheet.

![Synthetic cross-sections with known fronts, base and oriented Ercolano proposals](trace_study/figures/demo.png)

The figure shows synthetic layers with known geometry. The [study](trace_study/README.md) includes the measured PHerc. 800 results and a script for plotting the same comparisons on local crops.

## Repair a short interruption

- **Two known endpoints in a CT section.** [Trace a candidate path](TRACING.md) and check it against the surrounding slices. The optional native backend took 237 ms versus 551 ms for our full implementation on a batch of 95 PHerc. 800 windows, with matching single-precision coordinates on that machine.
- **A square gap in a depth grid.** [Estimate the missing depths](GAPS.md) using four methods weighted by how well they predict a surrounding ring. On 509 masked 7 × 7 windows the mean error fell from 1.89 native voxels for the average of two linear estimates to 1.46. A fixed squared-Laplacian fit reached 1.50.

Both tools run on a CPU. They assume the anchors belong to one sheet. Check for switches before editing a surface. The two studies measure different tasks.

## A faster CPU option for flattening

On three PHerc. 800 patches we measured **0.184 s** per patch with Ercolano quick and **0.371 s** with the Flatboi optimiser from Volume Cartographer (VC3D) using its optional early stop. These are medians on one logical CPU. Quick took less time in all 24 paired measurements. The median time saving within pairs was **46.6%**. We chose the quick setting after pilot tests on these same patches.

![Wall times on the three PHerc. 800 patches. The default Flatboi solver, early stopping, Ercolano and the quick option all use the same physical geometry.](uv_study/cpu.png)

We repeated the two faster settings on 15 windows from five other scrolls. Quick took less time in **58 of 60 pairs**, with a median paired saving of **49.2%**. Its mean absolute edge and area errors were lower on all 15 windows than those of early-stopped Flatboi. The measurements cover in-memory optimisation on one machine. Different solvers target different distortions. With early stopping, Flatboi was faster than standard Ercolano in all 24 pairs on PHerc. 800.

[Raw times](uv_study/flatboi/timing/evidence/runs.csv) · [Five-scroll follow-up](uv_study/flatboi/timing/evidence_other/runs.csv) · [Geometry at each speed](uv_study/flatboi/timing/evidence/quality.csv)

## How well does the flat map preserve distances?

We used existing surfaces from [Brilliant Nodes’ sheetstack 1.1.0 atlas](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3). We selected one dense window on each of its 82 PHerc. 800 charts. We compared the same 3D triangles with the Flatboi optimiser at its command-line defaults and with libigl ARAP. Across 884,644 within-window edges, we computed the mean absolute relative error separately for each window and gave every window equal weight.

![Mean length and area errors for the 82 windows, including chart 038 where standard Ercolano trails Flatboi.](uv_study/atlas.png)

Standard Ercolano reduced mean edge error from **0.268% to 0.227%** against Flatboi, a **15.4% relative reduction**. Mean local area error fell from **0.433% to 0.291%**. Both errors were lower than with either comparator in 81 of 82 windows. Window 038 lost accuracy after a boundary repair. Quick had lower means than both comparators on 82 of 82 windows, with most of its length advantage on the diagonals.

**Where Flatboi did better.** It had a lower 95th percentile of length errors than standard Ercolano in 67 of 82 windows and lower symmetric Dirichlet energy in 79. Five edges exceeded 10% error with Flatboi, six with quick and zero with standard Ercolano. These results concern the flattening stage. We make no claim of newly segmented area, verified sheet identity or improved reading from this experiment.

**Check on different scrolls.** We fixed the standard method after testing 27 windows on nine scrolls. In 15 windows on five other scrolls, mean edge error fell from 0.412% to 0.353% against Flatboi on the primary split. Reversing the diagonal preserved the advantage in all 15. The [full study](uv_study/README.md) includes both diagonals, other metrics, the unrefined method and instructions to render the same CT section locally.

## Run on your own patch

Use Python 3.12. The input is a tifxyz directory. The numbers specify the first row, first column, height and width in grid cells. Adjust them for your mesh.

```sh
python -m pip install ".[flatten]"
python -m ercolano.unwrap my_segment new_output --window 0 0 80 80 --quick
```

Omit `--quick` for standard mode. The output contains an OBJ with texture coordinates, the metric map with its original vertex indices and a quality report. We keep the largest component joined along cell edges. Inspect the retained cells, gaps and worst distortions before rendering. To verify the saved comparisons offline with the Python standard library, run `python uv_study/verify.py`.

## Local correction of a traced surface

Ercolano corrects local drift in a traced papyrus surface. It applies when an operator can still follow the same sheet in adjacent CT slices, particularly along a moderate bend.

The operator marks points on that sheet in Volume Cartographer (VC3D). Ercolano adjusts the surface between the points and saves a separate `tifxyz` segment. The operator can compare the original trace and the proposed correction on the same slice before choosing which surface to use.

## Where the correction helps

We tested 16 sites on PHerc. 306B and 1447 using the same ten simulated guides per trial for each correction. We repeated the placement five times per site. The initial trace is shown for reference. With each site weighted equally, we found a depth within five voxels of the reference at 61.51% of test positions with Ercolano and 55.92% with separate VC3D guides. Ercolano exceeded both VC3D results at nine sites, tied both at three and fell below both at two. The other two sites gave mixed results.

![Depth agreement, large errors and missing depths over 1,080 repeated checks per method.](depth_outcomes.svg)

Retaining more measurable positions helps explain the difference. On extreme folds we also recorded more errors beyond ten voxels than either VC3D setting. Check the sheet on adjacent slices before accepting an edit.

[See all 16 sites](depth_sites.svg). Run `python plot_depth.py` to check the plotted rates and rebuild both figures from the saved counts. The [evaluation protocol](EVALUATION.md) describes the reference surfaces and the limitations of these tests.

## Reproduce the 1.16 correction tables

Extract the ZIP and open the folder containing `run.py`. Use Python 3.12 with `venv` and `pip`. The first full run downloads packages into a local environment. It requires neither a GPU nor the original scans.

| System | Start |
|---|---|
| Windows | Double-click `Run.cmd` |
| macOS | Double-click `Run.command` if permitted, or run `python3 run.py` in Terminal |
| Linux | Run `python3 run.py` |

The program checks 460 reported rates against the saved counts, rebuilds the table for five scrolls, runs ten software tests and applies the correction to an artificial surface. Each run writes a new folder under `runs/`. Open `summary.md` for the table and `check.png` for the example.

For the numerical checks alone, run the following command offline with Python 3.10 or later.

```sh
python3 run.py --tables-only
```

The [usage guide](USAGE.md) covers the input files, correction of a real segment, output interpretation and scope of reproduction. The [evaluation protocol](EVALUATION.md) gives the measurements, settings and limitations.

## Depth errors on moderate bends

We compared three corrections on eight sites from PHerc. 306B and 1447. In each trial, we supplied the same ten simulated guide points to Ercolano and to VC3D, either separately or as an ordered group. We measured depth at other positions. A voxel is one cell in the 3D scan.

![Within five voxels of the reference, the original trace matched at 72.46% of test points, VC3D with separate guides at 85.43%, VC3D with grouped guides at 87.06% and Ercolano at 88.82%.](comparison.png)

Each site contributed equally after averaging five trials. At five voxels, the average difference remained positive when we omitted each site in turn. Both 95% intervals for the eight moderate sites include zero. One site accounted for the reduction in errors over ten voxels.

At the eight extreme folds, Ercolano returned a measurable depth more often than either VC3D setting, but also made more errors over ten voxels. A trace can switch to another sheet at a tight fold. The measurements assess geometry. We did not measure editing time or the number of letters read.

## CPU acceleration for guide checks

We can now check each withheld guide using only the vertices that contribute to its interpolated depth. On synthetic 65 × 65 meshes with 30 guides, median correction time fell from 120.19 to 45.22 ms on one logical CPU. All 140 paired tests across seven configurations produced identical vertex arrays. On 7 × 7 meshes, the new path was faster in only 10 of 20 pairs. See the [benchmark, raw timings and limitations](CPU.md) before enabling `--local-loo` in spline mode.

## Does correcting a surface help an ink reader?

We revisited a known surface error on PHerc. 306B documented by [Liam Warner and Nicola Bodill](https://github.com/SirProdigle/pherc0306b-first-letters/tree/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3). In this separate case study, we used the 1.16 spline on a local depth grid with 46 guides from an existing spiral surface. We compared each reader's strongest responses with a published tracing, keeping the number selected fixed within each comparison.

![PHerc. 306B. The spline recovered more marked pixels than the initial surface in each example. The M7-based surface led on the compact omicron with Reader V5. The spline led on the adjacent region with Reader V4.](reading.png)

On the compact omicron, Reader V5 recovered 7,596 marked pixels and lost 2,689 after correction. Overlap rose from 34,494 to 39,401 of 43,952 marked pixels. The M7-based surface reached 39,972. On the adjacent region with Reader V4, Ercolano reached 39,089 of 52,874, ahead of the M7-based surface (38,244) and the published touch-up (38,129).

The two omicron views overlap. This was a targeted check on a known letter. The size of the tracing sets the selection budget, and the surface methods use different information. These measurements do not establish a new reading or a general advantage over other methods.

See the [case study and limitations](READING.md) and [all 18 paired comparisons](reading_counts.csv). Run `python3 compare_reading.py` with NumPy to check the counts, or supply your own aligned maps to measure gains and losses.

## Files and attribution

- [Counts by trial](counts.csv) and [aggregate measurements](results.csv)
- [Pinned example dependencies](requirements-review.txt)
- [BSD 3-Clause license](LICENSE) and [data and software credits](NOTICE.md)

Dr. Rosario Patanè, independent researcher. AI tools assisted with software development, experiments, analysis and drafting.
