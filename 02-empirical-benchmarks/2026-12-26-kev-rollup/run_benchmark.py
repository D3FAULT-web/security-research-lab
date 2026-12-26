"""Audit finding-level flag preservation after ticket aggregation."""
import csv
import hashlib
import json
import math
import platform
import re
import sys
from datetime import date
from pathlib import Path
from time import perf_counter_ns

FIELDS = "cveID vendorProject product dateAdded knownRansomwareCampaignUse".split()
SOURCE = "ec537d5d88fca959982a3e1bd4fbedaf0fff76d3"
MODES = ["First", "Last", "Any", "Split"]
WINDOWS = [1, 7, 30, 90, 365]


def catalog(path):
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(FIELDS) <= set(reader.fieldnames or []):
            raise ValueError("Missing KEV columns")
        for row in reader:
            key, vendor, product, day, status = [row[k] for k in FIELDS]
            if (not re.fullmatch(r"CVE-\d{4}-\d{4,}", key) or key in seen
                    or not vendor.strip() or not product.strip() or status not in ("Known", "Unknown")):
                raise ValueError("Invalid KEV row")
            seen.add(key)
            yield (date.fromisoformat(day)-date(1970,1,1)).days, key, (vendor, product), status == "Known"


def project(path):
    raw = Path(path).read_bytes()
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() != SOURCE:
        raise ValueError("Wrong source revision")
    list(catalog(path))
    with open(path, newline="") as src, open("kev.csv","w",newline="") as dst:
        w = csv.DictWriter(dst, FIELDS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(csv.DictReader(src))


def synthetic():
    with open("events.jsonl") as f:
        for i, line in enumerate(f):
            r = json.loads(line)
            if (r["id"] != i or r["second"] != 30*i or type(r["flag"]) is not bool
                    or r["flag"] != (r["evidence"] in ("correlated","confirmed"))):
                raise ValueError("Invalid endpoint observation")
            yield r["second"]//86400, i, r["host"], r["flag"]


def replay(rows, days, mode, timed):
    tickets, keys, samples = {}, [], []
    for day, _, entity, flag in rows:
        if timed:
            start = perf_counter_ns()
        key = (entity, day//days, flag if mode == "Split" else None)
        if mode == "Any":
            tickets[key] = tickets.get(key, False) or flag
        elif mode == "Last":
            tickets[key] = flag
        else:
            tickets.setdefault(key, flag)
        if timed:
            samples.append(perf_counter_ns()-start)
        keys.append(key)
    counts = [0]*4
    for row, key in zip(rows, keys):
        counts[2*row[-1]+tickets[key]] += 1
    return len(tickets), counts, samples


def measure(name, rows, days, mode):
    n, (tn, fp, fn, tp), _ = replay(rows, days, mode, False)
    times = sorted(t for _ in range(7) for t in replay(rows,days,mode,True)[2])
    def q(p):
        return times[math.ceil(p*len(times))-1]
    return dict(dataset=name, days=days, policy=mode, records=len(rows), tickets=n,
                tp=tp, fp=fp, tn=tn, fn=fn, recall=tp/(tp+fn), precision=tp/(tp+fp),
                fpr=fp/(fp+tn), evasion_rate=fn/(tp+fn), p95_ns=q(.95), p99_ns=q(.99))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        project(sys.argv[1])
    data = {"KEV": sorted(catalog("kev.csv")), "Endpoint": list(synthetic())}
    results = [measure(name, rows, d, mode) for name,rows in data.items()
               for d in WINDOWS for mode in MODES]
    with open("results.csv","w",newline="") as out:
        w = csv.DictWriter(out, results[0], lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    hashes = {p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ("kev.csv","events.jsonl")}
    Path("summary.json").write_text(json.dumps(dict(source_blob=SOURCE, sha256=hashes,
        python=platform.python_version(), machine=platform.machine(), repeats=7, results=results),indent=2)+"\n")
    print("Completed", len(results), "comparisons")
