"""Replot the PHerc. 800 comparison from local copies of the cited public data."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from join import read

INK = "#133448"
SUB = "#405A68"
BLUE = "#4BDAFF"
GOLD = "#FFB341"
# Page, face window (row start/stop, col start/stop), lower XYZ of cube, width, Z cuts.
SITES = [
    (28, (138,151,25,38), (3840,2176,10368), 256, (10408,10513)),
    (79, (68,75,312,319), (3328,5888,13440), 128, (13495,13525)),
    (10, (133,139,1190,1195), (5760,6912,10240), 128, (10265,10280)),
    (74, (29,35,88,94), (4480,7552,12544), 128, (12569,12599)),
]


def section(xyz, selection, z):
    """Intersect both triangles, keeping the diagonal used in the area sum."""
    y, x = np.where(selection)
    cells = xyz[y[:,None]+[0,0,1,1], x[:,None]+[0,1,0,1]]
    triangles = cells[:, [0,1,2,3,2,1]].reshape(-1,3,3).astype(float)
    for tri in triangles:
        line = []
        for a,b in zip(tri, tri[[1,2,0]]):
            if (a[2] <= z < b[2]) or (b[2] <= z < a[2]):
                line.append((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2])
        if len(line) == 2:
            yield line


def slice_xy(root, origin, side, z):
    img = np.empty((side,side), dtype=np.uint8)
    for y in range(0,side,128):
        for x in range(0,side,128):
            f = root / str(z//128) / str((origin[1]+y)//128) / str((origin[0]+x)//128)
            block = np.memmap(f, mode="r", dtype="u1", shape=(128,128,128))
            img[y:y+128,x:x+128] = block[z%128]
    return img


def panel(ax, gray, base, extra, col):
    ax.imshow(gray, cmap="gray", vmin=0, vmax=185, interpolation="nearest")
    for lines, color in [(base,BLUE), (extra if col else [],GOLD)]:
        if len(lines):
            ax.add_collection(LineCollection(lines,linewidths=2.8,colors="#101D24"))
            ax.add_collection(LineCollection(lines,linewidths=1.6,colors=color))
    ax.set_xlim(-.5, len(gray)-.5)
    ax.set_ylim(len(gray)-.5, -.5)
    ax.set_axis_off()


def figure(site, args):
    num, (r,t,c,d), lo, side, levels = site
    name = f"page{num:03}"
    folder = args.charts/name
    xyz, _, _ = read(folder)
    with np.load(args.results/(name+".npz")) as saved:
        base, add = saved["initial"], saved["keep"]
    compare = getattr(args, "baseline", None)
    if compare:
        with np.load(compare/(name+".npz")) as saved:
            if not np.array_equal(base, saved["initial"]):
                raise ValueError("the certainty masks must match")
            before = saved["keep"]
    # The published grayscale rendering starts at the bounding box of valid points.
    # SheetStack's render pitch is 4 native voxels against 20 on this chart.
    valid = np.all(xyz >= 0,axis=2)
    start, stop = (fn(np.argwhere(valid),axis=0) for fn in (np.min,np.max))
    with Image.open(folder/"flat.jpg") as source:
        flat = np.asarray(source.convert("L"))
    assert np.all(np.abs(np.array(flat.shape)-5*(stop-start)-1)<4)
    h,w=flat.shape
    # Crop in the chart's own frame. Draw the same intensity values on both sides.
    v = int(((t+r)/2-start[0])*5)
    u = int(((d+c)/2-start[1])*5)
    width=min(w,560 if num==79 else 1160,int(h*1.95))
    height=round(width/1.95)
    left=int(np.clip(u-width//2,0,w-width))
    top=int(np.clip(v-height//2,0,h-height))
    col=(np.arange(left,left+width)//5+start[1]).clip(0,base.shape[1]-1)
    row=(np.arange(top,top+height)//5+start[0]).clip(0,base.shape[0]-1)
    bg=flat[top:top+height,left:left+width]
    visible=base[np.ix_(row,col)]
    plt.rcParams.update({"font.family":"DejaVu Sans","text.color":INK})
    fig=plt.figure(figsize=(11.6,8.35))
    fig.text(.033,.949, f"PHerc. 800    /    Page {num:03}",size=17.5,weight="bold")
    fig.text(.033,.91,"Same surface window and CT planes. The white box locates the chart detail shown below.",size=10.6,color=SUB)
    titles = (("Ercolano   /   axis-aligned boxes", "Ercolano   /   oriented bounds")
              if compare else ("SheetStack   /   certain faces", "Ercolano   /   certain + proposed"))
    fig.text(.033,.862,titles[0],fontsize=12,weight="bold")
    fig.text(.516,.862,titles[1],fontsize=12,weight="bold")
    for j in (0,1):
        ax=fig.add_axes([.033+.483*j,.516,.451,.322])
        under=(bg.astype(float)/255)[:,:,None]
        # Context is dimmed. Inside each reference face the source luminance is unchanged.
        rgb=np.repeat(under*.29,3,axis=-1)
        rgb[visible]=under[visible]
        if j or compare:
            new=(add if j else before)[np.ix_(row,col)]
            rgb[new]=np.minimum(1,under[new]*[1,.89,.67]+[.18,.08,0])
        ax.imshow(rgb)
        ax.add_patch(Rectangle(((c-start[1])*5-left,(r-start[0])*5-top),
                     5*(d-c),5*(t-r),ec="white",fc="none",lw=1.25))
        ax.set_axis_off()
    fig.text(.033,.472,"XY sections",size=11,weight="bold")
    fig.text(.174,.472,"Cyan marks certain faces. Amber marks proposals. Each pair uses one identical CT slice.",size=10,color=SUB)
    window=np.s_[r:t,c:d]
    a=xyz[r:t+1,c:d+1]
    for k,z in enumerate(levels):
        image=slice_xy(args.level_zero,lo,side,z)
        curves=[]
        for mask in ((base,add,before) if compare else (base,add)):
            curves.append([np.asarray(line)-lo[:2] for line in section(a,mask[window],z)])
        for j in (0,1):
            x=.032+.483*k+.230*j
            ax=fig.add_axes([x,.124,.222,.296])
            panel(ax,image,curves[0],curves[2] if compare and not j else curves[1],j or compare)
            ax.plot([side*.06,side*.06+25],[side*.92]*2,color="white",linewidth=2.2)
            methods = ("Boxes", "Oriented") if compare else ("Input", "With proposals")
            ax.set_title(methods[j]+f"    Z {z}",size=9.4,color=INK,pad=5)
    fig.text(.033,.082,f"XY origin ({lo[0]}, {lo[1]})   /   {side} × {side} native voxels   /   White bar 216 µm   /   Gaps are left open.",size=9.6,color=SUB)
    fig.text(.033,.044,"Chart adapted from Brilliant Nodes’ SheetStack. CT 20250521135224 by G. Angelotti et al., EduceLab and Vesuvius Challenge. CC BY-NC 4.0.",size=8.25,color=SUB)
    suffix = "-oriented.png" if compare else ".png"
    fig.savefig(args.output/(name+suffix),dpi=165)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("charts","results","level_zero","output"):
        p.add_argument(arg,type=Path)
    p.add_argument("--baseline", type=Path, help="directory with the original box selections")
    p.add_argument("--page", type=int, choices=[s[0] for s in SITES])
    args=p.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    for site in SITES:
        if args.page is None or site[0] == args.page:
            figure(site,args)
