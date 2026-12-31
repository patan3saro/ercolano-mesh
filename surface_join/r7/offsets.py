"""One 128³ CT block in Z,Y,X order, XYZ local coordinates, and XYZ normals.
The main result is signed offset, edge before/after, fine edge before/after.
Pass explain=True for scores, votes, orientations, and reasons for abstention.
"""
from pathlib import Path
import numpy as np,ctypes as C
lib=C.CDLL(str(Path(__file__).with_name('liboffsets.so')))
entry=lib.offsets;P=C.c_void_p
entry.argtypes=[P,P,P,C.c_int,C.c_int,P,P];entry.restype=None
REASONS=('accepted','invalid centre or normal','missing or weak lateral profiles','insufficient polarity agreement','no eligible improvement','shift would lose CT support')
FIELDS='reason positive negative valid score_minus score_plus wins_minus wins_plus gradient_before gradient_after proposal first_pitch'.split()
def read(vol,xyz,normals,mode='four',explain=False):
 if mode not in ('four','pair'):raise ValueError('mode must be four or pair')
 v=np.ascontiguousarray(vol)
 x=np.require(xyz,dtype=np.float64,requirements=['C','A'])
 n=np.require(normals,dtype=np.float32,requirements=['C','A'])
 if v.shape!=(128,)*3 or v.dtype!=np.uint8:raise ValueError('requires a uint8 128 cubed CT block')
 if x.ndim!=2 or x.shape[1]!=3 or x.shape!=n.shape or len(x)>2**31-1:raise ValueError('expected matching N × 3 arrays')
 if not np.all((x>=0)&(x<128)) or not np.isfinite(n).all():raise ValueError('invalid sampling coordinate or normal')
 out=np.empty((len(x),5),dtype='i1')
 audit=np.empty((len(x),48),dtype='d') if explain else None
 entry(v.ctypes.data,x.ctypes.data,n.ctypes.data,len(x),int(mode=='pair'),out.ctypes.data,audit.ctypes.data if explain else None)
 if not explain:return out
 notes={k:audit[:,j] for j,k in enumerate(FIELDS)}
 notes['lateral']=audit[:,12:].reshape(-1,4,3,3)
 return out,notes
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('block');p.add_argument('geometry');p.add_argument('out');p.add_argument('--mode',choices=('four','pair'),default='four')
 a=p.parse_args()
 g=np.load(a.geometry,allow_pickle=False);v=np.load(a.block,allow_pickle=False)
 output,keys=read(v,g[:,:3],g[:,3:],a.mode,True)
 np.savez_compressed(a.out,flags=output,reasons=np.array(REASONS),**keys)
