# Single-CPU timing on three PHerc. 800 charts

We compared four settings of two flattening methods. The charts labelled 013, 014 and 015 contain 6,511, 6,561 and 6,490 vertices respectively, with 6,346, 6,400 and 6,288 quadrilateral cells. These are three examples on one scroll. We used the same vertices and initial UVs in all four settings.

## Methods and glossary

| Arm | Operation timed | Maximum work |
|---|---|---|
| ercolano | Ercolano standard, flatten(P, UV, Q) | 50 relaxation steps and up to 5 refinement rounds |
| quick | Ercolano quick, flatten(P, UV, Q, steps=8, rounds=1) | 8 relaxation steps and up to 1 refinement round |
| native | Flatboi optimiser from Volume Cartographer at its command-line defaults | 50 SLIM steps with early stopping disabled |
| early | Same Flatboi optimiser with the documented option `--tol=1e-5` | Up to 50 SLIM steps with early stopping |

* **P** contains fixed three-dimensional coordinates. **UV** contains the initial two-dimensional coordinates. **Q** contains four vertex indices per valid grid cell.
* **Split 1–3** denotes the diagonal joining the upper right and lower left corners. We reproduced the vertex insertion and triangle order of VC3D meshGrid on the selected cells. Ercolano works with both diagonals internally. We evaluated the output of each method on split 1–3.
* **SLIM** stands for Scalable Locally Injective Mappings. We used symmetric Dirichlet energy. The optional relative stopping rule monitors the decrease in this energy. It does not impose a target error on individual edge lengths.
* **Relaxation** adjusts a chart to preserve distances between connected points. **Refinement** reduces relative strain with an iteratively reweighted least-squares update. Both Ercolano modes include the full checks for triangle orientation and boundary contacts.
* **Wall time** measures elapsed time. **Process time** measures CPU time consumed by the process. The raw table records both in nanoseconds. Summary tables report seconds.
* **Paired ratio** divides the reference time by the tested time in the same case and block. A value above 1 favours the tested method. The median of these ratios can differ from the ratio of separate medians. **Time reduction** uses the paired reference time as denominator. The two statistics are aggregated separately.

## Design

We ran one warm-up per case and arm, followed by eight blocks containing all four arms on each of the three charts. We excluded only the twelve warm-up calls. The remaining 96 calls yield 24 comparisons per pair of settings. We rotated case order across blocks. Within each case we used two cycles of a balanced four-treatment Williams design. The initial order in a cycle is 0, 1, 3, 2 with arm numbers assigned in table order. Subsequent orders add a cyclic offset to each arm number. Each arm occurs twice at each position and each ordered transition between distinct arms occurs twice per case. The summary script checks this balance.

We fixed affinity to one allowed logical processor, ID 8 in the measured environment. We checked affinity before and after the operation in both implementations. We forced a single thread for OpenMP, PaStiX, OpenBLAS, MKL, BLIS and NumExpr. We checked Python BLAS thread counts with threadpoolctl and the thread count printed by the VC3D PaStiX solver. We did not control other tenants, CPU frequency or host scheduling. The machine is virtualised. The environment file reports the processor name exposed to the guest.

We began from in-memory arrays. We excluded import, process startup, file handling, serialisation, reindexing inputs or outputs and external quality checks. We included solver precomputation, matrix assembly, factorisation and the complete optimisation call. We used the original Flatboi constructor and slim_run routine with a timer inside a separate C++ executable. Timers include the upstream progress formatting and internal stretch checks, with progress streams directed to memory. PaStiX may also emit a topology warning to the captured diagnostic stream. We started a fresh C++ process for each call and timed only the in-memory operation in it. The Python process persisted. No solver state was cached across calls. Elapsed time uses std::chrono::steady_clock or time.perf_counter_ns. Process CPU time uses CLOCK_PROCESS_CPUTIME_ID or time.process_time_ns.

## Evidence tables

* **runs.csv** contains every call in execution order. Block 0 is warm-up. For Ercolano, iterations denotes relaxation steps and refinement_cap the maximum number of additional rounds. For Flatboi, iterations is the actual number of SLIM steps. Checks or energy records the Ercolano protection diagnostics or final SLIM energy.
* **by_case.csv** reports per-case medians, quartiles, ranges and repeatability checks. The output hash is over row-major float64 UV bytes. Reference hashes cover complete NPY files. The initial hash covers the input archive for Ercolano and the serialised matrices for Flatboi. We check maximum Euclidean UV differences below 1e-6 chart units relative to the reference and the matching warm-up.
* **paired.csv** aligns measurements by case and block. **comparisons.csv** gives timing ratios. The all_24_pairs rows pool the 24 case-block pairs. The three_case_total rows first sum the three times within each block and then compare the eight block totals.
* **quality.csv** reports errors on the actual warm-up outputs. Check output hashes before treating those scores as common to measured repeats. Mean edge error measures mean absolute relative length error on unique edges. Area error sums absolute triangle area differences and divides by total 3D area. Lower symmetric Dirichlet excess favours more isometric maps. A nonpositive triangle indicates collapse or reversal. Boundary pairs count detected contacts.

## Reproduction

Build the separate external comparison kit in the directory containing the timing folder, using REPRODUCE.md. Supply the case files in ../cases and the untimed native directory from runner.py. Supply the Ercolano reference files ../out/PHerc0800_0{13,14,15}_{ercolano,quick}_13.npy using the first result of the corresponding flatten calls from the table. The early Flatboi reference is created at warm-up if absent. Make the same version of Ercolano importable using PYTHONPATH. Set the logical CPU number to one allowed by the local environment. Run the following from the kit directory.

```bash
sh timing/time_harness.sh
sh timing/tolerance_harness.sh
cpu=8
taskset -c "$cpu" python timing/bench_cpu.py "$cpu"
python timing/summarise.py
python timing/check_quality.py /path/to/uv_study/benchmark.py
```

The measured software versions and SHA-256 values are in evidence/environment.json. The two timing builds use the same commands and optimisation flags as the main study. They generate third-party source and executables locally. Keep generated build products outside the Ercolano repository and exclude them from distributions. Fresh results go to timing/measurements. The original measurements are retained in timing/evidence. To recheck the published timing summaries without recompiling either method, run `python timing/summarise.py timing/evidence` on a working copy.

## Limitations

These settings differ in objective and stopping rule. We did not equalise final accuracy, measure the full VC3D application or test default multicore performance. The quick setting was developed after preliminary timing experiments on these charts. The comparison is exploratory. Repeats describe run-time variability on three selected charts from a single scroll. They cannot establish generalisation to independent scrolls. A faster solver can produce larger geometric errors. Neither speed nor geometric distortion establishes text legibility.

## Five additional scrolls

We also timed the two faster variants in the 15 replication windows. The comparison was exploratory. We selected it after seeing the PHerc. 800 timings. We kept the solver settings fixed. On the same single logical processor we used one warm-up and four measured blocks per window with alternating order, cycling the window order across blocks. Both methods ran first twice per window. The 60 pairs represent five scrolls. Early stopping used 3 to 10 iterations.

| Measure | Ercolano quick | Flatboi early stop |
|---|---:|---:|
| Median elapsed time per call | 0.1314 s | 0.2290 s |
| Median process CPU time per call | 0.1314 s | 0.2255 s |
| Mean edge error | 0.4067% | 0.4807% |
| Mean local area error | 0.4894% | 0.7758% |
| Average within-window 95th percentile | 1.3615% | 1.4066% |

Quick was faster in 58 of 60 paired calls. The median paired reduction in elapsed time was 49.24%. The median of the paired speed ratios was 1.97. We found lower mean edge and local area errors with quick in all 15 windows. The 95th percentile was lower in 9 of 15. See the [runs](evidence_other/runs.csv), [quality](evidence_other/quality.csv) and [environment](evidence_other/environment.json). The early stop changes the geometric result. Against 50 Flatboi iterations, quick wins on mean edge error in 12 of these 15 windows.

To reproduce both experiments, generate the reference arrays first using [references.py](../../references.py) in the parent work directory as described in the [study](../../README.md). After the four-arm experiment above, run these additional commands from the kit directory with the same CPU setting and module path.

```bash
taskset -c "$cpu" python timing/other_cpu.py "$cpu"
python timing/other_quality.py "$REPO/uv_study/benchmark.py"
```

The two-arm experiment uses ../confirm and ../out2 and writes to timing/measurements_other. The parent study script verify.py checks the published numbers directly from the raw rows.
