"""Reproduce the 1.16 tables, then run a synthetic correction in a new directory."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys
import tempfile

import check_bends
import verify_results

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv-ercolano"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
LOCK = ROOT / "requirements-review.txt"


def comparison():
    """Compute each site's mean first. A large site must not outweigh a small one."""
    counts = verify_results.rows("counts.csv")
    archived = {(r["panel"], r["model"]): r for r in verify_results.rows("results.csv")}
    for row in archived.values():
        for key, value in row.items():
            if key not in {"panel", "model"} and value and not math.isfinite(float(value)):
                raise ValueError(f"Nonfinite {key} in results.csv")
    groups = [
        ("Moderate", lambda r: r["stratum"] == "moderate"),
        ("Extreme", lambda r: r["stratum"] == "extreme"),
        ("Small 16", lambda r: r["scroll"] in {"306B", "1447"}),
        ("139 transfer", lambda r: r["scroll"] == "139"),
    ]
    for scroll in ("343", "800"):
        for n in ("10", "30"):
            groups.append((f"{scroll} / {n}", lambda r, s=scroll, k=n:
                           r["scroll"] == s and r["points"] == k))
    rows = [["Panel", "Original", "VC3D separate", "VC3D grouped", "Ercolano"]]
    for label, select in groups:
        result = [label]
        for method in ("input", "VC", "ordered", "spline"):
            sites = {}
            for r in counts:
                if r["model"] == method and select(r):
                    sites.setdefault(r["site"], []).append(int(r["hit5"]) / int(r["n"]))
            if not sites or any(len(trials) != 5 for trials in sites.values()):
                raise ValueError(f"Incomplete trials for {label}, {method}")
            pct = 100 * mean(mean(trials) for trials in sites.values())
            if abs(pct - float(archived[label, method]["hit5"])) > 1e-7:
                raise ValueError(f"Five-voxel mismatch for {label}, {method}")
            result.append(f"{pct:.2f}")
        rows.append(result)
    return rows


def call(python, *args, log=None):
    subprocess.run([str(python), "-B", *map(str, args)], cwd=ROOT, check=True, stdout=log)


def prepare_environment():
    if sys.version_info < (3, 11):
        raise RuntimeError("The pinned example requires Python 3.11 or newer. Use Python 3.12.")
    if not ENV.exists():
        print("Creating a local Python environment.", flush=True)
        call(sys.executable, "-m", "venv", ENV)
    if ENV.is_symlink() or not (ENV / "pyvenv.cfg").is_file() or not PYTHON.is_file():
        raise RuntimeError("The local environment is incomplete. Extract a new copy of the ZIP.")
    print("Checking the pinned packages. Missing wheels require internet access.", flush=True)
    call(PYTHON, "-m", "pip", "install", "--disable-pip-version-check", "--no-input",
         "--only-binary=:all:", "-q", "-r", LOCK)
    call(PYTHON, "-m", "pip", "check")
    return PYTHON


def demo(python, folder):
    print("Running the software tests and synthetic example.", flush=True)
    call(python, "-m", "unittest", "-v", "test_ercolano")
    d = folder / "demo"
    call(python, "example.py", d)
    with (folder / "correction.json").open("w", encoding="utf-8") as log:
        call(python, "-m", "ercolano", d / "mesh", d / "points.json", d / "proposal",
             "--shape", 192, 192, 192, "--frame", d / "frame.json", log=log)
    call(python, "-m", "ercolano.sections", d / "synthetic.tif", 96,
         d / "mesh", d / "proposal", folder / "check.png")
    report = json.loads((d / "proposal/review.json").read_text(encoding="utf-8"))
    if report["accepted"] or not report["review_required"] or report["guide_count"] != 10:
        raise ValueError("Unexpected review status for the synthetic correction")
    with (folder / "check.png").open("rb") as png:
        if png.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("Invalid comparison image")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--tables-only", action="store_true", help="No downloads or third-party packages")
    mode.add_argument("--current-env", action="store_true", help="Use installed packages without pip")
    args = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise RuntimeError("Run without -O or PYTHONOPTIMIZE so that test assertions are active.")
    if sys.version_info < (3, 10):
        raise RuntimeError("Use Python 3.10 or newer for the tables, 3.12 for the full run.")
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[name] = "1"
    print("Recomputing the reported rates from counts.csv.", flush=True)
    verify_results.check()
    check_bends.compare()
    table = comparison()
    base = ROOT / "runs"
    base.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="review-", dir=base))
    with (folder / "comparison.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(table)
    print("Five-voxel agreement, percent", flush=True)
    print(folder / "comparison.csv", flush=True)
    for row in table:
        print("  ".join(f"{cell:>14}" for cell in row), flush=True)
    if not args.tables_only:
        interpreter = sys.executable if args.current_env else prepare_environment()
        demo(interpreter, folder)
        print("Synthetic example only", folder / "check.png", flush=True)
    lines = ["# Ercolano 1.16", "", "## Agreement within five voxels (%)", "",
             "Recomputed from archived counts. No CT volumes were processed.", "",
             "| " + " | ".join(table[0]) + " |", "|---|---:|---:|---:|---:|"]
    lines.extend("| " + " | ".join(row) + " |" for row in table[1:])
    lines += ["", "Moderate and extreme refer to PHerc. 306B and 1447. "
              "Their combined row covers the same 16 sites. For PHerc. 343 and 800 "
              "the number after the slash is the number of guides on the same area.", ""]
    if args.tables_only:
        lines.append("The software tests and synthetic example were not requested.")
    else:
        lines += ["## Synthetic example", "", "The tests and example passed. "
                  "The illustration uses an artificial surface and is excluded from the table.",
                  "", "![Synthetic comparison](check.png)", "",
                  "[Correction record](demo/proposal/review.json)"]
    (folder / "summary.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print("Completed", folder / "summary.md", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError, ValueError, KeyError) as error:
        print(f"Run stopped. {error}", file=sys.stderr)
        print("For the offline count check, run this script with --tables-only.", file=sys.stderr)
        sys.exit(1)
