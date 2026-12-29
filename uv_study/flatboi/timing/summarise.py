"""Audit the order and synchronise each pair within the same case and block."""
from pathlib import Path
import numpy as np
import csv
import sys
import json
from collections import Counter

folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'measurements'
rows = list(csv.DictReader((folder/'runs.csv').open()))
names = ['PHerc0800_013', 'PHerc0800_014', 'PHerc0800_015']
arms = ['ercolano', 'quick', 'native', 'early']
assert len(rows) == 108
for pos, row in enumerate(rows):
    block = pos // 12
    chart = (pos // 4 + block) % 3
    phase = (block - 1 + chart) % 4
    expected = [arms[(x + phase) % 4] for x in (0,1,3,2)]
    assert int(row['block']) == block and int(row['warmup']) == (block == 0)
    assert row['arm'] == expected[pos%4] and row['case'] == names[chart]
    assert int(row['sequence']) == pos
    assert float(row['max_uv_to_reference']) < 1e-6
    assert float(row['max_uv_to_warmup']) < 1e-6
    if row['arm'] in ('ercolano', 'quick'):
        assert json.loads(row['checks_or_energy'])['fraction'] > 0.
    if row['arm'] == 'native':
        assert int(row['iterations']) == 50
    if row['arm'] == 'early':
        assert 2 <= int(row['iterations']) <= 50
for name in names:
    counted = [r for r in rows if r['case']==name and r['block']!='0']
    order = np.array([r['arm'] for r in counted]).reshape(8,4)
    for position in order.T:
        assert Counter(position) == Counter({a:2 for a in arms})
    assert Counter((a,b) for seq in order for a,b in zip(seq,seq[1:])) == Counter(
        {(a,b):2 for a in arms for b in arms if a!=b})

def write(filename, data):
    with (folder/filename).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0])
        writer.writeheader()
        writer.writerows(data)

results, paired, comparisons = [], [], []
for unit in ['wall', 'process']:
    values = np.empty((3,8,4))
    for i, name in enumerate(names):
        for j, arm in enumerate(arms):
            selected = [r for r in rows if r['case']==name and r['arm']==arm]
            assert len(selected) == 9
            assert len(set(r['initial_sha256'] for r in selected)) == 1
            assert len(set(r['reference_sha256'] for r in selected)) == 1
            sec = np.array([int(r[unit+'_ns'])*1e-9 for r in selected[1:]])
            values[i,:,j] = sec
            results.append(dict(
                clock=unit, case=name, arm=arm, n=8,
                min_iterations=min(int(r['iterations']) for r in selected),
                max_iterations=max(int(r['iterations']) for r in selected),
                min_s=sec.min(), q25_s=np.quantile(sec, .25),
                median_s=np.median(sec), q75_s=np.quantile(sec, .75), max_s=sec.max(),
                output_hash_count_incl_warmup=len(set(r['output_sha256'] for r in selected)),
                max_uv_reference_incl_warmup=max(float(r['max_uv_to_reference']) for r in selected),
                max_uv_to_first_incl_warmup=max(float(r['max_uv_to_warmup']) for r in selected)))
        for k, times in enumerate(values[i]):
            paired.append(dict(clock=unit, case=name, block=k+1,
                               **{arm+'_s':x for arm,x in zip(arms,times)}))
    series = [*zip(names,values), ('three_case_total',values.sum(axis=0)),
              ('all_24_pairs',values.reshape(-1,4))]
    for scope, times in series:
        for i,j in [(0,2),(0,3),(1,2),(1,3),(1,0),(3,2)]:
            a, b = times[:,i], times[:,j]
            ratios = b/a
            comparisons.append(dict(
                clock=unit, scope=scope, tested=arms[i], reference=arms[j],
                n=len(a), tested_median_s=np.median(a), reference_median_s=np.median(b),
                reference_over_tested_median=np.median(ratios),
                min_ratio=ratios.min(), max_ratio=ratios.max(),
                ratio_of_medians=np.median(b)/np.median(a),
                paired_time_reduction_median_pct=np.median(100*(1-a/b)),
                tested_faster=int((a<b).sum())))
write('by_case.csv', results)
write('paired.csv', paired)
write('comparisons.csv', comparisons)
for row in comparisons:
    if row['scope']=='all_24_pairs' or (row['tested']=='quick' and row['reference']=='early'):
        print(row['clock'], row['scope'], row['tested'], row['reference'],
              *[round(row[k], 5) for k in ('tested_median_s','reference_median_s',
                'reference_over_tested_median','min_ratio','max_ratio',
                'paired_time_reduction_median_pct','tested_faster')])
