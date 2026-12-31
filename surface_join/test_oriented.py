"""Tests for the optional oriented library, including non-flat quads."""
import os
from pathlib import Path
import unittest

import numpy as np
from guard import Guard

SO = Path(os.environ.get("ORIENTED_LIB", Path(__file__).with_name("oriented.so")))
BOXES = Path(os.environ.get("BOXES_LIB", Path(__file__).with_name("boxes.so")))


@unittest.skipUnless(SO.is_file(), "build oriented.so for these tests")
class TestOriented(unittest.TestCase):
    def setUp(self):
        self.guard = Guard((64,64,64), 1, SO)
        self.mask = np.ones((1,1), dtype=bool)

    def test_sheets_with_overlapping_boxes(self):
        x, y = np.indices((2,2))*20+10
        q = np.stack((x,y,x), axis=2)
        shifted = q + [0,0,12]
        coarse = Guard((64,64,64), 1, BOXES)
        coarse.add(q, self.mask)
        self.assertFalse(coarse.remaining(shifted, self.mask, 0, 1).any())
        self.guard.add(q, self.mask)
        self.assertTrue(self.guard.remaining(shifted, self.mask, 0, 1).all())
        self.assertFalse(self.guard.remaining(shifted, self.mask, 6, 1).any())
        crossing = q.copy()
        crossing[:,:,2] = 40-x
        self.assertFalse(self.guard.remaining(crossing, self.mask, 0, 1).any())

    def test_containment_and_margin(self):
        rng = np.random.default_rng(20261231)
        for width in (1, 3, 4, 8):
            grid = Guard((64, 69, 73), width, SO)
            for i in range(50):
                q = rng.uniform(8, 55, (4,3)).astype("f4")
                if i < 3:
                    q[:,i] = 24
                grid.bits.fill(0)
                grid.add(q.reshape(2,2,3), self.mask)
                # Each convex combination lies inside the four-corner envelope.
                # Form differences first so a constant coordinate on a bin
                # boundary stays exact despite floating-point summation.
                weights = rng.dirichlet(np.ones(4), 100)
                points = q[0] + weights[:,1:] @ (q[1:].astype(float) - q[0])
                x,y,z = (points / width).astype(np.int64).T
                bit = (z*grid.bins[1]+y)*grid.bins[0]+x
                self.assertTrue(((grid.bits[bit//8] >> (bit%8)) & 1).all())
                close = points + rng.uniform(-5.99, 5.99, points.shape)
                cells = np.repeat(close, 4, axis=0).reshape(-1,2,3)
                mask = np.zeros((len(cells)-1,1), bool)
                mask[::2] = True
                self.assertFalse(grid.remaining(cells, mask, 6, 1).any())

    def test_vertex_permutation_and_collapsed_edge(self):
        p = np.array([[10,10,10],[30,10,30],[10,30,31],[30,30,15]], dtype="f4")
        self.guard.add(p.reshape(2,2,3), self.mask)
        for order in ([3,2,1,0], [1,0,3,2], [0,1,2,0]):
            other = p[order].reshape(2,2,3)
            self.assertFalse(self.guard.remaining(other, self.mask, 0, 1).any())


if __name__ == "__main__":
    unittest.main()
