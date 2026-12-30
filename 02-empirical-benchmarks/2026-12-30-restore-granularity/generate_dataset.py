from random import Random
SEED=301226

def synthetic(n,noise):
    rng=Random(SEED+n)
    k=round(512*noise/100)
    return [b'Z'*(512-k)+rng.randbytes(k) for _ in range(n)]

def starts(n,noise):
    rng=Random(SEED+n*100+noise)
    for _ in range(2500):
        yield [rng.random() for _ in range(4)]
