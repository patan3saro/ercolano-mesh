"""Locate unwrapped landmarks on a PHerc. 800 tifxyz chart, in native voxels."""
import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PITCH = {"SheetWalk": 18, "TurnLinks": 20}
SIDE = 28


def sample(grid, col, row):
    """Interpolate surface positions on cells split along the (1,0) to (0,1) diagonal."""
    grid = np.asarray(grid)
    if grid.ndim != 3 or grid.shape[-1] != 3:
        raise ValueError("Expected (height, width, 3) vertex positions")
    col, row = np.broadcast_arrays(np.asarray(col, float), np.asarray(row, float))
    valid = (col >= 0) & (row >= 0) & (col < grid.shape[1]-1) & (row < grid.shape[0]-1)
    if not valid.all():
        raise ValueError("Point outside the chart")
    x, y = col.astype(int), row.astype(int)
    vertices = grid[y[..., None] + [0, 0, 1, 1], x[..., None] + [0, 1, 0, 1]]
    complete = np.isfinite(vertices).all(axis=(-1, -2)) & (vertices >= 0).all(axis=(-1, -2))
    u, v = col-x, row-y
    last = np.maximum(0, u+v-1)
    weights = np.stack([1-u-v+last, u-last, v-last, last], axis=-1)
    clean = np.where(complete[..., None, None], vertices, 0.)
    xyz = np.sum(clean * weights[..., None], axis=-2)
    return np.where(complete[..., None], xyz, np.nan)


def verify(grid, point):
    """Check that the UV and XY markers identify the same position in the scan."""
    step = PITCH[point["chart_source"]]
    col = int(point["col0"]) + float(point["u"]) / step
    row = int(point["row0"]) + SIDE - float(point["v"]) / step
    xyz = sample(grid, col, row)
    expected = np.array([float(point[k]) for k in "xyz"])
    error = np.linalg.norm(xyz-expected)
    if not np.isfinite(error) or error > 0.001:
        raise ValueError(f"Check the input chart and orientation. Residual {error} voxels")
    return xyz, error


def records(path=HERE / "landmarks.csv"):
    with Path(path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plate", choices=list("ABCD"))
    parser.add_argument("chart", type=Path, help="directory with x.tif, y.tif, z.tif")
    parser.add_argument("--points", type=Path, default=HERE / "landmarks.csv",
                        help="landmark CSV for these plates (defaults to Q+)")
    args = parser.parse_args()
    planes = []
    for axis in "xyz":
        with Image.open(args.chart / (axis + ".tif")) as image:
            planes.append(np.array(image))
    grid = np.stack(planes, axis=-1)
    points = [p for p in records(args.points) if p["plate"] == args.plate]
    if not points:
        parser.error(f"No landmarks found for plate {args.plate} in {args.points}")
    for point in points:
        xyz, error = verify(grid, point)
        print(args.plate, point["arrow"], point["status"], xyz.round(4),
              f"residual {error:.6f} voxels")


if __name__ == "__main__":
    main()
