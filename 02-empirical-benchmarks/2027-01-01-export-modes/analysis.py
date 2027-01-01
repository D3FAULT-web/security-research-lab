import csv,gzip,random,json,hashlib,math
from pathlib import Path
from statistics import median
from generate_dataset import cases,arms,targets,plan

def summarize():
    trials=list(csv.DictReader(open('trials.csv')))
    assert len(trials)==len(list(plan()))
    records=[]
    with gzip.open('raw.csv.gz','rt') as stream:
        rows=csv.reader(stream)
        assert next(rows)=='trial index goal first last errno ns'.split()
        for j,(s,b,a) in enumerate(plan()):
            t=trials[j]
            assert (t['case'],int(t['block']),t['arm'])==(s,b,a)
            wall,cpu,rss,end=[int(t[k]) for k in ('wall_ns','cpu_ns','rss_KiB','end_mask')]
            assert min(wall,cpu,rss)>0 and 0<=end<=511
            ns=[]
            extra=blocked=fail=wrong=private=0
            for i,m in enumerate(targets(s,b)):
                tid,k,g,x,y,e,d=map(int,next(rows))
                assert (tid,k,g)==(j,i,m) and d>0 and e>=0
                assert -1<=x<=511 and -1<=y<=511 and (e or min(x,y)>=0)
                ns.append(d)
                private+=g==384
                fail+=e!=0
                extra+=any(z>=0 and z&~g for z in (x,y))
                blocked+=e==0 and g==416 and not y&32
                wrong+=e==0 and y!=g
            n=len(ns)
            records.append(dict(case=s,block=b,arm=a,n=n,private=private,extra=extra,
               blocked=blocked,wrong=wrong,failed=fail,mask_changed=int(end!=cases[s][2]),
               files_s=n*1e9/wall,cpu_us=cpu/n/1000,rss_KiB=rss,
               p95_us=sorted(ns)[math.ceil(.95*n)-1]/1000))
        assert next(rows,None) is None
    with open('results.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        w.writeheader()
        w.writerows(records)
    report={}
    for s in cases:
        data={}
        rates={}
        n=cases[s][-1]
        rng=random.Random(71)
        draws=[rng.choices(range(n),k=n) for _ in range(5000)]
        def bounds(seq):
            v=sorted(seq)
            return [v[125],v[4874]]
        for a in arms:
            group=sorted([r for r in records if r['case']==s and r['arm']==a],key=lambda r:r['block'])
            q={k:sum(r[k] for r in group) for k in 'n private extra blocked wrong failed mask_changed'.split()}
            q.update({k:median(r[k] for r in group) for k in 'files_s cpu_us rss_KiB p95_us'.split()})
            rates[a]=[median(group[i]['files_s'] for i in idx) for idx in draws]
            q['ci']=bounds(rates[a])
            for k in ['blocked','extra']:
                q[k+'_100k']=100000*q[k]/q['n']
            data[a]=q
        rank=sorted([a for a,q in data.items() if not(q['extra']+q['wrong']+q['failed'])],
                    key=lambda a:-data[a]['files_s'])
        row=dict(arms=data,eligible=rank)
        if len(rank)>1:
            u,v=rank[:2]
            row['gain']=data[u]['files_s']/data[v]['files_s']-1
            row['gain_ci']=bounds(x/y-1 for x,y in zip(rates[u],rates[v]))
        report[s]=row
    Path('summary.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    summarize()
