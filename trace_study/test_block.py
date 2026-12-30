"""Offline smoke tests. Compile trace_block first."""
import subprocess,tempfile
from pathlib import Path
import numpy as np
from records import records,centres,area
from combine import combine
from edge_audit import self_test
def main():
    self_test()
    exe=Path(__file__).with_name('trace_block').resolve()
    with tempfile.TemporaryDirectory()as tmp:
        f=Path(tmp)/'volume.raw';out=Path(tmp)/'out.bin'
        f.write_bytes(b'wrong size')
        assert subprocess.run([exe,f,'A',out],capture_output=True).returncode!=0
        for pitch,m,n,sigma in [(5.5,0,0,0),(2.64,.12,.29,12)]:
            z,y,x=np.ogrid[:128,:128,:128]
            h=(x-64.43+m*(y-64)+n*(z-64))/np.sqrt(1+m*m+n*n)
            rng=np.random.default_rng(14806)
            raw=116-38*np.sin(2*np.pi*h/pitch)+sigma*rng.normal(size=h.shape)
            np.clip(np.round(raw),1,255).astype('u1').tofile(f)
            both=[]
            for mode in ('A','base'):
                subprocess.run([exe,f,mode,out],check=True)
                v=records(out);p=centres(v);both.append(v)
                assert ((p>=0)&(p<128)).all() and (area(v,69.12)>0).all()
                if not sigma:
                    assert len(v)>1000 and not v['axis'].any()
                    a=(p[:,2]-64.43)/pitch
                    assert np.abs((a-np.rint(a))*pitch).max()<.15
            mix=combine(*both)
            assert all(len(piece)>=100 and (piece['flags']&1).all() for _,piece in mix)
            assert all((piece['flags']==3).all() for source,piece in mix if source)
            counts=[sum(len(x)for s,x in mix if s==i)for i in (0,1)]
            print('pitch',pitch,'cells from A and base',counts)
            if not sigma:assert counts[0]>1000 and counts[1]==0
            else:assert counts[1]>100
        np.zeros((128,128,128),dtype='u1').tofile(f)
        subprocess.run([exe,f,'A',out],check=True)
        assert not len(records(out))
if __name__=='__main__':main()
