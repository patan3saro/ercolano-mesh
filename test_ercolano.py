"""Small format and numerical regression tests. No scan-derived data."""
import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from example import create
from ercolano.cli import edit, targets
from ercolano.sections import intersection
from ercolano.surface import correct
from ercolano.tifxyz import read_tifxyz


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r=Path(tmp.name)/'example'
        create(self.r)
        self.src=self.r/'mesh'
        self.frame=self.r/'frame.json'
        self.guides=self.r/'points.json'
        self.dest=self.r/'proposal'
        self.shape=(192,)*3
        self.mesh,self.mask,_=read_tifxyz(self.src)
        self.nodes=(self.mesh-96)[:,:,[2,0,1]]
        self.p=targets(json.loads(self.guides.read_text()))[:,[2,0,1]]-96

    def test_round_trip(self):
        report=edit(self.src,self.guides,self.dest,self.shape,self.frame)
        v,mask,meta=read_tifxyz(self.dest)
        self.assertTrue(mask.all() and report['trigger'] and report['review_required'])
        self.assertFalse(report['accepted'])
        np.testing.assert_array_equal(v[3,3],self.mesh[3,3])
        np.testing.assert_array_equal(read_tifxyz(self.src)[0],self.mesh)
        self.assertEqual(meta['target_volume'],'synthetic-example')
        self.assertEqual(report,json.loads((self.dest/'review.json').read_text()))

    def test_auto_frame(self):
        info=edit(self.src,self.guides,self.dest,self.shape)
        self.assertEqual(info['basis'],'central_difference')
        np.testing.assert_allclose(np.array(info['V']).T@np.array(info['V']),np.eye(3),atol=1.e-6)

    def test_does_not_replace(self):
        for path in [self.src,self.src/'nested',self.frame]:
            with self.assertRaises(ValueError):edit(self.src,self.guides,path,self.shape)

    def test_bounds(self):
        with self.assertRaises(ValueError):edit(self.src,self.guides,self.dest,(100,)*3)
        self.assertFalse(self.dest.exists())

    def test_invalid_frame(self):
        self.frame.write_text('{"center_zyx":[96,96,96],"V":[[0,0,0],[0,0,0],[0,0,0]]}')
        with self.assertRaises(ValueError):edit(self.src,self.guides,self.dest,self.shape,self.frame)

    def test_point_validation(self):
        for q in [self.p[:3],self.p+300,np.zeros((4,3)),self.p[[1,1,2,3,4]],np.full_like(self.p,np.nan)]:
            with self.assertRaises(ValueError):correct(self.nodes,q)
        o=json.loads(self.guides.read_text())
        o['collections']['1']['points']['2']={'p':[1,2,3]}
        with self.assertRaises(ValueError):targets(o)

    def test_noop(self):
        p=self.nodes[[1,1,5,5],[1,5,1,5]]
        q,info=correct(self.nodes,p)
        np.testing.assert_allclose(q,self.nodes,atol=1e-8)
        self.assertTrue(info['consistent'])

    def test_order_and_pin(self):
        q,info=correct(self.nodes,self.p)
        z,_=correct(self.nodes,self.p[::-1])
        np.testing.assert_allclose(z,q,atol=1.e-8)
        np.testing.assert_allclose(q[:,:,1:],self.nodes[:,:,1:])
        self.assertLessEqual(abs(q-self.nodes).max(),max(map(abs,info['residuals_vox']))+1.e-8)

    def test_retention(self):
        p=self.nodes[[2,2,4,4],[2,4,2,4]].copy()
        p[:,0]+=[30,-30,-30,30]
        q,info=correct(self.nodes,p)
        self.assertFalse(info['trigger'])
        np.testing.assert_array_equal(q,self.nodes)
        forced,r=correct(self.nodes,p,force_spline=True)
        self.assertEqual(r['decision'],'propose')
        self.assertTrue((abs(forced-q)>10).any())

    def test_slice(self):
        pieces=intersection(self.mesh,self.mask,96)
        np.testing.assert_allclose(pieces[:,:,0],96)
        self.assertGreater(len(pieces),0)
        self.assertEqual(len(intersection(self.mesh,self.mask,170)),0)
        self.assertEqual(len(intersection(self.mesh,~self.mask,96)),0)
