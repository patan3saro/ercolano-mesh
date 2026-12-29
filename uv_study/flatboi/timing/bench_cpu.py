"""One logical CPU. 1 warm-up plus 8 measured blocks. All file I/O outside clocks."""
from pathlib import Path
import os,json,time,csv,subprocess,hashlib,sys,platform,inspect,re
root=Path(__file__).resolve().parent
core=int(sys.argv[1])
os.sched_setaffinity(0,{core});assert os.sched_getaffinity(0)=={core}
for k in 'OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS PASTIX_NUM_THREADS NUMEXPR_NUM_THREADS BLIS_NUM_THREADS'.split():os.environ[k]='1'
import numpy as np, scipy, shapely, threadpoolctl
from ercolano.flatten import flatten
corefiles=[Path(inspect.getsourcefile(flatten)).with_name(x+'.py')for x in ['flatten','charts','tifxyz']]
paths=sorted((root/'../../cases').glob('PHerc0800_01[345].npz'))
assert len(paths)==3
out=root/'measurements';out.mkdir(exist_ok=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(Path(p).read_bytes())
meta=dict(affinity=sorted(os.sched_getaffinity(0)),env={k:v for k,v in os.environ.items()if k.endswith('_NUM_THREADS')},python=sys.version,platform=platform.platform(),processor=next(l.split(':')[-1].strip()for l in Path('/proc/cpuinfo').read_text().splitlines()if l.startswith('model name')),numpy=np.__version__,scipy=scipy.__version__,shapely=shapely.__version__,threadpoolctl=threadpoolctl.__version__,threads=[{k:v for k,v in t.items()if k!='filepath'}for t in threadpoolctl.threadpool_info()],sha256={p.name:sha(p)for p in corefiles+paths+[root/'benchmark_timed.cpp',root/'flat_timed',root/'benchmark_tolerance.cpp',root/'flat_tolerance',Path(__file__)]})
assert all(t['num_threads']==1 for t in meta['threads'])
(out/'environment.json').write_text(json.dumps(meta,indent=2))
def call_vc(P,UV,F,Q,arm):
 if arm in ('native','early'):
  order=np.unique(Q[:,[0,1,3,2]].ravel(),return_index=True)[1].argsort();restore=np.argsort(order)
  P=P[order];UV=UV[order];F=restore[Q[:,[[3,0,1],[3,1,2]]].reshape(-1,3)]
 data=np.asarray([len(P),len(F)],'<i4').tobytes()+np.asarray(P,'<f8').tobytes('F')+np.asarray(UV,'<f8').tobytes('F')+np.asarray(F,'<i4').tobytes('F')
 src=root/'timed_input.bin';dst=root/'timed_output.bin';src.write_bytes(data)
 z=subprocess.run([str(root/('flat_timed' if arm=='native' else 'flat_tolerance')),str(src),str(dst),str(core)],capture_output=True,env={**os.environ,'LD_LIBRARY_PATH':str((root/'../deps/usr/lib/x86_64-linux-gnu').resolve())})
 if z.returncode!=0 or b'IPARM_THREAD_NBR=1 (' not in z.stderr:raise RuntimeError(z.returncode,z.stderr,z.stdout)
 parts=z.stdout.decode().split('CLOCK ')[-1].split()
 t,c,e=parts[:3]
 k=50 if arm=='native' else int(parts[3])
 assert 2<=k<=50
 u=np.fromfile(dst,'<f8').reshape((len(P),2),order='F')
 if arm in ('native','early'):u=u[restore]
 src.unlink();dst.unlink()
 return u,int(t),int(c),str(e),digest(data),k
def run(case,arm,block,seq):
 assert os.sched_getaffinity(0)=={core}
 data=np.load(case);P,UV,F,Q=[data[k]for k in ('P','UV','F','Q')]
 if arm in ('ercolano','quick'):
  relaxed,refined=(50,5) if arm=='ercolano' else (8,1)
  c0=time.process_time_ns();w0=time.perf_counter_ns()
  u,checks=flatten(P,UV,Q) if arm=='ercolano' else flatten(P,UV,Q,steps=8,rounds=1)
  dt=time.perf_counter_ns()-w0;ct=time.process_time_ns()-c0
  notes=json.dumps(checks,sort_keys=True)
  ref=root/'../../out'/f'{case.stem}_{arm}_13.npy'
  input_sha=sha(case)
 else:
  refined=0
  u,dt,ct,notes,input_sha,relaxed=call_vc(P,UV,F,Q,arm)
  ref=root/'..'/arm/f'{case.stem}.npy'
  if arm=='early' and block==0 and not ref.exists():
   ref.parent.mkdir(exist_ok=True)
   np.save(ref,u)
 assert os.sched_getaffinity(0)=={core} and u.shape==UV.shape and np.isfinite(u).all()
 delta=np.linalg.norm(u-np.load(ref),axis=1).max()
 assert delta<1e-6,(case,arm,delta)
 if block==0:np.save(root/f'{case.stem}_{arm}_warm.npy',u)
 delta2=np.linalg.norm(u-np.load(root/f'{case.stem}_{arm}_warm.npy'),axis=1).max()
 assert delta2<1e-6,(case,arm,delta2)
 return dict(case=case.stem,arm=arm,iterations=relaxed,refinement_cap=refined,block=block,warmup=int(block==0),sequence=seq,wall_ns=dt,process_ns=ct,initial_sha256=input_sha,output_sha256=digest(u.tobytes()),reference_sha256=sha(ref),max_uv_to_reference=delta,max_uv_to_warmup=delta2,checks_or_energy=notes)
with (out/'runs.csv').open('w',newline='')as f:
 w=None
 for block in range(9):
  for i in range(3):
   case=paths[(i+block)%3]
   treatments=['ercolano','quick','native','early']
   phase=(block-1+paths.index(case))%4
   arms=[treatments[(x+phase)%4]for x in (0,1,3,2)]
   for arm in arms:
    seq=block*12+i*4+arms.index(arm)
    r=run(case,arm,block,seq);print(seq,r['case'],arm,round(r['wall_ns']*1e-9,3),round(r['process_ns']*1e-9,3),r['max_uv_to_reference'],flush=True)
    if w is None:w=csv.DictWriter(f,fieldnames=r);w.writeheader()
    w.writerow(r);f.flush()
assert all(sha(p)==meta['sha256'][p.name]for p in corefiles)
