"""Generate a separate tifxyz proposal while preserving the original segment."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import numpy as np
from .surface import require, correct
from .tifxyz import read_tifxyz, write_proposal


def targets(data):
    require(str(data.get('vc_pointcollections_json_version')) == '1', 'Use VC3D point collections v1')
    groups = data.get('collections')
    require(isinstance(groups, dict) and 4 <= len(groups) <= 50, 'Expected 4 to 50 collections')
    points = []
    for group in groups.values():
        members = group.get('points')
        require(isinstance(members, dict) and len(members) == 1, 'Expected one XYZ target per collection')
        point = np.asarray(next(iter(members.values()))['p'], dtype=float)
        require(point.shape == (3,) and np.isfinite(point).all(), 'Invalid XYZ target')
        points.append(point[::-1])
    return np.array(points)


def frame_at(mesh, filename=None):
    if filename is not None:
        obj = json.loads(Path(filename).read_text(encoding='utf-8'))
        c = np.array(obj['center_zyx'], dtype=float)
        V = np.array(obj['V'], dtype=float)
    else:
        i, j = np.array(mesh.shape[:2]) // 2
        c = mesh[i, j]
        a = mesh[i+1, j] - mesh[i-1, j]
        b = mesh[i, j+1] - mesh[i, j-1]
        normal = np.cross(a, b)
        require(np.linalg.norm(normal) > 1e-8, 'Degenerate center')
        a /= np.linalg.norm(a)
        normal /= np.linalg.norm(normal)
        V = np.stack([normal, a, np.cross(normal, a)], axis=1)
    require(c.shape == (3,) and np.isfinite(c).all() and V.shape == (3, 3) and np.isfinite(V).all()
            and np.allclose(V.T @ V, np.eye(3), atol=1e-6, rtol=0), 'Expected an orthonormal frame')
    return c, V


def edit(source, guide_file, output, shape, frame=None, mode='spline', *, local_loo=False):
    """Read an existing segment and write one new proposal. Never modify the source."""
    src, dst = Path(source), Path(output)
    require(mode in ('spline', 'guarded'), 'Unknown correction mode')
    require(not dst.exists() and not dst.is_symlink() and src.resolve() not in dst.resolve().parents,
            'Choose a new directory outside the source')
    p, mask, meta = read_tifxyz(src)
    require(mask.all(), 'Use a complete local patch without holes')
    require(all(3 <= n <= 65 and n % 2 for n in p.shape[:2]), 'Expected odd grid dimensions between 3 and 65')
    size = np.asarray(shape)
    require(size.shape == (3,) and size.dtype.kind in 'iu' and (size > 1).all(), 'Use the volume size in ZYX')
    raw = Path(guide_file).read_bytes()
    guides = targets(json.loads(raw))
    for z in [p, guides]:
        require(np.all((z >= 0) & (z <= size - 1)), 'Coordinates outside volume')
    c, V = frame_at(p, frame)
    v, report = correct((p-c) @ V, (guides-c) @ V, force_spline=(mode == 'spline'), local_loo=local_loo)
    proposed = v @ V.T + c
    pin = report['seed_vertex']
    proposed.reshape(-1, 3)[pin] = p.reshape(-1, 3)[pin]
    q = proposed.astype('f').astype(float)
    require(np.all((q >= 0) & (q <= size - 1)), 'Proposed surface leaves the volume. No export.')
    if report['decision'] == 'retain':
        require(np.array_equal(q, p), 'Unexpected change to retained surface')
    notes = []
    if not report['trigger']:
        notes.append('Guide agreement check failed. Compare nearby slices before using any edit.')
    if report['candidate_max_shift'] > 10:
        notes.append('Large candidate displacement. Inspect neighboring layers.')
    if any((np.linalg.norm(np.diff(q, axis=j), axis=-1) >
            2*np.linalg.norm(np.diff(p, axis=j), axis=-1)).any() for j in (0, 1)):
        notes.append('An edge more than doubled. Check local distortion.')
    report.update(source_uuid=meta.get('uuid'), volume_zyx=size.tolist(), center_zyx=c.tolist(),
                  V=V.tolist(), basis='supplied' if frame is not None else 'central_difference',
                  points_sha256=hashlib.sha256(raw).hexdigest(),
                  input_zyx_sha256=hashlib.sha256(p.astype('<f4').tobytes()).hexdigest(),
                  output_zyx_sha256=hashlib.sha256(q.astype('<f4').tobytes()).hexdigest(),
                  warnings=notes)
    data = json.dumps(report, indent=2, allow_nan=False) + '\n'
    write_proposal(src, dst, q, mask)
    try:
        (dst/'review.json').write_text(data, encoding='utf-8')
    except OSError:
        shutil.rmtree(dst)
        raise
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'points', 'output'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--frame', type=Path, help='JSON containing center_zyx and V')
    parser.add_argument('--shape', type=int, nargs=3, required=True, metavar=('Z', 'Y', 'X'))
    parser.add_argument('--mode', choices=['spline','guarded'], default='spline')
    parser.add_argument('--local-loo', action='store_true',
                        help='Evaluate withheld guides only on their supporting vertices (spline mode)')
    args = parser.parse_args()
    try:
        print(json.dumps(edit(args.source, args.points, args.output, args.shape, args.frame, args.mode,
                              local_loo=args.local_loo), indent=2))
    except (ValueError, KeyError, TypeError, OSError, AttributeError, np.linalg.LinAlgError) as error:
        parser.error(str(error))
