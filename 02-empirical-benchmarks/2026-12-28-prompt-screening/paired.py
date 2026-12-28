"""Two-sided exact McNemar test and prevalence-only sensitivity check."""
import json
from math import comb
from pathlib import Path

d = json.loads(Path("summary.json").read_text())
p = d["positive_pairs"]["Held-out"]
n = p["01"] + p["10"]
tail = sum(comb(n, i) for i in range(min(p["01"], p["10"]) + 1))
print("Exact paired p", min(1, 2 * tail / 2**n))
prior = 1 - d["tiers"]["0"] / sum(d["tiers"].values())
for r in d["results"][:2]:
    tp = prior * r["recall"]
    print(r["model"], "projected precision", tp / (tp + (1 - prior) * r["fpr"]))
