"""Experimental repeatable CPU flattening. Own sparse chart solver, unchanged topology guards.
Import with the published ercolano package on PYTHONPATH. Each reusable plan belongs to one worker.
"""
from pathlib import Path
import numpy as np
import ctypes as C
from ercolano.flatten import length,edges,protect,triangles,_difference
P=C.c_void_p
lib=C.CDLL(str(Path(__file__).with_name('factor.so')))
lib.chart_plan.argtypes=[C.c_int,P,C.c_int,P,C.c_int];lib.chart_plan.restype=P
lib.chart_prepare.argtypes=[P,P,C.c_double];lib.chart_prepare.restype=C.c_int
lib.chart_solve.argtypes=[P,P,C.c_int];lib.chart_solve.restype=None
lib.chart_free.argtypes=[P];lib.chart_free.restype=None
def array(x):return np.require(x,dtype='<f8',requirements=['C','A'])
class System:
 _p=None
 def __init__(self,g,e,d):
  self.n=len(g)*d;self.m=len(e)
  self._p=lib.chart_plan(len(g),g.ctypes.data,len(e),e.ctypes.data,d)
  if not self._p:raise ValueError('unable to construct sparse system')
 def factor(self,v=None,mu=0):
  if v is not None:
   v=array(v)
   if v.shape!=(self.m,2):raise ValueError('invalid Jacobian')
  if lib.chart_prepare(self._p,None if v is None else v.ctypes.data,mu):raise ArithmeticError('matrix factorization failed')
 def solve(self,rhs):
  t=np.array(rhs,dtype='d',order='C',copy=True).reshape(self.n,-1)
  lib.chart_solve(self._p,t.ctypes.data,t.shape[1])
  return t.reshape(rhs.shape)
 def __del__(self):
  if self._p:lib.chart_free(self._p)
def validate(p,grid,q):
 if p.shape!=(len(grid),3) or not np.isfinite(p).all():raise ValueError('invalid XYZ array')
 for t in (triangles(q),triangles(np.roll(q,1,axis=1))):
  a,b,c=p[t.T]
  if (length(np.cross(b-a,c-a))<=0).any():raise ValueError('degenerate triangle')
class UV:
 def __init__(self,grid,q):
  g=self.grid=np.array(grid,dtype='d',order='C',copy=True)
  n=len(g)
  if g.shape!=(n,2) or not (4<=n<=100000) or not np.isfinite(g).all():raise ValueError('invalid grid')
  q=np.asarray(q)
  if q.dtype.kind not in 'iu' or q.ndim!=2 or q.shape[1]!=4 or not len(q) or q.min()<0 or q.max()>=n:raise ValueError('invalid quads')
  self.q=q=q.astype('i4',order='C',copy=True)
  self.e=e=edges(q,n).astype('i4',order='C')
  self.B=_difference(e,n);self.BT=self.B.T
  self.a=System(g,e,1);self.a.factor()
  self.k=System(g,e,2)
  self.grid.flags.writeable=False;self.q.flags.writeable=False;self.e.flags.writeable=False
 def flatten(self,p,steps=8,rounds=1):
  p=array(p);g=self.grid
  validate(p,g,self.q)
  if steps<1 or rounds<1:raise ValueError('positive iteration count required')
  B=self.B;BT=self.BT;d=length(B@p)
  if d.min()<=0:raise ValueError('coincident vertices')
  u=g.copy()
  for _ in range(steps):
   a=B@u;h=length(a)
   if not (h>0).all():raise ValueError('collapsed spring')
   b=BT@(a*(d/h)[:,None])
   b[0]+=g[0]
   u=self.a.solve(b)
  u+=g.mean(0)-u.mean(0)
  mu=1e-6/np.median(d)**2
  def cost(r):
   return np.sum(.001*np.hypot(.001,r)+.015*r*r+.375*np.maximum(abs(r)-.03,0.)**2)
  for _ in range(rounds):
   v=B@u;h=length(v);r=h/d-1
   w=np.sqrt(.001/np.hypot(.001,r)+.03+.75*np.maximum(abs(r)-.03,0.)/np.maximum(abs(r),1e-14))
   J=v*(w/(d*h))[:,None]
   self.k.factor(J,mu)
   delta=self.k.solve(BT@(J*(-r*w)[:,None]))
   start=cost(r)
   for k in range(10):
    trial=u+(.5**k)*delta
    if cost(length(B@trial)/d-1)<=start:
     u=trial;break
   else:break
  return protect(g,u,self.q,self.e)
