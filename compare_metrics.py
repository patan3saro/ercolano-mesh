"""Recalculate the comparisons in BENCHMARKS.md. Standard library unless --plot."""
import argparse
import csv
from pathlib import Path
from statistics import mean, median
from math import isclose

ROOT = Path(__file__).resolve().parent
# Historical aggregates from the local checks in README.md, in original cm².
CT = [
    ("Central edge", 18579.59, 6939.53, 12170.52, "1.52"),
    ("Higher confidence", 7935.93, 3616.98, 5641.63, "1.51"),
    ("All five probes", 7935.93, 2040.59, 3261.47, "1.51"),
]


def rows(name):
    with (ROOT/name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def percent(before, after):
    return 100 * (after / before - 1)


def report():
    def contrast(label, a, b):
        print(f"{label:43s} {a:12.5f} -> {b:12.5f}  {percent(a, b):+8.2f}%")

    print("Signed relative change. A decrease is preferable for time and error.")
    original = (ROOT/"README.md").read_text(encoding="utf-8")
    for title, total, a, b, version in CT:
        if not (0 < a <= b <= total and all(f"{v:,.2f}" in original for v in (a, b, total))):
            raise ValueError(f"Check historical figures for {title}")
        contrast(title + " / " + version, a, b)
        print(f"    Share of input {100*a/total:.2f}% -> {100*b/total:.2f}%")
    for name, a, b in [
        ("Central edge 1.51, broad", 6939.53, 11575.06),
        ("Short paths", 3749, 5423),
        ("Dominant edge / voxels", 3.69, 2.71),
        ("Falling edge / voxels", 3.79, 2.28),
        ("Rising edge / voxels", 3.46, 7.31),
        ("Peak / voxels", 3.05, 4.37),
        ("Trace RMS / three", 1.23, 1.07),
        ("Trace RMS / five", 1.86, 1.49),
        ("Trace RMS / seven", 2.13, 1.52),
        ("7 x 7 gap / mean of two lines", 1.886, 1.460),
        ("7 x 7 gap / squared Laplacian", 1.500, 1.460),
        ("3 x 3 gap / mean of two lines", 1.326, 1.163),
        ("3 x 3 gap / squared Laplacian", 1.182, 1.163),
        ("Tracing backend / ms", 551, 237),
        ("Guide checks / ms", 120.19, 45.22),
    ]:
        contrast(name, a, b)

    charts = rows("surface_join/evidence/pages.csv")
    start = sum(float(r["input_cm2"]) for r in charts)
    contrast("Pages / cm²", start, start + sum(float(r["selected_cm2"]) for r in charts))
    updated = rows("surface_join/evidence/pages_oriented.csv")
    if len(charts) != 82 or len(updated) != 82:
        raise ValueError("Missing pages")
    for a, b in zip(charts, updated):
        if any(a[k] != b[k] for k in a if not k.startswith("selected")):
            raise ValueError("The page inputs changed")
    old_area = sum(float(r["selected_cm2"]) for r in charts)
    new_area = sum(float(r["selected_cm2"]) for r in updated)
    contrast("Pages / selected cm²", old_area, new_area)
    contrast("Pages / oriented cm²", start, start + new_area)
    print(sum(float(b["selected_cm2"]) > float(a["selected_cm2"])
              for a, b in zip(charts, updated)), "pages have larger selections")

    values = rows("surface_join/evidence/expansion.csv")
    sizes = rows("surface_join/evidence/expansion_sizes.csv")
    for row in values:
        tag = row["setting"]
        base = float(row["starting_cm2"])
        gross = float(row["gross_cm2"])
        area = sum(float(r["cm2"]) for r in sizes if r["setting"] == tag)
        other = float(row["boundary_triangles_cm2"]) + float(row["local_faces_cm2"])
        if not (isclose(area, float(row["patches_cm2"]), abs_tol=1e-6) and
                isclose(base + area + other, gross, abs_tol=1e-6) and
                isclose(percent(base, gross), float(row["increase_pct"]), abs_tol=1e-6)):
            raise ValueError(f"Inconsistent totals for {tag}")
        contrast(f"Gross / {tag}", base, gross)
        if tag == "permissive":
            for cutoff in (1, 9, 64, 1000):
                large = sum(float(r["cm2"]) for r in sizes
                            if r["setting"] == tag and int(r["min_faces"]) >= cutoff)
                print(f"At least {cutoff:4d} grid faces, gross {base+large:.2f} cm²")
    a, b = [float(r["patches_cm2"]) for r in values[:2]]
    contrast("Oriented vs boxes / retained patches", a, b)
    contrast("Oriented vs boxes / gross", base+a, base+b)
    for bins in ("4", ""):
        source = rows(f"surface_join/evidence/order{bins}.csv")
        for key in sorted({r["reference"] for r in source}):
            run = [r for r in source if r["reference"] == key]
            if run[0]["source"] != "Reference":
                raise ValueError("Missing starting surface")
            start = float(run[0]["cm2"])
            contrast(f"{key} / {bins or 8} voxels", start, sum(float(r["cm2"]) for r in run))
            if key == "SheetWalk" and bins == "4":
                sizes = rows("surface_join/evidence/component_sizes.csv")
                for tag in ("comparison", "exploratory"):
                    sub = [r for r in sizes if r["setting"] == tag]
                    area = sum(float(r["area_cm2"]) for r in sub)
                    if tag == "comparison" and not isclose(area, sum(float(r["cm2"]) for r in run[1:]), abs_tol=1e-6):
                        raise ValueError("Component totals disagree")
                    contrast(tag, start, start + area)

    for sample, size, split in [("atlas", 82, "13"), ("replication", 15, "02")]:
        data = [r for r in rows(f"uv_study/{sample}.csv") if r["split"] == split]
        if sample == "atlas":
            data.extend(r for r in rows("uv_study/quick.csv") if r["case"].startswith("PHerc0800_"))
        for metric in ("mean_pct", "area_mae_pct", "p95_pct"):
            for target in ("ercolano", "quick") if sample == "atlas" else ("ercolano",):
                for ref in ("flatboi", "arap"):
                    def read(arm):
                        return {r["case"]:float(r[metric]) for r in data if r["method"] == arm}
                    a, b = read(ref), read(target)
                    if not (a.keys() == b.keys() and len(a) == size):
                        raise ValueError("Different comparison sets")
                    contrast(f"{sample} {ref}/{target} {metric}", mean(a.values()), mean(b.values()))
    for suffix, sample, expected in (("", "PHerc. 800", 24), ("_other", "Five other scrolls", 60)):
        pairs = {}
        for r in rows(f"uv_study/flatboi/timing/evidence{suffix}/runs.csv"):
            if int(r["warmup"]) or r["arm"] not in ("quick", "early"):
                continue
            pair = pairs.setdefault((r["case"], r["block"]), {})
            if r["arm"] in pair:
                raise ValueError(f"Duplicate timing for {sample}")
            pair[r["arm"]] = r
        if len(pairs) != expected or any(set(p) != {"quick", "early"} for p in pairs.values()):
            raise ValueError(f"Incomplete timing pairs for {sample}")
        for clock, label in (("process_ns", "process CPU"), ("wall_ns", "elapsed")):
            early = [int(p["early"][clock]) for p in pairs.values()]
            quick = [int(p["quick"][clock]) for p in pairs.values()]
            if min(early + quick) <= 0:
                raise ValueError(f"Invalid {label} timing for {sample}")
            speed = [a / b for a, b in zip(early, quick)]
            diff = [percent(a, b) for a, b in zip(early, quick)]
            print(f"{sample} {label}, quick {median(quick)/1e6:.2f} ms vs early stop "
                  f"{median(early)/1e6:.2f} ms, median speedup {median(speed):.2f}x, "
                  f"paired change {median(diff):+.2f}%, "
                  f"faster in {sum(v < 0 for v in diff)}/{len(diff)} pairs")
    reading = rows("reading_counts.csv")
    for r in reading:
        if r["surface"] == "spline":
            key = r["reader"], r["region"]
            group = [s for s in reading if (s["reader"], s["region"]) == key]
            for ref in ("input", "touchup", "M7"):
                a = r["before"] if ref == "input" else next(s["after"] for s in group if s["surface"] == ref)
                contrast(f"{key[0]} {key[1]} vs {ref}", int(a), int(r["after"]))


def plot(path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    ink, grey = "#102f41", "#445f6f"
    blue, green = "#728ca1", "#08716b"
    fig = plt.figure(figsize=(11.8, 6.4), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()

    def label(x, y, value, size, color=ink, bold=False, align="left"):
        ax.text(x, y, value, fontsize=size, color=color, ha=align, va="center",
                weight="bold" if bold else "normal")
    label(.04, .918, "How much input area passes the CT check?", 21, bold=True)
    label(.04, .845, "PHerc. 800    /    Same input faces and original 3D area weights before and after each correction", 11, grey)
    for x, name, color in [(.328, "Input", blue), (.445, "Ercolano", green)]:
        ax.add_patch(Rectangle((x, .756), .014, .026, color=color))
        label(x+.023, .768, name, 10.5, grey)
    label(.96, .768, "Relative gain", 10.5, grey, align="right")
    for j, (title, total, a, b, version) in enumerate(CT):
        y = .639 - j*.195
        ax.plot([.04,.96], [y+.09]*2, color="#e2e8eb", lw=.9)
        label(.04, y+.029, title, 13, bold=True)
        label(.04, y-.024, f"{total:,.2f} cm²  /  v{version}", 10.5, grey)
        for value, off, color in [(a,.032,blue), (b,-.032,green)]:
            width = .465 * value / total
            ax.add_patch(Rectangle((.328, y+off-.021), .465, .042, color="#edf2f4"))
            ax.add_patch(Rectangle((.328, y+off-.021), width, .042, color=color))
            label(.338+width, y+off, f"{value/total:.1%}", 10, ink, True)
        label(.96, y, f"{percent(a,b):+.2f}%", 16, green, True, "right")
    label(.04, .102, "Bars show the share passing on each input. A gain of 75.38% moves the share from 37.35% to 65.50%.", 10, grey)
    label(.04, .052, "The tests overlap. Local CT agreement cannot establish unique surface area, sheet identity or readability.", 10, grey)
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    report()
    if args.plot:
        plot(args.plot)
