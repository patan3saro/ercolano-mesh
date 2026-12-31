"""Draw the process-time ratios from the two paired flattening studies."""
import csv
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
TIMING = HERE.parents[1] / "uv_study" / "flatboi" / "timing"


def pairs(folder):
    data = {}
    with (TIMING/folder/"runs.csv").open(newline="",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not int(r["warmup"]) and r["arm"] in ("quick","early"):
                key = (r["case"], int(r["block"]))
                data.setdefault(key,{})[r["arm"]] = int(r["process_ns"])
    return sorted(item["early"]/item["quick"] for item in data.values())


def figure():
    samples = [("PHerc. 800", pairs("evidence")),("Five other scrolls", pairs("evidence_other"))]
    xmax = max(4, int(max(max(v) for _,v in samples))+1)
    x = lambda ratio: 298 + (ratio-.5)*672/(xmax-.5)
    assert min(min(v) for _,v in samples) >= .5
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="445" viewBox="0 0 1160 445" role="img">',
             '<title>Quick flattening compared with early-stopped Flatboi on one logical CPU</title>',
             '<desc>Each circle represents a matched run. Diamonds mark median CPU speedups of 1.85 and 1.87 times.</desc>',
             '<rect width="1160" height="445" rx="14" fill="#f7f6f1"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="#153941">',
             '<text x="35" y="46" font-size="29" font-weight="bold">Flattening the same patch on one CPU</text>',
             '<text x="35" y="82" font-size="19">Flatboi with early stopping ÷ Ercolano quick   ·   Process time per matched run</text>']
    for tick in range(1,xmax+1):
        col = "#526669" if tick==1 else "#c9d5d4"
        lines += [f'<path d="M{x(tick):.1f} 123 v211" stroke="{col}" stroke-width="1.5"/>',
                  f'<text x="{x(tick):.1f}" y="363" text-anchor="middle" font-size="18">{tick}×</text>']
    lines.append(f'<text x="{x(1):.1f}" y="114" text-anchor="middle" font-size="16">Equal time</text>')
    for i,(label,ratios) in enumerate(samples):
        y = 172 + i*110
        faster = sum(r>1 for r in ratios)
        lines += [f'<text x="35" y="{y-5}" font-size="21" font-weight="bold">{label}</text>',
                  f'<text x="35" y="{y+23}" font-size="17">Faster in {faster} of {len(ratios)} pairs</text>']
        points = []
        for ratio in ratios:
            px = x(ratio)
            for dy in [0,-9,9,-18,18,-27,27,-36,36,-45,45]:
                if all((px-a)**2+(dy-b)**2>=80 for a,b in points):
                    break
            points.append((px,dy))
            fill = "#177f76" if ratio>1 else "#ac5533"
            lines.append(f'<circle cx="{px:.2f}" cy="{y+dy}" r="4" fill="{fill}" opacity=".85"/>')
        m = median(ratios)
        lines += [f'<path d="M{x(m):.2f} {y-48} l8 9 -8 9 -8 -9 z" fill="#efb44b" stroke="#16383e" stroke-width="2"/>',
                  f'<text x="1067" y="{y+2}" text-anchor="middle" font-size="31" font-weight="bold">{m:.2f}×</text>',
                  f'<text x="1067" y="{y+25}" text-anchor="middle" font-size="16">median</text>']
    lines += ['<text x="35" y="411" font-size="18">Each dot is one pair. Diamonds mark medians. Values above 1× favour Ercolano quick.</text>',
              '</g></svg>']
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    (HERE/"speed.svg").write_text(figure(),encoding="utf-8")
