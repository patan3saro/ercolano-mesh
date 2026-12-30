#!/usr/bin/env python3
"""Compare two localizations to a shared 1-D intensity target. NumPy and SciPy only.

Input NPZ arrays "profiles" (N by 105, sampled at 0.25 voxel on [-13,13])
and "half" (N numbers, first prediction = +half, second = -half).
Coordinates are relative to the midpoint. This is a local agreement statistic,
not ground truth for material identity. See --self-test or --demo.
"""
import argparse
import csv
import json
import numpy as np
from scipy.ndimage import gaussian_filter1d

GRID = np.linspace(-13., 13., 105)
STEP = float(GRID[1] - GRID[0])
KINDS = ('absolute', 'rising', 'falling', 'bright', 'dark')


def target(profiles, kind='absolute', sigma=1.25, radius=8.):
    """Return subvoxel peak position, signed derivative and amplitude for each ray."""
    x = np.asarray(profiles, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != GRID.size or not np.isfinite(x).all():
        raise ValueError('Expected finite N by 105 intensity profiles')
    if not (0 < sigma <= 3.) or radius <= 0 or radius + 3*sigma + STEP > 13.:
        raise ValueError('Window and smoothing support must fit the input profiles')
    if kind not in KINDS:
        raise ValueError('Unknown target type')
    grad = gaussian_filter1d(x, sigma/STEP, order=1, truncate=3.)/STEP
    if kind in ('bright', 'dark'):
        signal = gaussian_filter1d(x, sigma/STEP, truncate=3.)
        score = signal if kind == 'bright' else -signal
    elif kind == 'absolute':
        score = np.abs(grad)
    else:
        score = grad if kind == 'rising' else -grad
    # Prefer the stronger local extremum. A flat pair of adjacent samples
    # represents one extremum. Non-adjacent ties are left unresolved.
    left, centre, right = score[:, :-2], score[:, 1:-1], score[:, 2:]
    mask = (centre > left) & (centre >= right)
    if kind not in ('bright', 'dark'):
        mask &= centre > 1e-10
    denom = np.where(mask, 2*centre - left - right, 1.)
    offset = np.clip((right-left)/(2*denom), -.5, .5)
    position = GRID[1:-1] + STEP * offset
    mask &= np.abs(position) <= radius
    candidates = np.where(mask, centre, -np.inf)
    pick = np.argmax(candidates, axis=1)
    ii = np.arange(len(x))
    value = candidates[ii, pick]
    ties = np.sum(np.isclose(candidates, value[:, None], rtol=1e-10, atol=1e-10), axis=1)
    keep = np.isfinite(value) & (ties == 1)
    result = [position[ii, pick], grad[ii, pick + 1], value]
    return tuple(np.where(keep, vec, np.nan) for vec in result)


def errors(profiles, half, **kwargs):
    """Both predictions use one shared image target. Missing targets stay NaN."""
    p, g, a = target(profiles, **kwargs)
    h = np.asarray(half, dtype=float)
    if h.shape != p.shape or not np.isfinite(h).all():
        raise ValueError('Expected one finite half-separation per profile')
    return p, g, a, h - p, -h - p


def triplet_errors(first, second, threshold=2.):
    """Use signed residuals at three consecutive probes for each method."""
    result = []
    for v in (first, second):
        a = np.asarray(v, dtype=float)
        if a.ndim != 2 or a.shape[1] != 3 or not np.isfinite(a).all():
            raise ValueError('Expected finite N by 3 residuals')
        result.append((np.all(np.abs(a) <= threshold, axis=1), a.std(axis=1)))
    return result


def demo_data():
    # Synthetic profiles only, with positive and negative contrast.
    offsets = np.array([1.5, -2., .75, -1.])
    sign = np.array([1., -1., -1., 1.])
    profiles = 120 + 40 * sign[:, None] * np.tanh((GRID - offsets[:, None]) / .8)
    return profiles, np.array([1., -1.8, -.75, .4]), offsets, sign


def self_test():
    x, h, expected, sign = demo_data()
    p, g, _, a, b = errors(x, h)
    np.testing.assert_allclose(p, expected, atol=.02)
    np.testing.assert_array_equal(np.sign(g), sign)
    # Swapping predictions swaps their errors but leaves the target unchanged.
    q, _, _, c, d = errors(x, -h)
    np.testing.assert_allclose(q, p)
    np.testing.assert_allclose([a,b], [d,c])
    rev = errors(x[:, ::-1], -h)
    np.testing.assert_allclose(rev[0], -p, atol=1e-9)
    np.testing.assert_allclose(rev[1], -g, atol=1e-9)
    for k, s in [('rising', 1.), ('falling', -1.)]:
        q = target(x, kind=k)[0]
        np.testing.assert_allclose(q[sign == s], expected[sign == s], atol=.02)
        assert np.isnan(q[sign != s]).all()
    assert np.isnan(target(np.ones((1, 105)))[0]).all()
    bump = np.exp(-GRID**2/2.)
    assert np.isnan(target(bump[None])[0][0])  # two equally strong edges
    assert abs(target(bump[None], kind='bright')[0][0]) < 1e-8
    ((ok1, r1), (ok2, r2)) = triplet_errors([[3,3,3]], [[-1,0,1]])
    assert not ok1[0] and ok2[0] and r1[0] == 0 and r2[0] > 0
    print('PASS: localization, polarity, swap, reversal, ties, brightness and triplets')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--input', help='NPZ with profiles and half')
    source.add_argument('--demo', action='store_true')
    source.add_argument('--self-test', action='store_true')
    parser.add_argument('--kind', choices=KINDS, default='absolute')
    parser.add_argument('--sigma', type=float, default=1.25)
    parser.add_argument('--radius', type=float, default=8.)
    parser.add_argument('--csv', help='Optional path for per-ray residuals')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.demo:
        x, h = demo_data()[:2]
    else:
        with np.load(args.input, allow_pickle=False) as data:
            x, h = data['profiles'], data['half']
    p, g, amp, a, b = errors(x, h, kind=args.kind, sigma=args.sigma, radius=args.radius)
    good = np.isfinite(p)
    result = dict(total=len(p), measured=int(good.sum()), rising=int((g > 0).sum()))
    if good.any():
        for key, v in [('first', a), ('second', b)]:
            result[key] = dict(median_abs=float(np.median(np.abs(v[good]))),
                               within_two=float(np.mean(np.abs(v[good]) <= 2)))
    print(json.dumps(result, indent=2))
    if args.csv:
        with open(args.csv, 'w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(('position','gradient','amplitude','first_error','second_error'))
            writer.writerows(zip(p, g, amp, a, b))


if __name__ == '__main__':
    main()
