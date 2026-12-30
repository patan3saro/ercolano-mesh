"""Offline tests for short local interruptions in a depth chart."""
import unittest

import numpy as np

from ercolano.gaps import predict


class GapTests(unittest.TestCase):
    def test_planes(self):
        for size in range(7, 18):
            r, c = np.indices((size, size))
            plane = (3.4 + .25*r - .41*c)[None]
            masked = plane.copy()
            masked[:, 3:-3, 3:-3] = np.nan
            methods, result, weights = predict(masked)
            np.testing.assert_allclose(result, plane[:, 3:-3, 3:-3], atol=1e-10)
            for k in range(4):
                np.testing.assert_allclose(methods[:, k], result, atol=1e-10)
            np.testing.assert_allclose(weights.sum(1), 1)
            self.assertTrue(np.all(np.isnan(masked[:, 3:-3, 3:-3])))

    def test_hidden_and_transposed(self):
        batch = np.random.default_rng(146).normal(size=(3, 13, 13))
        truth = predict(batch)[1]
        batch[:, 3:-3, 3:-3] = 1e6
        np.testing.assert_array_equal(predict(batch)[1], truth)
        np.testing.assert_allclose(predict(batch.transpose(0, 2, 1))[1],
                                   truth.transpose(0, 2, 1), atol=1e-10)

    def test_reject_bad_inputs(self):
        for shape in [(0, 9, 9), (3, 6, 6), (1, 18, 18), (9, 9), (1, 7, 8)]:
            with self.assertRaises(ValueError):
                predict(np.zeros(shape))
        with self.assertRaises(ValueError):
            predict(np.full((1, 7, 7), np.nan))


if __name__ == '__main__':
    unittest.main()
