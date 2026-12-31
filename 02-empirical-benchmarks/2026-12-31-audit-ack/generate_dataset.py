"""Deterministic generated inputs, never production telemetry."""
from random import Random

def records(n, size, producers=1):
    rng = Random(12732)
    output = []
    while len(output) < n:
        for p in rng.sample(range(producers), producers):
            output.append(f'{len(output):06} source={p} event=access'.encode().ljust(size-1) + b'\n')
    return output[:n]

def design():
    rng = Random(12731)
    for block in range(24):
        cells = [(r,m) for r in (500,16000) for m in ('single','full','deadline')]
        rng.shuffle(cells)
        for order,(rate,mode) in enumerate(cells):
            yield block,order,rate,mode

if __name__ == '__main__':
    for row in design():
        print(*row)
