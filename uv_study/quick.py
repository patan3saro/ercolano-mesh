"""Exploratory short run. Three development cases recur in the atlas, counted once."""
from benchmark import argparse, np, Path, flatten, evaluate, save


def trial(root):
    seen = set()
    for folder in ['cases', 'confirm', 'atlas']:
        files = sorted((root/folder).glob('PHerc*.npz'), key=lambda f: ('0800' not in f.name, f.name))
        for f in files:
            a = np.load(f)
            p, g, q = a['P'], a['UV'], a['Q']
            if f.stem in seen:
                orig = np.load(root/'cases'/f.name)
                if not all(np.array_equal(orig[k], a[k]) for k in ('P', 'UV', 'Q')):
                    raise ValueError(f"Different windows for {f.stem}")
                continue
            seen.add(f.stem)
            t = q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
            u, _ = flatten(p, g, q, steps=8, rounds=1)
            yield dict(case=f.stem, cohort=folder, split='13', method='quick', **evaluate(p, q, t, u))
    if len(seen) != 121:
        raise ValueError(f"Expected 121 distinct case IDs, found {len(seen)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="contains cases/, confirm/ and atlas/")
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    save(args.output, trial(args.folder))
