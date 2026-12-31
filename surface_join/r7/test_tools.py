"""Synthetic tests for the two CPU tools. No scan or network access required."""
import ctypes as C
from pathlib import Path
import unittest
import numpy as np
from offsets import read, entry, REASONS
from quick_uv import UV
from ercolano.flatten import flatten

HERE = Path(__file__).parent.resolve()


class Offsets(unittest.TestCase):
    def setUp(self):
        r = np.random.default_rng(864800)
        self.v = r.integers(0, 256, (128,) * 3, dtype='u1')
        self.p = r.uniform(0, 128, (10000, 3))
        self.n = r.normal(size=self.p.shape).astype('f')
        self.n[:4] = np.eye(4, 3)

    def test_scoring(self):
        scalar = C.CDLL(str(HERE / 'libscalar.so')).offsets
        scalar.argtypes, scalar.restype = entry.argtypes, None
        for mode in ('pair', 'four'):
            plain = read(self.v, self.p, self.n, mode)
            flags, notes = read(self.v, self.p, self.n, mode, explain=True)
            np.testing.assert_array_equal(plain, flags)
            np.testing.assert_array_equal(flags[:, 0] != 0, notes['reason'] == 0)
            self.assertTrue(np.all((notes['reason'] >= 0) & (notes['reason'] < len(REASONS))))
            self.assertGreater(np.count_nonzero(flags[:, 0]), 30)
            other = np.empty_like(flags)
            scalar(self.v.ctypes.data, self.p.ctypes.data, self.n.ctypes.data, len(self.p),
                   int(mode == 'pair'), other.ctypes.data, None)
            np.testing.assert_array_equal(flags, other)

    def test_flat_and_invalid(self):
        self.v.fill(75)
        flags, info = read(self.v, self.p, self.n, explain=True)
        self.assertTrue(np.all(flags[:, 0] == 0))
        self.assertEqual(info['reason'][3], 1)
        self.assertEqual(read(self.v, self.p[:0], self.n[:0]).shape, (0, 5))
        with self.assertRaises(ValueError):
            read(self.v[1:], self.p, self.n)
        with self.assertRaises(ValueError):
            read(self.v, self.p, self.n[1:])
        self.p[0] = np.nan
        with self.assertRaises(ValueError):
            read(self.v, self.p, self.n)

    def test_direction(self):
        v = np.empty_like(self.v)
        v[:] = np.clip(np.round(100 + 50 * np.tanh((np.arange(128)-64)/2)), 1, 255)
        p = np.array([[63., 64., 64.], [65., 64., 64.]])
        n = np.array([[1., 0., 0.]] * 2)
        for mode in ('pair', 'four'):
            a = read(v, p, n, mode)
            b = read(v, p, -n, mode)
            np.testing.assert_array_equal(a[:, 0], [1, -1])
            np.testing.assert_array_equal(a[:, 0], -b[:, 0])
            np.testing.assert_array_equal(a[:, 1:], b[:, 1:])


class Flatten(unittest.TestCase):
    def test_new_positions_on_fixed_topology(self):
        y, x = np.indices((12, 15))
        g = np.column_stack((x.ravel(), y.ravel())).astype(float)
        j = np.arange(len(g)).reshape(y.shape)[:-1, :-1].ravel()
        q = j[:, None] + [0, 1, 16, 15]
        plan = UV(g, q)
        for scale in [0.2, 0.88, 0.31]:
            p = np.column_stack((g, scale * np.cos(g[:, 0] * .33) * np.sin(g[:, 1] * .42)))
            saved = p.copy()
            u, info = plan.flatten(p)
            v, ref = flatten(p, g, q, steps=8, rounds=1)
            np.testing.assert_allclose(u, v, rtol=0, atol=1e-7)
            np.testing.assert_array_equal(saved, p)
            for key in ('initial_flips_both_splits', 'initial_boundary_pairs'):
                self.assertEqual(info[key], ref[key])
        with self.assertRaises(ValueError):
            plan.flatten(np.zeros_like(p))
        with self.assertRaises(ValueError):
            UV(g, q + 1)


if __name__ == '__main__':
    unittest.main()
