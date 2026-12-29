"""Rebuild two figures from published Ercolano 1.16 counts using standard Python."""
import csv
from pathlib import Path
from statistics import mean
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
MODELS = {"input": "Initial trace", "VC": "VC3D separate",
          "ordered": "VC3D grouped", "spline": "Ercolano"}
PANELS = {"Small 16": "All 16 sites", "Moderate": "Moderate bends", "Extreme": "Extreme folds"}
INK, DIM, GREEN, RUST = "#102f44", "#41596b", "#03695d", "#9d3e1a"


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def summarize():
    rows = {}
    groups = {}
    for r in read("counts.csv"):
        site, model, panel = r["site"], r["model"], r["stratum"].title()
        if panel not in ("Moderate", "Extreme") or model not in MODELS:
            continue
        key = site, model, int(r["seed"])
        n, hit, far, keep = (int(r[c]) for c in ("n", "hit5", "far", "keep"))
        require(key not in rows and r["points"] == "10", key)
        require(n > 0 and min(hit, far) >= 0 and hit + far <= keep <= n, key)
        rows[key] = (n, hit, far, keep)
        detail = panel, r["scroll"], n
        require(groups.setdefault(site, detail) == detail, site)
    require(len(groups) == 16 and len(rows) == 320, "Unexpected trial count")
    rates = {}
    for site in groups:
        for model in MODELS:
            trials = [rows[site, model, i] for i in range(5)]
            rates[site, model] = tuple(mean(100 * r[k] / r[0] for r in trials)
                                       for k in (1, 2, 3))
    saved = {(r["panel"], r["model"]): r for r in read("results.csv")}
    panels = {}
    for panel in PANELS:
        sites = sorted(s for s in groups if panel == "Small 16" or groups[s][0] == panel)
        checks = sum(groups[s][2] * 5 for s in sites)
        averages = {}
        for model in MODELS:
            values = tuple(mean(rates[s, model][k] for s in sites) for k in range(3))
            ref = saved[panel, model]
            require(int(ref["evaluations"]) == checks and int(ref["sites"]) == len(sites), panel)
            for value, key in zip(values, ("hit5", "far", "keep")):
                require(abs(value - float(ref[key])) < 1e-7, (panel, model, key))
            averages[model] = values
        panels[panel] = sites, checks, averages
    return panels, groups, rates


class SVG:
    def __init__(self, h, title, description):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="930" height="{h}" '
            f'viewBox="0 0 930 {h}" font-family="Arial, Liberation Sans, sans-serif">',
            f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
        ]
        self.box(0, 0, 930, h, "#fff")
        self.label(26, 34, "ERCOLANO 1.16     /     PHerc. 306B and 1447", 17, GREEN, True)
        self.label(904, 34, "10 guides    ·    5 placements per site", 17, DIM, False, "end")
        self.label(26, 80, title, 34, INK, True)

    def label(self, x, y, msg, size=17, fill=INK, bold=False, align="start"):
        weight = 700 if bold else 400
        self.items.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
                          f'font-weight="{weight}" fill="{fill}">{escape(str(msg))}</text>')

    def box(self, x, y, w, h, fill):
        if w > 0:
            self.items.append(f'<rect x="{x:.3f}" y="{y}" width="{w:.3f}" height="{h}" fill="{fill}"/>')

    def save(self, name):
        (HERE / name).write_text("\n".join(self.items + ["</svg>", ""]), encoding="utf-8")


def overview(panels):
    chart = SVG(905, "How closely did each trace follow the reference?",
                "Each bar covers all test positions. Missing depths count as misses. "
                "On extreme folds Ercolano gave more matches and more large errors than either VC3D setting.")
    chart.label(26, 115, "Bars split all checks by absolute depth error in voxels. Each site has equal weight.", 20, DIM)
    colors = ("#007a69", "#83c6c3", "#c95a27", "#cfd9df")
    for x, label, color in zip((26, 215, 403, 610),
                               ("Within 5", "Over 5 to 10", "Over 10", "No unique depth"), colors):
        chart.box(x, 141, 19, 19, color)
        chart.label(x + 28, 157, label, 19, INK, True)
    for i, (panel, (sites, checks, averages)) in enumerate(panels.items()):
        y = 181 + 210 * i
        chart.box(26, y, 878, 40, "#eaf0f3")
        chart.label(37, y + 27, PANELS[panel], 22, INK, True)
        chart.label(252, y + 27, f"{checks:,} checks per method", 17, DIM)
        for x, col in zip((680, 783, 894), ("Within 5", "Over 10", "No depth*")):
            chart.label(x, y + 26, col, 17, INK, True, "end")
        for j, (model, label) in enumerate(MODELS.items()):
            hit, far, keep = averages[model]
            cy = y + 69 + j * 37
            chart.label(37, cy, label, 19, INK, model == "spline")
            x = 209
            for portion, color in zip((hit, keep - hit - far, far, 100 - keep), colors):
                chart.box(x, cy - 17, portion * 3.64, 21, color)
                x += portion * 3.64
            for tx, val in zip((680, 783, 894), (hit, far, 100 - keep)):
                chart.label(tx, cy, f"{val:.2f}%", 19, INK, model == "spline", "end")
    chart.box(26, 815, 878, 1, "#bed0da")
    chart.label(26, 846, "* Missing or ambiguous depths count as misses. A large error requires a measured depth.", 18, DIM)
    chart.label(26, 876, "Checks recur across placements. The 16 sites share two scans. Guide points are excluded.", 18, DIM)
    chart.save("depth_outcomes.svg")


def sites_chart(panels, groups, rates):
    chart = SVG(1024, "Five-voxel agreement at each site",
                "Mean percentages by site, and differences between Ercolano and each VC3D configuration.")
    chart.label(26, 115, "Each cell averages five trials. Differences use unrounded rates and are in percentage points.", 19, DIM)
    chart.box(26, 137, 878, 67, INK)
    chart.label(409, 161, "Within five voxels (%)", 18, "white", True, "middle")
    chart.label(772, 161, "Ercolano minus VC3D", 18, "white", True, "middle")
    columns = (286, 401, 518, 627, 760, 886)
    for x, label in zip((101, 185, *columns), ("Site", "n", "Initial", "Separate", "Grouped", "Ercolano",
                                                "Separate", "Grouped")):
        chart.label(x, 191, label, 17, "#fff", True, "end")
    for i, panel in enumerate(("Moderate", "Extreme")):
        y = 215 + 353 * i
        chart.box(26, y, 878, 36, "#dce9eb")
        chart.label(38, y + 25, PANELS[panel], 20, INK, True)
        for j, site in enumerate(panels[panel][0]):
            yy = y + 37 + 37 * j
            if j % 2:
                chart.box(26, yy, 878, 37, "#f2f6f7")
            if j == 4:
                chart.box(26, yy, 878, 1, "#acbec6")
            chart.label(38, yy + 25, site, 18)
            chart.label(185, yy + 25, groups[site][2], 18, DIM, False, "end")
            for x, model in zip(columns, MODELS):
                chart.label(x, yy + 25, f"{rates[site, model][0]:.2f}", 18, INK, model == "spline", "end")
            for x, model in zip(columns[4:], ("VC", "ordered")):
                d = rates[site, "spline"][0] - rates[site, model][0]
                color = GREEN if d > 0 else RUST if d < 0 else DIM
                chart.label(x, yy + 25, f"{d:+.2f}" if d else "0.00", 18, color, bool(d), "end")
    chart.box(26, 922, 878, 1, "#bed0da")
    chart.label(26, 949, "m = PHerc. 306B    ·    w = PHerc. 1447    ·    n = test positions per placement and method", 18, DIM)
    chart.label(26, 976, "Positive differences favor Ercolano. Both VC3D settings used the same guides as Ercolano.", 18, DIM)
    chart.label(26, 1003, "Missing or ambiguous depths count as misses. Some sites were used during development.", 18, DIM)
    chart.save("depth_sites.svg")


if __name__ == "__main__":
    panels, groups, rates = summarize()
    overview(panels)
    sites_chart(panels, groups, rates)
