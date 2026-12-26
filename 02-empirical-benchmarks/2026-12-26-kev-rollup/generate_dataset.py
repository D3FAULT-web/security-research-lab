"""Generate inert endpoint observations with bursty activity."""
import json
import random


def events():
    rng = random.Random(20261226)
    for i in range(30000):
        if i % 10 == 0:
            host = int(200 * rng.random() ** 2)
            campaign = rng.random() < .14
        tier = rng.choices([0, 1, 2, 3], [60, 22, 12, 6] if campaign else [998, 2, 0, 0])[0]
        yield dict(id=i, second=i*30, host=f"node-{host:03}", event_id=rng.choice([1,3,11]),
                   bytes=max(0, round(rng.gauss(2048, 480))) + tier*256,
                   evidence=["routine", "suspicious", "correlated", "confirmed"][tier],
                   flag=tier >= 2)


if __name__ == "__main__":
    with open("events.jsonl", "w") as out:
        for row in events():
            print(json.dumps(row, sort_keys=True), file=out)
