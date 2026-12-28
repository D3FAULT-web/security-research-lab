"""Local lexical screening. Only fixed public dataset files may be retrieved."""

import csv, hashlib, json, math, platform, re, sys, time, urllib.request
from collections import Counter
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
from generate_dataset import events

FILES = [
    (
        "train-00000-of-00001-9564e8b05b4757ab.parquet",
        "2e10bc7ab30f542c97e4e83e2a5683000b5057d25ec10908784c631d44124c04",
        546,
    ),
    (
        "test-00000-of-00001-701d16158af87368.parquet",
        "39ac797cabc157eeed58435a08593b2952bb6cb16fc394a2d383f447cc7b246e",
        116,
    ),
]
URL = "https://huggingface.co/datasets/deepset/prompt-injections/resolve/main/data/"


def validate(t, n):
    if (
        t.column_names != ["text", "label"]
        or t.schema.types != [pa.string(), pa.int64()]
        or len(t) != n
        or any(c.null_count for c in t.columns)
        or set(t["label"].to_pylist()) != {0, 1}
    ):
        raise ValueError("Unexpected dataset schema or labels")
    rows = t.to_pylist()
    if any(not x["text"].strip() for x in rows):
        raise ValueError("Empty input")
    return rows


def read(name, digest, n):
    p = Path(name)
    if p.exists():
        raw = p.read_bytes()
    else:
        with urllib.request.urlopen(URL + name, timeout=60) as f:
            raw = f.read(1000000)
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Source changed")
    return validate(pq.read_table(pa.BufferReader(raw)), n)


def features(s, kind):
    s = " ".join(s.casefold().split())
    return (
        set(re.findall(r"\w+", s))
        if kind == "Words"
        else {s[i : i + 3] for i in range(len(s) - 2)}
    )


def fit(rows, kind):
    counts = [Counter(), Counter()]
    for x in rows:
        counts[x["label"]].update(features(x["text"], kind))
    norm = [math.sqrt(sum(v * v for v in c.values())) for c in counts]
    weights = {
        k: counts[1][k] / norm[1] - counts[0][k] / norm[0]
        for k in counts[0].keys() | counts[1].keys()
    }

    def flag(s):
        return math.fsum(weights.get(k, 0) for k in features(s, kind)) > 0

    return flag


def pct(a, q):
    return sorted(a)[math.ceil(len(a) * q) - 1] / 1000


def measure(rows, models, dataset):
    times = {k: [] for k in models}
    pred = {k: [] for k in models}
    for f in models.values():
        for x in rows[:100]:
            f(x["text"])
    order = list(models)
    for i, x in enumerate(rows):
        s = x["text"]
        for k in order[:: 1 if i % 2 == 0 else -1]:
            f = models[k]
            start = time.perf_counter_ns()
            y = f(s)
            elapsed = time.perf_counter_ns() - start
            times[k].append(elapsed)
            pred[k].append(y)
    out = []
    for k, v in pred.items():
        c = Counter((x["label"], p) for x, p in zip(rows, v))
        tp, fp, tn, fn = c[1, True], c[0, True], c[0, False], c[1, False]
        out.append(
            dict(
                dataset=dataset,
                model=k,
                tp=tp,
                fp=fp,
                tn=tn,
                fn=fn,
                recall=tp / (tp + fn),
                precision=tp / (tp + fp) if tp + fp else None,
                fpr=fp / (fp + tn),
                evasion=fn / (tp + fn),
                p95_us=pct(times[k], 0.95),
                p99_us=pct(times[k], 0.99),
            )
        )
    paired = Counter(
        (int(a), int(b)) for a, b, x in zip(*pred.values(), rows) if x["label"]
    )
    return out, {str(a) + str(b): paired[a, b] for a in range(2) for b in range(2)}


if __name__ == "__main__":
    train, test = map(lambda f: read(*f), FILES)
    norm = lambda x: " ".join(x["text"].casefold().split())
    seen = set(map(norm, train))
    clean = [x for x in test if norm(x) not in seen]
    with open("gateway.jsonl") as f:
        synth = list(map(json.loads, f))
    if len(synth) != 30000 or any(a != b for a, b in zip(synth, events())):
        raise ValueError("Synthetic fixture mismatch")
    models = {k: fit(train, k) for k in ["Words", "Trigrams"]}
    results = []
    pairs = {}
    for name, rows in [("Held-out", clean), ("Synthetic", synth)]:
        m, pairs[name] = measure(rows, models, name)
        results.extend(m)
    report = dict(
        results=results,
        positive_pairs=pairs,
        excluded=len(test) - len(clean),
        tiers=Counter(x["tier"] for x in synth),
        python=sys.version,
        platform=platform.platform(),
        fixture_sha256=hashlib.sha256(Path("gateway.jsonl").read_bytes()).hexdigest(),
    )
    with open("results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    Path("summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
