"""Recompute the reported comparisons from the shipped measurement tables, offline."""
from pathlib import Path
import csv
from statistics import median, mean
from itertools import product

ROOT = Path(__file__).resolve().parent
TIMING = ROOT/'flatboi'/'timing'


def rows(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def timing(folder, arms, n_windows, blocks):
    data = rows(TIMING/folder/'runs.csv')
    keys = {(r['case'], int(r['block']), r['arm']): r for r in data}
    names = sorted({r['case'] for r in data})
    assert len(names) == n_windows
    assert len(data) == len(keys) == n_windows*len(arms)*(blocks+1)
    pairs = list(product(names, range(1, blocks+1)))
    for c, arm in product(names, arms):
        for k in range(blocks+1):
            item = keys[c, k, arm]
            assert int(item['warmup']) == (k == 0)
            assert float(item['max_uv_to_reference']) < 1e-6
            assert float(item['max_uv_to_warmup']) < 1e-6
            assert int(item['wall_ns'])>0 and int(item['process_ns'])>0
    for m in arms:
        print(m, 'median seconds', round(median(int(keys[c,k,m]['wall_ns']) for c,k in pairs)/1e9,6))
    for a, b in [('quick','early')] + ([('ercolano','native'),('ercolano','early')] if 'native' in arms else []):
        ratio = [int(keys[c,k,b]['wall_ns'])/int(keys[c,k,a]['wall_ns']) for c,k in pairs]
        print(a, 'vs', b, sum(r>1 for r in ratio), '/', len(pairs),
              'median paired ratio', round(median(ratio),4),
              'median % time saved', round(100*median(1-1/r for r in ratio),3))
    quality = rows(TIMING/folder/'quality.csv')
    q = {(r['case'], r['arm']):r for r in quality}
    assert len(q) == n_windows*len(arms)
    for k in ('mean_pct', 'area_mae_pct', 'p95_pct', 'sd_excess'):
        delta = [float(q[c, 'early'][k])-float(q[c, 'quick'][k]) for c in names]
        print(k, 'quick below early', sum(d>0 for d in delta), '/', n_windows)


def geometry(group, split, n):
    subset = [r for r in rows(ROOT/(group+'.csv')) if r['split'] == split]
    index = {(r['case'], r['method']):r for r in subset}
    cases = sorted({r['case'] for r in subset})
    methods = ['grid','arap','flatboi','ercolano']
    if group != 'atlas':
        methods.extend(['slim','springs'])
    assert len(cases)==n and len(index)==len(subset)==n*len(methods)
    if split == '13':
        for r in rows(ROOT/'quick.csv'):
            if r['case'] in cases:
                index[r['case'], 'quick'] = r
        methods.append('quick')
    for c in cases:
        for field in ('edges','triangles','vertices'):
            assert len({index[c,m][field] for m in methods})==1
    print(group,split,n,'windows',sum(int(index[c,'grid']['edges']) for c in cases),'edges')
    for method in methods:
        scores = [index[c,method] for c in cases]
        print(method, *[round(mean(float(r[f]) for r in scores),6)
                        for f in ('mean_pct','area_mae_pct','p95_pct','sd_excess')],
              'edges >10%', sum(int(r['over10']) for r in scores))
        if method not in ('quick','ercolano'):
            continue
        assert all(int(r['nonpositive'])==int(r['boundary_pairs'])==0 for r in scores)
        for field in ('mean_pct','area_mae_pct','p95_pct'):
            dif = [float(index[c,'flatboi'][field])-float(index[c,method][field]) for c in cases]
            win = sum(float(index[c,method][field]) < min(float(index[c,m][field])
                      for m in ('arap','flatboi')) for c in cases)
            print(' ', field, 'lower than both', win, '/', n, 'lower than Flatboi', sum(d>0 for d in dif))
            if group=='replication' and method=='ercolano' and field=='mean_pct':
                clusters = [mean(dif[i:i+3]) for i in range(0,n,3)]
                assert all(len({c[:9] for c in cases[i:i+3]})==1 for i in range(0,n,3))
                loo = [(sum(clusters)-d)/(len(clusters)-1) for d in clusters]
                print('  leave-one-scroll-out mean gain in points', min(loo), max(loo))
    return index


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    for group,n in [('development',27),('replication',15)]:
        for split in ['02','13']:
            geometry(group,split,n)
    idx=geometry('atlas','13',82)
    sens=rows(ROOT/'sensitivity.csv')
    assert len(sens)==82*4
    for r in sens:
        a,b=int(r['sides']),int(r['diagonals'])
        expected=idx[r['case'],r['method']]
        assert a+b==int(expected['edges'])
        recomputed=(a*float(r['sides_pct'])+b*float(r['diagonals_pct']))/(a+b)
        assert abs(recomputed-float(expected['mean_pct']))<1e-8
    for m in ['flatboi','ercolano','quick']:
        print('sides only', m, mean(float(r['sides_pct']) for r in sens if r['method']==m))
    timing('evidence', ['native','early','ercolano','quick'], 3, 8)
    timing('evidence_other', ['early','quick'], 15, 4)
    print("All consistency checks passed.")


if __name__ == "__main__":
    main()
