"""Measure non-overlapping donor boxes for one public winding inventory.

Supply the extracted windings directory of the chosen reconstruction and the
directory containing the Max-Unroll strips. Measurements, no training.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from guard import Guard, complete
from join import geometry, read, write_obj
from whole import strip, PITCH


def inventory(root):
    """Return winding folders in chart order after checking the common volume."""
    folders=sorted(p.parent for p in root.glob("*/meta.json"))
    if len(folders) not in (133,156):
        raise ValueError("use the full PHerc. 800 windings directory")
    for path in folders:
        meta=json.loads((path/"meta.json").read_text())
        scan=meta.get("volume_uuid") or meta.get("coordinates",{}).get("volume_uuid")
        if scan!="20250521135224":
            raise ValueError(f"{path} belongs to a different volume")
    return folders


def run(args):
    folders=inventory(args.windings)
    out=args.output
    out.mkdir(exist_ok=False,parents=True)
    guard=Guard((9867,9867,24298),args.bin_width,args.library)
    total=0.
    with (out/"windings.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["winding","complete_faces","area_cm2"])
        for path in folders:
            meta=json.loads((path/"meta.json").read_text())
            xyz,valid,_=read(path)
            guard.add(xyz,valid)
            area,_=geometry(xyz,valid,1/meta["scale"][0])
            cm2=area.sum()*PITCH**2
            total+=cm2
            writer.writerow([path.name,int(valid.sum()),cm2])
    print("Fixed reference area in cm²",total,flush=True)
    previous=None
    gain=0.
    with (out/"patches.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["strip","faces","area_cm2","all_trusted_cm2"])
        for i in range(28):
            name=f"strip-{i:03}"
            xyz, grade=strip(args.strips/(name+".tar.zst"))
            if previous is not None and not (
                np.array_equal(xyz[:,:144],previous[0]) and
                np.array_equal(grade[:,:144],previous[1])):
                raise ValueError(f"seam mismatch at {name}")
            previous=xyz[:,-144:].copy(),grade[:,-144:].copy()
            valid=complete((grade>=2)&(xyz>=0).all(-1)&np.isfinite(xyz).all(-1))
            if i:
                valid[:,:143]=False
            area,shape=geometry(xyz,valid,8)
            keep=guard.remaining(xyz,shape,args.margin,args.minimum)
            guard.add(xyz,keep)
            value=area[keep].sum()*PITCH**2
            trusted=area[keep & complete(grade==3)].sum()*PITCH**2
            writer.writerow([name,int(keep.sum()),value,trusted])
            gain+=value
            np.savez_compressed(out/(name+".npz"),keep=keep)
            if args.obj and keep.any():
                write_obj(out/(name+".obj"),xyz,keep)
            del area,shape,keep,valid,xyz,grade
    settings=dict(reference=[p.name for p in folders],bin_width=args.bin_width,
                  margin=args.margin,minimum=args.minimum)
    (out/"settings.json").write_text(json.dumps(settings,indent=2)+"\n")
    print("Candidate area in cm²",gain)
    print("Combined geometric inventory in cm²",total+gain)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ["windings","strips","output"]:
        p.add_argument(key,type=Path)
    p.add_argument("--library",type=Path)
    p.add_argument("--bin-width",type=int,default=8)
    p.add_argument("--margin",type=int,default=6)
    p.add_argument("--minimum",type=int,default=9)
    p.add_argument("--obj",action="store_true")
    run(p.parse_args())
