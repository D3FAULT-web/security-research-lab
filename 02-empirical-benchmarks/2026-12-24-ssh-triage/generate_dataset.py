"""Offline SSH telemetry simulator. No network actions."""
import random
import json
from pathlib import Path

SEED = 20261224
OUTPUT = Path("synthetic.jsonl")


def generate():
    rng = random.Random(SEED)
    sizes = [2, 3, 3, 4] * 2500
    rng.shuffle(sizes)
    events = []
    for i, size in enumerate(sizes):
        tier = rng.choices(["routine", "single", "burst", "partial"],
                           weights=[94, 2, 2, 2])[0]
        host = f"edge-{rng.randrange(16):02d}"
        source = f"192.0.2.{rng.randint(1, 254)}"
        user = rng.choice(["ops", "backup", "deploy", "monitor", "guest"])
        fail = f"authentication failure; logname= uid=0 euid=0 tty=NODEVssh ruser= rhost={source} user={user}"
        unknown = "check pass; user unknown"
        opened = f"session opened for user {user} by (uid=0)"
        closed = f"session closed for user {user}"
        start = f"connection from {source}"
        end = "connection closed"
        if tier == "routine":
            seq = rng.choices([[opened, closed], [fail, opened], [unknown, end]],
                              weights=[94, 4, 2])[0]
        elif tier == "single":
            seq = [unknown, fail]
        elif tier == "burst":
            seq = [fail] * size
        else:
            seq = [unknown, rng.choice([fail, end])]
        if len(seq) < size and rng.random() < .65:
            seq.insert(0, start)
        while len(seq) < size:
            seq.append(end if seq[-1] != opened else closed)
        # Keep each synthetic process inside one minute, with second-level ties.
        t = (i // 100) * 60 + rng.randrange(45)
        for message in seq:
            t += min(3, max(0, round(rng.gauss(.65, .65))))
            events.append(dict(second=t, host=host, pid=i+1000,
                               component="sshd(pam_unix)", message=message, tier=tier))
    events.sort(key=lambda e: e["second"])
    with OUTPUT.open("w", encoding="utf8", newline="\n") as out:
        for event in events:
            print(json.dumps(event, sort_keys=True), file=out)
    print(f"Wrote {len(events):,} events to {OUTPUT}")


if __name__ == "__main__":
    generate()
