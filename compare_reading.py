"""Measure agreement with a tracing on a common grid. See READING.md."""
from pathlib import Path
import argparse
import csv
import json

import numpy as np


def compare(tracing, before, after, valid=None):
    """Select as many positions as the tracing covers. Resolve ties in row order."""
    truth, first, second = map(np.asarray, (tracing, before, after))
    if truth.ndim != 2 or first.shape != truth.shape or second.shape != truth.shape:
        raise ValueError("Provide three 2D arrays on the same grid")
    mask = np.ones_like(truth, dtype=bool) if valid is None else np.asarray(valid)
    if mask.shape != truth.shape or mask.dtype != np.bool_:
        raise ValueError("valid must be a Boolean mask on the same grid")
    if not np.isin(truth[mask], [0, 1]).all():
        raise ValueError("Use a binary tracing")
    marked = truth[mask].astype(bool)
    n, k = len(marked), int(marked.sum())
    if not 0 < k < n:
        raise ValueError("Both marked and unmarked positions are required")

    def hits(scores):
        if scores.dtype.kind not in 'fiu' or not np.isfinite(scores[mask]).all():
            raise ValueError("Use finite, real scores on the evaluation grid")
        selected = np.zeros(n, dtype=bool)
        selected[np.argsort(-scores[mask].astype(float), kind="stable")[:k]] = True
        return selected & marked

    a, b = hits(first), hits(second)
    return dict(n=n, k=k, before=int(a.sum()), after=int(b.sum()),
                gained=int((b & ~a).sum()), lost=int((a & ~b).sum()))


def check_table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    identities = set()
    for r in rows:
        key = (r["region"], r["reader"], r["surface"])
        n, k, a, b, g, lost = (int(r[t]) for t in
                              ("n", "k", "before", "after", "gained", "lost"))
        if (key in identities or not 0 < k < n or min(a, b) < max(0, 2*k-n)
                or max(a, b) > k or not 0 <= g <= k-a or not 0 <= lost <= a
                or b != a+g-lost or int(r["net"]) != b-a):
            raise ValueError(f"Inconsistent row: {key}")
        identities.add(key)
        print(*key, f"{a} -> {b} of {k}, net {b-a:+d}")
    expected = {(area, reader, surface)
                for area, readers in (("compact", ("V4", "V5")),
                                      ("full", ("V3", "V4")),
                                      ("adjacent", ("V3", "V4")))
                for reader in readers for surface in ("spline", "touchup", "M7")}
    if identities != expected:
        raise ValueError("Unexpected comparison set")
    print(f"Checked arithmetic for {len(rows)} paired comparisons.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maps", nargs="?", type=Path,
                        help="NPZ with tracing, before, after and optional valid")
    args = parser.parse_args()
    if args.maps is None:
        check_table(Path(__file__).with_name("reading_counts.csv"))
    else:
        with np.load(args.maps, allow_pickle=False) as data:
            result = compare(data["tracing"], data["before"], data["after"],
                             data["valid"] if "valid" in data else None)
        print(json.dumps(result, indent=2))
