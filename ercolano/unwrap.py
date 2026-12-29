"""Export a separate UV proposal from an existing, traced tifxyz patch."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from .charts import chart, full_cells, triangles
from .flatten import edges, flatten, length, signed_area2
from .tifxyz import read_tifxyz


def obj(path, p, u, t):
    # One isotropic scaling and a single V flip (raster rows point down).
    uv = (u - u.min(axis=0)) / np.ptp(u, axis=0).max()
    uv[:, 1] = 1 - uv[:, 1]
    with path.open('x', encoding='ascii') as f:
        f.write("# XYZ in input voxels. Texture V points up. See chart.npz for metric UV.\n")
        np.savetxt(f, p, fmt="v %.17g %.17g %.17g")
        np.savetxt(f, uv, fmt="vt %.17g %.17g")
        np.savetxt(f, np.repeat(t+1, 2, axis=1), fmt="f %d/%d %d/%d %d/%d")


def export(src, dst, window=None, split='13', quick=False):
    src, dst = Path(src), Path(dst)
    if dst.exists() or dst.is_symlink():
        raise FileExistsError(dst)
    if src.resolve() in dst.resolve().parents:
        raise ValueError("Choose a destination outside the input segment")
    p, mask, meta = read_tifxyz(src)
    if meta['scale'][0] != meta['scale'][1]:
        raise ValueError("An isotropic sampling grid is required")
    if (src/'mask.tif').exists():
        with Image.open(src/'mask.tif') as im:
            values = np.asarray(im)
        if values.shape != mask.shape or values.dtype != np.uint8:
            raise ValueError("Expected one uint8 mask plane matching the input grid")
        mask &= values == 255
    h, w = mask.shape
    y, x, ny, nx = window if window is not None else (0, 0, h-1, w-1)
    if min(y, x) < 0 or min(ny, nx) < 1 or y+ny >= h or x+nx >= w:
        raise ValueError("Window must lie inside the grid. Give height and width in cells")
    if split not in ('13', '02'):
        raise ValueError("split must be 13 or 02")
    sl = np.s_[y:y+ny+1, x:x+nx+1]
    step = 1./meta['scale'][0]
    xyz, grid, q, ij = chart(p[sl][..., ::-1], mask[sl], step)
    steps, rounds = (8, 1) if quick else (50, 5)
    uv, info = flatten(xyz, grid, q, steps=steps, rounds=rounds)
    t = triangles(q) if split == '02' else q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
    i, j = edges(t, len(xyz)).T
    target = length(xyz[i]-xyz[j])
    info.update(split=split, step=step, window_cells=[y, x, ny, nx],
                vertices=len(xyz), edges=len(i), triangles=len(t), cells=len(q),
                complete_input_cells=int(full_cells(mask[sl]).sum()),
                nonpositive=int((signed_area2(uv, t) <= 0).sum()), steps=steps, rounds=rounds)
    for name, pos in [('grid', grid), ('output', uv)]:
        err = 100*np.abs(length(pos[i]-pos[j])/target-1)
        info[name] = dict(mean_pct=float(err.mean()), p95_pct=float(np.percentile(err, 95)),
                          max_pct=float(err.max()), over10=int((err > 10).sum()))
    dst.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(dst/'chart.npz', P=xyz, UV=uv, grid=grid, Q=q, F=t,
                        ij=ij + [y, x], step=step)
    obj(dst/'chart.obj', xyz, uv, t)
    (dst/'report.json').write_text(json.dumps(info, indent=2, allow_nan=False)+'\n')
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--window", nargs=4, type=int, metavar=("ROW", "COL", "HEIGHT", "WIDTH"))
    parser.add_argument("--split", choices=['13', '02'], default='13')
    parser.add_argument("--quick", action="store_true", help="8 projections and one refinement")
    args = parser.parse_args()
    print(json.dumps(export(args.source, args.destination, args.window, args.split, args.quick), indent=2))


if __name__ == "__main__":
    main()
