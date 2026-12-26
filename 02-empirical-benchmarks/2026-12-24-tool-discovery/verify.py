"""Check trace totals and an independent grant calendar without importing study.py."""
from pathlib import Path
import csv
import sys


def load(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))


root = Path(sys.argv[1] if len(sys.argv)>1 else 'results')
data = load("events.csv")
summary = load("summary.csv")
assert len(summary)==16 and len(data)==7680
assert len({(r['size'],r['mode'],r['seed'],r['tenant'],r['tick']) for r in data})==len(data)
for row in data:
    t = int(row['tick'])
    allowed = row['target']!='0' or t in range(12) or t in range(24,36)
    assert int(row['eligible'])==allowed
    assert not int(row['ok']) or allowed
    assert int(row['foreign'])==0
for rec in summary:
    batch = [r for r in data if (r['size'],r['mode'])==(rec['size'],rec['mode'])]
    assert len(batch)==480
    for k in ('tokens','ok','eligible','revoked','foreign','stale','calls','hits'):
        assert sum(int(r[k]) for r in batch)==int(rec[k])
    ratio = int(rec['tokens'])/int(rec['ok'])
    assert round(ratio,2)==float(rec['per_success'])
    baseline = next(r for r in summary if r['size']==rec['size'] and r['mode']=='fresh')
    saving = 100*(1-ratio/(int(baseline['tokens'])/int(baseline['ok'])))
    assert round(saving,2)==float(rec['saved_pct'])
print('Verified 7680 trace rows and 16 configurations')
