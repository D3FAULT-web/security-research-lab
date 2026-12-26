"""Reproducible simulation of context costs for tool discovery. No network service."""
import csv
import json
import platform
import random
import statistics as st
import sys
from functools import lru_cache
from pathlib import Path
from time import perf_counter_ns

import tiktoken

ENC = tiktoken.get_encoding("o200k_base")
MODES = ("fresh", "ttl", "epoch", "lag3")
SIZES = (1, 4, 16, 64)
SEARCH = {"name":"find_tool", "description":"Fetch eligible schemas by group or exact key.",
          "inputSchema":{"type":"object","properties":{"q":{"type":"string"}},"required":["q"]}}


@lru_cache(None)
def tokens(text):
    return len(ENC.encode_ordinary(text))


def cost(msg):
    return tokens(json.dumps(msg, sort_keys=True, separators=(",", ":")))


def epoch(t):
    return int(t >= 12) + int(t >= 24) + int(t >= 36)


def version(t):
    return 1 + int(t >= 18) + int(t >= 34)


def permitted(i, t):
    return i != 0 or epoch(t) % 2 == 0


def definition(tenant, i, v):
    return {"name": f"invoice_{i}", "description": f"Read invoice status for {tenant} queue {i}. Revision {v}.",
            "inputSchema": {"type": "object", "properties": {
                "invoice_id": {"type": "string"}, f"region_v{v}": {"type":"string"}},
                "required":["invoice_id"], "additionalProperties":False}}


def workload(n, seed):
    rng = random.Random(seed)
    for t in range(48):
        for tenant in ("amber", "blue"):
            # Stress revocation and schema transitions, randomize other lookups.
            i = 0 if t % 12 in (0, 1, 10, 11) else rng.randrange(n)
            group = t % 4 == 2 or (n >= 4 and t % 8 == 3)
            yield t, tenant, i, group


class Discovery:
    def __init__(self, n, mode):
        self.n, self.mode, self.cache = n, mode, {}

    def fetch(self, t, tenant, query):
        # All cache variants query current truth on a miss. Only the cache key
        # sees delayed version metadata in the experimental failure control.
        meta = max(0, t - 3) if self.mode == "lag3" else t
        key = tenant, query
        if self.mode in ("epoch", "lag3"):
            key += (epoch(meta), version(meta))
        if self.mode != "fresh" and key in self.cache:
            stamp, items = self.cache[key]
            if t - stamp < 10:
                return items, 1
        ids = [i for i in range(self.n) if permitted(i,t)]
        if query.startswith("group:"):
            ids = [i for i in ids if i // 4 == int(query[6:])][:2]
        elif query.startswith("id:"):
            ids = [i for i in ids if i == int(query[3:])]
        items = [(tenant, i, version(t), definition(tenant,i,version(t))) for i in ids]
        if self.mode != "fresh":
            self.cache[key] = t, items
        return items, 0

    def task(self, t, tenant, target, group):
        start = perf_counter_ns()
        full = self.mode == "fresh"
        queries = ["all"] if full else [f"id:{target}"]
        if group and not full:
            queries.insert(0, f"group:{target//4}")
        visible, messages = [], ([] if full else [[SEARCH]])
        hits = calls = 0
        for q in queries:
            items, hit = self.fetch(t, tenant, q)
            calls += 1
            hits += hit
            visible.extend(items)
            if not full:
                messages.append({"name":"find_tool","arguments":{"q":q}})
            messages.append([row[3] for row in items])
            if any(i == target for _,i,_,_ in items):
                break
        elapsed = perf_counter_ns() - start
        eligible = permitted(target,t)
        # Independent current-state check, no execution and no historic context.
        ok = eligible and any(a == tenant and i == target and v == version(t)
                              for a,i,v,_ in visible)
        return dict(tick=t,tenant=tenant,target=target,group=int(group),eligible=int(eligible),
                    ok=int(ok),tokens=sum(map(cost,messages)),calls=calls,hits=hits,
                    foreign=sum(a != tenant for a,_,_,_ in visible),
                    revoked=sum(not permitted(i,t) for _,i,_,_ in visible),
                    stale=sum(v != version(t) for _,_,v,_ in visible),ns=elapsed)


def run():
    rows = []
    for n in SIZES:
        for seed in range(5):
            order = list(MODES)
            random.Random(seed).shuffle(order)
            for m in order:
                lab = Discovery(n,m)
                for args in workload(n,seed):
                    rows.append(dict(size=n,seed=seed,mode=m,**lab.task(*args)))
    return rows


def summarize(rows):
    def rate(batch):
        good = sum(r["ok"] for r in batch)
        return sum(r["tokens"] for r in batch)/good if good else None
    summary = []
    for n in SIZES:
        for m in MODES:
            batch = [r for r in rows if r["size"] == n and r["mode"] == m]
            by_seed = [rate([r for r in batch if r["seed"] == seed]) for seed in range(5)]
            totals = {k:sum(r[k] for r in batch) for k in
                      ("eligible","ok","tokens","calls","hits","foreign","revoked","stale")}
            duration = sorted(r["ns"] for r in batch)
            if m == "fresh":
                base = rate(batch)
            per = rate(batch)
            cut = 100*(1-per/base) if base and per is not None else None
            passed = (cut is not None and cut >= 25 and totals["eligible"] == totals["ok"]
                      and not any(totals[k] for k in ("foreign","revoked","stale")))
            summary.append(dict(size=n,mode=m,**totals,
                                per_success=round(per,2) if per is not None else None,
                                saved_pct=round(cut,2) if cut is not None else None,
                                min_seed=round(min(by_seed),2),max_seed=round(max(by_seed),2),
                                p50_ns=st.median(duration),p95_ns=duration[455],gate=passed))
    return summary


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv)>1 else "rerun")
    out.mkdir(exist_ok=True)
    data = run()
    write_csv(out/"events.csv",data)
    write_csv(out/"summary.csv",summarize(data))
    (out/"environment.txt").write_text(f"{platform.python_version()} {platform.system()} {platform.machine()}\ntiktoken {tiktoken.__version__} o200k_base\n")
    print((out/"summary.csv").read_text())
