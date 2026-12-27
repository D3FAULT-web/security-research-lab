"""Create inert gateway events using numeric resampling, without mail bodies."""
import gzip
import csv
import hashlib
import json
import math
import random
from pathlib import Path

SEED = 271226
DIGEST = 'b1ef93de71f97714d3d7d4f58fc9f718da7bbc8ac8a150eff2778616a8097b12'


def parse(row):
    if len(row) != 58 or row[-1] not in ('0', '1'):
        raise ValueError('Expected 57 features and a binary label')
    x = tuple(map(float, row[:-1]))
    if not all(math.isfinite(v) and v >= 0 for v in x) or max(x[:54]) > 100:
        raise ValueError('Invalid frequency or run length')
    if not all(v.is_integer() for v in x[-2:]):
        raise ValueError('Noninteger run count')
    return x, int(row[-1])


def split():
    path = Path('spambase.data.gz')
    if hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest() != DIGEST:
        raise ValueError('Source changed')
    train, test = [], []
    with gzip.open(path, 'rt') as f:
        for row in csv.reader(f):
            x, y = parse(row)
            key = hashlib.sha256(repr(x[:54]).encode()).digest()
            (test if key[0] < 64 else train).append((x[:54], y))
    if len(train) + len(test) != 4601 or any({y for _, y in s} != {0, 1} for s in [train, test]):
        raise ValueError('Unexpected class support')
    return train, test


def generate():
    rng = random.Random(SEED)
    source = split()[0]
    pools = [[x for x, y in source if y == c] for c in (0, 1)]
    t = 0
    with open('events.jsonl', 'w') as f:
        for i in range(30000):
            t += 1 + int(rng.expovariate(1/120))
            y = int(rng.random() < (0.25 if i % 3000 < 300 else 0.03))
            tier = rng.choice([1, 2, 3]) if y else 0
            scale = [1, 1, .65, .35][tier]
            x = [min(100, round(v*scale*max(.5, rng.gauss(1, .08)), 4))
                 for v in rng.choice(pools[y])]
            print(json.dumps(dict(id=i, elapsed_ms=t, tier=tier, spam=y, freq=x)), file=f)


if __name__ == '__main__':
    generate()
