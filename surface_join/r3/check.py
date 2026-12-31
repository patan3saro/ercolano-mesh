"""Recalculate the R3 evidence tables. Requires Python 3, with optional NumPy for intervals."""
import argparse
import csv
from math import fsum
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent


def read(name, directory=ROOT):
    with (directory / (name + ".csv")).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def areas():
    data = read("area")
    prior = read("area", ROOT.parent / "r1")
    total = lambda rows, k: fsum(float(r[k]) for r in rows)
    print("Distance   Gross       Net        High net   Supported   Δ net vs R1    Δ high vs R1 (cm²)")
    for d in (4,8,12,16):
        rows = [r for r in data if int(r["tolerance_voxels"]) == d]
        require(sorted(int(r["phase"]) for r in rows) == list(range(4)), "Missing ray phase")
        gross, high = map(float, [rows[0]["gross_cm2"], rows[0]["high_cm2"]])
        require(all(float(r["gross_cm2"])==gross and float(r["high_cm2"])==high
                    for r in rows), "Gross totals changed within a distance")
        net = gross * total(rows,"retained") / total(rows,"sampled")
        scale = high / total(rows,"high_sampled")
        hnet = scale * total(rows,"high_retained")
        supported = scale * total(rows,"high_supported")
        require(0 <= supported <= hnet <= high <= gross and hnet <= net <= gross, "Invalid area")

        def baseline(name):
            t = [r for r in prior if r["selection"]==name and int(r["tolerance_vx"])==d]
            require(len(t)==4, "Missing reference phases")
            return (float(t[0]["gross_cm2"]) * total(t,"sampled_net") / total(t,"sampled"),
                    float(t[0]["high_cm2"]) * total(t,"sampled_high_net") / total(t,"sampled_high"))

        a,b = baseline("R1")
        print(f"{d:3} vx    {gross:10.2f} {net:10.2f} {hnet:10.2f} {supported:10.2f} "
              f"{net-a:+12.2f} {hnet-b:+12.2f}")
        if d == 8:
            for name in ("R1", "Max-Unroll", "TurnLinks", "SheetWalk"):
                ref = baseline(name)[1]
                print(f"  {name}   R3 high net gain {100*(hnet/ref-1):+.2f}%")
            print(f"  Nearby second trace {100*supported/hnet:.2f}%")


def crossings():
    rays = read("crossings")
    require(len(rays)==768 and {(int(r["height"]),int(r["angle"])) for r in rays}
            == {(z,a) for z in range(96) for a in range(8)}, "Invalid radial grid")
    require(all(int(r["intervals"])==max(int(r["crossings"])-1,0) for r in rays),
            "Inconsistent intervals")
    n = lambda key: sum(int(r[key]) for r in rays)
    print(f"Crossings/ray {n('crossings')/len(rays):.2f}. "
          f"Long {n('over64')}/{n('intervals')} = {100*n('over64')/n('intervals'):.2f}%. "
          f"Under 2 voxels before discount {n('below2_raw')}/{n('raw_intervals')}.")


def contrast(intervals):
    records = read("contrast")
    counts = {}
    for sample,size in [("shared",325),("held",128)]:
        print(sample, "  blocks  centres  original%  current%   both%   losses%   flips%")
        candidates = [("R3","balanced"), ("R1","balanced"), ("Q2","balanced"),
                      ("Max-Unroll","balanced"), ("TurnLinks","balanced"), ("SheetWalk","balanced")]
        if sample == "held":
            candidates += [("R3",m) for m in ("cautious","four","strict")]
        for method,mode in candidates:
            rows = sorted([r for r in records if r["sample"]==sample and r["surface"]==method
                           and r["mode"]==mode], key=lambda r:int(r["block"]))
            require([int(r["block"]) for r in rows]==list(range(size)), "Missing or duplicate block")
            for r in rows:
                n,b,a,g,l,f,m,h,p = [int(r[k]) for k in ("centres","before","after","gains",
                                                          "losses","both_eligible","both_before",
                                                          "both_after","flips")]
                require(n>=10 and 0<f<=n and 0<=b<=n and 0<=a<=n and a-b==g-l
                        and 0<=l<=b and 0<=g<=n-b and 0<=p<=n
                        and 0<=m<=min(b,f) and 0<=h<=min(a,f), "Invalid counts")
            total = lambda k: sum(int(r[k]) for r in rows)
            rate = lambda k,den: mean(100*int(r[k])/int(r[den]) for r in rows)
            n = total("centres")
            print(f"{method+' '+mode:21} {size} {n:7d} {rate('before','centres'):7.2f} "
                  f"{rate('after','centres'):7.2f} {rate('both_after','both_eligible'):7.2f} "
                  f"{100*total('losses')/n:7.2f} {100*total('flips')/n:7.2f}")
            if sample=="held":
                counts[method,mode]=rows
    a,b = counts["R3","balanced"],counts["R3","cautious"]
    for mode in ("cautious","four","strict"):
        for x,y in zip(a,counts["R3",mode]):
            require(all(x[k]==y[k] for k in ("centres","before","both_eligible","both_before")),
                    "Mismatched control")
    print("Held blocks with higher primary rate than original:",
          sum(int(r["after"])>int(r["before"]) for r in a))
    if intervals:
        import numpy as np
        draws = np.random.default_rng(864800).integers(128,size=(8000,128))
        for key,den in [("after","centres"), ("both_after","both_eligible"),
                        ("losses","centres"), ("flips","centres")]:
            diff = np.array([int(x[key])-int(y[key]) for x,y in zip(a,b)],float)
            weights = np.array([int(x[den]) for x in a],float)
            if key in ("after","both_after"):
                diff /= weights
                weights[:] = 1
            q = 100*diff[draws].sum(1)/weights[draws].sum(1)
            lo,hi = np.percentile(q,[2.5,97.5])
            print(f"Balanced minus cautious, {key} {100*diff.sum()/weights.sum():+.3f} pp "
                  f"[{lo:+.3f}, {hi:+.3f}]")
    return sum(int(r["centres"]) for r in a)


def clocks(n):
    rows = read("clocks")
    modes = ("original","cautious","four","strict","balanced")
    require(len(rows)==55 and all(int(r["centres"])==n for r in rows), "Timing population")
    for mode in modes:
        t = [r for r in rows if r["mode"]==mode]
        require(sorted(int(r["run"]) for r in t)==list(range(11)), "Missing timing pair")
        require(sorted(int(r["slot"]) for r in t if int(r["run"]))==sorted(list(range(5))*2),
                "Unbalanced order")
    for col in ("cpu_ns","elapsed_ns"):
        def values(mode):
            return [int(r[col]) for r in sorted(rows,key=lambda r:int(r["run"]))
                    if int(r["run"]) and r["mode"]==mode]
        a,b = values("cautious"),values("balanced")
        require(min(a+b)>0,"Invalid clock")
        ratios = [x/y for x,y in zip(a,b)]
        print(f"{col} cautious {median(a)/1e6:.2f} ms, balanced {median(b)/1e6:.2f} ms, "
              f"paired speedup {median(ratios):.2f}x, faster in {sum(s>1 for s in ratios)}/10")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intervals",action="store_true",help="paired resampling with NumPy")
    areas()
    crossings()
    clocks(contrast(parser.parse_args().intervals))
