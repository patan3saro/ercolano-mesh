"""Measure geometry on actual charts returned by all four solvers."""
from pathlib import Path
import numpy as np
import csv
import importlib.util
import sys

here = Path(__file__).absolute().parent
spec = importlib.util.spec_from_file_location('study_quality', sys.argv[1])
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)
rows = []
for path in sorted((here/'../../cases').glob('PHerc0800_01[345].npz')):
    f = np.load(path)
    p, q = f['P'], f['Q']
    triangles = q[:, [[3, 0, 1], [3, 1, 2]]].reshape(-1, 3)
    for arm in ['ercolano', 'quick', 'native', 'early']:
        uv = np.load(here/f'{path.stem}_{arm}_warm.npy')
        rows.append(dict(case=path.stem, diagonal='13', arm=arm,
                         **study.evaluate(p, q, triangles, uv)))
with (here/'measurements/quality.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r['case'], r['arm'], *[round(r[k], 6) for k in
          ('mean_pct', 'p95_pct', 'max_pct', 'sd_excess', 'area_mae_pct')],
          r['nonpositive'], r['boundary_pairs'])
