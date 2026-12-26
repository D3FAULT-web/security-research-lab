"""Exhaust all day offsets for fixed 30-day KEV batches."""
from run_benchmark import catalog, replay, MODES
import csv

rows = sorted(catalog("kev.csv"))
with open("offsets.csv", "w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["offset","policy","tickets","fn","fp","tn","tp"])
    for offset in range(30):
        shifted = [(d-offset,k,e,y) for d,k,e,y in rows]
        for mode in MODES:
            n,(tn,fp,fn,tp),_ = replay(shifted,30,mode,False)
            out.writerow([offset,mode,n,fn,fp,tn,tp])
