"""Estimate a square hole from three observed rings of a regular depth grid."""
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=24)
def _rules(n):
    """Fixed-boundary linear operators for four candidate continuations."""
    m = n + 4
    indices = np.arange(m*m).reshape(m, m)
    centre = indices[1:-1, 1:-1].ravel()
    hole = indices[2:-2, 2:-2].ravel()
    eye = np.eye(m*m)
    lap = (4*eye[centre] - eye[centre+1] - eye[centre-1]
           - eye[centre+m] - eye[centre-m])

    def solve(matrix):
        free = matrix[:, hole]
        result = -np.linalg.solve(free.T @ free, free.T @ matrix)
        result[:, hole] = 0
        return result

    # Harmonic extension enforces zero Laplacian inside the gap.
    # Including the adjacent known ring yields the squared-Laplacian fit.
    interior = lap.reshape(n+2, n+2, -1)[1:-1, 1:-1].reshape(n*n, -1)
    harmonic = solve(interior)
    plate = solve(lap)
    position = (np.arange(1, n+1)/(n+1))[None, :, None]
    left = eye[indices[2:-2, 1]][:, None, :]
    right = eye[indices[2:-2, -2]][:, None, :]
    along = (left*(1-position) + right*position).reshape(n*n, -1)
    down = along.reshape(n, n, m, m).transpose(1, 0, 3, 2).reshape(n*n, -1)
    return np.stack((along, down, harmonic, plate))


def predict(ring):
    """Return candidates, weighted estimates and weights for B square windows.

    Input shape (B, n+6, n+6), n=1..11. Values are depths in grid units.
    The central n by n is ignored. Every other value must be finite.
    Candidate order is row, column, harmonic, squared Laplacian.
    """
    f = np.array(ring, dtype=float, copy=True)
    if f.ndim != 3 or f.shape[1] != f.shape[2] or not 7 <= f.shape[1] <= 17 or not len(f):
        raise ValueError('Expected a nonempty batch of 7 to 17 pixel square windows')
    n = f.shape[1] - 6
    f[:, 3:-3, 3:-3] = 0
    if not np.isfinite(f).all():
        raise ValueError('Three complete finite boundary rings are required')

    def proposals(a, k):
        pred = a.reshape(len(a), -1) @ _rules(k).reshape(4*k*k, -1).T
        return pred.reshape(len(a), 4, k, k)

    inner = proposals(f[:, 1:-1, 1:-1], n)
    outer = proposals(f, n+2)
    border = np.ones((n+2, n+2), bool)
    border[1:-1, 1:-1] = False
    observed = f[:, None, 2:-2, 2:-2][:, :, border]
    err = abs(outer[:, :, border] - observed).mean(-1)
    weights = (err + 0.035)**-3 * np.array([0.3, 0.3, 1., 1.])
    weights /= weights.sum(axis=1, keepdims=True)
    estimate = np.sum(weights[:, :, None, None] * inner, axis=1)
    return inner, estimate, weights
