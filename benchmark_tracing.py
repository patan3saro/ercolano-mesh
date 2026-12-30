"""One-thread paired timing on generated inputs. Run from the repository root."""
import argparse
import csv
import os
import platform
import time
from pathlib import Path

for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np
import scipy
from ercolano.tracing import clear_cache, trace


def synthetic(seed=145):
    """Fixed artificial layers. The benchmark measures execution and rounding."""
    rng = np.random.default_rng(seed)
    windows = []
    for width in (192, 256):
        for height in (144, 176, 208, 240, 272, 304):
            y, x = np.indices((height, width))
            t = x / (width - 1)
            for bend in (14, -20):
                a, b = rng.uniform(0.25, 0.75, size=2) * (height - 1)
                depth = a * (1 - t) + b * t + bend * np.sin(np.pi * t)
                image = 92 + 48 * np.cos((y - depth) * 2 * np.pi / 23)
                image += rng.normal(0, 7, image.shape)
                windows.append((image.clip(0, 255).astype(np.uint8), a, b))
    return windows


def measure(cases, methods, precision, repeats):
    rng = np.random.default_rng(145)
    for method in methods:
        diffs = []
        for image, a, b in cases:
            expected = trace(image, a, b, backend='full', precision=precision)
            actual = trace(image, a, b, backend=method, precision=precision)
            if actual.tobytes() != expected.tobytes():
                diffs.append(float(np.max(abs(actual - expected))))
        print(f'{method}: {len(cases)-len(diffs)}/{len(cases)} byte-identical to full, '
              f'maximum absolute change {max(diffs, default=0):.6g} rows')
    rows = []
    for epoch in range(repeats):
        order = rng.permutation(len(cases))
        for slot in range(len(methods)):
            method = methods[(epoch + slot) % len(methods)]
            clear_cache()
            start = time.perf_counter_ns()
            for idx in order:
                trace(*cases[idx], backend=method, precision=precision)
            ms = (time.perf_counter_ns() - start) / 1e6
            rows.append(dict(epoch=epoch, slot=slot, method=method, precision=precision,
                             windows=len(cases), elapsed_ms=ms))
    for method in methods:
        times = np.array([r['elapsed_ms'] for r in rows if r['method'] == method])
        if method == 'full':
            baseline = times
        print(f'{method}: {np.median(times):.2f} ms per batch, '
              f'{np.median(baseline) / np.median(times):.2f}x relative to full, '
              f'faster in {np.sum(times < baseline)}/{repeats} passes')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native', action='store_true', help='include the compiled library')
    parser.add_argument('--precision', choices=('single', 'mixed'), default='single')
    parser.add_argument('--repeats', type=int, default=12)
    parser.add_argument('--csv', type=Path, help='new file for per-pass timings')
    args = parser.parse_args()
    methods = ['full', 'tiles'] + (['native'] if args.native else [])
    if args.repeats < 1 or args.repeats % len(methods):
        parser.error('use a positive multiple of the number of methods')
    if args.csv and args.csv.exists():
        parser.error('output file already exists')
    print(platform.platform(), platform.python_version(), np.__version__, scipy.__version__)
    rows = measure(synthetic(), methods, args.precision, args.repeats)
    if args.csv:
        with args.csv.open('x', newline='') as fp:
            writer = csv.DictWriter(fp, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
