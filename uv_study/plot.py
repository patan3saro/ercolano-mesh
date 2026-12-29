"""Rebuild the two figures from aggregate geometry and time measurements only."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parent
INK = '#122C40'
GRAY = '#465D70'
TEAL = '#006F68'
BLUE = '#385F9A'
RUST = '#A33E20'
LIGHT = '#DCE6E9'


def read(path):
    with open(ROOT/path, newline='') as f:
        return list(csv.DictReader(f))


def figure(title, subtitle, category, h):
    fig = plt.figure(figsize=(10, h), facecolor='white')
    def label(x, y, s, size=14, c=INK, bold=False, align='left'):
        fig.text(x, y, s, ha=align, va='center', color=c, fontsize=size,
                 weight='bold' if bold else 'normal')
    label(.055, .96, 'ERCOLANO  1.41     /     PHerc. 800     /     '+category, 13, TEAL, True)
    label(.055, .903, title, 26, INK, True)
    label(.055, .845, subtitle, 15, GRAY)
    return fig, label


def number(x, it):
    return f'{x:.3f}'.replace('.', ',' if it else '.')


def save(fig, out):
    fig.savefig(out, dpi=175, facecolor='white', metadata={'Software':'Ercolano'})
    plt.close(fig)


def atlas(it, out):
    rows = read('atlas.csv')
    keys = sorted({r['case'] for r in rows})
    assert len(keys) == 82 and len(rows) == 328
    by_id = {(r['case'], r['method']): r for r in rows}
    by_id.update({(r['case'], 'quick'):r for r in read('quick.csv')})
    def values(m, field):
        return np.array([float(by_id[k, m][field]) for k in keys])
    fig, label = figure('La distorsione su 82 finestre' if it else 'Distortion across 82 windows',
                        ('Una finestra per carta di sheetstack. Stessi vertici 3D per tutti i metodi.'
                         if it else 'One window per sheetstack chart. All methods use the same 3D vertices.'),
                        'GEOMETRIA' if it else 'GEOMETRY', 10)
    labels = ['Metodo', 'Lunghezza', 'Area', 'P95'] if it else ['Method', 'Length', 'Area', 'P95']
    for col, text in enumerate(labels):
        label([.055,.565,.747,.94][col],.773,text,14,GRAY,True,'left' if col==0 else 'right')
    mset = [('arap','ARAP',GRAY), ('flatboi','Flatboi  (VC3D)',BLUE),
            ('ercolano','Ercolano',TEAL),('quick','Ercolano rapido' if it else 'Ercolano quick',INK)]
    for k, (method, name, color) in enumerate(mset):
        y = .72-.051*k
        label(.055, y, name, 16, color, k==2)
        for pos, metric in zip([.565,.747,.94],['mean_pct','area_mae_pct','p95_pct']):
            label(pos,y,number(values(method, metric).mean(),it)+'%',16,color,k==2,'right')
    fig.add_artist(Line2D([.055,.945],[.751,.751],c=LIGHT))
    label(.055,.514,('Errori medi per finestra. P95 indica il 95° percentile degli errori di lunghezza.'
                      if it else 'Window averages. P95 is the 95th percentile of edge length errors.'),12,GRAY)
    gain = values('flatboi','mean_pct')-values('ercolano','mean_pct')
    better = (gain>0).sum()
    assert better == 81 and np.where(gain<0)[0].tolist()==[37]
    label(.055,.452,(f'Ercolano riduce l’errore di lunghezza in {better}/82 finestre'
                     if it else f'Ercolano lowers mean edge error in {better}/82 windows'),17,INK,True)
    label(.055,.409,('Flatboi meno Ercolano, in punti percentuali' if it else
                     'Flatboi minus Ercolano, in percentage points'),13,GRAY)
    ax = fig.add_axes([.138,.192,.795,.195])
    x = np.arange(1,83)
    ax.bar(x,gain,width=.82,color=np.where(gain>0,TEAL,RUST))
    ax.axhline(0,c=INK,lw=1)
    ax.set(xlim=(0,83),ylim=(-.08,.106),xticks=[1,10,20,30,38,50,60,70,82])
    ax.set_yticks([-.05,0,.05,.1], [t.replace('.',',' if it else '.') for t in ['−0.05','0','+0.05','+0.10']])
    ax.tick_params(length=0, labelsize=12, colors=GRAY, pad=6)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color=LIGHT,linewidth=.7)
    ax.text(40,-.054,'038   Flatboi',color=RUST,fontsize=13,weight='bold',va='center')
    label(.055,.118,('Ogni barra corrisponde a una carta. La 038 favorisce Flatboi.'
                      if it else 'Each bar represents a chart. Chart 038 favours Flatboi.'),14,INK,True)
    label(.055,.076,('Flatboi ha un P95 migliore in 67 finestre. Ercolano rapido vince sulle lunghezze in 82/82.'
                      if it else 'Flatboi has lower P95 in 67 windows. Quick has lower mean edge error in 82/82.'),12,GRAY)
    label(.055,.036,'Brilliant Nodes, sheetstack 1.1.0   /   Vesuvius Challenge & EduceLab   /   '+('884.644 spigoli   /   1–3' if it else '884,644 edges   /   1–3')+'',10,GRAY)
    save(fig, out)


def cpu(it, out):
    rows = [r for r in read('flatboi/timing/evidence/runs.csv') if int(r['warmup']) == 0]
    assert len(rows)==96
    fig, label = figure('Tempi su un solo core' if it else 'Time on one logical CPU',
                        ('Finestre 013, 014 e 015. Otto ripetizioni per finestra e configurazione.'
                         if it else 'Windows 013, 014 and 015. Eight timed runs per window and setting.'),
                        'CPU', 7.4)
    titles = (['Flatboi  ·  50 iterazioni','Flatboi  ·  arresto anticipato','Ercolano  ·  50 + 5','Ercolano rapido  ·  8 + 1']
              if it else ['Flatboi  ·  50 iterations','Flatboi  ·  early stop','Ercolano  ·  50 + 5','Ercolano quick  ·  8 + 1'])
    ax = fig.add_axes([.070,.222,.845,.515])
    records = []
    for arm in ['native','early','ercolano','quick']:
        v = np.array([int(r['wall_ns'])*1e-9 for r in rows if r['arm']==arm])
        assert len(v) == 24
        records.append(v)
    lim=max(x.max() for x in records)
    for k,(v,color) in enumerate(zip(records,[BLUE,BLUE,TEAL,TEAL])):
        y=3-k
        md=np.median(v)
        ax.plot([0,md],[y,y],color=LIGHT,lw=10,solid_capstyle='butt')
        ax.scatter(v,y+.1*np.sin(np.arange(len(v))*2.4),color=color,alpha=.52,s=20,edgecolors='none')
        ax.scatter([md],[y],s=90,c=color,marker='D',edgecolor='white',lw=1,zorder=3)
        ax.text(0,y+.34,titles[k],ha='left',va='center',color=color,weight='bold',fontsize=15)
        ax.text(lim*1.04,y+.34,number(md,it)+' s',ha='right',va='center',color=color,weight='bold',fontsize=17)
    ax.set(xlim=(-.03*lim,1.06*lim),ylim=(-.3,3.8))
    ax.spines[:].set_visible(False)
    ax.set_yticks([])
    ax.set_xticks(np.arange(0,lim+.05,1))
    ax.tick_params(length=0,labelsize=12,colors=GRAY)
    ax.grid(axis='x',color=LIGHT,lw=.7)
    ax.set_axisbelow(True)
    label(.055,.134,('Secondi per chiamata. Il rombo indica la mediana delle 24 misure.'
                      if it else 'Seconds per call. Each diamond marks the median of 24 measurements.'),14,INK,True)
    label(.055,.081,('Solo calcolo in memoria. Flatboi si ferma dopo 3 o 4 iterazioni con tolleranza 0,00001.'
                      if it else 'In-memory solvers only. Flatboi stops after 3 or 4 iterations with tolerance 0.00001.'),12,GRAY)
    label(.055,.034,('Mesh identiche. Le configurazioni producono distorsioni diverse.' if it else
                      'Same input meshes. The four configurations produce different distortions.'),12,GRAY)
    save(fig, out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--italian',action='store_true')
    ap.add_argument('--out',type=Path,default=ROOT)
    ap.add_argument('--only-atlas',action='store_true')
    opts=ap.parse_args()
    atlas(opts.italian, opts.out/('Ercolano141-800.png' if opts.italian else 'atlas.png'))
    if not opts.only_atlas:
        cpu(opts.italian, opts.out/('Ercolano141-CPU.png' if opts.italian else 'cpu.png'))
