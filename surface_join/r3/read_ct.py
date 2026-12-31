"""Generate reversible display offsets for local coordinates in a CT block."""
import argparse
import ctypes
from pathlib import Path

import numpy as np


def read_profiles(volume, xyz, normals, mode="balanced"):
    """Return one signed voxel offset and four edge flags per centre."""
    if mode not in ("original", "cautious", "balanced"):
        raise ValueError("Unknown sampling mode")
    block = np.asarray(volume)
    if block.shape != (128, 128, 128) or block.dtype != np.uint8:
        raise ValueError("Expected uint8 volume in z, y, x order, shape (128, 128, 128)")
    block = np.ascontiguousarray(block)
    points = np.require(xyz, dtype=np.float64, requirements=["C", "A"])
    vectors = np.require(normals, dtype=np.float32, requirements=["C", "A"])
    if points.ndim != 2 or points.shape[1] != 3 or vectors.shape != points.shape:
        raise ValueError("Centres and normals must have identical (n, 3) shapes")
    if len(points) > np.iinfo(np.int32).max or not np.isfinite(vectors).all():
        raise ValueError("Invalid normal data or too many points")
    if not ((points >= 0) & (points < 128)).all():
        raise ValueError("Use finite coordinates local to this 128-voxel block")
    result = np.empty((len(points), 5), dtype=np.int8)
    lib = ctypes.CDLL(str(Path(__file__).with_name("libprofiles.so").resolve()))
    f = lib.read_profiles
    f.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*2 + [ctypes.c_void_p]
    f.restype = None
    f(block.ctypes.data, points.ctypes.data, vectors.ctypes.data, len(points),
      ("original", "cautious", "balanced").index(mode), result.ctypes.data)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("volume", help="Native uint8 block in a .npy file")
    parser.add_argument("points", help="CSV with header x,y,z,nx,ny,nz")
    parser.add_argument("output", help="New CSV path")
    parser.add_argument("--mode", choices=["original","cautious","balanced"], default="balanced")
    args = parser.parse_args()
    with open(args.points, encoding="utf-8-sig") as src:
        if src.readline().strip() != "x,y,z,nx,ny,nz":
            parser.error("Expected x,y,z,nx,ny,nz")
        pts = np.loadtxt(src, delimiter=",", ndmin=2)
    if pts.shape[1] != 6:
        parser.error("Expected six numbers per row")
    out = read_profiles(np.load(args.volume, allow_pickle=False), pts[:, :3], pts[:, 3:], args.mode)
    with open(args.output, "x", encoding="utf-8") as dst:
        np.savetxt(dst, out, fmt="%d", delimiter=",", comments="",
                   header="offset_voxels,edge_before,edge_after,fine_before,fine_after")
