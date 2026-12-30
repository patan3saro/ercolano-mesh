"""Numerical and geometric checks with generated windows and no network."""
import os
import unittest

import numpy as np
from ercolano.tracing import trace


class TestTracing(unittest.TestCase):
    def test_horizontal_and_anchors(self):
        image = np.full((145, 192), 108, dtype=np.uint8)
        f = trace(image, 73.25, 73.25)
        np.testing.assert_allclose(f, 73.25, rtol=0, atol=1e-12)
        self.assertEqual(f.shape, (192,))
        a, b = 0.125, 143.875
        f = trace(image, a, b)
        self.assertEqual((f[0], f[-1]), (a, b))
        self.assertTrue(np.all((f >= 0) & (f < len(image))))

    def test_bend(self):
        x = np.arange(256)
        true = 120 + 20 * np.sin(np.pi * x / 255)
        image = 90 + 45 * np.cos((np.arange(240)[:, None] - true) * 2 * np.pi / 27)
        f = trace(image.astype(np.uint8), true[0], true[-1])
        chord = np.linspace(true[0], true[-1], 256)
        self.assertLess(np.mean(abs(f - true)), np.mean(abs(chord - true)))

    def test_validation(self):
        img = np.zeros((128, 256), dtype=np.uint8)
        for obj in (img[..., None], img[:7], img.astype(float), np.tile(img, (1, 3))):
            with self.assertRaises(ValueError):
                trace(obj, 2, 5)
        for value in (np.nan, -1, 128, np.inf):
            with self.assertRaises(ValueError):
                trace(img, value, 4)
        with self.assertRaises(ValueError):
            trace(img, 10, 15, backend='missing')
        with self.assertRaises(ValueError):
            trace(img, 10, 15, precision='missing')

    def check_backend(self, backend):
        rng = np.random.default_rng(145)
        for h, w in [(8, 8), (92, 130), (128, 192), (194, 256), (291, 192), (448, 256)]:
            # Include noncontiguous views, a short last tile and fallback shapes.
            data = rng.integers(0, 256, (h, w), dtype=np.uint8)[:, ::-1]
            original = data.copy()
            for a, b in ((h * 0.25, h * 0.75), (h - 3.5, h - 1)):
                for precision in ('single', 'mixed'):
                    f = trace(data, a, b, backend=backend, precision=precision)
                    ref = trace(data, a, b, backend='full', precision=precision)
                    np.testing.assert_allclose(f, ref, rtol=0, atol=2e-4)
                    self.assertEqual((f[0], f[-1]), (a, b))
            np.testing.assert_array_equal(data, original)

    def test_tiles(self):
        self.check_backend('tiles')

    @unittest.skipUnless(os.environ.get('ERCOLANO_TEST_NATIVE') == '1', 'optional C++ backend')
    def test_native(self):
        self.check_backend('native')


if __name__ == '__main__':
    unittest.main()
