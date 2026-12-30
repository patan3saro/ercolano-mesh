"""Read local block proposals and measure sampled 3D areas in cm²."""
import numpy as np
DTYPE=np.dtype([('chart','<u4'),('z','<u2'),('t','<u2'),('d','<u2',(4,)),('axis','u1'),('gradient','u1'),('coherence','u1'),('flags','u1')])
def records(path):
    return np.fromfile(path,dtype=DTYPE)
def centres(v):
    """Centres on the 1–3 diagonal, in ZYX. The output has shape (n,3)."""
    d=(v['d'][:,1].astype(float)+v['d'][:,3])/64
    t=v['t']+.5
    y=v['axis']==1
    return np.column_stack((v['z']+.5,np.where(y,d,t),np.where(y,t,d)))
def area(v,spacing_um):
    d=v['d'].astype(float)/32
    return sum(np.sqrt(1+(d[:,k]-d[:,1])**2+(d[:,k]-d[:,3])**2) for k in (0,2))*.5*(spacing_um*1.e-4)**2
