"""Recompute the aggregate rates from evaluation counts. Requires only Python."""
from pathlib import Path
from statistics import mean
from collections import defaultdict
import csv


def rows(name):
    with (Path(__file__).parent / name).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def check():
    groups = defaultdict(list)
    matched = defaultdict(set)
    unique = set()
    for r in rows('counts.csv'):
        key = (r['site'], r['points'], r['seed'])
        model = r['model']
        if (key, model) in unique:
            raise ValueError('Repeated observation')
        unique.add((key, model))
        matched[key].add(int(r['n']))
        if r['stratum'] == 'field':
            panels = [r['scroll'] + ' / ' + r['points']]
        elif r['scroll'] == '139':
            panels = ['139 transfer']
        else:
            panels = [r['stratum'].title(), 'Small 16', r['scroll']]
        if not (0 <= int(r['hit2']) <= int(r['hit5']) <= int(r['keep']) <= int(r['n'])
                and 0 <= int(r['far']) <= int(r['keep']) - int(r['hit5'])):
            raise ValueError('Invalid count')
        for label in panels:
            groups[label, model].append(r)
    if len(unique) != 940 or len(matched) != 140 or any(len(v)!=1 for v in matched.values()):
        raise ValueError('Missing measurements or mismatched denominators')
    table = rows('results.csv')
    if set(groups) != {(r['panel'],r['model']) for r in table} or len(table) != len(groups):
        raise ValueError('Incomplete table')
    n = 0
    for target in table:
        sample = groups[target['panel'],target['model']]
        sites = {r['site'] for r in sample}
        if (len(sample) != int(target['placements']) or len(sites) != int(target['sites'])
                or sum(int(r['n']) for r in sample) != int(target['evaluations'])
                or any(r['points']!=target['point_budget'] for r in sample)):
            raise ValueError('Denominators')
        for metric in ('hit2','hit5','keep','far','euclid2','euclid5','euclid_far','missing_or_far'):
            if not target[metric]:
                if any(r[metric] for r in sample):
                    raise ValueError('Unexpected observations')
                continue
            def fraction(row):
                d = int(row['n'])
                if metric == 'missing_or_far':
                    return (d-int(row['keep'])+int(row['far']))/d
                return int(row[metric])/d
            value = 100*mean(mean(fraction(r) for r in sample if r['site']==site) for site in sites)
            if abs(value-float(target[metric])) > 1e-7:
                raise ValueError((target['panel'],target['model'],metric))
            n += 1
    print(f'Checked {n} aggregate rates on {len(matched)} matched placements across {len(table)} rows.')


if __name__ == '__main__':
    check()
