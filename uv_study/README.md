# Flattening a traced tifxyz patch

A regular grid in a rendered image can stretch a sheet unevenly. We compare distances between the same vertices before and after mapping them to a plane. We also measure how much the area of each triangle changes. This study starts from surfaces traced by other researchers. All results below are conditional on the input sheet and mask.

[Performance on one CPU](flatboi/timing/CPU.md) · [Flatboi comparison](flatboi/REPRODUCE.md) · [Attribution](../NOTICE.md)

## Use on an existing segment

Install from the repository root with `python -m pip install ".[flatten]"`. Use an output folder that does not yet exist, outside the source segment.

```sh
python -m ercolano.unwrap my_tifxyz output --window 0 0 80 80
python -m ercolano.unwrap my_tifxyz preview --window 0 0 80 80 --quick
```

The four window values specify zero-based row, column and size in cells. A window of 80 by 80 cells needs 81 by 81 vertices. Omitting the window selects the full input, which can require much more memory. Start with a small patch. Supply a standard isotropic tifxyz segment with float32 x, y and z channels in voxels. A full triple of −1 denotes a hole. If present, a uint8 mask.tif must be 255 at each retained vertex. Check the mask convention first.

We retain complete quads and the largest component joined along cell edges, measured by number of cells. Where two parts touch only at a vertex, the extractor removes the less supported cell and repeats component selection. It resolves equal support in row-major order. This can discard substantial support. Compare `complete_input_cells` with `cells` in the report. The output covers one component at a time. Nothing bridges holes in 3D.

* **chart.obj** contains unchanged XYZ positions, triangular faces and UV texture coordinates with V pointing up. We fit both axes with one scale and translate to the unit square. No image texture is supplied.
* **chart.npz** stores XYZ in P, planar coordinates in UV with rows increasing downwards, initial grid, cell indices Q, triangle indices F, original row and column in ij, and step. Planar coordinates use the source voxel as the length unit. Use these coordinates for measurement.
* **report.json** gives input and output errors, discarded support by count, checks and repair diagnostics. `fraction` is the retained displacement if the map needs a fallback towards the grid. The default output split is 1–3. Pass `--split 02` for the other diagonal.

Compare the CT on adjacent slices before relying on the surface. Both solvers preserve any tracing error in the original XYZ. The CLI has no dependency on ink predictions, reader weights or stored examples.

## Method

The four vertices of a grid cell run clockwise on the image from the top left. We use its four sides and both diagonals, deduplicating shared pairs. We alternate projections of the 2D displacements onto their 3D target lengths with a sparse global least-squares solve. One fixed vertex removes translation in this step. We reuse the matrix factorisation and recenter the result.

For each pair let r be the planar distance divided by the original 3D chord length, minus one. We refine both coordinates jointly by iteratively reweighted Gauss–Newton steps with a decreasing-cost line search. The loss per pair, up to a constant, is

```text
0.001 hypot(0.001, r) + 0.015 r² + 0.375 max(|r| − 0.03, 0)²
```

The first term favours small typical errors, while the other terms penalise larger strains. The last term is a soft penalty. It does not impose a hard 3% limit. We use 50 projections and up to five refinements in standard mode, eight and one in quick mode. The unrefined control uses 50 projections. These parameters reflect exploratory choices on the development data.

We test positive signed area under both splits and check the boundary segments for contact, including contacts between holes. For compression across a slit we regularise the UV displacement around the offending gap. If necessary we halve the displacement towards the input grid until both checks pass. The original XYZ positions stay fixed. These floating-point diagnostics do not certify sheet identity, physical separation of nearby sheets or watertight topology.

## Results and limitations

We compare with element-based ARAP in libigl and the SLIM optimisation routine of VC3D Flatboi using symmetric Dirichlet energy. We start every method on the same regular map and leave its scale unchanged after optimisation. We anchor the first vertex for ARAP. In Flatboi we use the command-line defaults of 50 iterations and no early stop, without a boundary penalty. We also tested the documented tolerance 0.00001 on the CPU cases. The native split connects vertices 1 and 3. Our comparison runs the actual external optimiser in isolation, excluding the VC3D interface and the upstream construction or resampling of the mesh. Ordinary libigl SLIM is a numerical cross-check of the same approach.

| Cohort | Split | Windows | ARAP | Flatboi | Springs only | Ercolano |
|---|---|---:|---:|---:|---:|---:|
| Development, nine scrolls | 0–2 | 27 | 0.3418% | 0.3415% | 0.3714% | 0.2957% |
| Development, nine scrolls | 1–3 | 27 | 0.3445% | 0.3442% | 0.3744% | 0.2963% |
| Replication, five other scrolls | 0–2 | 15 | 0.4124% | 0.4123% | 0.4464% | 0.3530% |
| Replication, five other scrolls | 1–3 | 15 | 0.4079% | 0.4078% | 0.4418% | 0.3494% |

Each value is the unweighted average of window means of absolute relative edge error. We count each edge once within a window, including the selected diagonal. There are 268,504 such edges in development and 179,166 in replication for each split. We use three windows per scroll, so weighting windows equally also weights scrolls equally. Treat scrolls as units. Adjacent edges, windows and alternative splits are dependent. The data are dense parts of one public atlas and do not constitute a random sample of all sheets.

**Primary check.** We fixed standard mode before applying it to the replication set. On the primary 0–2 split the mean gain over Flatboi was 0.05934 percentage points, or 14.39% relative. Leaving each replication scroll out in turn gives gains of 0.04554 to 0.06425 points. All five scroll means favour Ercolano. With only five independent signs even a two-sided exact sign test would give 0.0625 under a fair independent null. We draw no population-wide superiority conclusion. On the native split the relative reduction was 14.32%. The shorter mode and the CPU follow-up are exploratory.

**Different objectives.** We divide the sum of absolute area changes by the sum of original 3D triangle areas per window. This error is 0.4327% versus 0.6597% for Flatboi in the primary replication. It does not measure newly recovered area. The mean within-window 95th percentile of edge error is worse for Ercolano, 1.3113% versus 1.2529%. Flatboi also has lower area-weighted symmetric Dirichlet energy. We report the excess over the isometric minimum as the sum of squared differences between each singular value of the per-face Jacobian and its reciprocal, averaged using 3D area weights. The directional score approximates the mean absolute deviation of tangent stretch from one using 32 midpoint directions in the first quadrant of the singular basis. In the primary replication, this error is 0.3675% versus 0.4134%.

**Boundary checks.** Neither method had a flipped triangle or a detected boundary contact in replication. On PHerc. 813 window 006 in development, both ARAP and Flatboi had two boundary intersections in each split. These can bound a single overlapping region. We found none with Ercolano. The results are too sparse to infer general collision rates.

**PHerc. 800 stress test.** We then ran the same comparison on the native split for one dense window from every chart in all three PHerc. 800 archives. The 82 windows include the earlier 013, 014 and 015. Excluding those, standard Ercolano improved both mean length and local area errors against Flatboi in 78 of 79 windows. Quick did so in 79 of 79. These are repeated observations from one scroll and were inspected during development. Do not pool them with replication or add the two sets of PHerc. 800 results.

![The 82 individual differences in mean absolute edge error, including the loss on chart 038.](atlas.png)

On 038 the standard solve detected six intersecting boundary pairs before repair. The final map passed the checks but its mean edge error was 0.2106%, against 0.1457% for Flatboi. Quick reached 0.1369%. We kept this failure in all averages. Across 82 windows, maximum edge errors were 6.42% for standard, 15.97% for quick and 12.91% for Flatboi. The quick mode's 82 wins depend on the metric. Restricting the comparison to horizontal and vertical grid edges, standard reduced the mean error by 15.10% relative to Flatboi. Quick reduced it by just 0.18%, winning 49 windows. No window is a whole scroll. These are measurements of pre-existing mesh patches.

[Development](development.csv) · [Replication](replication.csv) · [PHerc. 800](atlas.csv) · [Quick](quick.csv) · [Sides and diagonals](sensitivity.csv)

## Data selection

We used [sheetstack pages at commit 21cdd880](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3/pages). We thank Brilliant Nodes, Vesuvius Challenge and EduceLab. Use local copies under the applicable [CC BY-NC 4.0 terms](https://creativecommons.org/licenses/by-nc/4.0/) and check [asset credits](../NOTICE.md). No training is involved. These data are for geometry research. Coordinate filtering cannot establish the provenance of any upstream training data or eligibility for a separate ink prize.

* Development uses [nine archives](sources.sha256) for PHerc. 343, 358, 800 (part b), 813, 826, 1203, 1218, 1447 and 1667.
* Replication uses [five archives](replication.sha256) for PHerc. 125 (part a), 191, 211, 257 and 332 (part a). We restricted this group to archives with a usable coordinate frame. Other scans and reconstructions can have different origins or scales.
* The [PHerc. 800 extension](atlas.sha256) uses parts a, b and c. The CT example uses the 8.64 µm scan 20250521135224.

We rank pages within each archive by complete mask cells with all four vertex values 255 and positive Z below floor(2 × depth / 3). See [prepare.py](prepare.py) for the numerical cutoffs. The atlas extension uses every page. Otherwise we keep the first three by count, breaking ties by name. Within a page we also require positive X and Y. We select the densest window of up to 80 × 80 cells, breaking ties in row-major order. We then apply the connected-component rule above. This can exclude a large fraction of a window. On PHerc. 211 chart 001, 3,642 of 5,998 complete cells remained. We chose the regions using coverage, before comparing solver results in each cohort. We used the metadata sampling scale, 20 voxels per grid interval or 80 on PHerc. 332 and 1667.

## Reproduce the comparisons

From the repository root, `python uv_study/verify.py` checks the stored tables offline. It recomputes comparisons and timing summaries. To regenerate the figures, run `python uv_study/plot.py` with Matplotlib and NumPy. Use `python -m unittest -v test_flatten` for the six small synthetic and export tests.

For the full study, put the original, unmodified ZIP files named in the three manifests in a local directory. Use a new work folder outside the repository. The following commands assume a Python 3.12 environment, Bash and Debian x86-64 for the optional external solver. Adapt REPO, WORK and DATA to your paths.

```bash
export REPO="$PWD"
export WORK="$(mktemp -d)"
export DATA=/path/to/local/pages
export PYTHONPATH="$REPO"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m pip install -r uv_study/requirements.txt
python uv_study/prepare.py "$DATA" "$WORK/cases"
python uv_study/prepare.py "$DATA" "$WORK/confirm" --replication
python uv_study/prepare.py "$DATA" "$WORK/atlas" --atlas
python uv_study/references.py "$WORK"
cp -R uv_study/flatboi "$WORK/flatboi"
```

For a Python-only comparison, `python uv_study/benchmark.py "$WORK/confirm" "$WORK/python.csv"` evaluates the four Python-accessible solvers and grid. The separate Flatboi column requires the [external build and runs](flatboi/REPRODUCE.md). Follow those instructions from `$WORK/flatboi`, including the additional cohort and native800. Build scripts retrieve pinned third-party materials into the work directory. Check their licenses and system requirements before use. Then run the following from the repository root.

```bash
python uv_study/benchmark.py "$WORK/cases" "$WORK/development.csv" --flatboi "$WORK/flatboi/equal" "$WORK/flatboi/native"
python uv_study/benchmark.py "$WORK/confirm" "$WORK/replication.csv" --flatboi "$WORK/flatboi/equal2" "$WORK/flatboi/native2"
python uv_study/atlas.py "$WORK/atlas" "$WORK/flatboi/native800" "$WORK/atlas.csv"
python uv_study/quick.py "$WORK" "$WORK/quick.csv"
python uv_study/sensitivity.py "$WORK/atlas" "$WORK/flatboi/native800" "$WORK/sensitivity.csv"
```

Use [the CPU instructions](flatboi/timing/CPU.md) for paired timings. Processor load, libraries and threading affect results. Compare scores numerically rather than expecting identical binary outputs across machines. The CSVs use percentages for fields ending in pct. The value 0.35 means 0.35 percent.

## Inspect the CT locally

[section.py](section.py) uses the central region of chart 014, with a single display range, the same native sampling pitch and a common central vertex. It shows the original XY section, its intersection with the source triangles, and CT sampled on the original, Flatboi and Ercolano maps. Use the locally available level 0 directory of PHerc0800/volumes/20250521135224-8.640um-1.2m-116keV-masked.zarr. This example requires uncompressed uint8 chunks of shape 128³ in ZYX order, indices Z 82–86, Y 33–38 and X 28–31 inclusive. It makes no network requests.

```bash
python uv_study/section.py "$WORK/cases/PHerc0800_014.npz" "$WORK/out/PHerc0800_014_ercolano_13.npy" "$WORK/flatboi/native/PHerc0800_014.npy" "$WORK/section.png" /path/to/level/0
```

The section at Z = 10,759 is displayed with Y horizontal and X vertical. The line is identical for all methods by construction. The surface views use linear interpolation on the planar triangles and trilinear CT interpolation. One cross-section cannot certify continuity over a patch. Keep scan-derived outputs under the source terms.
