"""Small regression tests for the paired comparison. Run with unittest."""
import unittest
import numpy as np
from compare_reading import compare


class PairedTest(unittest.TestCase):
    def test_equal_totals_can_hide_changes(self):
        y = [[1, 0], [1, 0]]
        old = [[3, 2], [1, 0]]
        new = [[1, 2], [3, 0]]
        self.assertEqual(compare(y, old, new), dict(
            n=4, k=2, before=1, after=1, gained=1, lost=1))

    def test_common_domain(self):
        y = [[1, 0], [1, 0]]
        good = [[True, True], [False, True]]
        a = [[0, 1], [float("nan"), 0]]
        b = [[1, 0], [2, 0]]
        self.assertEqual(compare(y, a, b, good), dict(
            n=3, k=1, before=0, after=1, gained=1, lost=0))

    def test_ties_and_unsigned_scores(self):
        y = [[1, 0, 0]]
        a = np.zeros((1, 3), dtype=np.uint8)
        b = np.array([[0, 255, 0]], dtype=np.uint8)
        self.assertEqual(compare(y, a, b)["lost"], 1)

    def test_invalid_data(self):
        with self.assertRaises(ValueError):
            compare([[0, 1]], [[0, float("nan")]], [[0, 1]])
        with self.assertRaises(ValueError):
            compare([[1, 1]], [[2, 0]], [[0, 1]])
        with self.assertRaises(ValueError):
            compare([[0, 1]], [[2]], [[1, 2]])


if __name__ == "__main__":
    unittest.main()
