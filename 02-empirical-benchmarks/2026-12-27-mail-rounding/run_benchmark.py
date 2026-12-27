"""Paired offline gateway replay. Times include representation and inference."""
import csv
import json
import math
import platform
import random
from collections import defaultdict
from time import perf_counter_ns
from generate_dataset import split, SEED


def presence(x):
    return tuple(v > 0 for v in x)


def rounded(x):
    return tuple(math.floor(v + .5) > 0 for v in x)


def bitmap(x):
    bits = sum(1 << i for i, v in enumerate(x) if v > 0)
    return tuple(bool(bits & (1 << i)) for i in range(54))


def fit(train, encode):
    groups = [[encode(x) for x, y in train if y == c] for c in (0, 1)]
    n, p = map(len, groups)
    offset = math.log(p/n)
    weights = []
    for a, b in zip(*[zip(*g) for g in groups]):
        u, v = (sum(a)+1)/(n+2), (sum(b)+1)/(p+2)
        offset += math.log((1-v)/(1-u))
        weights.append(math.log(v*(1-u)/(u*(1-v))))
    return offset, weights


def predict(x, encode, model):
    offset, weights = model
    return int(offset + sum(w for w, on in zip(weights, encode(x)) if on) >= 0)


def quantile(values, p):
    return sorted(values)[math.ceil(len(values)*p)-1]


def evaluate(name, rows, models):
    out, predictions = [], {}
    labels = [y for _, y in rows]
    for mode, (encode, model) in models.items():
        for x, _ in rows[:100]:
            predict(x, encode, model)
        times = []
        for _ in range(3):
            pred = []
            for x, _ in rows:
                start = perf_counter_ns()
                z = predict(x, encode, model)
                times.append(perf_counter_ns()-start)
                pred.append(z)
            if mode in predictions and predictions[mode] != pred:
                raise ValueError('Unstable replay')
            predictions[mode] = pred
        tp = sum(y*z for y, z in zip(labels, pred))
        fp = sum(pred)-tp
        fn = sum(labels)-tp
        tn = len(rows)-tp-fp-fn
        out.append(dict(dataset=name, mode=mode, tp=tp, fp=fp, tn=tn, fn=fn,
                        recall=tp/(tp+fn), precision=tp/(tp+fp), fpr=fp/(tn+fp),
                        evasion_rate=fn/(fn+tp), p95_us=quantile(times,.95)/1000,
                        p99_us=quantile(times,.99)/1000,
                        flips=sum(a != b for a,b in zip(predictions['Native'],pred))))
    if predictions['Native'] != predictions['Bitmap']:
        raise ValueError('Presence invariant failed')
    return out, predictions


def interval(rows, preds):
    groups = defaultdict(list)
    for (x,y), a,b in zip(rows,preds['Native'],preds['Rounded']):
        if y:
            groups[x].append(b-a)
    samples = list(map(lambda v: (sum(v),len(v)), groups.values()))
    rng = random.Random(SEED)
    draws = []
    for _ in range(5000):
        d,n = zip(*rng.choices(samples,k=len(samples)))
        draws.append(sum(d)/sum(n))
    return [quantile(draws,q) for q in (.025,.975)]


def main():
    train, test = split()
    base = fit(train,presence)
    models = dict(Native=(presence,base), Rounded=(rounded,base),
                  Refit=(rounded,fit(train,rounded)), Bitmap=(bitmap,base))
    real, p = evaluate('Holdout',test,models)
    with open('events.jsonl') as f:
        events = [json.loads(line) for line in f]
    if len(events)!=30000 or not all(e['id']==i and len(e['freq'])==54 and
            all(0<=v<=100 for v in e['freq']) and e['tier'] in range(4)
            and e['spam']==int(e['tier']>0) for i,e in enumerate(events)):
        raise ValueError('Invalid replay')
    synth, s = evaluate('Synthetic',[(e['freq'],e['spam']) for e in events],models)
    tiers = {t:{m:sum(z for e,z in zip(events,s[m]) if e['tier']==t) for m in models}
             for t in range(4)}
    for t in tiers:
        tiers[t]['count'] = sum(e['tier']==t for e in events)
    with open('results.csv','w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=real[0])
        w.writeheader()
        w.writerows(real+synth)
    with open('summary.json','w') as f:
        json.dump(dict(python=platform.python_version(), system=platform.system(),
                       train=len(train), holdout=len(test), seed=SEED, passes=3,
                       rounded_minus_native_recall_ci95=interval(test,p),
                       synthetic_flags_by_tier=tiers, results=real+synth), f,indent=2)


if __name__ == '__main__':
    main()
