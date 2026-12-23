"""Cross-check reported counts against each decision and inspect output files."""
import csv,json
from PIL import Image
from pathlib import Path

report=json.loads(Path("summary.json").read_text())
with open("predictions.csv") as f:
    rows=list(csv.DictReader(f))
with open("results.csv") as f:
    table=list(csv.DictReader(f))
assert len(report["results"])==len(table)==6
for r,line in zip(report["results"],table):
    assert all(str(v)==line[k] for k,v in r.items())
    sample=[a for a in rows if a["dataset"]==r["dataset"]]
    assert len(sample)==r["test"]
    for key,t,p in [("tp","1","1"),("fp","0","1"),("tn","0","0"),("fn","1","0")]:
        assert sum(a["truth"]==t and a[r["policy"]]==p for a in sample)==r[key]
    assert abs(r["recall"]+r["evasion_rate"]-1)<1e-10
    assert r["p99_us"]>=r["p95_us"]>0
for path,size,n in [("cover_article.png",(1600,900),1),("benchmark_chart.png",(1600,920),1),("detection_anim.gif",(960,510),41)]:
    with Image.open(path) as im:
        assert im.size==size and im.n_frames==n
        for i in range(n):
            im.seek(i)
            im.load()
print("Verified all six comparisons and decoded every frame.")
