"""Synthetic file-format example only. Uses no scan data or scientific labels."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image


def create(folder):
    folder=Path(folder)
    folder.mkdir(exist_ok=False,parents=True)
    src=folder/'mesh'
    src.mkdir()
    y,x=(np.indices((7,7))-3)*20.
    q=np.stack([96+y,96+x,96+.15*y],axis=2)
    for j,k in enumerate('zyx'):
        Image.fromarray(q[:,:,j].astype('f')).save(src/(k+'.tif'))
    metadata=dict(format='tifxyz',type='seg',scale=[.05,.05],target_volume='synthetic-example')
    (src/'meta.json').write_text(json.dumps(metadata))
    obj={'vc_pointcollections_json_version':'1','collections':{}}
    for i,(r,c) in enumerate([(1,1),(1,3),(1,5),(2,2),(2,4),(4,2),(4,4),(5,1),(5,3),(5,5)],1):
        p=q[r,c].copy()
        p[2]+=x[r,c]*.2
        obj['collections'][str(i)]={'name':'target','points':{str(i):{'p':p[::-1].tolist()}}}
    (folder/'points.json').write_text(json.dumps(obj,indent=2))
    basis={'center_zyx':[96.]*3,'V':[[0,1,0],[0,0,1],[1,0,0]]}
    (folder/'frame.json').write_text(json.dumps(basis,indent=2))
    yy,xx=np.indices((192,192))-96
    view=20+180*np.exp(-((xx-yy*.2)**2)/14)+20*np.cos((xx-yy*.2)*.3)
    Image.fromarray(view.astype('u1')).save(folder/'synthetic.tif')


if __name__ == '__main__':
    create(sys.argv[1])
