"""Planar coordinates for one connected papyrus chart. All XYZ vertices stay fixed."""
import numpy as np
from scipy.sparse import coo_matrix, eye
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

from .charts import triangles


def length(v):
    return np.sqrt(np.einsum("ij,ij->i", v, v))


def edges(faces, n):
    """One unordered pair per edge. Quads include both diagonals."""
    i, j = np.triu_indices(faces.shape[1], 1)
    a, b = faces[:, i].astype(np.int64), faces[:, j]
    key = np.minimum(a, b) * n + np.maximum(a, b)
    return np.column_stack(np.divmod(np.unique(key), n))


def signed_area2(u, t):
    a, b, c = u[t.T]
    x, y = b-a, c-a
    return x[:, 0]*y[:, 1] - x[:, 1]*y[:, 0]


def boundary(q, n):
    a = q.ravel().astype(np.int64)
    b = np.roll(q, -1, axis=1).ravel()
    key, count = np.unique(np.minimum(a, b)*n + np.maximum(a, b), return_counts=True)
    e = np.column_stack(np.divmod(key[count == 1], n))
    degree = np.bincount(e.ravel())
    if (count > 2).any() or (degree[degree != 0] != 2).any() or not len(e):
        raise ValueError("A manifold chart with boundary is required")
    return e


def collisions(u, rim):
    """Boundary contacts, excluding the common endpoint of consecutive edges."""
    import shapely
    lines = shapely.linestrings(u[rim])
    i, j = shapely.STRtree(lines).query(lines, predicate="intersects")
    i, j = i[i < j], j[i < j]
    apart = (rim[i, :, None] != rim[j, None, :]).all(axis=(1, 2))
    overlap = ~shapely.touches(lines[i], lines[j])
    return np.column_stack([i, j])[apart | overlap]


def _difference(e, n):
    r = np.arange(len(e)).repeat(2)
    return coo_matrix((np.tile([1., -1.], len(e)), (r, e.ravel())),
                      shape=(len(e), n)).tocsr()


def _solve(matrix):
    return splu(matrix.tocsc(), permc_spec="MMD_AT_PLUS_A").solve


def _relax(p, grid, e, steps):
    B = _difference(e, len(p))
    d = length(B @ p)
    if np.min(d) <= 0:
        raise ValueError("Coincident vertices within a cell")
    L = B.T @ B
    L[0, 0] += 1.
    solve = _solve(L)
    u = grid.copy()
    for _ in range(steps):
        a = B @ u
        h = length(a)
        if not (h > 0).all():
            raise ValueError("Collapsed spring during relaxation")
        b = B.T @ (a * (d / h)[:, None])
        b[0] += grid[0]
        u = solve(b)
    return u + (grid.mean(0)-u.mean(0))


def _separate(grid, free, e, active, weight, step):
    """Screened displacement field around a compressed gap in the input grid."""
    pairs = cKDTree(grid[active]).query_pairs(5 * step, output_type="ndarray")
    i, j = active[pairs].T
    compressed = length(grid[i]-grid[j]) > 1.3*length(free[i]-free[j]) + .15*step
    cross = np.column_stack([i[compressed], j[compressed]])
    if not len(cross):
        return None
    ids = np.unique(cross)
    near = cKDTree(grid[ids]).query(grid, distance_upper_bound=60*step)[0] < np.inf
    all_pairs = np.vstack((e[near[e].any(axis=1)], cross))
    B = _difference(all_pairs, len(grid))
    A = B[:, near]
    target = np.zeros((len(all_pairs), 2))
    target[-len(cross):] = weight * (B[-len(cross):] @ (grid-free))
    result = free.copy()
    result[near] += _solve(A.T @ A + 1e-4 * eye(A.shape[1]))(A.T @ target)
    return result


def protect(grid, free, q, e):
    """Require both splits to face forward and all boundary loops to be simple."""
    rim = boundary(q, len(grid))
    ts = (triangles(q), triangles(np.roll(q, 1, axis=1)))

    def check(u):
        if not np.isfinite(u).all():
            raise ValueError("Non-finite UV")
        contact = collisions(u, rim)
        flips = [t[signed_area2(u, t) <= 0] for t in ts]
        ids = np.unique(np.concatenate([rim[contact].ravel(), *(f.ravel() for f in flips)]))
        return ids, len(contact), sum(map(len, flips))

    active, n, flips = check(free)
    log = dict(initial_boundary_pairs=n, initial_flips_both_splits=flips,
               repair_attempts=0, fraction=1.)
    if not len(active):
        return free, log
    step = length(grid[q[:1, 1]]-grid[q[:1, 0]])[0]
    for k in range(6):
        u = _separate(grid, free, e, active, .55 + .075*k, step)
        if u is None:
            break
        log["repair_attempts"] += 1
        ids, _, _ = check(u)
        if not len(ids):
            return u, log
        active = np.union1d(active, ids)
    for k in range(1, 26):
        log["fraction"] = 2.**(-k) if k < 25 else 0.
        u = grid + (free-grid) * log["fraction"]
        if not len(check(u)[0]):
            return u, log
    raise ValueError("Invalid input grid")


def flatten(p, grid, q, steps=50, refine=True, rounds=5):
    """Use XYZ, grid and quadrilaterals returned by ercolano.charts.chart."""
    if rounds < 1:
        raise ValueError("At least one reweighting round is required")
    if steps < 1:
        raise ValueError("At least one iteration is required")
    for t in (triangles(q), triangles(np.roll(q, 1, axis=1))):
        a, b, c = p[t.T]
        if (length(np.cross(b-a, c-a)) <= 0).any():
            raise ValueError("Degenerate 3D triangle")
    e = edges(q, len(p))
    free = _relax(p, grid, e, steps)
    if refine:
        free = _refine(p, free, e, rounds=rounds)
    return protect(grid, free, q, e)


def _refine(p, u, e, rounds=5, width=.001, floor=.03, tail=.75):
    """IRLS Gauss-Newton updates of relative edge strain, with a quadratic tail."""
    i, j = e.T
    d = length(p[i]-p[j])
    row = np.arange(len(i)).repeat(4)
    col = (2 * e[:, [0, 0, 1, 1]] + [0, 1, 0, 1]).ravel()
    damping = 1e-6 / np.median(d)**2
    reg = damping * eye(2*len(p))

    def cost(v):
        r = length(v[i]-v[j])/d - 1
        return np.sum(width*np.hypot(width, r) + (floor/2)*r*r +
                      (tail/2)*np.maximum(abs(r)-.03, 0.)**2)

    for _ in range(rounds):
        v = u[i]-u[j]
        h = length(v)
        r = h/d - 1
        w = np.sqrt(width/np.hypot(width, r) + floor +
                    tail*np.maximum(abs(r)-.03, 0.)/np.maximum(abs(r), 1e-14))
        g = v * (w/(d*h))[:, None]
        J = coo_matrix((np.column_stack((g, -g)).ravel(), (row, col)),
                       shape=(len(e), 2*len(p))).tocsr()
        delta = _solve(J.T @ J + reg)(J.T @ (-r*w)).reshape(-1, 2)
        start = cost(u)
        for k in range(10):
            trial = u + (.5**k)*delta
            if cost(trial) <= start:
                u = trial
                break
        else:
            break
    return u
