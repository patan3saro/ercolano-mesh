"""Generate the README figure from the published paired counts (Pillow)."""
import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).parent
ink = "#172F40"
muted = "#455F70"
teal = "#006E65"
blue = "#35618A"
rust = "#94412C"


def draw_chart():
    with (D / "reading_counts.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    canvas = Image.new("RGB", (1480, 1100), "white")
    draw = ImageDraw.Draw(canvas)

    def label(x, y, value, size=34, color=ink, bold=False, anchor="lt"):
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        font = ImageFont.truetype(name, size)
        rect = draw.textbbox((x, y), value, font=font, anchor=anchor)
        if min(rect[:2]) < 0 or rect[2] > canvas.width or rect[3] > canvas.height:
            raise ValueError(value)
        draw.text((x, y), value, fill=color, font=font, anchor=anchor)

    label(48, 36, "Agreement with a published tracing", 55, bold=True)
    label(50, 121, "PHerc. 306B    /    Share of marked pixels recovered at a fixed selection size", 34, muted)
    for i, (name, reader, title) in enumerate((
        ("compact", "V5", "Known omicron, compact crop"),
        ("full", "V4", "Same omicron, wider context"),
        ("adjacent", "V4", "Adjacent region, wider context"),
    )):
        ys = 209 + 254*i
        selected = {r["surface"]: r for r in rows if r["region"] == name and r["reader"] == reader}
        a = selected["spline"]
        k = int(a["k"])
        label(50, ys, title, 36, bold=True)
        label(1430, ys, f"Reader {reader}    /    {k:,} marked", 34, muted, anchor="rt")
        for j, (tag, count, color) in enumerate((
            ("Initial", a["before"], muted),
            ("Ercolano", a["after"], teal),
            ("Warner & Bodill", selected["touchup"]["after"], blue),
            ("M7-based", selected["M7"]["after"], rust),
        )):
            y = ys + 57 + 43*j
            frac = int(count) / k
            label(50, y, tag, 30, color, j == 1)
            draw.rectangle((361, y+3, 1170, y+24), fill="#E8EEF1")
            draw.rectangle((361, y+3, 361 + round(809*frac), y+24), fill=color)
            label(1430, y, f"{100*frac:.2f}%", 31, color, True, "rt")
    label(50, 979, "Each bar starts at zero. The full track represents all marked pixels.", 32, muted)
    label(50, 1034, "One known defect. The two omicron crops overlap. Compare within each panel.", 31, muted)
    canvas.save(D / "reading.png", optimize=True)


if __name__ == "__main__":
    draw_chart()
