"""Offline geometry checks. Set BOXES_LIB when the library is built elsewhere."""
from pathlib import Path
import tempfile
import unittest
import os
import numpy as np
from PIL import Image
from guard import Guard, complete, components
from join import geometry, write_obj, read
from whole import boundary, reserve_triangles
from follow import high_support
from priority import inventory


def plane(z=10., step=4., n=5):
    y,x = np.indices((n,n),dtype=np.float32)*step
    return np.stack((x,y,np.full_like(x, z)), axis=2)


class TestJoin(unittest.TestCase):
    def setUp(self):
        self.guard = Guard((48,48,48),pitch=1,library=os.environ.get("BOXES_LIB"))
        self.sel = np.ones((4,4), bool)

    def test_winding_confidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            values = np.array([[80, 95], [80, 79]], dtype=np.uint8)
            for name in ("confidence", "trust"):
                Image.fromarray(values).save(path/(name+".tif"))
            Image.fromarray(np.array([[2, 1], [2, 2]], dtype=np.uint8)).save(path/"support.tif")
            self.assertEqual(high_support(path, False).sum(), 3)
            self.assertEqual(high_support(path, True).sum(), 2)
            self.assertFalse(complete(high_support(path, True)).any())

    def test_winding_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            with self.assertRaises(ValueError):
                inventory(path)
            for i in range(133):
                folder = path/f"w{i:03}"
                folder.mkdir()
                (folder/"meta.json").write_text('{"coordinates":{"volume_uuid":"20250521135224"}}')
            self.assertEqual(len(inventory(path)), 133)
            (folder/"meta.json").write_text('{"volume_uuid":"123"}')
            with self.assertRaises(ValueError):
                inventory(path)

    def test_exact_margin_is_blocked(self):
        self.guard.add(plane(),self.sel)
        self.assertFalse(self.guard.remaining(plane(16),self.sel,6).any())
        self.assertTrue(self.guard.remaining(plane(17),self.sel,6).all())
        self.assertTrue(self.sel.all())

    def test_intersecting_faces_with_no_shared_corner(self):
        # Four interior grid lines of this vertical strip cut across a horizontal plane.
        self.guard.add(plane(),self.sel)
        other = plane(9.)[:,:,[2,0,1]]
        keep = self.guard.remaining(other,self.sel,0,1)
        self.assertFalse(keep[2,:].any())
        self.assertTrue(keep[[0,1,3],:].all())

    def test_components(self):
        grid = np.zeros((5,5),bool)
        grid[:2,:2] = True
        grid[2:,2:] = True
        self.assertEqual(int(components(grid,5).sum()),9)
        self.assertTrue(components(grid,9)[2:,2:].all())
        self.assertFalse(components(grid,10).any())

    def test_three_valid_corners(self):
        for j in range(4):
            q=plane(step=8,n=2)
            v=np.ones((2,2),bool)
            v.flat[j]=False
            q[~v]=-1
            tri, area, pos=boundary(q,v,0)
            np.testing.assert_array_equal(pos,[[0,0,j]])
            np.testing.assert_allclose(area,[32])
            self.assertTrue((tri>=0).all())
            reserve_triangles(self.guard,tri)
        self.assertFalse(self.guard.remaining(plane(step=8,n=2),self.sel[:1,:1],0,1).any())
        self.assertEqual(len(boundary(q,v,1)[0]),0)

    def test_reject_bad_inputs(self):
        with self.assertRaises(ValueError):
            self.guard.add(plane(),np.ones((4,5)))
        with self.assertRaises(ValueError):
            self.guard.add(plane(-1),self.sel)
        with self.assertRaises(ValueError):
            self.guard.remaining(plane(),self.sel,-1)
        with self.assertRaises(ValueError):
            self.guard.remaining(plane(100),self.sel)

    def test_area_fold_and_hole(self):
        q = plane()
        area, sound = geometry(q,self.sel,4)
        self.assertTrue(sound.all())
        self.assertEqual(area.sum(),256.)
        q[1,1] = q[0,0]
        self.assertFalse(geometry(q,self.sel,4)[1][0,0])
        q[1,1] = -1
        self.assertEqual(complete((q>=0).all(2)).sum(),12)

    def test_io_and_no_invented_faces(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            p=plane()
            for i,k in enumerate("xyz"):
                Image.fromarray(p[:,:,i]).save(folder/(k+".tif"))
            m=np.full((5,5),255,dtype="u1")
            m[2,2]=0
            Image.fromarray(m).save(folder/"mask.tif")
            xyz, all_faces, selected=read(folder)
            self.assertEqual(all_faces.sum(),16)
            self.assertEqual(selected.sum(),12)
            write_obj(folder/"part.obj",xyz,selected)
            lines=(folder/"part.obj").read_text().splitlines()
            self.assertEqual(sum(r.startswith("f ") for r in lines),24)
            self.assertEqual(sum(r.startswith("v ") for r in lines),24)


if __name__ == "__main__":
    unittest.main()
