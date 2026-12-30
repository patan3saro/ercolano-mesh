"""Find separated face patches on secondary tifxyz grids. Do not retriangulate gaps."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image
from guard import Guard, complete


def read(folder):
    def layer(filename):
        with Image.open(folder / filename) as im:
            return np.array(im)
    points = np.stack([layer(k + ".tif") for k in "xyz"], axis=-1).astype("f4")
    if points.ndim != 3 or min(points.shape[:2]) < 2:
        raise ValueError(f"{folder} is not a two-dimensional grid")
    valid = np.isfinite(points).all(axis=2) & (points >= 0).all(axis=2)
    mask = folder / "mask.tif"
    selected = (layer("mask.tif") > 0) if mask.is_file() else valid
    if selected.shape != valid.shape:
        raise ValueError("mask.tif must match x.tif")
    return points, complete(valid), complete(valid & selected)


def geometry(points, support, step):
    """Face areas in square voxels, and a shape filter for incoming faces."""
    if not np.isfinite(step) or step <= 0:
        raise ValueError("supply positive nominal spacing")
    area = np.zeros(support.shape, dtype=np.float64)
    clean = np.zeros_like(support, dtype=bool)
    dot = lambda u, v: np.einsum("ij,ij->i", u, v)
    for row in range(0, len(area), 64):
        y, x = np.where(support[row:row+64])
        y += row
        a, b, c, d = (points[y+j, x+i].astype(float) for j, i in
                      [(0, 0), (0, 1), (1, 0), (1, 1)])
        u, v = np.cross(b-a, c-a), np.cross(c-d, b-d)
        f, g = np.sqrt(dot(u, u)), np.sqrt(dot(v, v))
        area[y, x] = (f + g)/2
        ok = (dot(u, v) > 0.9*f*g)
        for t in (f, g):
            ok &= (t > 0.25*step**2) & (t < 2.25*step**2)
        for e in (b-a, c-a, b-d, c-d):
            ok &= dot(e, e) <= (1.5*step)**2
        clean[y, x] = ok
    return area, clean


def write_obj(path, xyz, mask):
    """Write exactly two triangles per selected face in native XYZ units."""
    y, x = np.where(mask)
    start = y*xyz.shape[1]+x
    verts, ids = np.unique(start[:, None]+[0, 1, xyz.shape[1], xyz.shape[1]+1],
                           return_inverse=True)
    with path.open("x", encoding="ascii") as f:
        np.savetxt(f, xyz.reshape(-1, 3)[verts], "v %.9g %.9g %.9g")
        faces = ids.reshape(-1, 4)[:, [0, 1, 2, 3, 2, 1]].reshape(-1, 3)+1
        np.savetxt(f, faces, "f %d %d %d")


def run(args):
    guard = Guard(args.extent, args.bin_width, args.library)
    if not np.isfinite(args.voxel_um) or args.voxel_um <= 0:
        raise ValueError("voxel size must be positive")
    names = [p.name for p in args.charts]
    if len(set(names)) != len(names):
        raise ValueError("chart folder names must be distinct")
    if args.expand and args.anchor:
        raise ValueError("use either --expand or --anchor")
    if not args.expand and not args.anchor:
        raise ValueError("provide --anchor or --expand")
    base = args.charts if args.expand else args.anchor
    for folder in base:
        if args.expand and not (folder/"mask.tif").is_file():
            raise ValueError("--expand requires mask.tif on each chart")
        p, _, occupied = read(folder)
        guard.add(p, occupied)
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    with (out/"areas.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["chart", "input_faces", "input_cm2", "proposed_faces",
                         "proposed_cm2", "selected_faces", "selected_cm2"])
        for folder in args.charts:
            p, valid, marked = read(folder)
            area, shape = geometry(p, valid, args.step)
            area *= (args.voxel_um/10000)**2
            start = marked if args.expand else np.zeros_like(marked)
            eligible = shape & ((valid & ~marked) if args.expand else marked)
            patches = guard.remaining(p, eligible, args.margin, args.minimum)
            guard.add(p, patches)
            np.savez_compressed(out/(folder.name+".npz"), initial=start, keep=patches)
            if args.obj and patches.any():
                write_obj(out/(folder.name+".obj"), p, patches)
            writer.writerow([folder.name, int(start.sum()), area[start].sum(),
                             int(eligible.sum()), area[eligible].sum(),
                             int(patches.sum()), area[patches].sum()])
    (out/"settings.json").write_text(json.dumps(vars(args), default=str, indent=2)+"\n")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("charts", type=Path, nargs="+", help="donor directories in priority order")
    parser.add_argument("--anchor", type=Path, action="append", help="reserve this chart first")
    parser.add_argument("--expand", action="store_true", help="test unmarked faces of the same charts")
    parser.add_argument("--extent", type=int, nargs=3, required=True, metavar=("X", "Y", "Z"))
    parser.add_argument("--voxel-um", type=float, required=True, help="isotropic spacing")
    parser.add_argument("--step", type=float, required=True, help="nominal grid step in voxels")
    parser.add_argument("--bin-width", type=float, default=8)
    parser.add_argument("--margin", type=float, default=6)
    parser.add_argument("--minimum", type=int, default=9)
    parser.add_argument("--library", type=Path, help="path to compiled boxes library")
    parser.add_argument("--obj", action="store_true", help="export selected patches as OBJ")
    parser.add_argument("--output", type=Path, required=True, help="fresh output directory")
    return parser.parse_args()


if __name__ == "__main__":
    run(arguments())
