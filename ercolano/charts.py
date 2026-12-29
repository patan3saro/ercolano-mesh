"""Extract a single side-connected chart from a tifxyz grid, preserving holes."""
import numpy as np
from scipy import ndimage


def full_cells(mask):
    return mask[:-1, :-1] & mask[1:, :-1] & mask[:-1, 1:] & mask[1:, 1:]


def _largest(cells):
    labels, count = ndimage.label(cells)
    if not count:
        raise ValueError("No complete quadrilateral in this region")
    return labels == 1 + np.argmax(np.bincount(labels.ravel())[1:])


def chart(points, valid, step):
    """Return XYZ, regular UV, ordered quadrilaterals and original (row, column).

    Keep the largest component by cell count. If two cells in it touch at a
    single corner with both other neighbours absent, remove the less supported
    one, break ties in row-major order and repeat. Never fill gaps.
    """
    valid = np.asarray(valid, dtype=bool)
    points = np.asarray(points, dtype=float)
    if valid.ndim != 2 or points.shape != (*valid.shape, 3):
        raise ValueError("Expected an H by W mask and H by W by 3 XYZ coordinates")
    if not np.isfinite(points[valid]).all() or not np.isfinite(step) or step <= 0:
        raise ValueError("Invalid coordinates or sampling step")
    cells = _largest(full_cells(valid))
    while True:
        a, b = cells[:-1, :-1], cells[:-1, 1:]
        c, d = cells[1:, :-1], cells[1:, 1:]
        corners = np.argwhere((a == d) & (b == c) & (a != b))
        if not len(corners):
            break
        support = ndimage.convolve(cells.astype(int), [[0, 1, 0], [1, 0, 1], [0, 1, 0]],
                                   mode="constant")
        for y, x in corners:
            pair = [(i, j) for i in (y, y+1) for j in (x, x+1) if cells[i, j]]
            if len(pair) == 2:
                cells[min(pair, key=lambda p: support[p])] = False
        cells = _largest(cells)
    width = valid.shape[1]
    y, x = np.nonzero(cells)
    ids = (y * width + x)[:, None] + [0, 1, width + 1, width]
    used, quads = np.unique(ids, return_inverse=True)
    ij = np.column_stack(np.unravel_index(used, valid.shape))
    return (points.reshape(-1, 3)[used], ij[:, ::-1] * float(step),
            quads.reshape(-1, 4).astype(np.int32), ij)


def triangles(quads):
    return np.vstack((quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]))
