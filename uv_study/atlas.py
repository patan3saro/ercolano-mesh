"""One region per PHerc. 800 chart, scored on the native diagonal."""
from benchmark import argparse, np, Path, solve, evaluate, save


def study(folder, vc, reuse=None):
    files = sorted(folder.glob('PHerc0800_*.npz'))
    if len(files) != 82:
        raise ValueError(f"Expected 82 prepared charts, found {len(files)}")
    for f in files:
        z = np.load(f)
        p, g, q = z["P"], z["UV"], z["Q"]
        t = q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
        for method in ['grid', 'arap', 'flatboi', 'ercolano']:
            if method == 'flatboi':
                u = np.load(vc / (f.stem + '.npy'))
            elif reuse and method != 'grid':
                u = np.load(reuse / (f.stem + '_' + method + '.npy'))
            else:
                u = solve(p, g, q, t, method)
            yield dict(case=f.stem, row=int(z["origin"][0]), column=int(z["origin"][1]),
                       split="13", method=method, **evaluate(p, q, t, u))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cases", type=Path)
    ap.add_argument("native800", type=Path)
    ap.add_argument("results", type=Path)
    args = ap.parse_args()
    save(args.results, study(args.cases, args.native800))
