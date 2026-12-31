import csv,gzip,json,random,sys
from statistics import median
from pathlib import Path

def interval(xs):
    rng=random.Random(12733)
    draws=sorted(median(rng.choices(xs,k=len(xs))) for _ in range(4000))
    return [median(xs),draws[99],draws[3899]]

def analyze(folder):
    rows=[]
    with gzip.open(folder/'primary.csv.gz','rt') as f:
        for x in csv.DictReader(f):
            rate=int(x['rate'])
            stamps=list(map(int,x['stamps_ns'].split()))
            times=sorted((stamps[i*len(stamps)//320]-i*(10**9//rate))/1e6 for i in range(320))
            rows.append(dict(block=int(x['block']),rate=rate,mode=x['mode'],
                p95_ms=times[303],over5=sum(t>5 for t in times),calls_per_k=len(stamps)*1000/320,
                events_s=320e9/int(x['elapsed_ns']),cpu_ms_k=int(x['cpu_ns'])/320000,
                rss_kib=int(x['rss_kib']),errors=int(x['errors'])))
    with (folder/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    report={}
    for rate in (500,16000):
        cells={}
        for m in ('single','full','deadline'):
            g=[x for x in rows if (x['rate'],x['mode'])==(rate,m)]
            p=[x['p95_ms'] for x in g]
            if m=='single':
                base=p
            cells[m]={k:median(x[k] for x in g) for k in ('events_s','cpu_ms_k','rss_kib','calls_per_k')}
            cells[m].update(p95_ms=interval(p),delta_ms=interval([a-b for a,b in zip(p,base)]),
                late5=sum(x['over5'] for x in g),failed=sum(x['errors'] for x in g),
                blocks_over5=sum(t>5 for t in p))
        report[str(rate)]=cells
    with (folder/'stress.csv').open() as f:
        faults=list(csv.DictReader(f))
    stress={}
    for m in ('single','full','deadline','flush','early'):
        g=[x for x in faults if x['mode']==m]
        loss=[max(0,int(x['ack'])-int(x['recovered'])) for x in g]
        stress[m]=dict(lost=sum(loss),worst=max(loss),affected=sum(bool(a) for a in loss),
            pending=sum(int(x['sent'])-int(x['ack']) for x in g))
    choices={}
    for rate,cells in report.items():
        for budget in (1,5,40):
            eligible=[(x['calls_per_k'],x['p95_ms'][0],m) for m,x in cells.items()
                if x['p95_ms'][0]<=budget and not x['failed'] and not stress[m]['lost']]
            choices[f'{rate}/{budget}']=min(eligible)[2] if eligible else None
    (folder/'summary.json').write_text(json.dumps(dict(primary=report,stress=stress,choices=choices),indent=2)+'\n')

if __name__=='__main__':
    analyze(Path(sys.argv[1]))
