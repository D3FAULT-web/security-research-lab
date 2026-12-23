"""Run three independent policies on the same chronological holdouts."""
import csv, hashlib, json, math, platform, random, re, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from time import perf_counter_ns
from urllib.request import urlopen
from generate_dataset import N, SEED

URL = "https://raw.githubusercontent.com/logpai/loghub/master/BGL/BGL_2k.log_structured.csv"
SHA = "3fe74103c0b02a28514534e2a47257a3f770135ca61afd425bbd3b9d6a31fe26"
ROUNDS = 10

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def primary():
    p = Path("BGL.csv")
    if not p.exists():
        data = urlopen(URL, timeout=45).read()
        if hashlib.sha256(data).hexdigest()!=SHA:
            raise ValueError("Upstream data changed. Review before updating the digest.")
        p.write_bytes(data)
    with p.open(newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != "LineId Label Timestamp Date Node Time NodeRepeat Type Component Level Content EventId EventTemplate".split():
            raise ValueError("Unexpected BGL columns")
        rows = []
        for i,r in enumerate(reader,1):
            if None in r or not all(r[k] for k in "Time Label Level Content Component".split()) or int(r["LineId"])!=i:
                raise ValueError(f"Invalid BGL row {i}")
            t = datetime.strptime(r["Time"], "%Y-%m-%d-%H.%M.%S.%f")
            rows.append((t,(r["Level"],r["Component"],r["Content"]),int(r["Label"]!="-"),r["Label"]))
    if len(rows)!=2000 or digest(p)!=SHA:
        raise ValueError("BGL snapshot mismatch")
    return [r[1:] for r in sorted(rows,key=lambda r:r[0])]

def secondary():
    rows=[]
    with open("service.jsonl") as f:
        for i,line in enumerate(f):
            r=json.loads(line)
            if r["seq"]!=i or r["tier"] not in range(4) or r["alert"]!=int(r["tier"]>0) or not all(isinstance(r[k],str) and r[k] for k in ("level","component","content","payload")):
                raise ValueError(f"Invalid service row {i}")
            rows.append(((r["level"],r["component"],r["content"]),r["alert"],str(r["tier"])))
    if len(rows)!=N:
        raise ValueError("Incomplete service stream")
    return rows

def tokens(x):
    return [x[1]]+re.findall("[a-z]+",x[2].lower())

def fit(train):
    counts=[Counter(),Counter()]
    sizes=[0,0]
    for x,y,_ in train:
        if x[0]=="FATAL":
            counts[y].update(tokens(x))
            sizes[y]+=1
    vocab=set(counts[0])|set(counts[1])
    prior=math.log(sizes[1]/sizes[0])
    def prob(k,w):
        return (counts[k][w]+1)/(counts[k].total()+len(vocab))
    weights={w:math.log(prob(1,w)/prob(0,w)) for w in vocab}
    normal=Counter(tuple(tokens(x)) for x,y,_ in train if x[0]=="FATAL" and not y)
    alerts={tuple(tokens(x)) for x,y,_ in train if y and x[0]=="FATAL"}
    veto={s for s,n in normal.items() if n>=3 and s not in alerts}
    return {"Fatal":lambda x:x[0]=="FATAL",
            "Veto":lambda x:x[0]=="FATAL" and tuple(tokens(x)) not in veto,
            "Bayes":lambda x:x[0]=="FATAL" and prior+sum(weights.get(w,0) for w in tokens(x))>=0}

def metrics(y,p):
    tp=sum(a*b for a,b in zip(y,p))
    fp=sum(p)-tp
    fn=sum(y)-tp
    tn=len(y)-sum(y)-fp
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,recall=tp/sum(y),precision=tp/sum(p) if sum(p) else None,
                fpr=fp/(fp+tn),evasion_rate=fn/sum(y))

def quant(v,q):
    return sorted(v)[math.ceil(len(v)*q)-1]

def evaluate(name,rows,writer):
    cut=len(rows)*3//5
    policies=fit(rows[:cut])
    xs,y,groups=zip(*rows[cut:])
    pred={k:[int(f(x)) for x in xs] for k,f in policies.items()}
    for i,truth in enumerate(y):
        writer.writerow([name,cut+i+1,groups[i],truth,*[p[i] for p in pred.values()]])
    timing={k:[] for k in policies}
    for j in range(ROUNDS):
        keys=list(policies)
        for k in keys[j%3:]+keys[:j%3]:
            f=policies[k]
            batch=[]
            for x in xs:
                start=perf_counter_ns()
                f(x)
                batch.append(perf_counter_ns()-start)
            timing[k].append(batch)
    result=[]
    for k,p in pred.items():
        all_ns=sum(timing[k],[])
        result.append(dict(dataset=name,policy=k,train=cut,test=len(y),**metrics(y,p),
                           p95_us=quant(all_ns,.95)/1000,p99_us=quant(all_ns,.99)/1000))
    # Resample the same contiguous blocks for every policy.
    rng=random.Random(SEED)
    b=len(y)//40
    blocks=[(sum(y[i:i+b]),*[sum(p[i:i+b]) for p in pred.values()]) for i in range(0,len(y),b)]
    draws=[]
    for _ in range(2000):
        n,a,v,c=map(sum,zip(*rng.choices(blocks,k=40)))
        if n:
            draws.append((a-v,a-c))
    detail=dict(block_size=b,valid_draws=len(draws),flags_removed_vs_fatal={},
                p99_by_pass_us={k:[quant(t,.99)/1000 for t in batches] for k,batches in timing.items()},
                strata={})
    for j,k in enumerate(["Veto","Bayes"]):
        detail["flags_removed_vs_fatal"][k]=[quant([d[j] for d in draws],q) for q in (.025,.975)]
    for g in sorted(set(groups)):
        idx=[i for i,a in enumerate(groups) if a==g]
        detail["strata"][g]=dict(rows=len(idx),flagged={k:sum(p[i] for i in idx) for k,p in pred.items()})
    return result,detail

if __name__=="__main__":
    output=dict(source=URL,sha256=SHA,python=sys.version,platform=platform.platform(),seed=SEED,
                rounds=ROUNDS,service_sha256=digest(Path("service.jsonl")),results=[],details={})
    with open("predictions.csv","w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["dataset","rank","group","truth","Fatal","Veto","Bayes"])
        for name,rows in [("BGL",primary()),("Service",secondary())]:
            results,detail=evaluate(name,rows,w)
            output["results"].extend(results)
            output["details"][name]=detail
    with open("results.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(output["results"][0]))
        w.writeheader()
        w.writerows(output["results"])
    Path("summary.json").write_text(json.dumps(output,indent=2)+"\n")
    print(Path("results.csv").read_text())
