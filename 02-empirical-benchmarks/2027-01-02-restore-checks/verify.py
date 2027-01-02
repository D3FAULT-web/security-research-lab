"""Independent design and ranking checks plus exact summary regeneration."""
import random,sys,json,itertools,math
from pathlib import Path
from statistics import median
from analyze import read,summarize

def verify(root):
    data=json.loads((root/'summary.json').read_text())
    assert data==summarize(root)
    meta=json.loads((root/'manifest.json').read_text())
    assert meta['rows']==143041 and meta['ucd_sha256']=='be4fecdb1e443150870aed25aefa85d2653fe48708a141f02ccc7c0441bc92c4'
    raw=read(root/'results.csv')
    arms=['Q','QF','I','IF']
    rng=random.Random(270102)
    assert [(int(r['block']),int(r['position']),r['arm']) for r in raw]==[
        (b,j,a) for b in range(-1,32) for j,a in enumerate(rng.sample(arms,4))]
    assert all(r['structural']==r['fk_rows']=='0' and min(int(r[k]) for k in ['wall_ns','cpu_ns','rss_kib'])>0 for r in raw)
    times={a:[int(r['wall_ns'])/1e6 for r in raw[4:] if r['arm']==a] for a in arms}
    m={a:median(t) for a,t in times.items()}
    stress=read(root/'stress.csv')
    keys={(int(r['size']),int(r['rep']),r['case'],r['arm']) for r in stress}
    assert len(stress)==len(keys)==480 and keys==set(itertools.product([512,8192],range(12),
        ['clean','orphan','order','both','semantic'],arms))
    for r in stress:
        assert int(r['fk_rows'])==int(r['arm'].endswith('F') and r['case'] in ('orphan','both'))
        assert int(r['structural'])==int(r['arm'].startswith('I') and r['case'] in ('order','both'))
    for row in data['grid_per_10000']:
        o,i=row['orphan']*10,row['order']*10
        scores=dict(Q=m['Q']+o+i,QF=m['QF']+i,I=m['I']+o,IF=m['IF'])
        assert scores[row['best']]==min(scores.values())
        assert all(abs(row['regret_ms'][a]-scores[a]+min(scores.values()))<0.00006 for a in arms)
    print(root,'rates per 10k at 100 s loss')
    for a,b in [('QF','Q'),('IF','I'),('I','Q'),('IF','QF'),('I','QF')]:
        diff=[x-y for x,y in zip(times[a],times[b])]
        assert abs(median(diff)-data['paired_ms'][a+'-'+b][0])<0.000006
        rng=random.Random(270102)
        samples=[]
        for _ in range(5000):
            idx=[k+j for k in rng.choices(range(0,32,4),k=8) for j in range(4)]
            samples.append((median(times[a][k] for k in idx)-median(times[b][k] for k in idx))/10)
        samples.sort()
        print(a,b,*[round(x,3) for x in ((m[a]-m[b])/10,samples[125],samples[4874])])
if __name__=='__main__':
    assert __debug__
    verify(Path(sys.argv[1]))
