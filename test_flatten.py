"""Small charts with known support and geometry. No network or original scans."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import numpy as np
from PIL import Image

from ercolano.charts import chart, triangles, full_cells
from ercolano.flatten import (boundary, collisions, edges, flatten, length,
                              protect, signed_area2)
from ercolano.unwrap import export


def grid(n=8):
    y, x = np.mgrid[0:n, 0:n]
    return np.dstack((20.+x, 30.+y, 40.+0*x)), np.ones((n, n), bool)


class ChartTests(unittest.TestCase):
    def test_isometry(self):
        p, g, q, _ = chart(*grid(), 1.)
        original = p.copy()
        for steps, rounds in [(50, 5), (8, 1)]:
            v, _ = flatten(p, g, q, steps=steps, rounds=rounds)
            np.testing.assert_allclose(v, g, atol=1e-10)
            np.testing.assert_array_equal(original, p)

    def test_hole_and_component(self):
        p, m = grid(12)
        m[3:5, 2:5] = False
        m[:, 8] = False
        p, g, q, ij = chart(p, m, 1)
        self.assertTrue((ij[:, 1] < 8).all())
        self.assertTrue(m[tuple(ij.T)].all())
        self.assertEqual(len(q), full_cells(m[:, :8]).sum())
        self.assertEqual(len(p)-len(edges(triangles(q), len(p)))+2*len(q), 0)

    def test_nonisometric_patch(self):
        p, m = grid()
        p[..., 0] *= 1.25
        p[..., 1] += .2*p[..., 0]
        p, g, q, _ = chart(p, m, 1.)
        i, j = edges(q, len(g)).T
        u, _ = flatten(p, g, q)
        np.testing.assert_allclose(length(p[i]-p[j]), length(u[i]-u[j]), atol=1e-6)
        self.assertEqual(len(collisions(u, boundary(q, len(g)))), 0)

    def test_repair(self):
        p, g, q, _ = chart(*grid(), 1.)
        folded = g.copy()
        folded[0] = g[-1] + .1
        self.assertGreater(len(collisions(folded, boundary(q, len(g)))), 0)
        u, log = protect(g, folded, q, edges(q, len(g)))
        self.assertGreater(log["initial_flips_both_splits"], 0)
        self.assertFalse(len(collisions(u, boundary(q, len(g)))))
        for faces in [triangles(q), triangles(np.roll(q, 1, axis=1))]:
            self.assertTrue((signed_area2(u, faces)>0).all())

    def test_invalid_inputs(self):
        xyz, mask = grid()
        with self.assertRaises(ValueError):
            chart(xyz, ~mask, 1.)
        p, g, q, _ = chart(xyz, mask, 1.)
        p[0] = p[1]
        with self.assertRaises(ValueError):
            flatten(p, g, q)

    def test_tifxyz_export(self):
        with TemporaryDirectory() as work:
            folder = Path(work)/'src'
            folder.mkdir()
            p, m = grid(10)
            m[4, 4] = False
            Image.fromarray(m.astype(np.uint8)*255).save(folder/'mask.tif')
            for k, im in zip('xyz', p.transpose(2, 0, 1)):
                Image.fromarray(im.astype('f')).save(folder/(k+'.tif'))
            (folder/'meta.json').write_text(json.dumps(dict(format='tifxyz', type='seg', scale=[1, 1])))
            dst = Path(work)/'out'
            info = export(folder, dst, [1, 1, 7, 7], quick=True)
            data = np.load(dst/'chart.npz')
            self.assertEqual(info['cells'], 45)
            np.testing.assert_array_equal(data['P'], p[tuple(data['ij'].T)])
            self.assertEqual((dst/'chart.obj').read_text().count('\nf '), 90)
            with self.assertRaises(FileExistsError):
                export(folder, dst)
            with self.assertRaises(ValueError):
                export(folder, folder/'nested')
            with self.assertRaises(ValueError):
                export(folder, Path(work)/'bad', [4, 4, 6, 6])


if __name__ == '__main__':
    unittest.main()
