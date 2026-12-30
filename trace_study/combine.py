"""Conservative dense-layer fallback on a single 128³ block. No gap filling."""
import argparse
import numpy as np
from scipy.ndimage import label
from records import records, DTYPE

def charts(v):
    if not len(v):return
    cuts=np.flatnonzero((np.diff(v['chart'])!=0)|(np.diff(v['axis'])!=0))+1
    yield from np.split(v,cuts)

def pieces(v,minimum=100):
    """Split after a cut, avoiding diagonal-only contacts in the projection."""
    if len(v)<minimum:return
    g=np.zeros((128,128),np.int32)
    z,t=v['z'],v['t']
    g[z,t]=np.arange(len(v))+1
    if np.count_nonzero(g)!=len(v):raise ValueError('repeated projected cell')
    while True:
        m=g>0
        code=m[:-1,:-1]+2*m[1:,:-1]+4*m[1:,1:]+8*m[:-1,1:]
        y,x=np.where((code==5)|(code==10))
        if not len(y):break
        same=code[y,x]==5
        a=g[y,x+~same]-1;b=g[y+1,x+same]-1
        drop=np.where(v['gradient'][a]<v['gradient'][b],a,b)
        g[z[drop],t[drop]]=0
    groups,_=label(g>0);ids=groups[z,t]
    for i in np.flatnonzero(np.bincount(ids)>=minimum):
        if i:yield v[ids==i]

def boxes(v,pad=0):
    y=bool(v['axis'][0])
    low=(v['d'].min(1).astype(int)-1)//32-pad
    high=v['d'].max(1).astype(int)//32+pad
    for j in range((high-low).max()+1):
        ids=np.flatnonzero(low+j<=high)
        d=low[ids]+j;t=v['t'][ids]
        yield ids,(v['z'][ids],d if y else t,t if y else d)

def combine(oriented,base):
    occupied=np.zeros((128,128,128),bool)
    result=[]
    for source,v in enumerate((oriented,base)):
        for patch in charts(v):
            keep=(patch['flags']&1)!=0
            if source:
                keep &= (patch['flags']&2)!=0
                for idx,xyz in boxes(patch,1):
                    keep[idx[occupied[xyz]]]=False
            for part in pieces(patch[keep]):
                for _,xyz in boxes(part):occupied[xyz]=True
                result.append((source,part))
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('oriented');p.add_argument('base');p.add_argument('output')
    args=p.parse_args()
    pieces_out=combine(records(args.oriented),records(args.base))
    data=np.concatenate([x for _,x in pieces_out]) if pieces_out else np.empty(0,DTYPE)
    np.savez_compressed(args.output,cells=data,
        source=np.asarray([s for s,_ in pieces_out],dtype=np.uint8),
        offsets=np.cumsum([0]+[len(x)for _,x in pieces_out]))
    for i,name in enumerate(('A','base')):
        lengths=[len(x)for s,x in pieces_out if s==i]
        print(name,len(lengths),'pieces',sum(lengths),'cells')
