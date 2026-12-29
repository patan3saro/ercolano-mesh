from pathlib import Path
import numpy as np,math,csv,re
def get_uv(f):return np.load(f)['uv'] if f.suffix=='.npz' else np.load(f)
def compare(a,b):return np.percentile(np.linalg.norm(a-b,axis=-1),[50,100])
def ij(F,uv):
 p,a,b=uv[F.T]; u=a-p;v=b-p;det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 return (det<=0).sum()
for d in ['equal','native','equal2','native2']:
 suffix='2' if d.endswith('2') else ''
 cohort='confirm' if suffix else 'cases'
 if not (Path(d)/'times.csv').exists():continue
 rows=[]
 for t in csv.DictReader(open(Path(d)/'times.csv')):
  case=t['name'];f=np.load('../'+cohort+'/'+case+'.npz');P=f['P'];Q=f['Q'];UV=f['UV'];F=f['F']
  ed=UV[Q][:,1:]-UV[Q][:,:1]
  assert np.all(ed==ed[0]),case
  assert np.array_equal(ed[0],np.array([[1,0],[1,1],[0,1]])*ed[0,0,0]),case
  u=np.load(Path(d)/f'{case}.npy')
  alt=Q[:,[[3,0,1],[3,1,2]]].reshape(-1,3)
  log=(Path(d)/f'{case}.log').read_text();assert 'PROGRESS 50/50' in log
  assert 'IPARM_THREAD_NBR=2 (' in log
  r={k:t[k]for k in ('name','vertices','faces','seconds')};r['step']=ed[0,0,0]
  r['p_error_float32']=np.abs(P.astype('float32').astype('float64')-P).max()
  r['uv_error_float32']=np.abs(UV.astype('float32').astype('float64')-UV).max()
  r['bad_02']=ij(F,u);r['bad_13']=ij(alt,u)
  r['E1']=float(re.search(r'\[it 1\] E = (\S+)',log)[1])
  r['E50']=float(re.search(r'\[it 50\] E = (\S+)',log)[1])
  for mode in ['../uv/'+case+'_slim.npz','equal_repeat/'+case+'.npy','native_repeat/'+case+'.npy','equal'+suffix+'/'+case+'.npy']:
   if Path(mode).is_file():
    b=get_uv(Path(mode));k=Path(mode).parent.stem
    r[k+'_med'],r[k+'_max']=compare(u,b)
  rows.append(r)
 keys=sorted(set(k for r in rows for k in r))
 with open(d+'_check.csv','w')as h:
  w=csv.DictWriter(h,fieldnames=keys);w.writeheader();w.writerows(rows)
 print(d,len(rows))
 for key in keys:
  if key=='name':continue
  ar=np.array([float(r[key])for r in rows if key in r]);print(key,len(ar),np.sum(ar),np.percentile(ar,[0,50,100]))
