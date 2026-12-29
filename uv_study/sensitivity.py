"""Decompose PHerc. 800 errors by edge type and repeat the short run on the same charts."""
from benchmark import argparse, np, Path, solve, flatten, save


def study(folder, external, reuse=None):
    files = sorted(folder.glob('PHerc0800_*.npz'))
    if len(files) != 82:
        raise ValueError("Expected 82 charts")
    for path in files:
        a = np.load(path)
        p, g, q = a['P'], a['UV'], a['Q']
        native = q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
        ends = np.stack((q, np.roll(q, 1, axis=1)), axis=-1).reshape(-1, 2)
        sides = np.unique(np.sort(ends, axis=1), axis=0)
        diagonal = q[:, [1, 3]]
        for m in ['arap', 'flatboi', 'ercolano', 'quick']:
            if m == 'flatboi':
                u = np.load(external/(path.stem+'.npy'))
            elif m == 'quick':
                u = flatten(p, g, q, steps=8, rounds=1)[0]
            elif reuse:
                u = np.load(reuse/(path.stem+'_'+m+'.npy'))
            else:
                u = solve(p, g, q, native, m)
            stats = dict(case=path.stem, method=m)
            for name, ends in [('sides', sides), ('diagonals', diagonal)]:
                i, j = ends.T
                length = np.linalg.norm(p[i]-p[j], axis=1)
                error = np.abs(np.linalg.norm(u[i]-u[j], axis=1)/length - 1)
                stats[name] = len(ends)
                stats[name+'_pct'] = 100*error.mean()
            yield stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cases", type=Path)
    ap.add_argument("native800", type=Path)
    ap.add_argument("results", type=Path)
    args = ap.parse_args()
    save(args.results, study(args.cases, args.native800))
