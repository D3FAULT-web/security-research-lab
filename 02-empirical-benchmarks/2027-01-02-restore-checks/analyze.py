import csv, random, json
from statistics import median
from generate_dataset import SEED, CASES

def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))

def interval(v):
    rng=random.Random(SEED)
    sims=sorted(median(rng.choices(v,k=len(v))) for _ in range(5000))
    return [round(x,5) for x in [median(v),sims[125],sims[4874]]]

def summarize(root):
    p=[r for r in read(root/'results.csv') if int(r['block'])>=0]
    s=read(root/'stress.csv')
    costs={}
    arms={}
    for a in ('Q','QF','I','IF'):
        group=[r for r in p if r['arm']==a]
        v=costs[a]=[int(r['wall_ns'])/1e6 for r in group]
        hits={}
        for c in CASES:
            g=[r for r in s if r['case']==c and r['arm']==a]
            hits[c]=sum(bool(int(r['structural']) or int(r['fk_rows'])) for r in g)
        tp=sum(hits.values())-hits['clean']
        fp=hits['clean']
        arms[a]=dict(ms=interval(v),p90_ms=sorted(v)[28],cpu_ms=median(int(r['cpu_ns']) for r in group)/1e6,
            rss_kib=median(int(r['rss_kib']) for r in group),rows_s=round(143041000/median(v)),
            alerts=hits,tp=tp,fp=fp,tn=24-fp,fn=96-tp,precision=tp/(tp+fp) if tp+fp else None,
            recall=tp/96,fpr=fp/24)
    effects={a+'-'+b:interval([x-y for x,y in zip(costs[a],costs[b])])
             for a,b in [('I','QF'),('QF','Q'),('IF','I'),('IF','QF'),('I','Q')]}
    grid=[]
    for o in (0,1,10,100):
        for i in (0,1,10,100):
            loss={a:median(costs[a])+10*(o*(1-d['alerts']['orphan']/24)+i*(1-d['alerts']['order']/24))
                  for a,d in arms.items()}
            best=min(loss,key=loss.get)
            grid.append(dict(orphan=o,order=i,best=best,regret_ms={a:round(x-loss[best],4) for a,x in loss.items()}))
    return dict(arms=arms,paired_ms=effects,grid_per_10000=grid)
