"""Independent structural checks, order statistics, fault accounting and rankings."""
import sys,csv,json,gzip,statistics,random
from pathlib import Path
from generate_dataset import design

def verify(folder):
    if not __debug__:
        raise RuntimeError('assertions required')
    with gzip.open(folder/'primary.csv.gz','rt') as f:
        src=list(csv.DictReader(f))
    with (folder/'results.csv').open() as f:
        dst=list(csv.DictReader(f))
    report=json.loads((folder/'summary.json').read_text())
    assert len(src)==len(dst)==144
    cells={}
    for a,b,expected in zip(src,dst,design(),strict=True):
        assert tuple(a[k] for k in ('block','order','rate','mode'))==tuple(map(str,expected))
        assert all(a[k]==b[k] for k in ('block','rate','mode','errors'))
        rate=int(a['rate'])
        m=a['mode']
        k=1 if m=='single' else 2 if rate==500 and m=='deadline' else 16
        stamps=list(map(int,a['stamps_ns'].split()))
        assert len(stamps)==int(a['calls'])==320//k
        assert all(x<y for x,y in zip(stamps,stamps[1:]))
        assert stamps[-1]==int(a['elapsed_ns']) and a['errors']=='0'
        assert min(int(a[t]) for t in ('cpu_ns','rss_kib'))>0
        lag=[t-i*10**9//rate for i,t in enumerate(t for t in stamps for _ in range(k))]
        assert min(lag)>=0
        assert sorted(lag)[-17]/1e6==float(b['p95_ms'])
        assert sum(t>5000000 for t in lag)==int(b['over5'])
        assert float(b['events_s'])==320*10**9/stamps[-1]
        assert float(b['cpu_ms_k'])==int(a['cpu_ns'])/320000
        assert b['rss_kib']==a['rss_kib'] and float(b['calls_per_k'])==1000/k
        cells.setdefault((a['rate'],m),[]).append(b)
    with (folder/'stress.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==320
    for m in ('early','flush','full','deadline','single'):
        group=[x for x in rows if x['mode']==m]
        assert [(int(x['size']),int(x['producers']),int(x['sent'])) for x in group]==[(s,p,n) for s in (64,512) for p in (1,4) for n in range(17,33)]
        lost=[]
        pending=0
        for x in group:
            ack,got,n=map(int,(x['ack'],x['recovered'],x['sent']))
            assert ack==(n//16*16 if m in ('full','deadline') else n)
            assert 0<=got<=n
            lost.append(max(ack-got,0))
            pending+=n-ack
        assert report['stress'][m]==dict(lost=sum(lost),worst=max(lost),affected=sum(i>0 for i in lost),pending=pending)
        if m!='early':
            assert not any(lost)
    def ci(v):
        rng=random.Random(12733)
        samples=sorted(statistics.median([v[int(24*rng.random())] for _ in range(24)]) for _ in range(4000))
        return [statistics.median(v),samples[99],samples[3899]]
    assert set(report['primary'])=={'500','16000'}
    for rate,c in report['primary'].items():
        assert set(c)=={'single','full','deadline'}
        for m,r in c.items():
            g=cells[rate,m]
            v=[float(x['p95_ms']) for x in g]
            assert r['p95_ms']==ci(v)
            assert r['delta_ms']==ci([t-float(z['p95_ms']) for t,z in zip(v,cells[rate,'single'])])
            assert r['blocks_over5']==sum(t>5 for t in v)
            assert r['late5']==sum(int(x['over5']) for x in g) and r['failed']==0
            for key in ('calls_per_k','cpu_ms_k','events_s','rss_kib'):
                assert r[key]==statistics.median(float(x[key]) for x in g)
        for budget in (1,5,40):
            options=sorted(c,key=lambda m:(c[m]['calls_per_k'],c[m]['p95_ms'][0],m))
            assert report['choices'][rate+'/'+str(budget)]==next((m for m in options if c[m]['p95_ms'][0]<=budget),None)
    print('Verified 144 trials, 46080 latencies, 320 exits and six decisions.')

if __name__=='__main__':
    verify(Path(sys.argv[1]))
