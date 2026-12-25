"""Offline batch review. Only the list of messages enters rank()."""
import csv, hashlib, io, json, math, platform, random, statistics, time, urllib.request
from collections import Counter, defaultdict, deque
from datetime import datetime
from pathlib import Path
from generate_dataset import events

URL='https://raw.githubusercontent.com/logpai/loghub/master/Apache/Apache_2k.log_structured.csv'
SHA='54331d12eedf513f2127f4d89f0284c8b15fddfa5471103abf9db2c73d737778'
POLICIES=['FIFO','Exact','Family','Denial first']
def check(condition):
    if not condition:
        raise ValueError('Unexpected input or inconsistent result')
def digest(data):
    return hashlib.sha256(data).hexdigest()
def primary():
    p=Path(URL.split('/')[-1])
    raw=p.read_bytes() if p.exists() else urllib.request.urlopen(URL,timeout=45).read()
    check(digest(raw)==SHA)
    reader=csv.DictReader(io.StringIO(raw.decode()))
    check(reader.fieldnames=='LineId Time Level Content EventId EventTemplate'.split())
    rows=list(reader)
    check(len(rows)==2000)
    out=[]
    for n,row in enumerate(rows,1):
        check(len(row)==6 and all(row.values()) and int(row['LineId'])==n)
        datetime.strptime(row['Time'],'%a %b %d %H:%M:%S %Y')
        check(row['Level'] in ('notice','error') and row['EventId'] in ['E'+str(i) for i in range(1,7)])
        if row['Level']=='error':
            out.append((row['Content'],'denial' if row['EventId']=='E4' else 'other'))
    check(len(out)==595 and Counter(y for _,y in out)['denial']==32)
    return out
def secondary():
    raw=Path('events.jsonl').read_bytes()
    out=[]
    for line,expected in zip(raw.splitlines(),events(),strict=True):
        row=json.loads(line)
        check(row==expected)
        out.append((row['message'],row['tier']))
    return out,digest(raw)
def family(m):
    if m.startswith('[client '):
        return m.partition('] ')[2].partition(':')[0]
    return m.split()[0] if not m.startswith('mod_jk') else ' '.join(m.split()[:3])
def rank(messages,policy,k):
    ids=range(len(messages))
    if policy=='FIFO':
        return list(ids[:k])
    if policy=='Denial first':
        return sorted(ids,key=lambda i:'Directory index forbidden by rule:' not in messages[i])[:k]
    check(policy in ('Family','Exact'))
    groups=defaultdict(deque)
    for i,m in enumerate(messages):
        groups[family(m) if policy=='Family' else m].append(i)
    q=deque(groups.values())
    out=[]
    while q and len(out)<k:
        g=q.popleft()
        out.append(g.popleft())
        if g:
            q.append(g)
    return out
def batches(rows,offset=0):
    seq=rows[offset:]+rows[:offset]
    return [([m for m,_ in seq[i:i+50]],[y for _,y in seq[i:i+50]]) for i in range(0,len(seq),50)]
def score(bs,p,k):
    total=Counter()
    chosen=Counter()
    hits=[]
    for msgs,labels in bs:
        ids=rank(msgs,p,math.ceil(len(msgs)*k/50))
        check(len(set(ids))==len(ids)==math.ceil(len(msgs)*k/50))
        total.update(labels)
        chosen.update(labels[i] for i in ids)
        hits.append(sum(labels[i] not in ('other','routine') for i in ids))
    tp=sum(hits)
    fp=chosen.total()-tp
    neg=total['other']+total['routine']
    pos=total.total()-neg
    return dict(tp=tp,fp=fp,fn=pos-tp,tn=neg-fp,recall=tp/pos,precision=tp/(tp+fp),
                fpr=fp/neg,evasion_rate=(pos-tp)/pos),hits,dict(chosen),dict(total)
def quant(a,q):
    return sorted(a)[math.ceil(q*len(a))-1]
def latency(bs):
    rng=random.Random(819)
    timings={p:[] for p in POLICIES}
    for rep in range(32):
        for msgs,_ in bs:
            for p in rng.sample(POLICIES,len(POLICIES)):
                k=math.ceil(len(msgs)/10)
                start=time.perf_counter_ns()
                result=rank(msgs,p,k)
                elapsed=time.perf_counter_ns()-start
                if rep:
                    timings[p].append(elapsed)
    return {p:dict(p95_ns=quant(v,.95),p99_ns=quant(v,.99),samples=len(v)) for p,v in timings.items()}
def main():
    real=primary()
    sim,sha=secondary()
    summary=dict(source=URL,sha256=SHA,synthetic_sha256=sha,python=platform.python_version(),
                 platform=platform.platform(),seed=20261225,datasets={})
    results=[]
    for name,rows in [('Apache',real),('Simulation',sim)]:
        bs=batches(rows)
        times=latency(bs)
        detail=summary['datasets'][name]=dict(policies={})
        for p in POLICIES:
            stats,hits,chosen,total=score(bs,p,5)
            detail['labels']=total
            detail['policies'][p]=dict(hits=hits,selected=chosen,
                offsets=[score(batches(rows,i),p,5)[0]['tp'] for i in range(50)],
                sweep=[score(bs,p,k)[0]['tp'] for k in range(1,16)])
            results.append(dict(dataset=name,policy=p,**stats,**times[p]))
        diffs=[a-b for a,b in zip(detail['policies']['Family']['hits'],detail['policies']['FIFO']['hits'])]
        rng=random.Random(925)
        draws=[sum(rng.choices(diffs,k=len(diffs))) for _ in range(2000)]
        detail['family_minus_fifo_batch_bootstrap_hits']=[quant(draws,q) for q in (.025,.975)]
    summary['results']=results
    Path('summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with open('results.csv','w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
if __name__=='__main__':
    main()
