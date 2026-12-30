"""Generate a synthetic example or display three user-supplied 128³ blocks locally."""
from pathlib import Path
import argparse,subprocess,tempfile
import numpy as np
from records import records
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

def segments(v,z):
    v=v[v['z']==z]
    if not len(v):return np.empty((0,2,2))
    t=np.column_stack((v['t'],v['t']+1))
    d=v['d'][:,:2]/32.
    xy=np.stack((d,t),axis=2)
    sel=v['axis']==1
    xy[sel]=xy[sel,:,::-1]
    return xy

def make_planes(i):
    # Falling fronts are analytic level sets h = integer * period.
    z,y,x=np.ogrid[:128,:128,:128]
    pitch,m,n,sigma,amp=[(6.7,.78,.2,21,6.),(2.64,.12,.29,12,0.),(1.54,-.068,-.164,12,0.)][i]
    rng=np.random.default_rng(14806)
    s=np.sqrt(1+m*m+n*n)
    u=64.43-m*(y-64)-n*(z-64)-amp*np.cos((y-64)/14.)
    raw=116-38*np.sin(2*np.pi*(x-u)/(s*pitch))+rng.normal(0,sigma,(128,128,128))
    return np.clip(np.round(raw),1,255).astype('u1'),u[64,:,0][None,:]+np.arange(-65,66)[:,None]*s*pitch

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',nargs=3,type=Path,metavar='CROP',help='three ZYX uint8 input files')
    parser.add_argument('--out',type=Path,default=Path('demo.png'))
    parser.add_argument('--exe',type=Path,default=Path('trace_block'))
    args=parser.parse_args()
    z=64
    fig,axes=plt.subplots(3,3,figsize=(10,9.3),dpi=140,facecolor='#fafbf9')
    fig.subplots_adjust(left=.085,right=.97,bottom=.094,top=.81,wspace=.028,hspace=.04)
    fig.text(.045,.946,('USER BLOCKS' if args.local else 'SYNTHETIC TEST   /   KNOWN LAYERS')+'                                ERCOLANO   1.48',color='#006e6a',size=11,weight='bold')
    fig.text(.045,.893,'Where the filters keep or lose the trace',size=20,color='#162f42',weight='bold')
    fig.text(.045,.855,'Same section in each row. Green marks candidate edges at local Z = 64.',size=11,color='#3a5564')
    for ax,title in zip(axes[0],['Input' if args.local else 'Known fronts in orange','Base filter','Oriented filter A']):
        ax.set_title(title,fontsize=11.2,fontweight='bold',color='#162f42',pad=6)
    with tempfile.TemporaryDirectory()as tmp:
        fn=Path(tmp)/'tile.raw';out=Path(tmp)/'tile.bin'
        for i in range(3):
            if args.local:
                raw=np.fromfile(args.local[i],dtype='u1').reshape(128,128,128)
                name='Crop '+str(i+1)
            else:
                raw,lines=make_planes(i)
                name=['Curved','Tight spacing','Undersampled'][i]
            raw.tofile(fn)
            axes[i,0].text(-.04,.5,name,transform=axes[i,0].transAxes,rotation=90,ha='center',va='center',fontsize=10,color='#3a5564')
            for j,mode in enumerate([None,'base','A']):
                ax=axes[i,j];ax.imshow(raw[z],cmap='gray',vmin=26,vmax=189,interpolation='nearest')
                ax.axis('off');ax.set_xlim(35.5,91.5);ax.set_ylim(84.5,42.5)
                if mode:
                    subprocess.run([args.exe.resolve(),fn,mode,out],check=True)
                    v=records(out)
                    ax.add_collection(LineCollection(segments(v,z),linewidths=1.2,colors='#09ffb5'))
                elif not args.local:
                    ax.plot(lines.T,np.arange(128),lw=.88,color='#ffab45')
    caption='A line can switch sheets. Check neighboring sections.' if args.local else 'The last row shows aliasing. Smooth tracks can follow the wrong layer.'
    fig.text(.085,.045,caption,color='#334e61',size=11)
    fig.savefig(args.out)
if __name__=='__main__':main()
