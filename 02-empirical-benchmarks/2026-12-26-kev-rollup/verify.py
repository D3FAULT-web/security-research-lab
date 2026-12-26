"""Cross-check the streaming implementation against grouped counts."""
import csv
import json
from collections import defaultdict
from pathlib import Path
from PIL import Image
from run_benchmark import catalog, synthetic, WINDOWS, MODES

summary = json.loads(Path("summary.json").read_text())
assert summary["sha256"] == {
    "kev.csv":"23b80cf8c8185aa4b8ac63e2d97a19318253d529644ab632e7f575d15366d64d",
    "events.jsonl":"aa5c94d46fa3e00da8569a9866fd90ae14ccb69201ed751045ceecdd089f4b94"}
data = {"KEV":sorted(catalog("kev.csv")), "Endpoint":list(synthetic())}
assert [len(v) for v in data.values()] == [1867,30000]


def check(row, records, days, offset):
    groups = defaultdict(list)
    for day, _, entity, bit in records:
        groups[entity,(day-offset)//days].append(bit)
    tp = fp = fn = tn = tickets = 0
    for bits in groups.values():
        pos, neg = sum(bits), len(bits)-sum(bits)
        policy = row["policy"]
        tickets += 1
        if policy == "Split":
            tickets += int(bool(pos and neg))
            tp += pos
            tn += neg
        elif {"First":bits[0],"Last":bits[-1],"Any":any(bits)}[policy]:
            tp += pos
            fp += neg
        else:
            fn += pos
            tn += neg
    assert [int(row[k]) for k in ("tp","fp","fn","tn","tickets")] == [tp,fp,fn,tn,tickets]
    if "recall" in row:
        assert row["records"] == len(records)
        assert [row[k] for k in ("recall","precision","fpr","evasion_rate")] == [
            tp/(tp+fn),tp/(tp+fp),fp/(fp+tn),fn/(tp+fn)]
        assert row["p99_ns"] >= row["p95_ns"] > 0


rows = list(csv.DictReader(open("results.csv")))
assert len(rows) == len(summary["results"]) == 40
for a,b in zip(rows,summary["results"]):
    assert a == {k:str(v) for k,v in b.items()}
    check(b,data[b["dataset"]],b["days"],0)
assert {(r["dataset"],int(r["days"]),r["policy"]) for r in rows} == {
    (n,d,m) for n in data for d in WINDOWS for m in MODES}
offsets = list(csv.DictReader(open("offsets.csv")))
assert [(int(r["offset"]),r["policy"]) for r in offsets] == [(i,m) for i in range(30) for m in MODES]
for r in offsets:
    check(r,data["KEV"],30,int(r["offset"]))
for name,size,n in [("cover_article.png",(1600,900),1),("benchmark_chart.png",(1500,870),1),
                    ("detection_anim.gif",(1000,540),30)]:
    with Image.open(name) as im:
        assert im.size == size and im.n_frames == n
        for i in range(n):
            im.seek(i)
            im.load()
            assert im.convert("L").getextrema()[1] > 200
print("PASS: 40 comparisons, 120 offset checks, two fixtures and three visuals")
