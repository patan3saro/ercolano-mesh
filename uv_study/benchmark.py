"""Reproduce the two-split experiment from the local .npz files from prepare.py."""
import argparse
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ercolano.flatten import (boundary, collisions, edges, flatten, length,
                              signed_area2, triangles)


def solve(p, g, q, t, method):
    if method == 'grid':
        return g.copy()
    if method in ('springs', 'ercolano'):
        return flatten(p, g, q, refine=method == 'ercolano')[0]
    import igl
    if method == 'arap':
        data = igl.ARAPData()
        data.max_iter = 50
        data.energy = igl.ARAP_ENERGY_TYPE_ELEMENTS
        igl.arap_precomputation(p, t.astype(np.int64), 2, np.array([0], 'i'), data)
        return igl.arap_solve(g[:1], data, g)
    if method != 'slim':
        raise ValueError(method)
    data = igl.slim_precompute(np.asfortranarray(p), np.asfortranarray(t),
                               np.asfortranarray(g), igl.SYMMETRIC_DIRICHLET,
                               np.zeros(0, 'i'), np.empty((0, 2)), 0.)
    return igl.slim_solve(data, 50)


def evaluate(p, q, t, u):
    if u.shape != (len(p), 2) or not np.isfinite(u).all():
        raise ValueError("Invalid UV coordinates")
    i, j = edges(t, len(p)).T
    e = 100 * np.abs(length(u[i]-u[j])/length(p[i]-p[j]) - 1)
    a, b, c = p[t.T]
    x, y = b-a, c-a
    area2 = length(np.cross(x, y))
    d = length(x)
    proj = (x*y).sum(axis=1)/d
    h = area2/d
    a, b, c = u[t.T]
    j0 = (b-a)/d[:, None]
    j1 = (c-a-j0*proj[:, None])/h[:, None]
    sigma = np.linalg.svd(np.stack((j0, j1), axis=2), compute_uv=False)
    sd = np.sum((sigma - 1/sigma)**2, axis=1)
    orientation = signed_area2(u, t)
    theta = (np.arange(32) + .5)*np.pi/64
    stretch = np.sqrt((sigma[:, :1]*np.cos(theta))**2 + (sigma[:, 1:]*np.sin(theta))**2)
    directional = np.average(np.abs(stretch-1).mean(1), weights=area2)
    # Area and energy use 3D area weights. Edge statistics count each edge once.
    return dict(vertices=len(p), triangles=len(t), edges=len(e),
                mean_pct=e.mean(), p95_pct=np.percentile(e, 95),
                directional_pct=100*directional, p99_pct=np.percentile(e, 99),
                max_pct=e.max(), over10=int((e > 10).sum()),
                area_mae_pct=100*np.abs(np.abs(orientation)-area2).sum()/area2.sum(),
                sd_excess=np.average(sd, weights=area2),
                nonpositive=int((orientation <= 0).sum()),
                boundary_pairs=len(collisions(u, boundary(q, len(p)))))


def experiment(folder, vc=None, maps=None, reuse=None):
    if maps is not None:
        maps.mkdir(exist_ok=True, parents=True)
    for f in sorted(folder.glob('PHerc*.npz')):
        z = np.load(f)
        p, g, q = z["P"], z["UV"], z["Q"]
        common = {}
        for diag in ["02", "13"]:
            t = triangles(q) if diag == "02" else q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
            for method in ["grid", "arap", "slim", "springs", "ercolano"] + (["flatboi"] if vc else []):
                name = f"{f.stem}_{method}_{diag}.npy"
                if method == "flatboi":
                    u = np.load(vc[diag] / (f.stem + ".npy"))
                elif reuse and method != "grid":
                    u = np.load(reuse/name)
                elif method in common:
                    u = common[method]
                else:
                    u = solve(p, g, q, t, method)
                    if method in ["springs", "ercolano"]:
                        common[method] = u
                if maps is not None:
                    np.save(maps/name, u)
                yield dict(case=f.stem, rank=int(z["rank"]), row=int(z["origin"][0]),
                           column=int(z["origin"][1]), split=diag, method=method,
                           **evaluate(p, q, t, u))


def save(path, rows):
    with open(path, "w", newline="") as out:
        writer = None
        for r in rows:
            if writer is None:
                writer = csv.DictWriter(out, list(r), lineterminator="\n")
                writer.writeheader()
            writer.writerow({k: format(x, ".12g") if isinstance(x, float) else x
                             for k, x in r.items()})
        if writer is None:
            raise ValueError("No prepared cases found")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cases", type=Path)
    ap.add_argument("results", type=Path)
    ap.add_argument("--save-maps", type=Path)
    ap.add_argument("--flatboi", type=Path, nargs=2, metavar=("EQUAL", "NATIVE"))
    args = ap.parse_args()
    external = dict(zip(["02", "13"], args.flatboi)) if args.flatboi else None
    save(args.results, experiment(args.cases, external, args.save_maps))
