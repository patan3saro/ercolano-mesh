"""Continue a priority run with high-support windings, fitted charts and pages."""
import argparse
from pathlib import Path
import csv
import json
import numpy as np
from PIL import Image
from guard import Guard, complete
from join import read, geometry, write_obj
from whole import strip, PITCH, SET_ASIDE
from priority import inventory


def high_support(folder, turnlinks):
    def layer(k):
        with Image.open(folder/(k+".tif")) as image:
            return np.array(image)
    if turnlinks:
        return (layer("support")==2) & (layer("trust")>=80)
    return layer("confidence")>=80


def run(args):
    settings=json.loads((args.priority/"settings.json").read_text())
    anchors=inventory(args.reference)
    other=inventory(args.alternate)
    if sorted([len(anchors),len(other)])!=[133,156]:
        raise ValueError("use one TurnLinks and one SheetWalk inventory")
    if settings["reference"] != [p.name for p in anchors]:
        raise ValueError("different reference from the priority run")
    guard=Guard((9867,9867,24298),settings["bin_width"],args.library)
    for folder in anchors:
        p,valid,_=read(folder)
        guard.add(p,valid)
    for i in range(28):
        name=f"strip-{i:03}"
        p,_=strip(args.strips/(name+".tar.zst"))
        with np.load(args.priority/(name+".npz")) as f:
            guard.add(p,f["keep"])
        del p
    grids=sorted(args.spiral.glob("z*_w*"))
    pages=sorted(args.charts.glob("page[0-9][0-9][0-9]"))
    if len(grids)!=95 or len(pages)!=82:
        raise ValueError("expected 95 grids and 82 pages")
    args.output.mkdir(exist_ok=False,parents=True)
    total=0.
    with (args.output/"more.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["chart","selected_faces","cm2"])
        for path in other+grids+pages:
            if path.name in SET_ASIDE:
                continue
            p,valid,marked=read(path)
            step=20
            if path in other:
                valid &= complete(high_support(path,len(other)==133))
                step=20 if len(other)==133 else 18
            elif path in pages:
                if not (path/"mask.tif").is_file():
                    raise ValueError("missing certainty mask")
                valid=marked
            area,shape=geometry(p,valid,step)
            chosen=guard.remaining(p,shape,settings["margin"],settings["minimum"])
            guard.add(p,chosen)
            cm2=area[chosen].sum()*PITCH**2
            total+=cm2
            writer.writerow([path.name,int(chosen.sum()),cm2])
            if chosen.any():
                np.savez_compressed(args.output/(path.name+".npz"),keep=chosen)
                if args.obj:
                    write_obj(args.output/(path.name+".obj"),p,chosen)
    print("Additional candidate area in cm²",total)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ["reference","strips","priority","alternate","spiral","charts","output"]:
        p.add_argument(key,type=Path)
    p.add_argument("--obj",action="store_true")
    p.add_argument("--library",type=Path)
    run(p.parse_args())
