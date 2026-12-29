"""Generate geometry controls outside the timed sections for the two CPU experiments."""
import argparse
from pathlib import Path
import numpy as np
from benchmark import flatten


def controls(root):
    for group, out in (('cases','out'),('confirm','out2')):
        folder = root/out
        folder.mkdir(exist_ok=True)
        for f in sorted((root/group).glob('PHerc*.npz')):
            if group == 'cases' and f.stem not in {f'PHerc0800_0{k}' for k in (13,14,15)}:
                continue
            z = np.load(f)
            p, g, q = z['P'], z['UV'], z['Q']
            for name, n, k in [('ercolano',50,5),('quick',8,1)]:
                u, _ = flatten(p, g, q, steps=n, rounds=k)
                np.save(folder/(f.stem+'_'+name+'_13.npy'), u)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work", type=Path)
    controls(ap.parse_args().work)
