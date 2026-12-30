"""Reproduce the PHerc. 800 strip and donor experiment from local source files."""
import argparse
import csv
import io
import json
from pathlib import Path
import subprocess
import tarfile
import numpy as np
from PIL import Image
from guard import Guard, complete
from join import read, geometry, write_obj

PITCH = 0.000864  # cm per voxel
# PHerc. 800 charts with over 50% splits in at least 20 post-repair pairs.
SET_ASIDE = {"z12272_w100", "z13472_w040", "z13472_w060", "z5664_w060", "z6272_w080"}


def strip(path):
    import tifffile
    planes = {}
    with subprocess.Popen(["zstd", "-dc", str(path.resolve())], stdout=subprocess.PIPE) as dec:
        with tarfile.open(fileobj=dec.stdout, mode="r|") as archive:
            for item in archive:
                k = Path(item.name).name
                if k not in ("x.tif", "y.tif", "z.tif", "grade.png", "meta.json"):
                    continue
                if not item.isfile() or item.size > 140_000_000 or k in planes:
                    raise ValueError(f"unexpected archive entry {k}")
                stream = io.BytesIO(archive.extractfile(item).read())
                if k.endswith(".tif"):
                    planes[k] = tifffile.imread(stream)
                elif k.endswith(".png"):
                    planes[k] = np.asarray(Image.open(stream))
                else:
                    planes[k] = json.load(stream)
        if dec.wait():
            raise ValueError("could not decompress strip")
    if not planes["meta.json"]["volume"].startswith("20250521135224-8.640um"):
        raise ValueError("different volume")
    points = np.stack([planes[k+".tif"] for k in "xyz"], axis=-1).astype("f4", copy=False)
    grades = planes["grade.png"]
    if grades.shape != points.shape[:2] or np.max(grades)>3:
        raise ValueError("unexpected grades")
    return points, grades


def boundary(points, valid, first):
    """Use only the triangle opposite a single absent or unsupported corner."""
    a = valid.astype(np.uint8)
    counts = a[:-1, :-1] + a[1:, :-1] + a[:-1, 1:] + a[1:, 1:]
    counts[:, :first] = 0
    y, x = np.where(counts == 3)
    r = y[:,None]+[0,0,1,1]
    c = x[:,None]+[0,1,0,1]
    missing = np.argmin(valid[r,c], axis=1)
    p = points[r,c].astype(float)
    i = np.arange(len(y))
    j = 3-missing
    origin, u, v = p[i,j], p[i,j^1], p[i,j^2]
    area = np.linalg.norm(np.cross(u-origin, v-origin),axis=1)*0.5
    ok = ((area > 8) & (area < 72) & (np.linalg.norm(u-origin,axis=1) <= 12)
          & (np.linalg.norm(v-origin,axis=1) <= 12)
          & (np.linalg.norm(u-v,axis=1) <= 12*np.sqrt(2)))
    return (np.stack([origin[ok],u[ok],v[ok]],axis=1), area[ok],
            np.stack([y[ok],x[ok],missing[ok]],axis=1))


def reserve_triangles(guard, triangles):
    if not len(triangles):
        return
    # A repeated vertex leaves the box unchanged. Ignore artificial spacer rows.
    strip_grid = triangles[:,[0,1,2,0]].reshape(-1,2,3)
    selected = np.zeros((len(strip_grid)-1,1), dtype=bool)
    selected[::2] = True
    guard.add(strip_grid,selected)


def build(args):
    out=args.output
    out.mkdir(exist_ok=False, parents=True)
    guard=Guard((9867,9867,24298),8,args.library)
    previous=None
    totals=[]
    for i in range(28):
        name=f"strip-{i:03}"
        xyz, grade=strip(args.strips/(name+".tar.zst"))
        if grade.shape != (3757,7377 if i!=27 else 4749):
            raise ValueError(f"unexpected dimensions for {name}")
        if previous is not None and not (
            np.array_equal(xyz[:,:144],previous[0]) and
            np.array_equal(grade[:,:144],previous[1])):
            raise ValueError(f"bad seam at {name}")
        previous=xyz[:,-144:].copy(),grade[:,-144:].copy()
        start=143 if i else 0
        trusted=(grade>=2) & (xyz>=0).all(-1) & np.isfinite(xyz).all(-1)
        full=complete(trusted)
        full[:,:start]=False
        guard.add(xyz,full)
        area, sound=geometry(xyz,full,8)
        tri, area_tri, ids=boundary(xyz,trusted,start)
        reserve_triangles(guard,tri)
        totals.append((name, int(full.sum()),area.sum()*PITCH**2,
                       int(sound.sum()), area[sound].sum()*PITCH**2,
                       len(tri),area_tri.sum()*PITCH**2))
        np.savez_compressed(out/(name+".npz"), boundary=ids)
        print(name, flush=True)
        del xyz, grade, area, full, sound, trusted, tri, ids
    with (out/"strips.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["strip","faces","cm2","shape_faces","shape_cm2","triangles","triangle_cm2"])
        writer.writerows(totals)
    with (out/"donors.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["chart","selected_faces","cm2"])
        grids=sorted(args.spiral.glob("z*_w*"))
        pages=sorted(args.charts.glob("page[0-9][0-9][0-9]"))
        if len(pages)!=82 or len(grids)!=95:
            raise ValueError("expect 82 pages and 95 Spiral Fitter charts")
        for path in grids+pages:
            if path.name in SET_ASIDE:
                continue
            xyz, valid, selected=read(path)
            if path in pages and not (path/"mask.tif").is_file():
                raise ValueError("missing page mask")
            area, shape=geometry(xyz,valid if path in grids else selected,20)
            keep=guard.remaining(xyz,shape,6,9)
            guard.add(xyz,keep)
            if keep.any():
                np.savez_compressed(out/(path.name+".npz"),keep=keep)
                write_obj(out/(path.name+".obj"),xyz,keep)
            writer.writerow([path.name,int(keep.sum()),area[keep].sum()*PITCH**2])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ["strips","spiral","charts","output"]:
        parser.add_argument(key,type=Path)
    parser.add_argument("--library",type=Path)
    build(parser.parse_args())
