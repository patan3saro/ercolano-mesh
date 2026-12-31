# Ercolano

Ercolano provides tools for working with traced papyrus sheets. **Local correction** adjusts a surface between guide points in a CT volume. **Flattening** gives a traced patch new planar coordinates for rendering while keeping every selected 3D vertex fixed. The two steps can run separately. We evaluated them separately.

[Use the flattening tool](uv_study/README.md) · [Check the CPU measurements](uv_study/flatboi/timing/CPU.md) · [Correct a surface](USAGE.md) · [Sources and credit](NOTICE.md)

## PHerc. 800 · Where can I inspect more of the sheet?

**14,311.85 cm² of estimated net high-confidence geometry** in Ercolano R7. The selection keeps every R3 high-confidence cell and adds **386.02 cm² net** in that tier. Across all levels we estimate **26,515.48 cm² net** after discounting likely repeats. A reviewer can follow marked locations from the unwrapped surface back to the original CT.

[Inspect the R7 evidence](surface_join/r7/README.md) · [Try the display and flattening tools](surface_join/r7/README.md#run-the-tools) · [Check the original five-scroll study](EVALUATION.md) · [Earlier R3 measurements](surface_join/r3/README.md)

[![PHerc. 800 site C. The top row places a CT surface image next to R3 and R7. Turquoise marks new cells. The arrows point to matching positions in the two XY sections below.](surface_join/r7/figures/site-C.jpg)](surface_join/r7/figures/site-C.jpg)

**Site C.** The same 4.84 mm window contains 464 complete high-confidence cells in R3 and 603 in R7. Compare arrow 2 in the upper right with the bottom row. Black gaps remain open. Other examples show [a bend](surface_join/r7/figures/site-A.jpg), [separate traces](surface_join/r7/figures/site-B.jpg) and [a nearly unchanged region](surface_join/r7/figures/site-D.jpg). Figures adapted from Vesuvius Challenge CT, TurnLinks and SheetWalk under [CC BY-NC 4.0](NOTICE.md#r7-evidence).

### Does the correction help with ink?

On **PHerc. 306B**, [Warner and Bodill](READING.md) had identified an omicron and a surface error. Without using their ink tracing or any reader score as a guide, Ercolano corrected the local surface. In the compact window, the strongest Reader V5 responses then matched **39,401 of 43,952 marked pixels (89.65%)**, up from **34,494 (78.48%)** at the same selection size. The M7-based surface reached 39,972. With Reader V4 on the neighbouring region, Ercolano led with 39,089, a net gain of 12,302 over the starting trace. These tests concern known writing. We have no new transcription from PHerc. 800.

[See all 18 comparisons and the reusable scoring tool](READING.md) · [Check the paired counts](reading_counts.csv) · [See the gain and loss plot](reading.png)

### How does R7 compare on the same PHerc. 800 scan?

| High-confidence selection | Estimated net cm² | R7 area gain | ATLAS agreement | Long gaps |
|---|---:|---:|---:|---:|
| Ercolano R7 | **14,311.85** | — | **91.76%** | **9.53%** |
| Ercolano R3 | 13,925.83 | +2.77% | 90.50% | 10.11% |
| Max-Unroll | 11,917.43 | +20.09% | 82.75% | 13.60% |
| TurnLinks | 7,450.44 | +92.09% | 74.22% | 11.75% |
| SheetWalk | 6,348.20 | +125.45% | 65.53% | 9.87% |

Each gain uses that row’s area as its denominator. Ercolano selects from existing community reconstructions. We applied the same eight-voxel repeat discount to each inventory, with source-specific confidence labels. ATLAS agreement averages the percentage of sampled locations per patch within six voxels and 25° of the selected geometry across 2,022 patches. Long gaps are intervals greater than 64 voxels on 768 radial rays. The [R7 study](surface_join/r7/README.md) reports sensitivity to the distance rule, possible layer confusion and checks where another method leads.

**View a nearby depth without changing the trace.** On 512 new CT blocks the four-profile tool increased mean edge support from 38.66% to **43.79%** on fixed R7 geometry, compared with our earlier balanced display. Max-Unroll’s high tier reached 44.27% with the same tool. The faster two-profile mode reached 43.21% at **1.41×** the speed of our balanced routine on one CPU core. Edge support measures local contrast. A strong edge can belong to a neighbouring layer.

[Check all overlap distances](surface_join/r7/data/area.csv) · [Locate the changes by height](surface_join/r7/data/bands.csv) · [CPU times and trade-offs](surface_join/r7/README.md#cpu-comparisons)


<details>
<summary>Previous R3 overview, original CT comparison and links</summary>

## PHerc. 800 · Follow a trace from the surface to the scan

**Ercolano R3 retains an estimated 13,925.83 cm² of net high-confidence geometry**, including the previous R1 selection. The estimate across all confidence levels is **25,746.52 cm²**. The stricter Q2 core (12,951.61 cm²) is included in both. The areas describe geometry. How much text is legible remains open.

[Inspect the R3 evidence](surface_join/r3/README.md) · [Try the reversible CT display tool](surface_join/r3/README.md#try-the-ct-tool) · [Check the CPU speedups](#a-faster-cpu-option-for-flattening)

The R1 plate below shows a region retained in R3. Start with the middle panel and follow the numbered arrows down to the same places in the original CT.

[![Two locations on PHerc. 800 that were separate in Q+ now connect on the Q2 grid. R1 shows the surrounding surface. The two lower pairs show the CT with and without the selected traces.](surface_join/r1/overview.jpg)](surface_join/r1/README.md)

[Open the unmarked surface at full size](surface_join/r1/surface.png) · [Follow one bend](surface_join/r1/plate-a.jpg) · [Find an isolated patch](surface_join/r1/plate-b.jpg) · [Check a gap](surface_join/r1/plate-c.jpg) · [Inspect the connection](surface_join/r1/plate-d.jpg)

### How does R3 compare on the same scan?

R3 adds **26.79 cm²** of net high-confidence geometry and **207.69 cm²** net overall relative to [R1](surface_join/r1/README.md). Another inventory has a nearby trace for 85.81% of R3's net high-confidence area. The area gain below is relative to each row using the same four-corner rule and eight-voxel discount for likely repeats.

| High-confidence selection | Net area (cm²) | R3 area gain | CT edge check | Crossings per ray | Long gaps |
|---|---:|---:|---:|---:|---:|
| Ercolano R3 | **13,925.83** | — | 34.12% | **67.15** | 10.11% |
| Ercolano R1 | 13,899.04 | +0.19% | 34.11% | 67.03 | 10.12% |
| Max-Unroll | 11,917.43 | +16.85% | 34.37% | 57.96 | 13.60% |
| TurnLinks | 7,450.44 | +86.91% | **34.95%** | 39.35 | 11.75% |
| SheetWalk | 6,348.20 | +119.37% | 33.47% | 36.46 | **9.87%** |

R3 selects from several inventories. Compared with Max-Unroll, the largest individual input by this rule, R3 retains 2,008.40 cm² more net high-confidence geometry. TurnLinks has the highest original edge rate on the 325 shared CT blocks. This rate averages the fraction of eligible centres passing a local contrast check in each block. On 768 radial rays, SheetWalk has the smallest fraction of intervals longer than 64 voxels (552.96 µm). Repeated traces and folds can add crossings.

**Inspect the same cells at a nearby depth.** On 128 additional blocks, the [balanced view](surface_join/r3/README.md#does-changing-display-depth-help) raised the R3 edge rate from 34.91% to 38.78% without moving the mesh. It ran **1.39× faster** than our cautious view on one CPU. The cautious view retained a slight lead on the two-scale check. A stronger edge can still belong to a neighbouring sheet.

[Four repeat distances and comparisons](surface_join/r3/README.md#what-changes-in-area) · [Recalculate the tables](surface_join/r3/check.py) · [Earlier R1 plates and benchmarks](surface_join/r1/README.md)

</details>

## What does Ercolano change on the same surface?

On PHerc. 800, the experimental correction increased the area passing a central CT edge check from **6,939.53 to 12,170.52 cm²** on the same 18,579.59 cm² of input. That is **5,230.99 cm² more passing the test (+75.38%)**. With the earlier correction on higher-confidence input, the gain under a five-probe check was **59.83%**. The corrections target these edges. Close layers can still attract two traces to the same edge.

![Share of fixed input area passing each CT check before and after local correction.](surface_join/figures/correction.png)

| Task | Result | Scope |
|---|---|---|
| Local tracing vs TurnLinks | **19.89% lower** shape error | 3,063 five-sample windows. TurnLinks led on rising edges. |
| Guided correction vs VC3D | **+5.59 percentage points** within five voxels | 16 sites with separate guides. Large misses increased on extreme folds. |
| Flattening vs Flatboi | **15.37% lower** mean edge error and **32.90% lower** mean local area error | 82 windows. Flatboi had smaller high-percentile edge errors. |
| Quick flattening vs early-stopped Flatboi | **1.87× CPU speedup** and **1.97× elapsed speedup** | 60 pairs on five other scrolls. Faster in 58. [Protocol](#a-faster-cpu-option-for-flattening) |

[All percentage comparisons, gains and losses](BENCHMARKS.md) · [Check the arithmetic](compare_metrics.py) · [Local CT evidence](#related-work-and-local-checks-on-pherc-800)

## How much surface did earlier PHerc. 800 studies select?

On [scan 20250521135224](https://scrollprize.org/data_browser/PHerc0800), changing only Ercolano’s spatial test raised the area selected for review from 1,000.90 to **1,290.64 cm² (+28.95%)**. With the same inputs and clearance, the gross inventory reached **23,681.84 cm²**. The increase in the whole inventory is 1.24%.

An earlier exploratory inventory reached **26,633.23 cm²** with weaker support and separation rules. The starting geometry includes estimates. Different traces can follow the same sheet. [Component sizes, local controls and external benchmarks](surface_join/coverage.md) explain why the distinct area of correctly traced papyrus remains unknown.

## How much of a second surface can we keep?

The [patch selection tool](surface_join/README.md) takes tifxyz charts and exports candidate patches as triangles for review. It preserves the input vertices and leaves gaps between patches open. Use it when overlapping reconstructions make it hard to see which parts of a second chart are worth inspecting.

On all **82 pages** from [Brilliant Nodes’ SheetStack](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3), the new orientation-aware test selected more candidate area with no change to the input. The original boxes retained 150.58 cm² and the new bounds retained **234.49 cm² (+55.72%)**. This represents 19.99% of the four-corner certainty mask area. The added faces remain lower-confidence proposals. On a local sample, 29.3% beat both CT controls and the threshold with either method, versus 35.4% of certain faces.

![Same PHerc. 800 page and same two native CT slices with the earlier and updated Ercolano patch selectors.](surface_join/figures/page028-oriented.png)

Amber marks candidates. At Z 10513 a separate segment appears and the gap remains open. [Build the new tool and check all 82 pages](surface_join/README.md#follow-the-tilt-of-a-patch) · [Four original CT comparisons including a weak result](surface_join/README.md#what-do-the-proposals-look-like) · [Figure credits and CC BY-NC 4.0 terms](NOTICE.md#surface-comparisons)

A separate experiment starts from [Forrest’s Max-Unroll](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt). After excluding bridges and counting shared strip columns once, our triangle inventory covers 20,652.35 cm². Patches from Spiral Fitter and SheetStack contribute another **15.61 cm²** under the geometric checks, for **20,667.96 cm² of candidate geometry**. The two experiments overlap. The area of distinct, correctly traced recto remains unknown.

In the earlier box experiment, [changing the starting reconstruction](surface_join/README.md#what-changes-with-the-starting-reconstruction) changes the result. With SheetWalk first, Ercolano selects **1,000.90 cm²** of additional patches for inspection, bringing the gross inventory to **23,392.10 cm²**. With TurnLinks first, the additions are larger at **1,506.81 cm²**, and the total is smaller at **22,894.31 cm²**. Both starting inventories include low-confidence and estimated surfaces. The added patches come from existing reconstructions. The experiment measures how much passes the geometric checks.

![Candidate area selected from each of 28 Max-Unroll strips for two starting reconstructions, by vertex grade.](surface_join/figures/order4.png)

The peaks occur in strips 07 and 25 respectively. [Counts, resolution check and reproduction commands](surface_join/README.md#what-changes-with-the-starting-reconstruction) · [Per-chart areas](surface_join/evidence/order4.csv)

## How closely does a trace follow the CT edge?

The [1.48 trace study](trace_study/README.md) includes a standalone CPU tracer for 128³ crops and a paired edge audit. The correction and flattening package remains at 1.46.

On PHerc. 800, Ercolano A followed the shape of the dominant local edge more closely than TurnLinks in 63 of 72 eligible blocks over five consecutive samples. After removing a constant offset per trace, the median RMS error was 1.49 versus 1.86 native voxels over a projected 276.48 µm. **The result depends on the target.** A seeks falling edges. TurnLinks was closer to rising edges and bright peaks. Local agreement cannot establish that a trace stays on one sheet.

![Synthetic cross-sections with known fronts, base and oriented Ercolano proposals](trace_study/figures/demo.png)

The figure shows synthetic layers with known geometry. The [study](trace_study/README.md) includes the measured PHerc. 800 results and a script for plotting the same comparisons on local crops.

## Related work and local checks on PHerc. 800

[SheetWalk](https://github.com/musicowololo-source/sheetwalk/tree/scrolls-1.1.0) and [TurnLinks](https://github.com/marttibot/turnlinks-data/tree/4dee2c03962a7390efdf79a0ccb0625c8c85bf6f) supply winding geometry across a scroll. [Forrest’s Max-Unroll](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt) distinguishes local agreement from stability of the turn number. Of its reported 28,497 cm², 12,667 are trusted, 8,276 likely and 7,554 bridged. We exclude Max-Unroll bridges from the matched comparisons. As the [imaging team explains](https://vesuviuschallenge.org/2026_open_problems#the-compressed-region-problem), compression can blur the boundary between adjacent turns. A consistent turn assignment can still miss a local CT edge, and an excellent edge fit can follow the wrong turn.

**What the correction adds.** Our experimental 1.51 correction keeps the input turn IDs fixed. It limits motion toward competing edges, checks shape on both triangles of each cell and tests whether an apparent gain at reduced resolution survives at native resolution. It does not resolve a physically indistinguishable contact. These preliminary measurements are separate from the [released tracer](trace_study/README.md). The experimental implementation and derived geometry remain unreleased.

<details>
<summary>Measurements, matched comparisons and failure cases · 30 December 2026</summary>

| PHerc. 800, fixed input area | TurnLinks with SheetWalk | Ercolano 1.50 | Ercolano 1.51 |
|---|---:|---:|---:|
| Central edge test on 7,935.93 cm² of higher-confidence input | 3,616.98 | 5,000.27 | 5,641.63 |
| All five probes pass on that input | 2,040.59 | 2,923.60 | 3,261.47 |
| Central test on 18,579.59 cm² including estimated geometry | 6,939.53 | 9,964.28 | 11,575.06 |

Areas are in cm². Rows overlap. We weight cells by their original 3D area. Higher-confidence input requires support 2, trust ≥80 and usable normals at all four corners. The central test requires an outward intensity increase above 5 from −4 to +4 native voxels at the midpoint of each cell’s shared triangle edge, an area ratio between 0.75 and 1.25, and both triangle normal cosines above 0.90. The reduced-volume objective favors this edge. Native checks use the same acquisition at 8.64 µm per voxel. These areas measure CT agreement on existing input. How much unique papyrus they represent remains unknown.

**Selection and failure modes.** A cautious subset admits newly passing cells only when all five probes agree. It retains 5,109.23 cm². On a subsequent 144-block native check (4.78 cm², 14,962 centers), 83.88% of selected area passed again, versus 82.41% for 1.50. The share of the whole sample passing at both scales rose from 51.99% to 54.10%. An exploratory five-station path test on this selected grid passed 5,423 of 14,357 short paths versus 3,749 on the input. It also accepted 33 of 2,225 constructed transitions to a neighboring turn versus zero on the input when endpoints had strong contrast. These controls do not estimate the true rate of sheet switches.

**What happens between turns?** The 1.51 local correction can pull two turns toward the same edge. On the same 15,101,268 selected cells, the area incident to a triangle contact between consecutive turn IDs rose from 3.09 cm² on the input to 216.79 cm² after correction. The count of contacting cell pairs rose from 7,421 to 538,692. Each incident cell contributes its original area once. A separate linear feasibility check agreed with the intersection test on 928 sampled triangle pairs. Contacts in a mesh do not measure the anatomical switch rate.

**Follow-up (experimental 1.52).** An extra adjustment at the cell center increased the area passing the broad central test to 12,170.52 cm². In 256 additional native blocks (31,874 centers, 10.91 cm²), the fraction passing at both scales increased from 47.69% to 50.13%. Native confirmation among selected cells changed from 78.93% to 78.81%. In the cautious subset, a minimum-weight vertex cover removed 92.65 cm² of 5,154.53 cm² to resolve the 561,241 detected contacts between consecutive IDs. Another 6,980 pairs remained within a turn or across more distant IDs. Removing both cells in each remaining pair left 5,058.96 cm². On the original 1.51 selection alone, the new geometry lost 0.79 cm² after the consecutive-ID cut. New candidates account for the overall gain. We skip pairs sharing a grid vertex within a turn. In a stricter check on the full cautious subset, excluding both cells wherever the tested projections could not establish separation above six native voxels left 3,862.37 cm². Six voxels (51.84 µm) are a sensitivity setting. The actual thickness is unknown. Choosing which cells to keep by area cannot identify the correct sheet.

In an exploratory comparison on the initial 144 native blocks with matched selection area per block, native confirmation was 88.47% versus 83.97% for Max-Unroll (1.65 cm²), and 89.47% versus 81.02% for SheetWalk (0.89 cm²). We paired mutually nearest original cell centers within 8 voxels, required a normal cosine above 0.90, then ranked the passing cells on each side by reduced-scale contrast. We required all four external corners to be trusted for Max-Unroll or at least 80% confident for SheetWalk. Without equalizing selected area, the Max-Unroll comparison was 84.38% versus 83.93%, with a 95% spatial bootstrap interval of −1.28 to +2.20 percentage points for the difference. Before the cautious filter, ignoring edge direction reduces the native advantage on the full matched sets to about one percentage point. The two comparisons use different subsets of regions sampled from the original TurnLinks geometry. The selection rule was developed after inspecting the initial blocks. Overall accuracy and any gain in readability remain open questions.

**A separate native comparison.** On 30,036 pairs of local proposals and Max-Unroll faces with four trusted corners (0.4170 cm²), 97.62% of Ercolano area and 91.53% of Max-Unroll area passed an absolute contrast test. We used reciprocal nearest centers within eight voxels, normal cosine above 0.90 and the smaller area in each pair. The test requires an intensity difference above 5 in either direction between −4 and +4 voxels along each normal. With the direction fixed, the same rates were 95.46% and 60.76%. Both the search and selection of Ercolano proposals favor CT edges. After selection and rematching, just 358 pairs remained (0.00491 cm²). The unsigned rates were 98.30% and 90.53%. These local measurements use different samples from the correction study above and from the patch inventory. They do not measure newly recovered area or establish overall superiority.

</details>

We thank the Vesuvius Challenge, EduceLab, ESRF, the teams behind SheetWalk, TurnLinks and Winding Surface Model v3, and Forrest for sharing data, geometry and diagnostic checks. See [credits and terms](NOTICE.md).

## Repair a short interruption

- **Two known endpoints in a CT section.** [Trace a candidate path](TRACING.md) and check it against the surrounding slices. The optional native backend took 237 ms versus 551 ms for our full implementation on a batch of 95 PHerc. 800 windows, with matching single-precision coordinates on that machine.
- **A square gap in a depth grid.** [Estimate the missing depths](GAPS.md) using four methods weighted by how well they predict a surrounding ring. On 509 masked 7 × 7 windows the mean error fell from 1.89 native voxels for the average of two linear estimates to 1.46. A fixed squared-Laplacian fit reached 1.50.

Both tools run on a CPU. They assume the anchors belong to one sheet. Check for switches before editing a surface. The two studies measure different tasks.

## A faster CPU option for flattening

**Quick flattening achieved a 1.85× CPU speedup on PHerc. 800 and a 1.87× speedup on five other scrolls.** Both comparisons use VC3D’s Flatboi optimiser with its optional early stop. We timed the same fixed 3D geometry on one logical CPU. Each pair uses the same patch and measurement block.

| Sample | Median process CPU per call, quick / Flatboi | CPU speedup | Elapsed speedup | Quick faster |
|---|---:|---:|---:|---:|
| PHerc. 800, three patches | 183.63 / 367.15 ms | **1.85×** | **1.87×** | 24/24 |
| Five other scrolls, 15 windows | 131.39 / 225.50 ms | **1.87×** | **1.97×** | 58/60 |

Speedup is the median of Flatboi time divided by quick time within each pair. The two times in milliseconds use separate medians, so dividing the displayed milliseconds can give a different answer. [Check both clocks and competing settings](BENCHMARKS.md#cpu-time-and-gap-repair).

![CPU speedup per matched pair. Ercolano quick used less CPU time in 24 of 24 pairs on PHerc. 800 and 58 of 60 pairs on five other scrolls.](surface_join/r3/speed.svg)

![Wall times on the three PHerc. 800 patches. The default Flatboi solver, early stopping, Ercolano and the quick option all use the same physical geometry.](uv_study/cpu.png)

We chose quick after pilot tests on the three PHerc. 800 patches. On the 15 follow-up windows, mean absolute edge-length error was 0.4067% for quick and 0.4807% for early-stopped Flatboi. Mean local area error was 0.4894% and 0.7758%, respectively. The two solvers optimise different objectives. Early-stopped Flatboi beat standard Ercolano in all 24 initial pairs. The timings cover in-memory flattening only.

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
