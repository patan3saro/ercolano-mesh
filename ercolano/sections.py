"""Inspect a proposed edit on a local axial TIFF in the same voxel frame."""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image
from .tifxyz import read_tifxyz
from .surface import require


def intersection(mesh, valid, level):
    """XY segments from triangle intersections. Skip coplanar faces and holes."""
    p = np.stack((mesh[:-1, :-1], mesh[:-1, 1:], mesh[1:, 1:], mesh[1:, :-1]), axis=-2)
    v = np.stack((valid[:-1, :-1], valid[:-1, 1:], valid[1:, 1:], valid[1:, :-1]), axis=-1)
    tris = np.array([[0, 1, 2], [0, 2, 3]])
    faces = p.reshape(-1, 4, 3)[:, tris].reshape(-1, 3, 3)
    good = v.reshape(-1, 4)[:, tris].reshape(-1, 3).all(axis=1)
    z = faces[:, :, 0]
    hits = good & (z.min(axis=1) <= level) & (z.max(axis=1) > level)
    pieces = []
    for tri in faces[hits]:
        pair = []
        for a,b in zip(tri, np.roll(tri, 1, axis=0)):
            if (a[0] <= level) != (b[0] <= level):
                point = a + (b - a) * ((level - a[0]) / (b[0] - a[0]))
                pair.append(point[1:][::-1])
        if len(pair) == 2 and np.linalg.norm(pair[0]-pair[1]) > 1e-8:
            pieces.append(pair)
    return np.asarray(pieces).reshape(-1,2,2)


def render(axial, z, original, proposal, output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    with Image.open(axial) as im:
        require(im.format == 'TIFF' and im.n_frames == 1, 'Use one grayscale axial TIFF')
        data = np.asarray(im, dtype=float)
    require(data.ndim == 2 and np.isfinite(data).all(), 'Expected one finite grayscale plane')
    require(np.isfinite(z) and z >= 0 and z == int(z), 'Use the slice index in the mesh frame')
    a, mask, m = read_tifxyz(original)
    b, support, n = read_tifxyz(proposal)
    require(m.get('target_volume') and m['target_volume'] == n.get('target_volume'), 'Different volume IDs')
    require(a.shape == b.shape, 'Use corresponding grids')
    for mesh,valid in [(a,mask),(b,support)]:
        require(np.all(mesh[valid,1:] <= np.array(data.shape)-1), 'Slice bounds do not contain the mesh')
    lo, hi = np.percentile(data, [1,99])
    require(hi > lo, 'No contrast in slice')
    fig,axes = plt.subplots(1,2,figsize=(12,6.6),layout='constrained')
    for ax,mesh,valid,title,color in [(axes[0],a,mask,'Source','#55E2F0'),(axes[1],b,support,'Proposal','#FFC455')]:
        lines = intersection(mesh,valid,z)
        ax.imshow(data,cmap='gray',vmin=lo,vmax=hi,interpolation='nearest')
        ax.add_collection(LineCollection(lines,linewidths=2.2,colors='#112230'))
        ax.add_collection(LineCollection(lines,linewidths=1.35,colors=color))
        ax.set_xlim(-.5,data.shape[1]-.5)
        ax.set_ylim(data.shape[0]-.5,-.5)
        ax.set_title(title if len(lines) else title+'  /  No crossing',loc='left',fontweight='bold',color='#142e43')
        ax.axis('off')
    fig.suptitle(f'Axial section at z = {int(z)}    /    Check adjacent slices before accepting an edit',size=13)
    dst=Path(output)
    for folder in (original,proposal):
        require(Path(folder).resolve() not in dst.resolve().parents, 'Write outside the segments')
    try:
        with dst.open('xb') as f:
            fig.savefig(f,format='png',dpi=180)
    finally:
        plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('axial_tiff',type=Path)
    parser.add_argument('z',type=int)
    for name in ['original','proposal','output_png']:
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    render(args.axial_tiff,args.z,args.original,args.proposal,args.output_png)


if __name__ == '__main__':
    main()
