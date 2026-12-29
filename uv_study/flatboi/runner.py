"""Supply the same physical vertices, fixed triangle set and starting chart to Flatboi. No post-fit scaling."""
from pathlib import Path
import numpy as np,sys,time,subprocess,csv,os,hashlib
import resource
root=Path(__file__).absolute().parent
def run(path,folder,mode='pastix',iterations=50):
 f=np.load(path);P=f['P'];uv=f['UV'];T=f['F']
 restore=np.arange(len(P))
 if folder.name.startswith('native'):
  Q=f['Q']
  # SurfaceMeshing::meshGrid registers c00,c01,c10,c11 in first visitation order, then faces (c10,c00,c01) (c10,c01,c11).
  assert (np.lexsort((uv[Q[:,0],0],uv[Q[:,0],1]))==np.arange(len(Q))).all()
  order=np.unique(Q[:,[0,1,3,2]].ravel(),return_index=True)[1].argsort()
  restore=np.argsort(order)
  P=P[order];uv=uv[order]
  T=restore[Q[:,[[3,0,1],[3,1,2]]].reshape(-1,3)]
 assert P.shape[1]==3 and uv.shape==(len(P),2) and T.shape[1]==3 and np.isfinite(P).all() and np.isfinite(uv).all() and np.array_equal(np.unique(T),np.arange(len(P)))
 a,b,c=uv[T.T];assert (((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])>0).all()
 p=folder/path.stem;src=p.with_suffix('.dat');dst=p.with_suffix('.uv')
 data=np.array([len(P),len(T)],'<i4').tobytes()+np.asarray(P,'<f8').tobytes('F')+np.asarray(uv,'<f8').tobytes('F')+np.asarray(T,'<i4').tobytes('F')
 src.write_bytes(data)
 t=time.perf_counter()
 z=subprocess.run([str(root/('flat_'+mode)),str(src),str(dst),str(iterations)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'PASTIX_NUM_THREADS':'2','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','LD_LIBRARY_PATH':str(root/'deps/usr/lib/x86_64-linux-gnu')})
 dt=time.perf_counter()-t
 p.with_suffix('.log').write_bytes(z.stdout);src.unlink()
 if z.returncode:raise ValueError((path, z.returncode,z.stdout[-1500:]))
 uv_new=np.fromfile(dst,'<f8').reshape((len(P),2),order='F')[restore];assert np.isfinite(uv_new).all();dst.unlink()
 np.save(p.with_suffix('.npy'),uv_new)
 return dict(name=path.stem,vertices=len(P),faces=len(T),seconds=dt,iterations=iterations,sha256_input=hashlib.sha256(data).hexdigest(),sha256_output=hashlib.sha256(uv_new.tobytes()).hexdigest())
if __name__=='__main__':
 folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True,parents=True)
 rows=[]
 for path in sorted(map(Path,sys.argv[3:])):
  r=run(path,folder,sys.argv[2]);print(r,flush=True);rows.append(r)
  with open(folder/'times.csv','w')as h:
   w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
