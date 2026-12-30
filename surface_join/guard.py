"""Conservative exclusion of quad patches covered by earlier input charts."""
import ctypes as C
from pathlib import Path
import math

import numpy as np
from scipy import ndimage


def components(mask, minimum):
    """Retain four-connected components with at least minimum complete faces."""
    if minimum < 1:
        raise ValueError("minimum must be at least one")
    ids, _ = ndimage.label(mask)
    keep = np.bincount(ids.ravel()) >= minimum
    keep[0] = False
    return keep[ids]


def complete(points):
    """Convert valid vertices to complete faces on the grid."""
    return points[:-1, :-1] & points[1:, :-1] & points[:-1, 1:] & points[1:, 1:]


class Guard:
    """An exclusion grid for proposals from disjoint charts. Use serially."""
    def __init__(self, extent, pitch=8, library=None):
        dims = tuple(extent)
        if len(dims) != 3 or not all(math.isfinite(x) and x > 0 for x in dims):
            raise ValueError("supply positive XYZ extents")
        if not math.isfinite(pitch) or pitch <= 0:
            raise ValueError("supply a positive bin width")
        self.pitch = float(pitch)
        sizes = tuple(math.ceil(x / pitch) for x in dims)
        if max(sizes) >= 2**31 or math.prod(sizes) >= 2**63:
            raise ValueError("grid too large")
        self.bins = np.array(sizes, dtype=np.int32)
        self.bits = np.zeros((math.prod(sizes)+7)//8, dtype=np.uint8)
        fn = Path(library) if library else Path(__file__).with_name("boxes.so")
        self._op = C.CDLL(str(fn.resolve())).quad_boxes
        self._op.argtypes = [C.c_void_p, C.c_void_p, C.c_double, C.c_double,
                             C.c_int, C.c_int, C.c_void_p, C.c_void_p, C.c_int]
        self._op.restype = C.c_int

    def _apply(self, xyz, mask, margin, insert):
        p = np.require(xyz, dtype=np.float32, requirements=["C", "A"])
        sel = np.array(mask, dtype=bool, order="C", copy=True)
        if p.ndim != 3 or p.shape[2] != 3 or min(p.shape[:2]) < 2:
            raise ValueError("expected an H x W x 3 chart")
        h, w = p.shape[:2]
        if sel.shape != (h-1, w-1) or max(h,w) >= 2**31-1:
            raise ValueError("face mask does not match grid")
        if not math.isfinite(margin) or margin < 0:
            raise ValueError("invalid exclusion margin")
        status = self._op(self.bits.ctypes.data, self.bins.ctypes.data, self.pitch,
                          margin, h, w, p.ctypes.data, sel.ctypes.data, insert)
        if status:
            raise ValueError("invalid selected vertex or outside grid, discard this guard")
        return sel

    def add(self, xyz, mask):
        """Reserve boxes for all selected faces. Abort the run on invalid input."""
        self._apply(xyz, mask, 0, True)

    def remaining(self, xyz, mask, margin=6, minimum=9):
        """Return components separated from all previously reserved faces."""
        keep = self._apply(xyz, mask, margin, False)
        return components(keep, minimum)
