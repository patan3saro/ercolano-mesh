"""Verify all per-chart counts and areas against the published run."""
import csv
from math import isclose
from pathlib import Path
import sys


def read(path):
    with path.open(newline="") as stream:
        return list(csv.reader(stream))


def compare(source, expected):
    actual = read(source)
    target = read(Path(__file__).with_name("evidence")/expected)
    if not actual or len(actual)!=len(target) or actual[0]!=target[0]:
        raise ValueError(f"{source} has different records or columns")
    for a,b in zip(actual[1:],target[1:]):
        if not a or len(a)!=len(b) or a[0]!=b[0]:
            raise ValueError(f"chart mismatch in {source}")
        for label,x,y in zip(actual[0][1:],a[1:],b[1:]):
            if not isclose(float(x),float(y),abs_tol=1e-8,rel_tol=0):
                raise ValueError(f"{a[0]} {label} differs: {x} vs {y}")
    print(f"{source} verified ({len(target)-1} records)")


if __name__=="__main__":
    pages, whole = map(Path,sys.argv[1:])
    compare(pages/"areas.csv","pages.csv")
    compare(whole/"strips.csv","strips.csv")
    compare(whole/"donors.csv","donors.csv")
