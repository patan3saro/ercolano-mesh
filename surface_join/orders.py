"""Compare the two PHerc. 800 priority runs and plot the common strip inputs."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def records(root, tag, reference, other):
    primary = read(root/tag/"windings.csv")
    yield [reference, "Reference", "all", sum(int(r["complete_faces"]) for r in primary),
           sum(float(r["area_cm2"]) for r in primary), ""]
    patches = read(root/tag/"patches.csv")
    if len(patches) != 28:
        raise ValueError("incomplete strip run")
    for r in patches:
        yield [reference, "Max-Unroll", r["strip"], int(r["faces"]),
               float(r["area_cm2"]), float(r["all_trusted_cm2"])]
    for r in read(root/(tag+"-more")/"more.csv"):
        key = r["chart"]
        source = {"w": other, "z": "Spiral Fitter", "p": "SheetStack"}[key[0]]
        yield [reference, source, key, int(r["selected_faces"]), float(r["cm2"]), ""]


def draw(rows, output, width):
    import matplotlib.pyplot as plt
    ink, grey = "#102f41", "#4b6471"
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.1), sharex=True, sharey=True)
    fig.subplots_adjust(left=.075, right=.972, top=.760, bottom=.185, hspace=.45)
    fig.text(.045, .922, "Which strips add the most candidate area?", size=20,
             weight="bold", color=ink)
    fig.text(.046, .866, "PHerc. 800    /    Max-Unroll strips after excluding overlap with the indicated reference",
             size=11, color=grey)
    fig.text(.046, .803, "Area in cm²", size=10, color=grey)
    for x, color, label in [(.575, "#14686c", "Four trusted corners"),
                            (.761, "#e39c49", "Includes likely corners")]:
        fig.text(x, .798, "■", color=color, size=17)
        fig.text(x+.023, .803, label, size=9.5, color=ink)
    for ax, name in zip(axes, ["SheetWalk", "TurnLinks"]):
        strips = [r for r in rows if r[0] == name and r[1] == "Max-Unroll"]
        total = np.array([r[4] for r in strips])
        trusted = np.array([r[5] for r in strips])
        pos = np.arange(len(strips))
        ax.bar(pos, trusted, width=.74, color="#14686c")
        ax.bar(pos, total-trusted, bottom=trusted, width=.74, color="#e39c49")
        i = int(total.argmax())
        ax.text(i, total[i]+2.5, f"{total[i]:.2f}", ha="center", weight="bold",
                color=ink, size=9.5)
        ax.set_title(f"{name} first     +{total.sum():,.2f} cm² from the strips",
                     loc="left", size=12, color=ink, weight="bold")
        ceiling = 81 if width == 8 else 101
        ax.set(ylim=(0, ceiling), xlim=(-.75, 27.75), yticks=range(0, ceiling-1, 20))
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dce5e7", linewidth=.7)
        ax.tick_params(length=0, colors=grey, labelsize=9, pad=5)
    axes[-1].set_xticks(pos, [f"{i:02}" for i in pos])
    fig.text(.076, .097, "Strip number    /    outer end to core", color=ink, size=10)
    fig.text(.076, .041, f"{width}-voxel bins   ·   Six-voxel margin   ·   At least nine faces per patch   ·   No bridge vertices",
             color=grey, size=10)
    fig.savefig(output, dpi=165, facecolor="white")
    plt.close(fig)


def run(root, out):
    settings = [json.loads((root/tag/"settings.json").read_text()) for tag in ("sw", "tl")]
    width = settings[0]["bin_width"]
    if width not in (4, 8) or any(
        (s["bin_width"], s["margin"], s["minimum"]) != (width, 6, 9) for s in settings
    ):
        raise ValueError("use matching 4- or 8-voxel bins, margin 6 and minimum 9")
    out.mkdir(parents=True, exist_ok=False)
    rows = [*records(root, "sw", "SheetWalk", "TurnLinks"),
            *records(root, "tl", "TurnLinks", "SheetWalk")]
    with (out/"order.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["reference", "source", "chart", "faces", "cm2", "strip_all_trusted_cm2"])
        writer.writerows(rows)
    for ref in ("SheetWalk", "TurnLinks"):
        subset = [r for r in rows if r[0] == ref]
        print(ref, "candidate increment", sum(r[4] for r in subset[1:]),
              "gross cm²", sum(r[4] for r in subset))
    draw(rows, out/"order.png", width)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.runs, args.output)
