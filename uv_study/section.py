"""Local inspection of the central part of PHerc0800_014. Writes no volume data to the repository."""
import argparse
from pathlib import Path
import numpy as np
from scipy import ndimage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as tri
from matplotlib.collections import LineCollection


def read_block(roots, z, y, x):
    for root in roots:
        for path in (root/str(z)/str(y)/str(x), root/f"{z}_{y}_{x}"):
            if path.exists():
                return np.fromfile(path, np.uint8).reshape((128,)*3)
    raise FileNotFoundError(f"Missing native Zarr block {(z, y, x)}")


def volume(roots):
    # XYZ input vertices, native array order ZYX.
    return np.block([[[read_block(roots, z, y, x) for x in range(28, 32)]
                      for y in range(33, 39)] for z in range(82, 87)])


def intersection(p, t, z):
    segments = []
    for face in p[t]:
        points = []
        for a, b in zip(face, np.roll(face, 1, axis=0)):
            if (a[2] <= z) != (b[2] <= z):
                points.append(a[:2]+(b[:2]-a[:2])*(z-a[2])/(b[2]-a[2]))
        if len(points) == 2:
            segments.append(points)
    return np.array(segments)


def sample(p, t, uv, ct):
    # Common physical pitch, translation to the same central vertex, no rotation.
    mid = 40*81+40
    X, Y = np.meshgrid(np.arange(-306, 306), np.arange(-176, 176))
    mesh = tri.Triangulation(*(uv-uv[mid]).T, triangles=t)
    points = np.stack([tri.LinearTriInterpolator(mesh, a)(X, Y).filled(np.nan) for a in p.T])
    pos = (points[::-1] - np.array([82, 33, 28])[:, None, None]*128)
    img = ndimage.map_coordinates(ct, pos, output=float, order=1, mode="constant", cval=np.nan)
    if not np.isfinite(img).all():
        raise ValueError("Requested ROI not fully covered")
    return img


def plot(src, res, vc, roots, output, it=False):
    a = np.load(src)
    p, q, grid = a['P'], a['Q'], a['UV']
    if (p.shape != (6561, 3) or tuple(a['origin']) != (119, 1625)
            or not np.allclose(p[3280], [3798.125, 4625.1875, 10758.75])):
        raise ValueError("Expected unmodified PHerc0800_014 case")
    t = q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
    ct = volume(roots)
    z = 10759
    curves = intersection(p, t, z)
    # Display Y horizontally and X vertically. Common XY plane for all three maps.
    curves = curves[:, :, ::-1] - [4319, 3675]
    plane = ct[z-82*128, 4319-33*128:4931-33*128, 3675-28*128:3905-28*128].T
    fig, panels = plt.subplots(5, 1, figsize=(10.2, 29.),
                              gridspec_kw={'height_ratios':[230, 230, 352, 352, 352]})
    fig.subplots_adjust(left=.035, right=.965, top=.937, bottom=.051, hspace=.21)
    fig.text(.035,.978,'PHerc. 800    /    014',fontsize=23,weight='bold',color='#122639',va='top')
    fig.text(.035,.951,('Stessi vertici 3D  ·  8,64 µm per campione  ·  barre da 1 mm'
                       if it else 'Same 3D vertices  ·  8.64 µm per sample  ·  1 mm scale bars'),fontsize=15)
    titles = (['Sezione TAC originale  ·  Z = 10 759','Stessa sezione con la traccia comune ai tre metodi',
               'Griglia di partenza  ·  sheetstack','Flatboi  ·  nucleo di VC3D','Ercolano 1.41']
              if it else ['Native CT section  ·  Z = 10,759','Same section with the trace shared by all methods',
                          'Initial grid  ·  sheetstack','Flatboi  ·  VC3D optimiser','Ercolano 1.41'])
    for k, ax in enumerate(panels):
        img = plane if k < 2 else sample(p, t, [grid, np.load(vc), np.load(res)][k-2], ct)
        ax.imshow(img, cmap='gray', vmin=25, vmax=165, interpolation='nearest')
        if k == 1:
            ax.add_collection(LineCollection(curves, colors='#02e9ee', lw=1.6))
        ax.set(xlim=(-.5, img.shape[1]-.5), ylim=(img.shape[0]-.5, -.5))
        ax.set_title(titles[k], loc='left', fontsize=16, weight='bold', color='#20384e', pad=7)
        y = img.shape[0]-13
        for color, lw in [('black', 6), ('white', 3)]:
            ax.plot([16,16+1/.00864],[y,y],lw=lw,c=color,solid_capstyle='butt')
        ax.axis('off')
    fig.text(.035, .028, ('La linea segue la mesh di partenza. Le ultime tre immagini campionano la TAC sulla mesh.'
                          if it else 'The line follows the source mesh. All three maps sample CT on this mesh.'), fontsize=12)
    fig.text(.035, .012, 'Vesuvius Challenge / EduceLab  ·  Brilliant Nodes, sheetstack  ·  CC BY-NC 4.0  ·  20250521135224',
             fontsize=10)
    fig.savefig(output, dpi=168, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", type=Path)
    ap.add_argument("ercolano", type=Path)
    ap.add_argument("flatboi", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("roots", nargs='+', type=Path)
    ap.add_argument("--italian", action="store_true")
    args = ap.parse_args()
    plot(args.case, args.ercolano, args.flatboi, args.roots, args.output, args.italian)
