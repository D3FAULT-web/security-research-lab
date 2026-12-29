"""Check the exploratory study and optionally compare a fresh replay."""
import csv,sys,json
from pathlib import Path

def read(root,file):
    with (Path(root)/file).open() as f: return list(csv.DictReader(f))

def audit(root):
    rows=read(root,'results.csv')
    arms={(r['cell'],r['pct'],r['seed'],r['method']):r for r in rows}
    assert len(arms)==len(rows)==576
    seen=set()
    totals={}
    for r in read(root,'ablation.csv'):
        key=(r['cell'],r['pct'],r['seed'])
        e=r['early']
        assert r['cell'] in ('tz','small') and e in ('0','1') and (key,e) not in seen
        seen.add((key,e))
        ref=arms[key+('on',)]
        assert 0<=int(r['overlap'])<=min(int(r['extra']),int(r['hits']))
        assert max(int(r['extra']),int(r['hits']))<=int(ref['deleted'])
        assert len(set(r['hit_ids'].split()))==int(r['hits'])
        if e=='0': assert ref['hit_ids']==r['hit_ids']
        t=totals.setdefault((r['cell'],r['pct'],e),[0,0,0])
        for i,k in enumerate(('extra','hits','overlap')): t[i]+=int(r[k])
    assert len(seen)==256
    print(totals)
    return arms

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    a=audit('evidence')
    if len(sys.argv)>1:
        b=audit(sys.argv[1])
        if json.loads(Path('evidence/env.json').read_text())['sqlite']==json.loads((Path(sys.argv[1])/'env.json').read_text())['sqlite']:
            for key in a:
                for field in ['hit_ids','restored','size','sha256']:
                    assert a[key][field]==b[key][field],(key,field)
            print('Matched all snapshot hashes and ID lists')
