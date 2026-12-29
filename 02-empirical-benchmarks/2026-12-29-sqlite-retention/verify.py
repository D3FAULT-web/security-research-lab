"""Recompute from trial records, with no imports from the benchmark runner."""
import csv,json,random,statistics,math,sys
from pathlib import Path
from generate_dataset import sample,digest

mean=statistics.fmean

def interval(values):
    r=random.Random(291226)
    draws=sorted(mean(r.choices(values,k=len(values))) for _ in range(4000))
    return [mean(values),draws[99],draws[3899]]

def check(records):
    groups={}
    for row in records:
        a={k:(v if k in ('cell','method','hit_ids','sha256') else int(v)) for k,v in row.items()}
        key=(a['cell'],a['pct'],a['seed'])
        block=groups.setdefault(key,{})
        assert a['method'] not in block
        block[a['method']]=a
    assert len(groups)==192
    result={}
    for j,cell in enumerate(('tz','small','large')):
        for pct in (10,80):
            blocks=[]
            for k in range(1,33):
                seed=291226+1000*j+10*pct+k
                block=groups[cell,pct,seed]
                rows,dead=sample(cell,seed,pct)
                order=['off','on','rebuild']
                random.Random(seed+999999).shuffle(order)
                assert set(block)==set(order)
                for i,m in enumerate(order):
                    a=block[m]
                    assert a['position']==i and a['n']==len(rows)
                    assert a['deleted']==len(dead) and a['restored']==len(rows)-len(dead)
                    ids=list(map(int,a['hit_ids'].split()))
                    assert len(ids)==len(set(ids))==a['hits'] and set(ids)<=dead
                    assert len(bytes.fromhex(a['sha256']))==32
                    assert 0<a['delete_ns']<a['total_ns'] and a['cpu_ns']>0
                    assert a['peak_kib']>0 and a['size']>0 and a['size']%4096==0
                blocks.append(block)
            s=result[f'{cell}-{pct}']={}
            for m in order:
                a=[b[m] for b in blocks]
                ms=[x['total_ns']/1e6 for x in a]
                s[m]=dict(hits=sum(x['hits'] for x in a),probes=sum(x['deleted'] for x in a),
                    exposed_files=sum(x['hits']>0 for x in a),
                    hit_pct=interval([100*x['hits']/x['deleted'] for x in a]),
                    ms=interval(ms),p95_ms=sorted(ms)[30],cpu_ms=mean(x['cpu_ns'] for x in a)/1e6,
                    mean_process_peak_MiB=mean(x['peak_kib'] for x in a)/1024,
                    mean_bytes=mean(x['size'] for x in a),rows_s=1000*a[0]['restored']/mean(ms))
            s['eligible']=[m for m in sorted(order) if s[m]['hits']==0]
            assert 'rebuild' in s['eligible'], 'recheck export eligibility'
            assert s['off']['hits']>0, 'recheck baseline eligibility'
            dt=[(b['on']['total_ns']-b['rebuild']['total_ns'])/1e6 for b in blocks]
            ds=[(b['on']['size']-b['rebuild']['size'])/1048576 for b in blocks]
            s['cross_MiB_s']=-1000*mean(ds)/mean(dt) if mean(dt)*mean(ds)<0 else None
            s['delta_ms']={}
            for rate in (0,1,10,100):
                d=interval([t+(1000*z/rate if rate else 0) for t,z in zip(dt,ds)])
                decision='rebuild' if d[1]>.5 else 'on' if d[2]<-.5 else 'uncertain'
                if 'on' not in s['eligible']: decision='rebuild only eligible'
                s['delta_ms'][str(rate) if rate else 'local']=[*d,decision]
    return result

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    for name in ['input.sha256','protocol.sha256']:
        for line in Path(name).read_text().splitlines():
            h,p=line.split()
            assert digest(Path(p).read_bytes()).hex()==h
    root=Path(sys.argv[1])
    with (root/'results.csv').open() as f: stats=check(csv.DictReader(f))
    summary=root/'summary.json'
    if '--write' in sys.argv: summary.write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')
    assert stats==json.loads(summary.read_text())
    print('Verified 576 snapshots and six independent cell summaries')
