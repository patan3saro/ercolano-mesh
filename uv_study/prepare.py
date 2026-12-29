"""Select windows from local, hash-checked sheetstack archives. No network I/O."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ercolano.charts import chart, full_cells, triangles

REPLICATION = {"0125": 20840, "0191": 18977, "0211": 19416, "0257": 18872, "0332": 33592}
DEPTH = {**REPLICATION, "0343": 17998, "0358": 14744, "0800": 24298, "0813": 16993,
         "0826": 16920, "1203": 18977, "1218": 23247, "1447": 24297, "1667": 37076}


def plane(z, prefix, key):
    with Image.open(BytesIO(z.read(prefix + key + ".tif"))) as im:
        return np.array(im)


def region(mask):
    cells = full_cells(mask)
    h, w = np.minimum(cells.shape, 80)
    sat = np.pad(cells.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    counts = sat[h:, w:] - sat[:-h, w:] - sat[h:, :-w] + sat[:-h, :-w]
    y, x = np.unravel_index(counts.argmax(), counts.shape)
    return int(y), int(x), int(h), int(w)


def prepare(src, out, replication=False, atlas=False):
    out.mkdir(exist_ok=True, parents=True)
    manifest = "replication.sha256" if replication else "sources.sha256"
    if atlas:
        manifest = "atlas.sha256"
    for line in Path(__file__).with_name(manifest).read_text().splitlines():
        digest, name = line.split()
        path = src / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong archive: {name}")
        code = name[5:9]
        with ZipFile(path) as z:
            ranked = []
            for entry in sorted(z.namelist()):
                if not entry.endswith("/mask.tif"):
                    continue
                prefix = entry[:-8]
                depth = plane(z, prefix, "z")
                good = ((plane(z, prefix, "mask") == 255) & (depth > 0) &
                        (depth < (2 * DEPTH[code]) // 3))
                count = int(full_cells(good).sum())
                if count:
                    ranked.append((-count, prefix))
                elif atlas:
                    print("No complete cell", prefix)
            for rank, (_, prefix) in enumerate(sorted(ranked)[:None if atlas else 3], 1):
                step = 1 / json.loads(z.read(prefix+"meta.json"))["scale"][0]
                xyz = np.stack([plane(z, prefix, k) for k in "xyz"], axis=-1)
                good = ((plane(z, prefix, "mask") == 255) & (xyz > 0).all(-1) &
                        (xyz[..., 2] < (2 * DEPTH[code]) // 3))
                y, x, h, w = region(good)
                sl = np.s_[y:y+h+1, x:x+w+1]
                p, uv, q, ij = chart(xyz[sl], good[sl], step)
                label = "PHerc" + code + "_" + prefix.rstrip("/")[-3:]
                print(label, rank, len(p), len(q), y, x, flush=True)
                np.savez(out / (label + ".npz"), P=p, UV=uv, F=triangles(q), Q=q,
                         ij=ij + [y, x], origin=[y, x], step=step, rank=rank)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("output", type=Path)
    cohort = parser.add_mutually_exclusive_group()
    cohort.add_argument("--replication", action="store_true")
    cohort.add_argument("--atlas", action="store_true")
    args = parser.parse_args()
    prepare(args.archives, args.output, args.replication, args.atlas)
