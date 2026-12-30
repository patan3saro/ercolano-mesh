# Select patches from overlapping papyrus surfaces

Given a reference surface and a second tifxyz grid, which faces of the second grid can we inspect without counting the same space twice? Ercolano reserves the reference faces first. It writes separate triangle patches from the remaining candidates. Every exported vertex comes from a supplied chart. The tool leaves gaps open and preserves each input’s own coordinates.

[Run on your files](#run-on-your-files) · [Real CT comparisons](#what-do-the-proposals-look-like) · [Whole-scroll inventory](#a-second-experiment-across-28-strips) · [Reproduce](#reproduce-the-measurements)

## Run on your files

From this directory on Linux with Python 3.10+, a C++17 compiler and a fresh output directory:

```sh
python -m pip install numpy scipy Pillow
g++ -std=c++17 -O3 -fPIC -shared boxes.cpp -o boxes.so
python test_join.py
python join.py --anchor reference --extent 9867 9867 24298 \
  --voxel-um 8.64 --step 20 --margin 6 --minimum 9 --obj \
  --output runs/patches candidate1 candidate2
```

All charts must use the **same scan and XYZ voxel frame**. Set the three extents to the volume dimensions in XYZ order, and the step to the nominal donor grid spacing in native voxels. Use isotropic voxels. Each folder needs same-sized x.tif, y.tif and z.tif planes. Invalid vertices are negative or nonfinite. A positive mask.tif value selects a vertex. Without that file all valid vertices count. The face mask requires all four corners. Supply one `--anchor` per reference chart. Sources are processed in argument order. Use distinct chart folder names.

For a second use case, replace the anchors with `--expand`. In this mode every input needs mask.tif. We reserve the marked faces of **all** charts before looking for lower-confidence faces anywhere. A face with at least one unmarked corner is eligible for review if all four positions exist.

- `areas.csv` gives counts and 3D areas in cm² per donor. The initial columns cover the marked faces in expansion mode. They are zero when references are separate.
- Per-chart NumPy archives contain initial and keep masks indexed by the top-left vertex of each face. Use the original chart to look up its coordinates.
- `--obj` exports exactly two triangles per selected face, in XYZ voxel units. A file can contain disconnected islands. No faces are added between islands. `settings.json` records the run parameters.

### What separation means

Each face is split from upper right to lower left. We sum the areas of the two triangles. For candidates, each doubled triangle area must be between 0.25 and 2.25 times the squared grid step. The four perimeter edges must each be at most 1.5 steps. The two oriented normal vectors must have cosine above 0.90.

We store conservative axis-aligned bounding boxes of all reference faces in a bit grid, with bins eight voxels wide. Expand a candidate box by the margin along each axis. Reject the face if the expanded box shares even one bin with the reference. Keep four-connected groups of at least nine surviving faces. Reserve them before the next donor. Binning can reject genuinely separate patches. Even a zero margin excludes shared bins. Priority and bin size affect yield.

The test protects against overlap with **previously reserved** charts. It does not check self-overlap within one incoming chart, resolve pre-existing reference duplicates, identify the recto or prove that nearby points belong to the same winding. Mesh thickness is unknown. A six-voxel margin is 51.84 µm here. The bit grid needs about 552 MiB for this volume. Halving the bin width increases its memory cost about eightfold. Do not mix reconstructions.

## What do the proposals look like?

We processed all 82 [SheetStack pages of PHerc. 800](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3/pages) in ascending order, with expansion enabled. These are existing lower-confidence positions in the public data. The useful output is the smaller set of separated patches a reviewer can open.

| Selection | Faces | Area in cm² |
|---|---:|---:|
| Original four-corner certainty mask | 3,892,786 | 1,172.94 |
| Other complete faces passing shape checks | 2,865,529 | 864.77 |
| Of those, retained for review | 497,677 | 150.58 |

The filter retains 17.41% of the candidate area. The review set is 12.84% of the starting mask area. SheetStack itself supplies the surface coordinates and certainty estimates. We do not promote the retained candidates to its certain class. [All 82 results](evidence/pages.csv)

**Reading the figures.** Left and right use the same SheetStack rendering, which already darkens uncertain regions. We dim context, show certain faces in grayscale and highlight proposed faces in amber. The white rectangle locates the portion of the chart intersected with both XY planes. The lower images compare the same native CT slice at the same intensity limits. The mask changes, the papyrus image stays fixed. The figures were chosen after inspection to show different outcomes. Local texture and two cuts cannot establish continuity over a winding.

### Page 028 · an isolated candidate

At Z 10408 the cyan and amber segments are far apart. At Z 10513 a candidate follows a boundary without a certain segment in the crop. No connecting face was inferred.

![Page 028, candidate on the edge of a larger region and XY sections at Z 10408 and 10513](figures/page028.png)

### Page 079 · two nearby pieces

The traces line up approximately in the first section. In the second, a bright structure crosses the extension. The gap between the traces is unresolved.

![Page 079, paired sections at Z 13495 and 13525](figures/page079.png)

### Page 010 · a weak result

Only 4 of 19 locally measurable candidate centers in this detail beat both translated controls and the threshold. Strong contrast alone would accept 18. Inspect the competing boundaries around the gap before using any proposed extension.

![Page 010, competing local boundaries at Z 10265 and 10280](figures/page010.png)

### Page 074 · a change between slices

The second XY plane cuts the proposal beyond the end of the visible reference trace. A patch can clear the geometric filter without showing where it belongs.

![Page 074, narrow layers at Z 12569 and 12599](figures/page074.png)

### A local check on the CT signal

In a convenience sample of 85 native chunks with usable points, we measured the absolute change from −4 to +4 voxels through each face center along the normal to its diagonals. We repeated this with the center translated by −8 and +8 voxels. All four samples must be positive, trilinearly interpolated and inside the same chunk. The last column requires a central change above 5 and greater than both controls. Each measured face counts once.

| Selection | Centers | Median change | Above 5 | Also beats both controls |
|---|---:|---:|---:|---:|
| Certain | 5,246 | 30.10 | 4,758 | 1,859 (35.4%) |
| Proposed | 949 | 22.11 | 821 | 278 (29.3%) |
| Other complete faces | 3,975 | 24.84 | 3,569 | 1,227 (30.9%) |

The proposals score lower than both other groups on this local test. Different groups cover different areas. Proximity to a strong CT edge cannot establish sheet identity. These observations provide a reason to inspect proposals before use. They do not estimate the success rate over the whole scroll.

## A second experiment across 28 strips

We used [Forrest’s preliminary Max-Unroll reconstruction](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt) of scan 20250521135224. The source distinguishes trusted and likely samples from estimated bridges. Our calculation uses the actual 3D grid and its grades. The author’s 20,942.8 cm² for trusted and likely ground uses different accounting. Its difference from our sum is not evidence that either reconstruction is more accurate.

| Component | 3D area in cm² |
|---|---:|
| Complete Max-Unroll faces with four trusted or likely vertices | 20,358.50 |
| Single supported triangles along incomplete borders | 293.85 |
| Spiral Fitter patches selected by Ercolano | 15.34 |
| SheetStack patches selected next | 0.27 |
| **Geometric inventory including proposals** | **20,667.96** |

We verified 144 identical vertex columns at each of 27 seams and skipped the 143 repeated face columns. With exactly three supported corners, we take only their triangle. It must have area between 8 and 72 square voxels, two grid edges at most 12 voxels and diagonal at most 12√2. No bridge vertex contributes. The reference accounts for 20,652.35 cm² before the two donor passes. All these faces and triangles block later proposals.

We used Paulo Camillo’s [Spiral Fitter grids](https://github.com/pscamillo/vesuvius-eligible-meshes/tree/66000516c97e043b696ce874f145e29638109c91) in filename order before the masked SheetStack pages. We set aside five of 95 grids with more than 50% splits among at least 20 post-repair pairs in the [repair table](https://github.com/dulgherustefan/vesuvius-repaired-sheets/blob/2b0252c6aa5bb5193bd518da6afb0dd085ce7b5e/index.csv). This exclusion is a sensitivity choice. The two donors contribute 52,543 faces in 199 components, **15.61 cm²**, about 0.076% of the reference. Of those, 14.06 cm² come from grids ending in w100. That concentration merits review.

**The two inventories overlap.** Do not add the 150.58 cm² page result to this table. The broad inventory includes distorted reference faces. Requiring the same shape check on complete reference faces leaves 19,876.35 cm² of those faces alone. Neither total measures confirmed new papyrus. No training, lettering or prize eligibility is inferred.

[Strip counts](evidence/strips.csv) · [Donor counts](evidence/donors.csv) · [Source credits and figure terms](../NOTICE.md#surface-comparisons)

## Reproduce the measurements

We used Linux, Python 3.12, g++ 14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Matplotlib 3.10.8 and tifffile 2026.12.12. Use the build command above. Install Matplotlib for figures and tifffile plus the zstd command-line utility for strips. Keep the inputs and results outside source control. The commands below assume a fresh `runs` directory and local copies of the cited public data obtained under their own terms.

1. Get PHerc0800_a.zip, PHerc0800_b.zip and PHerc0800_c.zip from the pinned [SheetStack pages](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3/pages). Verify them against [charts.sha256](evidence/charts.sha256). Unpack them into the same directory so that `data/PHerc0800/page001/x.tif` exists. Pass pages in numeric order.
2. Use the [AWS scan](https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/index.html#PHerc0800/volumes/20250521135224-8.640um-1.2m-116keV-masked.zarr/) at level 0. The figure and sampling scripts expect the original uncompressed 128³ uint8 chunks in Z/Y/X paths below `data/0`. [The figures](evidence/ct.sha256) require eleven objects. The [contrast sample](evidence/audit.sha256) lists the 85 contributing chunks. All manifest paths are relative to the indicated data root. We did not use missing neighbors as zero intensity.
3. For the separate strip run, place the 28 original [strip-NNN.tar.zst archives](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/) in `data/strips` and the [95 Spiral Fitter folders](https://github.com/pscamillo/vesuvius-eligible-meshes/tree/66000516c97e043b696ce874f145e29638109c91/meshes/PHerc0800) in `data/spiral`. The inputs include areas reserved for evaluation. Do not use them to train models.

```sh
python -m pip install matplotlib tifffile
export LC_ALL=C
python join.py --expand --extent 9867 9867 24298 --voxel-um 8.64 --step 20 \
  --margin 6 --minimum 9 --obj --output runs/pages data/PHerc0800/page*
(cd data/0 && sha256sum -c ../../evidence/ct.sha256 && sha256sum -c ../../evidence/audit.sha256)
python figures.py data/PHerc0800 runs/pages data/0 runs/figures
python sampling.py data/PHerc0800 runs/pages data/0 evidence/audit.sha256
(cd data/strips && sha256sum -c ../../evidence/strips.sha256)
python whole.py data/strips data/spiral data/PHerc0800 runs/whole
python check.py runs/pages runs/whole
```

The whole-scroll run writes row, column and missing corner for each boundary triangle, per-chart face masks and donor OBJ files. Missing corners are indexed 0 to 3 in row-major order. The per-strip CSV separates complete and shape-filtered faces. Reference faces with all four supported vertices can be rebuilt from the stated grade and seam rules. All area calculations use 8.64 µm per voxel. Small differences from other published totals can arise from support and triangle conventions.
