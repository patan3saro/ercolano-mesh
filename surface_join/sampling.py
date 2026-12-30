"""Measure absolute local CT contrast for a supplied list of native Zarr chunks."""
import argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from join import read


def measure(charts, results, root, paths):
    table={}
    for rel in paths:
        z,y,x = map(int,rel.split("/"))
        table[x,y,z]=root/rel
    available=np.zeros((100,100,200),bool)
    for k in table:
        available[k]=True
    groups=[[],[],[]]
    for folder in sorted(charts.glob("page[0-9][0-9][0-9]")):
        m, valid, _ = read(folder)
        with np.load(results/(folder.name+".npz")) as f:
            masks = f["initial"], f["keep"]
        y,x = np.where(valid)
        quad=m[y[:,None]+[0,0,1,1],x[:,None]+[0,1,0,1]].astype(float)
        center=quad.mean(1)
        tile=(center//128).astype(int)
        ok=available[tuple(tile.T)]
        quad,center,tile,y,x=(a[ok] for a in (quad,center,tile,y,x))
        direction=np.cross(quad[:,3]-quad[:,0],quad[:,2]-quad[:,1])
        direction/=np.maximum(np.linalg.norm(direction,axis=1)[:,None],1e-10)
        for key in np.unique(tile,axis=0):
            j=(tile==key).all(1)
            block=np.memmap(table[tuple(key)],dtype="u1",mode="r",shape=(128,)*3)
            pts = center[j,None,:]-key*128
            pts = pts + np.array([-12,-4,4,12])[None,:,None]*direction[j,None,:]
            values=map_coordinates(block,pts.reshape(-1,3)[:,::-1].T,
                                   order=1,output=float,cval=0).reshape(-1,4)
            valid=(values>0).all(1) & (np.linalg.norm(direction[j],axis=1)>.999)
            left,mid,right=np.abs(np.diff(values,axis=1)).T
            kind=np.where(masks[0][y[j],x[j]],0,np.where(masks[1][y[j],x[j]],1,2))
            for i in np.flatnonzero(valid):
                groups[kind[i]].append((mid[i],mid[i]>5,mid[i]>max(5,left[i],right[i])))
    for label,group in zip(["initial","selected","other"],groups):
        if group:
            contrast, passed, stronger = np.array(group).T
            print(label,len(group),int(passed.sum()),int(stronger.sum()),np.median(contrast))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("charts","results","level_zero","manifest"):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    paths=[line.split()[-1] for line in args.manifest.read_text().splitlines() if line.strip()]
    measure(args.charts,args.results,args.level_zero,paths)
