"""Geometry-only VC3D tifxyz interchange. NumPy arrays use ZYX voxel order."""
from pathlib import Path
import json
import shutil
import uuid

import numpy as np
from PIL import Image


def _offset(value):
    v = np.asarray(value, dtype=np.float64)
    if v.shape != (3,) or not np.isfinite(v).all() or (v < 0).any() or (v != np.rint(v)).any():
        raise ValueError("origin_zyx must be the nonnegative integer corner of the source crop")
    return v


def _channel(path, kind):
    with Image.open(path) as im:
        if im.format != 'TIFF' or im.n_frames != 1:
            raise ValueError(f"Single TIFF plane required: {path.name}")
        a = np.array(im)
    if a.ndim != 2 or a.dtype.kind != kind[0] or a.dtype.itemsize != int(kind[1]):
        raise ValueError(f"Unexpected channel format in {path.name}, expected {kind}")
    return a


def read_tifxyz(src, *, origin_zyx=(0, 0, 0)):
    """Return global (rows, cols, 3) ZYX, Boolean support and unmodified source metadata."""
    src = Path(src)
    offset = _offset(origin_zyx)
    meta = json.loads((src / 'meta.json').read_text(encoding="utf-8"))
    if meta.get('format') != 'tifxyz' or meta.get('type') != 'seg':
        raise ValueError("Expected VC3D tifxyz segment metadata")
    scale = np.asarray(meta['scale'], dtype=np.float64)
    if scale.shape != (2,) or not np.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError("Invalid scale")
    p = np.stack([_channel(src / f'{k}.tif', 'f4') for k in 'zyx'], -1).astype(np.float64)
    missing = (p == -1).all(axis=-1)
    if not np.isfinite(p).all() or (p[~missing] < 0).any():
        raise ValueError("All coordinates must be finite and nonnegative or a full (-1,-1,-1) hole")
    p[~missing] += offset
    return p, ~missing, meta


def _area(p, keep):
    # VC3D area convention, two triangles along the top-left / bottom-right diagonal.
    ok = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]
    a, b = p[:-1, :-1][ok], p[:-1, 1:][ok]
    c, d = p[1:, 1:][ok], p[1:, :-1][ok]
    s = np.linalg.norm(np.cross(b - a, c - a), axis=-1)
    t = np.linalg.norm(np.cross(c - a, d - a), axis=-1)
    return float((s + t).sum() * .5)


def write_proposal(src, dst, points_zyx, mask, *, origin_zyx=(0, 0, 0), target_volume=None):
    """Export a new proposal at the source sampling. Inputs are already in global voxels."""
    src, dst = Path(src), Path(dst)
    if src.resolve() in dst.resolve().parents:
        raise ValueError("Destination must be outside the source segment")
    if dst.exists() or dst.is_symlink():
        raise FileExistsError(dst)
    original, support, ref = read_tifxyz(src, origin_zyx=origin_zyx)
    offset = _offset(origin_zyx)
    if target_volume is None and np.any(offset):
        raise ValueError("A translated patch needs an explicit target_volume")
    volume = ref.get("target_volume") if target_volume is None else target_volume
    if not isinstance(volume, str) or not volume.strip():
        raise ValueError("Expected a target volume identifier")
    p = np.asarray(points_zyx)
    keep = np.asarray(mask)
    if p.shape != original.shape or p.dtype.kind not in 'fiu' or keep.shape != support.shape or keep.dtype != bool:
        raise ValueError("Expected a numeric ZYX array and a Boolean mask on the original grid")
    if np.any(keep & ~support):
        raise ValueError("Proposal cannot expand support into source holes")
    if not np.any(keep):
        raise ValueError("No supported points remain")
    v = p[keep]
    if not np.isfinite(v).all() or np.any(v < 0) or np.any(v > np.finfo('f4').max):
        raise ValueError("Unsupported coordinate in proposal")
    q = np.full(p.shape, -1, dtype='f4')
    q[keep] = v
    valid = q[keep].astype(float)
    area = _area(q.astype(float), keep)
    if not np.isfinite(area) or area <= 0:
        raise ValueError("No nondegenerate supported quadrilateral remains")
    meta = dict(format="tifxyz", type="seg", scale=ref['scale'], uuid=str(uuid.uuid4()),
                source="Ercolano 1.16", target_volume=volume, area_vx2=area,
                bbox=[valid.min(0)[::-1].tolist(), valid.max(0)[::-1].tolist()],
                ercolano=dict(source_uuid=ref.get('uuid'), source_volume=ref.get('target_volume'),
                              source_origin_zyx=offset.astype(int).tolist(),
                              support_before=int(support.sum()), support_after=int(keep.sum())))
    pitch = ref.get('vc_gsfs_params', {}).get('voxelsize', ref.get('ercolano', {}).get('pitch_um'))
    if pitch is not None:
        pitch = float(pitch)
        if not np.isfinite(pitch) or pitch <= 0:
            raise ValueError("Invalid isotropic pitch")
        meta['area_cm2'] = area * (pitch / 10000.)**2
        meta['ercolano']['pitch_um'] = pitch
    if 'seed' in ref:
        seed = np.asarray(ref['seed'], dtype=float)
        if seed.shape != (3,) or not np.isfinite(seed).all():
            raise ValueError("Invalid seed")
        # A trace correction may move the seed itself. Record only the source position.
        meta['ercolano']['source_seed_xyz'] = (seed + offset[::-1]).tolist()
    gen = None
    if (src / 'generations.tif').exists():
        gen = _channel(src / 'generations.tif', 'u2')
        if gen.shape != keep.shape:
            raise ValueError("Inconsistent generations grid")
        gen[~keep] = 0
        meta['max_gen'] = int(gen.max())
    dst.mkdir(parents=True, exist_ok=False)
    try:
        for i, k in enumerate('zyx'):
            Image.fromarray(q[:, :, i]).save(dst / f'{k}.tif')
        if gen is not None:
            Image.fromarray(gen).save(dst / 'generations.tif')
        (dst / 'meta.json').write_text(json.dumps(meta, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        r, m, _ = read_tifxyz(dst)
        if not np.array_equal(q, r) or not np.array_equal(keep, m):
            raise IOError("Proposal did not survive TIFF round-trip")
    except Exception:
        shutil.rmtree(dst)
        raise
    return meta
