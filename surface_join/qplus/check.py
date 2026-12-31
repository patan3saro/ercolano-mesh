"""Recalculate the PHerc. 800 Q+ tables from the published summaries."""
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
METHODS = ("SheetWalk", "TurnLinks", "Max-Unroll", "Q+")
TOLS = (4, 8, 12, 16)


def table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, label):
    if not condition:
        raise ValueError(f"Inconsistent data in {label}")


def total(rows, key):
    return sum(float(r[key]) for r in rows)


def areas():
    groups = defaultdict(list)
    for row in table("area.csv"):
        key = row["method"], int(row["tolerance_vox"])
        groups[key].append(row)
    require(set(groups) == {(m, t) for m in METHODS for t in TOLS}, "coverage")
    net = {}
    supported = {}
    for key, rows in groups.items():
        require(sorted(int(r["phase"]) for r in rows) == [0, 1, 2, 3], key)
        base = float(rows[0]["high_cm2"])
        for r in rows:
            require(float(r["high_cm2"]) == base > 0, key)
            require(0 <= float(r["second_source"]) <= float(r["sampled_net"])
                    <= float(r["sampled_high"]), key)
            if key[0] == "Q+":
                require(0 <= float(r["two_high_sources_qplus"]) <= float(r["second_source"]), key)
        scale = base / total(rows, "sampled_high")
        net[key] = scale * total(rows, "sampled_net")
        supported[key] = scale * total(rows, "second_source")
    for m in METHODS:
        series = [net[m, t] for t in TOLS]
        require(series == sorted(series, reverse=True), m)
        diff = net["Q+", 8] - net[m, 8]
        print(f"{m:12}", "  ".join(f"{n:9,.2f}" for n in series),
              f"  2 sources {supported[m, 8]:9,.2f}  Q+ gain {diff:+,.2f} ({diff/net[m, 8]:+.2%})")
    q = groups["Q+", 8]
    base = float(q[0]["high_cm2"])
    second_high = base * total(q, "two_high_sources_qplus") / total(q, "sampled_high")
    phases = [base * float(r["sampled_net"]) / float(r["sampled_high"]) for r in q]
    print(f"Q+ supported {supported['Q+', 8]/net['Q+', 8]:.2%}, two high {second_high:,.2f} cm²")
    print(f"Q+ phase range {min(phases):,.2f} to {max(phases):,.2f} cm²")
    print(f"Q+ proximity discount {base-net['Q+', 8]:,.2f} cm²")
    for found, rounded in [(net["Q+", 8], 12358.92), (supported["Q+", 8], 10666.24),
                           (second_high, 6009.30)]:
        require(math.isclose(found, rounded, abs_tol=0.005), "headline")


def paired(file, fields):
    groups = defaultdict(dict)
    for row in table(file):
        key = tuple(int(row[k]) for k in fields)
        m = row["method"]
        require(m in METHODS and m not in groups[key], (file, key, m))
        groups[key][m] = row
    require(all(set(v) == set(METHODS) for v in groups.values()), file)
    return groups


def local():
    blocks = paired("contrast.csv", ("block",))
    require(len(blocks) == 325, "common CT blocks")
    for block in blocks.values():
        require(len({r["cluster"] for r in block.values()}) == 1, "cluster")
        for r in block.values():
            require(int(r["centers"]) >= 10 and 0 <= int(r["passed"]) <= int(r["centers"]), "CT")
    rays = paired("density.csv", ("level", "direction"))
    require(set(rays) == {(i, j) for i in range(96) for j in range(8)}, "radial grid")
    for m in METHODS:
        ct = [int(b[m]["passed"]) / int(b[m]["centers"]) for b in blocks.values()]
        rows = [r[m] for r in rays.values()]
        for r in rows:
            hits = int(r["retained"])
            require(0 <= hits <= int(r["high_hits"]), m)
            require(max(0, hits-1) == int(r["intervals"]) >= int(r["over_32"])
                    >= int(r["over_64"]) >= 0, m)
        counts = [int(r["retained"]) for r in rows]
        print(f"{m:12}  CT {mean(ct):.2%}   radial mean {mean(counts):.2f}"
              f"   median {median(counts):.1f}   gaps over 64 voxels"
              f" {total(rows, 'over_64') / total(rows, 'intervals'):.2%}")


if __name__ == "__main__":
    areas()
    local()
