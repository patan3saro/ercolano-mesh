# Ercolano 1.16

## Software use and reproduction of results

Extract the code ZIP into a writable folder. Open the directory containing `run.py`. In the private research archive this directory is `public/`. Use Python 3.12 with `venv` and `pip` for the full example. The example runs on a CPU.

### 1. Standard run

| System | Start from the extracted directory |
|---|---|
| Windows | Double-click `Run.cmd` or run `py -3.12 run.py` |
| macOS | Double-click `Run.command` if permitted, or run `python3 run.py` in Terminal |
| Linux | Run `python3 run.py` in a terminal |

The launcher first checks the measurements. It then creates a local environment named `.venv-ercolano` and installs the versions in `requirements-review.txt`. This step requires an internet connection on the first run. It leaves the system Python installation unchanged. No scroll data are downloaded.

Each run creates a separate directory under `runs/`. The last line of a successful run gives the path to `summary.md`. A partial run can leave a CSV even when the example failed. Check the exit status and the final line.

| Output in that directory | Contents |
|---|---|
| `summary.md` | Comparison table and scope of the completed run |
| `comparison.csv` | Eight rows of results, with four methods per row |
| `check.png` | Original surface on the left and proposed correction on the right, using an artificial CT slice |
| `demo/mesh/` and `demo/points.json` | Example input surface and guide points |
| `demo/proposal/` | New surface, including `review.json` with displacement and review flags |

The ten software tests and the example check the file formats and correction procedure. The artificial surface contributes no observations to the scientific results.

### 2. Numerical reproduction

Run the following command for a count check without downloads or third-party packages. Python 3.10 or later is sufficient. On Windows, replace `python3` with `py -3`.

```sh
python3 run.py --tables-only
```

The program recomputes 460 rates in 62 rows of `results.csv` from 940 rows of `counts.csv` covering 140 matched placements. It also checks the effect of omitting each moderate site in turn. The comparison table gives the percentage of test positions within five voxels of the reference. Each site has equal weight after averaging its five trials.

| Example row | Original | VC3D separate | VC3D grouped | Ercolano |
|---|---:|---:|---:|---:|
| Eight moderate bends | 72.46% | 85.43% | 87.06% | 88.82% |

The 16-site row combines the same eight moderate bends and eight extreme folds. On PHerc. 343 and 800, the two guide counts refer to the same area on each scroll. The file `EVALUATION.md` describes the other measures and the three limitations.

This check starts from archived trial counts. Repeating the original tracing from CT data requires the source scans, reference surfaces, published M7 predictions, the specified VC3D build and the experiment scripts. The source ZIP contains no scans or native VC3D binaries.

### 3. Correction of an existing segment

After the standard run, activate the local environment from the directory containing `run.py`. Use the command for your system.

| Terminal | Command |
|---|---|
| Linux or macOS | `source .venv-ercolano/bin/activate` |
| Windows Command Prompt | `.venv-ercolano\Scripts\activate.bat` |

The commands below assume a surface folder named `mesh`, a guide file named `points.json` and a parent volume measuring 192 × 192 × 192 voxels. Substitute the actual file paths and volume dimensions. The optional frame file is described below.

```sh
python -m ercolano mesh points.json proposal --shape 192 192 192 --frame frame.json
```

| Input | Requirements |
|---|---|
| `mesh/` | A complete local `tifxyz` surface with `meta.json` and single-plane float32 channels `x.tif`, `y.tif`, `z.tif`. Each grid dimension must be odd and between 3 and 65. The metadata must include a volume ID. |
| `points.json` | Four to 50 VC3D v1 point collections. Each collection contains one XYZ point on the intended sheet. Use points inside the patch, distributed across an area even after removing any one point. |
| `--shape Z Y X` | Dimensions of the parent CT volume in that order. The surface and points must use the same volume coordinates. |
| `--frame frame.json` | Optional. Set `center_zyx` to an existing vertex. The columns of the orthonormal matrix `V` specify the depth, row and column directions in ZYX coordinates. If omitted, the program estimates the frame at the center. The study used a separate VC3D orientation probe. |
| `proposal/` | A new directory outside the source segment. The program refuses to overwrite an existing proposal. |

For a second run with the included example, keep the terminal in the code folder. Replace `RUN` below with the name of the run directory printed by the launcher.

```sh
python -m ercolano runs/RUN/demo/mesh runs/RUN/demo/points.json runs/RUN/demo/second --shape 192 192 192 --frame runs/RUN/demo/frame.json
python -m ercolano.sections runs/RUN/demo/synthetic.tif 96 runs/RUN/demo/mesh runs/RUN/demo/second runs/RUN/second.png
```

### 4. Inspection before use

For a real segment, supply a single full-size grayscale axial TIFF and its index in the parent volume. The example below uses slice 96.

```sh
python -m ercolano.sections slice.tif 96 mesh proposal check.png
```

Read `proposal/review.json` and compare the two traces at the same contrast. Inspect the slices above and below. Discard a proposal that crosses to another sheet. The original segment remains unchanged. The program does not accept an edit on the operator's behalf.

The default thin plate spline estimates depth changes between guides. It fixes the starting point and limits shifts to the observed range of guide offsets, including zero. SciPy smoothing is set to 1. The optional `--mode guarded` predicts each guide from the others. It keeps the original when the mean error exceeds five voxels and improves by less than 25% relative to the original. It remains optional because it reduced agreement on the 16-site comparison.

### 5. Optional installation and individual checks

Running the modules directly from the code folder does not require installing the package. To use the commands from other folders, run `python -m pip install ".[review]"` in an activated environment. The commands `ercolano` and `ercolano-sections` take the same arguments as `python -m ercolano` and `python -m ercolano.sections`, respectively.

With the dependencies already installed, `python run.py --current-env` runs the full example without invoking pip. The individual checks are also available.

```sh
python -m unittest -v test_ercolano
python verify_results.py
python check_bends.py
```

- If a package has no compatible wheel, use Python 3.12 in a fresh extraction. The table check remains available without those packages.
- If the example cannot create files, move the extracted directory to a writable location.
- If the numbers disagree, retain the error message and verify that both CSV files came from the same release. Leave Python optimization disabled so all checks run.
