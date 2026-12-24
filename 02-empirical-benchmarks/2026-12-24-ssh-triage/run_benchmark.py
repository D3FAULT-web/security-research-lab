"""Paired comparison of one-record SSH triage policies."""
import csv
import json
import platform
import random
import sys
from collections import Counter
from datetime import datetime
from hashlib import sha256
from math import ceil
from pathlib import Path
from time import perf_counter_ns
from urllib.request import urlopen
from generate_dataset import OUTPUT, SEED

FILE = Path("Linux_2k.log_structured.csv")
URL = "https://raw.githubusercontent.com/logpai/loghub/master/Linux/" + FILE.name
HASH = "7c86d7b0ecb961a25f00d9475a154df97613b9974f31ce142a146caa2017c71e"
POLICIES = ["First", "Last", "Priority"]
ORDERS = ["Recorded", "Reverse ties"]
REPEATS = 21


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def real():
    if not FILE.exists():
        with urlopen(URL, timeout=45) as response:
            data = response.read()
        check(sha256(data).hexdigest() == HASH, "Upstream snapshot changed")
        FILE.write_bytes(data)
    with FILE.open(newline="", encoding="utf8") as f:
        reader = csv.DictReader(f)
        check(
              reader.fieldnames == "LineId Month Date Time Level Component PID Content EventId EventTemplate".split(),
              "Invalid Linux schema")
        rows = list(reader)
    check(len(rows) == 2000, "Unexpected sample size")
    events = []
    for i, r in enumerate(rows, 1):
        check(int(r["LineId"]) == i and r["Content"] and r["EventId"].startswith("E")
              and r["Level"] == "combo" and r["EventTemplate"], "Invalid Linux record")
        dt = datetime.strptime("2000 "+r["Month"]+" "+r["Date"]+" "+r["Time"], "%Y %b %d %H:%M:%S")
        if r["Component"] == "sshd(pam_unix)":
            t = int((dt-datetime(2000, 1, 1)).total_seconds())
            target = r["EventId"] in {"E16", "E17", "E18", "E19"}
            events.append((t, r["Level"], int(r["PID"]), r["Content"], "failure" if target else "other"))
    check(sha256(FILE.read_bytes()).hexdigest() == HASH, "Snapshot mismatch")
    return events


def synthetic():
    events = []
    with OUTPUT.open(encoding="utf8") as f:
        for line in f:
            r = json.loads(line)
            check(set(r) == set("second host pid component message tier".split())
                  and r["component"] == "sshd(pam_unix)" and type(r["pid"]) is int
                  and type(r["second"]) is int and isinstance(r["message"], str)
                  and isinstance(r["host"], str) and r["tier"] in ("routine","single","burst","partial"),
                  "Invalid simulated row")
            events.append(tuple(r[k] for k in ("second","host","pid","message","tier")))
    check(len(events) == 30000, "Unexpected synthetic size")
    return events


def prepare(events, reverse, real_data):
    truth, stream, tiers = {}, [], {}
    for _, (t, host, pid, message, tier) in sorted(enumerate(events),
            key=lambda x: (x[1][0], -x[0] if reverse else x[0])):
        key = (host, pid, t//60)
        truth[key] = truth.get(key, False) or (tier == "failure" if real_data else tier != "routine")
        if not real_data:
            check(tiers.setdefault(key, tier) == tier, "Mixed scenarios")
        stream.append((key, message))
    return stream, truth, tiers


def update(state, key, message, policy):
    hit = message.startswith("authentication failure;")
    if policy == "First":
        state.setdefault(key, hit)
    elif policy == "Last":
        state[key] = hit
    elif key not in state or hit:
        state[key] = hit


def replay(stream, policy, times=None):
    state = {}
    for key, msg in stream:
        before = perf_counter_ns()
        update(state, key, msg, policy)
        if times is not None:
            times.append(perf_counter_ns()-before)
    return state


def score(name, order, policy, state, truth, tiers, times):
    counts = Counter((v,state[k]) for k,v in truth.items())
    tp, fn, fp, tn = [counts[p] for p in [(True,True),(True,False),(False,True),(False,False)]]
    times.sort()
    def quantile(q):
        return times[ceil(q*len(times))-1]
    return dict(dataset=name, order=order, policy=policy, groups=len(truth),
                tp=tp, fn=fn, fp=fp, tn=tn, recall=tp/(tp+fn),
                precision=tp/(tp+fp) if tp+fp else None, fpr=fp/(tn+fp),
                miss_rate=fn/(fn+tp), p95_ns=quantile(.95), p99_ns=quantile(.99),
                **{s+"_hits":sum(state[k] for k,v in tiers.items() if v==s)
                   for s in ("single","burst","partial")} if tiers else {})


def main():
    rng = random.Random(SEED)
    rows, curves, meta = [], {}, {}
    for name, events in [("Linux", real()), ("Simulation", synthetic())]:
        for order in ORDERS:
            stream, truth, tiers = prepare(events, order==ORDERS[1], name=="Linux")
            meta[name] = dict(events=len(stream), groups=len(truth), positives=sum(truth.values()),
                              tiers=dict(Counter(tiers.values())))
            expected = {p:replay(stream,p) for p in POLICIES}
            times = {p:[] for p in POLICIES}
            for _ in range(REPEATS):
                for policy in rng.sample(POLICIES, len(POLICIES)):
                    check(replay(stream,policy,times[policy]) == expected[policy], "Unstable decisions")
            for p in POLICIES:
                rows.append(score(name,order,p,expected[p],truth,tiers,times[p]))
            if order == ORDERS[0]:
                keys = [k for k in truth if truth[k]]
                curves[name] = [{p:sum(expected[p][k] for k in keys[:i]) for p in POLICIES}
                                for i in range(len(keys)+1)]
    with open("results.csv","w",newline="") as out:
        writer = csv.DictWriter(out,fieldnames=list(rows[-1]))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(source=URL,sha256=HASH,synthetic_sha256=sha256(OUTPUT.read_bytes()).hexdigest(),
                   seed=SEED,replays=REPEATS,python=sys.version,platform=platform.platform(),
                   datasets=meta,results=rows,cumulative_hits=curves)
    Path("summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(meta,indent=2))


if __name__ == "__main__":
    main()
