"""Run after building libprofiles.so. The fixtures are synthetic."""
import unittest

import numpy as np

from read_ct import read_profiles


class Profiles(unittest.TestCase):
    def setUp(self):
        self.ct = np.full((128,128,128), 80, dtype=np.uint8)
        self.points = [[64,64,64]]
        self.normals = [[0,0,1]]

    def test_constant(self):
        np.testing.assert_array_equal(read_profiles(self.ct, self.points, self.normals),
                                      [[0,0,0,0,0]])

    def test_display_reversal(self):
        self.ct[68] = 100
        self.ct[69:] = 165
        saved = self.ct.copy()
        for mode in ("cautious", "balanced"):
            out = read_profiles(self.ct, self.points*2, [[0,0,1],[0,0,-1]], mode)
            np.testing.assert_array_equal(out[:,0], [1,-1])
            np.testing.assert_array_equal(out[0,1:], out[1,1:])
        self.assertEqual(read_profiles(self.ct, self.points, self.normals, "original")[0,0], 0)
        np.testing.assert_array_equal(self.ct, saved)

    def test_independent_vote(self):
        self.ct[68] = 100
        self.ct[69:] = 165
        self.ct[:,62:67,62:67] = np.random.default_rng(42).integers(1,255,(128,5,5))
        self.assertEqual(read_profiles(self.ct, self.points, self.normals)[0,0], 1)

    def test_weak_support(self):
        self.ct[68:] = 165
        self.assertEqual(read_profiles(self.ct, self.points, self.normals)[0,0], 0)
        self.ct[68,:,65:] = 100
        self.assertEqual(read_profiles(self.ct, self.points, self.normals)[0,0], 0)
        self.ct[68,65:,:] = 100
        self.assertEqual(read_profiles(self.ct, self.points, self.normals)[0,0], 1)

    def test_missing_data(self):
        self.ct[68] = 100
        self.ct[69:] = 165
        self.ct[76,64,64] = 0
        out = read_profiles(self.ct, self.points+[[64,64,5]], self.normals*2)
        np.testing.assert_array_equal(out[:,0], [0,0])
        np.testing.assert_array_equal(out[:,1:3], -1)
        np.testing.assert_array_equal(read_profiles(self.ct, self.points, [[0,0,0]]),
                                      [[0,-1,-1,-1,-1]])

    def test_input_validation(self):
        for xyz in ([[np.nan,1,1]], [[-1,2,3]], [[64,64]], [[128,2,2]]):
            self.assertRaises(ValueError, read_profiles, self.ct, xyz, self.normals)
        self.assertRaises(ValueError, read_profiles, self.ct[:70], self.points, self.normals)
        self.assertRaises(ValueError, read_profiles, self.ct, self.points, self.normals, "other")


if __name__ == "__main__":
    unittest.main()
