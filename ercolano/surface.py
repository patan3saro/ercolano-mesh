"""Interior depth correction on an existing small VC3D patch. Depth and tangent distances are in voxels."""
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.sparse import csr_matrix

def require(test,reason):
    if not test: raise ValueError(reason)

def grid(a):
    a=np.asarray(a,dtype=float)
    require(a.ndim==3 and a.shape[-1]==3 and min(a.shape[:2])>=3 and max(a.shape[:2])<=65 and np.isfinite(a).all(),'Expected a finite local mesh, 3 to 65 nodes on each side')
    return a

def sample_operator(nodes, xy):
    """Match the two triangles per quad, then bilinear sampling on the evaluation raster.
    Ambiguous projections and unsupported cells are flagged. The origin is (0,0).
    """
    nodes=grid(nodes)
    xy=np.asarray(xy,float)
    require(xy.ndim==2 and xy.shape[1]==2 and np.isfinite(xy).all(),'Expected 2D coordinates')
    ids=np.arange(nodes.shape[0]*nodes.shape[1]).reshape(nodes.shape[:2])
    tri=np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],-1).reshape(-1,4)
    faces=tri[:,[[0,1,2],[0,2,3]]].reshape(-1,3)
    p=nodes.reshape(-1,3);front=p[faces,1:]
    corners=np.array([[0,0],[1,0],[1,1],[0,1]])
    x=np.floor(xy)[:,None,:]+corners
    weights=np.prod(1-abs(x-xy[:,None,:]),2)
    raw,ix=np.unique(x.reshape(-1,2),axis=0,return_inverse=True)
    ix=ix.reshape(x.shape[:2])
    mi=front.min(1)-1e-4;mx=front.max(1)+1e-4
    basis=front[:,1:]-front[:,:1]
    good=abs(np.linalg.det(basis))>=1e-8
    inv=np.zeros_like(basis);inv[good]=np.linalg.inv(basis[good])
    low=np.full(len(raw),np.inf);hi=-low
    ind=np.zeros((len(raw),3),int);area=np.zeros_like(ind,float)
    for i in range(0,len(raw),128):
        r=raw[i:i+128]
        j,k=np.where((r[:,0,None]>=mi[:,0])&(r[:,0,None]<=mx[:,0])&
                     (r[:,1,None]>=mi[:,1])&(r[:,1,None]<=mx[:,1])&good)
        j+=i
        ab=np.einsum('ij,ijk->ik',raw[j]-front[k,0],inv[k])
        w=np.c_[1-ab.sum(1),ab];ok=w.min(1)>=-1e-6
        j,k,w=j[ok],k[ok],w[ok]
        z=(p[faces[k],0]*w).sum(1)
        np.minimum.at(low,j,z);np.maximum.at(hi,j,z)
        ind[j]=faces[k];area[j]=w
    valid=np.isfinite(low)&(hi-low<.001)
    ok=(valid[ix]*weights).sum(1)>=1-1e-12
    op=csr_matrix(((area[ix]*weights[:,:,None]).ravel(),
                  (np.repeat(np.arange(len(xy)),12),ind[ix].ravel())),shape=(len(xy),len(p)))
    return op,ok

def _residual_spline(x, residual, vertices, pin):
    """Fit the guide residuals subject to observed displacement bounds."""
    require(np.linalg.matrix_rank(x - x.mean(0)) == 2, 'Collinear guide positions')
    rbf = RBFInterpolator(x, residual, kernel='thin_plate_spline', smoothing=1.)
    shift = np.clip(rbf(vertices), min(0., residual.min()), max(0., residual.max()))
    if pin is not None:
        shift[pin] = 0.
    require(np.isfinite(shift).all(), 'Ill-conditioned fit')
    return shift


def correct(nodes, targets, *, force_spline=False, local_loo=False):
    """Predict an interior surface from targets in (depth, row, column) voxel units.

    The seed is at the origin. Every guide must map to a unique supported surface
    location. Only supplied guides enter the leave-one-out decision.
    In forced spline mode, local_loo evaluates each withheld-guide fit only
    at vertices used to sample that guide. The full fit is unchanged.
    """
    require(not local_loo or force_spline, 'Use local_loo only in spline mode')
    nodes = grid(nodes)
    p = np.asarray(targets, dtype=float)
    require(p.ndim == 2 and p.shape[1] == 3 and 4 <= len(p) <= 50 and np.isfinite(p).all(),
            'Supply four to fifty finite 3D targets')
    z = nodes.reshape(-1, 3)
    require(np.max(abs(z)) < 1e6 and np.max(abs(p)) < 1e6, 'Use local voxel units')
    pin = int(np.argmin(np.linalg.norm(z, axis=1)))
    require(np.linalg.norm(z[pin]) < .01, 'Seed must coincide with a vertex')
    xy = p[:, 1:]
    require(len(np.unique(xy, axis=0)) == len(xy), 'Coincident guide projections')
    a, ok = sample_operator(nodes, xy)
    require(ok.all(), 'A target has no unique supported projection')
    residual = p[:, 0] - a @ z[:, 0]
    full = _residual_spline(xy, residual, z[:, 1:], pin)
    held_errors = []
    for i in range(len(xy)):
        keep = np.arange(len(xy)) != i
        row = a[i:i+1]
        if local_loo:
            # At most 4 raster corners x 3 vertices. Pin the seed in local indices.
            ids = row.indices
            hit = np.flatnonzero(ids == pin)
            values = _residual_spline(xy[keep], residual[keep], z[ids, 1:],
                                      int(hit[0]) if hit.size else None)
            shift = np.zeros(len(z))
            shift[ids] = values
        else:
            shift = _residual_spline(xy[keep], residual[keep], z[:, 1:], pin)
        held_errors.append(float(abs((row @ shift)[0] - residual[i])))
    before = float(np.mean(abs(residual)))
    after = float(np.mean(held_errors))
    # Fixed before evaluating the 1.16 panel. This tests predictability, not sheet identity.
    consistent = after <= 5.
    improved = after <= .75 * before
    trigger = consistent or improved
    apply = trigger or force_spline
    result = nodes.copy()
    if apply:
        result[:, :, 0] += full.reshape(nodes.shape[:2])
    report = dict(guide_count=len(xy), seed_vertex=pin, mode='spline' if force_spline else 'guarded',
                  consistent=consistent, relative_gain_test=improved, trigger=trigger,
                  decision='propose' if apply else 'retain', input_mae=before, withheld_guide_mae=after,
                  residuals_vox=residual.tolist(), withheld_errors_vox=held_errors,
                  candidate_max_shift=float(abs(full).max()), review_required=True, accepted=False)
    if local_loo:
        report['local_loo'] = True
    return result, report
