"""Alternative arithmetic for the published run only."""
from csv import DictReader
import json, math
from pathlib import Path

if not __debug__: raise RuntimeError('Assertions required')
with open('evidence/results.csv') as f:
    raw=list(DictReader(f))
summary=json.loads(Path('evidence/summary.json').read_text())
for key,s in summary.items():
    rows=[r for r in raw if r['cell']+'-'+r['pct']==key]
    totals={}
    for m in ('on','off','rebuild'):
        a=[r for r in rows if r['method']==m]
        assert len(a)==32
        def total(k): return sum(int(x[k]) for x in a)
        assert total('hits')==s[m]['hits']
        assert total('deleted')==s[m]['probes']
        assert sum(bool(x['hit_ids']) for x in a)==s[m]['exposed_files']
        assert (total('hits')==0)==(m in s['eligible'])
        assert math.isclose(total('restored')*1e9/total('total_ns'),s[m]['rows_s'])
        totals[m]=(total('total_ns')/32000000,total('size')/32)
    for rate,(point,lo,hi,decision) in s['delta_ms'].items():
        cost={m:t+(0 if rate=='local' else 1000*b/1048576/int(rate)) for m,(t,b) in totals.items()}
        assert math.isclose(cost['on']-cost['rebuild'],point,abs_tol=1e-10)
        best=min(s['eligible'],key=cost.get)
        if decision!='uncertain': assert decision.startswith(best)
    print(key,s['eligible'],s['delta_ms']['local'][-1])
