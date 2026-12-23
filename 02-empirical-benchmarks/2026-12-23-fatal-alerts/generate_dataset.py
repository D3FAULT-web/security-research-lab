"""Generate inert JSON service telemetry with a late vocabulary shift."""
import json
import random
from pathlib import Path

SEED = 231226
N = 40000

def generate():
    rng = random.Random(SEED)
    with Path("service.jsonl").open("w") as out:
        for i in range(N):
            tier = rng.choices(range(4), [940, 30, 20, 10])[0]
            severity = "FATAL" if rng.random() < [.095, .99, .86, .62][tier] else rng.choice(["INFO", "WARNING"])
            component = rng.choice(["queue", "cache", "gateway", "storage"])
            message = rng.choice([
                ["request completed", "worker restart recovered", "timeout retry succeeded", "replica sync completed"],
                ["worker restart exhausted", "timeout retry exhausted"],
                ["replica sync delayed", "worker restart stalled", "timeout retry succeeded"],
                ["request completed", "replica sync delayed", "worker restart recovered"]
            ][tier])
            if i >= 26000 and rng.random() < .32:
                message = message.replace("worker restart", "process recycle").replace("completed","finished").replace("timeout retry","deadline replay")
            size = max(32, round(rng.gauss([300, 600, 1100, 2100][tier], 140)))
            row = dict(seq=i, timestamp_ms=1767225600000+i*100, component=component,
                       level=severity, content=f"{message} job={rng.randrange(100000)} bytes={size}",
                       duration_ms=max(1, round(rng.gauss(45+12*tier,15))),
                       payload="x"*size, tier=tier, alert=int(tier>0))
            print(json.dumps(row, separators=(",",":")), file=out)
    print(f"Wrote {N} service events with seed {SEED}.")

if __name__ == "__main__":
    generate()
