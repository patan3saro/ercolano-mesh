"""Recalculate the R1 evidence tables with Python 3 and the standard library."""
import csv
from collections import defaultdict
from math import fsum, isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SELECTIONS = ("SheetWalk", "TurnLinks", "Max-Unroll", "M+", "Q+", "M2", "Q2", "R1")
TOLERANCES = (4, 8, 12, 16)


def rows(name):
    with (HERE / (name + ".csv")).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(x, y):
    require(isclose(x, y, rel_tol=0, abs_tol=0.00001), f"{x} differs from {y}")


def total(records, column):
    return fsum(float(r[column]) for r in records)


def areas():
    data = defaultdict(list)
    for r in rows("area"):
        data[r["selection"], int(r["tolerance_vx"])].append(r)
    estimates = {}
    for name in (*SELECTIONS, "R1 complete"):
        for tolerance in TOLERANCES:
            group = data[name, tolerance]
            require(sorted(int(r["phase"]) for r in group) == list(range(4)), name)
            gross, high = (float(group[0][k]) for k in ("gross_cm2", "high_cm2"))
            for r in group:
                close(float(r["gross_cm2"]), gross)
                close(float(r["high_cm2"]), high)
            net = gross * total(group, "sampled_net") / total(group, "sampled")
            scale = high / total(group, "sampled_high")
            high_net = scale * total(group, "sampled_high_net")
            supported = scale * total(group, "sampled_high_net_supported")
            require(0 <= supported <= high_net <= high and high_net <= net <= gross, name)
            estimates[name, tolerance] = gross, net, high_net, supported
    print("Selection        gross        net   high net    supported    R1 high gain")
    for name in (*SELECTIONS, "R1 complete"):
        gross, net, high, supported = estimates[name, 8]
        change = 100 * (estimates["R1", 8][2] / high - 1)
        print(f"{name:12} {gross:10.2f} {net:10.2f} {high:10.2f} {supported:12.2f} {change:12.2f}%")
    for t in TOLERANCES:
        close(estimates["R1", t][2], estimates["R1 complete", t][2])
        print(f"{t:2} voxels   R1 net {estimates['R1', t][1]:.2f}   "
              f"R1 high {estimates['R1', t][2]:.2f}   M+ net {estimates['M+', t][1]:.2f}")
    phased = [float(r["gross_cm2"]) * float(r["sampled_net"]) / float(r["sampled"])
              for r in data["R1", 8]]
    print(f"R1 net by phase, range {min(phased):.2f} to {max(phased):.2f}")
    return estimates


def bands(estimates):
    data = defaultdict(list)
    for r in rows("bands"):
        data[r["selection"]].append(r)
    for name in (*SELECTIONS, "R1 complete"):
        group = sorted(data[name], key=lambda r: int(r["band"]))
        require(len(group) == 24, name)
        for i, r in enumerate(group):
            require(int(r["band"]) == i and int(r["z_first"]) == 1024 * i and
                    int(r["z_last"]) == min(24297, 1024 * (i + 1) - 1), name)
        close(total(group, "net_cm2"), estimates[name, 8][1])
        close(total(group, "high_net_cm2"), estimates[name, 8][2])
        data[name] = group
    for baseline, field in (("Q+", "high_net_cm2"), ("M+", "net_cm2")):
        changes = [float(a[field]) - float(b[field]) for a, b in zip(data["R1"], data[baseline])]
        i = changes.index(max(changes))
        print(f"R1 {field} vs {baseline}, {sum(d > 0 for d in changes)} positive bands. "
              f"Largest gain {changes[i]:.2f} in band {i}.")


def contrast():
    rates = defaultdict(dict)
    for r in rows("contrast"):
        pair = r["sample"], r["selection"]
        index = int(r["block"])
        passed, count = int(r["passed"]), int(r["centers"])
        require(index not in rates[pair] and 0 <= passed <= count and count > 0, pair)
        rates[pair][index] = 100 * passed / count
    for sample, names, n in (("high", SELECTIONS, 325),
                             ("additions", ("Q+", "Q2 additions"), 167),
                             ("edge", ("complete cells", "edge triangles"), 787)):
        for name in names:
            values = rates[sample, name]
            require(set(values) == set(range(n)), f"Unpaired blocks in {sample} / {name}")
            print(f"{sample:11} {name:16} {n} blocks   CT {mean(values.values()):.2f}%")


def crossings():
    data = defaultdict(list)
    for r in rows("crossings"):
        data[r["selection"]].append(r)
    for name in SELECTIONS:
        group = data[name]
        indices = {(int(r["level"]), int(r["angle"])) for r in group}
        require(len(group) == 768 and indices == {(i, j) for i in range(96) for j in range(8)}, name)
        for key in ("high_", ""):
            counts = [int(r[key + "retained"]) for r in group]
            intervals = sum(max(n - 1, 0) for n in counts)
            gaps = total(group, key + "long_gaps")
            print(f"{name:11} {'high' if key else 'all':4} {mean(counts):6.2f} crossings per ray, "
                  f"{100 * gaps / intervals:.2f}% of intervals over 64 voxels")


def sites():
    for r in rows("sites"):
        close(sum(float(r[k]) for k in ("core_cm2", "other_complete_cm2", "partial_cm2")),
              float(r["local_gross_cm2"]))
        require(int(r["qplus_cells"]) <= int(r["q2_cells"]) <= int(r["r1_full_cells"]) <= 784,
                r["plate"])


if __name__ == "__main__":
    bands(areas())
    contrast()
    crossings()
    sites()
