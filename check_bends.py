"""Reproduce the moderate-bend sensitivity analysis from per-placement counts."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

def by_site():
    values = defaultdict(list)
    with Path(__file__).with_name('counts.csv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['stratum'] == 'moderate' and r['model'] in ('spline', 'ordered', 'VC', 'input'):
                for measure in ('hit5', 'hit2', 'far', 'keep'):
                    key = (r['site'], r['model'], measure)
                    values[key].append(100 * int(r[measure]) / int(r['n']))
    if len(values) != 8 * 4 * 4 or any(len(seq) != 5 for seq in values.values()):
        raise ValueError('Expected eight sites with five placements each.')
    return {k: mean(v) for k, v in values.items()}

def compare():
    v = by_site()
    sites = sorted({s for s, m, k in v})
    for k in ('hit5', 'hit2', 'far'):
        for method in ('VC', 'ordered'):
            d = [v[s, 'spline', k] - v[s, method, k] for s in sites]
            loo = [mean(d[:i] + d[i+1:]) for i in range(len(d))]
            print(f'{k} vs {method} in percentage points, mean {mean(d):+.2f}, '
                  f'omitting one site {min(loo):+.2f} to {max(loo):+.2f}')
            if k == 'hit5':
                wins, losses = sum(x>1e-8 for x in d), sum(x< -1e-8 for x in d)
                assert (wins, losses) == (4,1) and min(loo)>0
                print(f'{wins} wins, {len(d)-wins-losses} ties, {losses} loss')
            if k == 'far':
                assert sum(x < -1e-8 for x in d)==1 and max(d)<1e-8

if __name__ == '__main__':
    compare()
