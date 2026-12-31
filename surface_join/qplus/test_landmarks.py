"""Numerical checks that need no external scans."""
import unittest
import numpy as np
from landmarks import records, sample, verify


class Landmarks(unittest.TestCase):
    def setUp(self):
        self.grid = np.array([[[0., 0, 1], [1, 0, 1]], [[0, 1, 1], [1, 1, 3]]])

    def test_triangle_diagonal(self):
        xyz = sample(self.grid, [.25, .75, .5], [.25, .75, .5])
        np.testing.assert_allclose(xyz, [[.25, .25, 1], [.75, .75, 2], [.5, .5, 1]])

    def test_missing_corner_invalidates_cell(self):
        for value in (np.nan, -1):
            self.grid[1, 1, 2] = value
            self.assertTrue(np.isnan(sample(self.grid, .1, .1)).all())

    def test_frame(self):
        for x in (-1, 1, np.nan):
            with self.assertRaises(ValueError):
                sample(self.grid, x, .5)

    def test_vertical_direction(self):
        point = dict(chart_source="TurnLinks", col0=0, row0=0,
                     u=5, v=555, x=.25, y=.25, z=1)
        self.assertEqual(verify(self.grid, point)[1], 0)
        with self.assertRaises(ValueError):
            verify(self.grid, dict(point, z=2))

    def test_published_sites(self):
        rows = records()
        self.assertEqual(len(rows), 8)
        self.assertEqual({(r["plate"], r["arrow"]) for r in rows},
                         {(p, i) for p in "ABCD" for i in "12"})
        for r in rows:
            self.assertEqual(r["status"], "excluded" if r["plate"]+r["arrow"] == "C2" else "retained")
            for axis in "xy":
                self.assertTrue(0 <= float(r[axis]) - int(r[axis+"0"]) < 432)


if __name__ == "__main__":
    unittest.main()
