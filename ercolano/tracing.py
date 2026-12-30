"""Trace an anchored curve in a small axial CT section. See TRACING.md."""

import ctypes as ct
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import ndimage as nd


@lru_cache(maxsize=1)
def _load():
    lib = ct.CDLL(str(Path(__file__).with_name('_tracing.so').resolve()))
    pointer, integer = ct.c_void_p, ct.c_int
    lib.prepare.argtypes = [pointer, integer, integer, pointer, pointer, pointer]
    lib.prepare.restype = integer
    lib.matrows.argtypes = [integer] * 4 + [pointer, pointer, integer]
    lib.matrows.restype = integer
    impulse = np.zeros(19)
    impulse[9] = 1.
    return lib, nd.gaussian_filter1d(impulse, 0.9)[9:14].copy()


def _channels(image, native):
    if native:
        img = np.ascontiguousarray(image)
        lib, kernel = _load()
        result = np.empty((3, *img.shape), dtype='f')
        work = np.empty((2, *img.shape), dtype='f')
        if lib.prepare(img.ctypes.data, *img.shape, kernel.ctypes.data,
                       result.ctypes.data, work.ctypes.data):
            raise ValueError('Invalid native window')
        return result

    dy, dx = np.gradient(nd.gaussian_filter(image.astype('f'), 0.9))
    energy = dy * dy + dx * dx
    # Double-angle representation. A bright particle should not dominate
    # the tangent estimate, and reversing edge polarity should not flip it.
    return np.stack((dy * dy - dx * dx, -2 * dy * dx, energy)) * (1 / (energy + 40))


@lru_cache(maxsize=2)
def _kernel(sigma):
    radius = int(3 * sigma + 0.5)
    w = np.exp(-0.5 / sigma**2 * np.arange(-radius, radius + 1)**2)
    return (w / w.sum())[radius:].copy()


def _rows(n, lo, hi, sigma, dtype, native):
    weights = _kernel(sigma)
    radius = len(weights) - 1
    if radius >= n:
        # The kernel can reflect more than once for a small input.
        op = nd.gaussian_filter1d(np.eye(n), sigma, axis=0, truncate=3.0)
        return op[lo:hi].astype(dtype)

    if native:
        lib, _ = _load()
        result = np.empty((hi - lo, n), dtype=dtype)
        if lib.matrows(n, lo, hi, radius, weights.ctypes.data,
                       result.ctypes.data, dtype == 'f'):
            raise ValueError('Invalid Gaussian operator')
        return result

    table = np.zeros(2 * n + 1)
    table[:radius + 1] = weights
    i, j = np.arange(lo, hi)[:, None], np.arange(n)
    # Reflected neighbours across the left and right pixel boundaries.
    line = table[abs(i - j)] + table[i + j + 1] + table[2 * n - (i + j + 1)]
    return line.astype(dtype, copy=False)


@lru_cache(maxsize=16)
def _operator(n, sigma, dtype, native):
    return _rows(n, 0, n, sigma, dtype, native)


def clear_cache():
    """Drop the cached 1D operators. No window data survive a trace call."""
    _operator.cache_clear()
    _kernel.cache_clear()


def trace(image, start, end, *, backend='tiles', precision='single'):
    """Return one local row coordinate per column, including both endpoints.

    Use a 2D uint8 window, zero-based endpoint rows at the left and right
    edges, and roughly isotropic pixel spacing. The result is a proposal.
    Check adjacent slices for layer changes. See TRACING.md for the backends.
    """
    img = np.asarray(image)
    if img.ndim != 2 or img.dtype != np.uint8 or min(img.shape) < 8 or max(img.shape) > 512:
        raise ValueError('Expected a 2D uint8 window of 8 to 512 pixels per axis')
    height, width = img.shape
    a, b = float(start), float(end)
    if not (0 <= a <= height - 1 and 0 <= b <= height - 1):
        raise ValueError('Endpoint outside the window')
    if precision not in ('single', 'mixed') or backend not in ('tiles', 'native', 'full'):
        raise ValueError('Unknown precision or backend')

    if width not in (192, 256) or not 128 <= height <= 448:
        backend = 'full'
    native = backend == 'native'
    dtype = 'f' if precision == 'single' else 'd'
    channels = _channels(img, native).astype(dtype, copy=False)
    right = _operator(width, 34, dtype, native).T
    # Each iteration may request two neighbouring rows at a fractional depth.
    block = height if backend == 'full' else 32
    seen = np.zeros((height + block - 1) // block, dtype=bool)
    field = np.empty((2, height, width), dtype='f')
    columns = np.arange(width)
    chord = np.linspace(a, b, width)
    mean_slope = (b - a) / (width - 1)
    curve = chord.copy()
    for _ in range(6):
        row = curve.clip(0, height - 2).astype(int)
        frac = curve - row
        first, stop = row.min() // block, (row.max() + 1) // block + 1
        if backend == 'full':
            first, stop = 0, 1
        elif dtype == 'f' and stop * block > height and height % block < 16:
            # Very short final products may select a different BLAS kernel.
            return trace(img, a, b, backend='full', precision=precision)

        for tile in range(first, stop):
            if seen[tile]:
                continue
            last = tile + 1
            while last < stop and not seen[last]:
                last += 1
            lo, hi = tile * block, min(last * block, height)
            if backend == 'full':
                left = _operator(height, 24, dtype, False)
            else:
                left = _rows(height, lo, hi, 24, dtype, native)
            vertical = left @ channels
            if dtype == 'd':
                # Match float32 storage between the two 1D passes.
                vertical = vertical.astype('f').astype('d')
            x, y, energy = (vertical @ right).astype('f', copy=False)
            field[0, lo:hi] = np.tan(0.5 * np.arctan2(y, x)).clip(-1.35, 1.35)
            field[1, lo:hi] = np.hypot(x, y) / (energy + 0.02)
            seen[tile:last] = True

        slope, confidence = (field[:, row, columns] * (1 - frac)
                             + field[:, row + 1, columns] * frac)
        residual = slope - mean_slope
        integrated = np.cumsum((residual[:-1] + residual[1:]) * 0.5)
        # Distribute the closure error preferentially in uncertain intervals.
        weight = np.cumsum((1 - confidence[1:])**2 + 0.005)
        target = chord.copy()
        target[1:] += 0.9 * (integrated - integrated[-1] * (weight / weight[-1]))
        curve = np.clip(0.35 * curve + 0.65 * target, 3, height - 3)
    curve[0], curve[-1] = a, b
    return curve
