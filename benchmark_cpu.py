"""Paired CPU timings of Ercolano's spline correction on synthetic patches."""
import csv
import os
import platform
import sys
import time
from pathlib import Path

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np
import scipy
from ercolano.surface import correct


def patch(side, guides, seed):
    rng = np.random.default_rng(seed)
    y, x = 4. * (np.indices((side, side)) - side // 2)
    # A bent sheet. Its central vertex is the fixed seed.
    depth = .0008 * y**2 + .0002 * x**2 + 2. * np.sin(y / 11.)
    nodes = np.stack((depth, y, x), axis=-1)
    xy = rng.uniform(x.min() + 1., x.max() - 1., (guides, 2))
    xy[0] = [.25, -.5]  # The first guide uses the pinned vertex.
    u, v = xy.T
    z = (.0008 * u**2 + .0002 * v**2 + 2. * np.sin(u / 11.) +
         4. * np.sin(v / 18.) + rng.normal(0., 1. if seed % 2 else 11., guides))
    return nodes, np.column_stack((z, xy))


def measure(side, guides, seed):
    nodes, targets = patch(side, guides, seed)
    order = [False, True] if seed % 2 == 0 else [True, False]
    results = {}
    for local in order:
        cpu = time.process_time_ns()
        start = time.perf_counter_ns()
        surface, report = correct(nodes, targets, force_spline=True, local_loo=local)
        wall = time.perf_counter_ns() - start
        cpu = time.process_time_ns() - cpu
        results[local] = surface, report, wall / 1e6, cpu / 1e6
    base, a, wall_a, cpu_a = results[False]
    fast, b, wall_b, cpu_b = results[True]
    np.testing.assert_array_equal(base, fast)
    err = np.abs(np.subtract(a['withheld_errors_vox'], b['withheld_errors_vox']))
    np.testing.assert_allclose(err, 0., rtol=0., atol=1e-8)
    np.testing.assert_allclose(a['withheld_guide_mae'], b['withheld_guide_mae'], rtol=0., atol=1e-8)
    for key in ('trigger', 'decision', 'consistent', 'relative_gain_test'):
        if a[key] != b[key]:
            raise AssertionError((key, side, guides, seed))
    return dict(side=side, guides=guides, seed=seed, first='local' if order[0] else 'full',
                full_ms=wall_a, local_ms=wall_b, full_cpu_ms=cpu_a, local_cpu_ms=cpu_b,
                max_guide_delta_vox=float(err.max()), trigger=bool(a['trigger']))


def main():
    print(platform.platform(), platform.python_version(), np.__version__, scipy.__version__, file=sys.stderr)
    info = Path('/proc/cpuinfo')
    if info.exists():
        print(next((s for s in info.read_text().splitlines() if s.startswith('model name')), ''), file=sys.stderr)
    if hasattr(os, 'sched_getaffinity'):
        print('Allowed CPUs', sorted(os.sched_getaffinity(0)), file=sys.stderr)
    writer = None
    for side, guides in [(7, 10), (17, 10), (33, 10), (33, 30), (65, 10), (65, 30), (65, 50)]:
        for seed in (100, 101):
            measure(side, guides, seed)
        rows = [measure(side, guides, seed) for seed in range(20)]
        if writer is None:
            writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator='\n')
            writer.writeheader()
        writer.writerows(rows)
        full, local = (np.median([r[k] for r in rows]) for k in ('full_ms', 'local_ms'))
        print(f'{side}x{side} | {guides} guides | {full:.2f} ms | {local:.2f} ms | {full/local:.2f}x',
              file=sys.stderr)


if __name__ == '__main__':
    main()
