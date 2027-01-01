"""Workload assignments are external to the policies."""
import random

# threads, creations, initial mask, repetitions
cases = {'primary1':(1,512,0o027,24),'primary8':(8,512,0o027,24),
         'rare':(8,128,0o027,8),'drift':(8,1024,0o027,8),
         'tight':(8,512,0o077,8),'loose':(8,512,0,8)}
arms = ['private','scoped','locked','explicit','promote']

def plan():
    for primary in (True, False):
        rng = random.Random(1701 if primary else 1702)
        blocks = [(s,b) for s,(_,_,_,r) in cases.items()
                  if s.startswith('primary') == primary for b in range(r)]
        rng.shuffle(blocks)
        for s,b in blocks:
            order = arms.copy()
            rng.shuffle(order)
            for a in order:
                yield s,b,a

def targets(s,b):
    t,n,_,_=cases[s]
    rng=random.Random(1702+100*b+list(cases).index(s))
    for i in range(n):
        p={'rare':.01,'drift':.90 if i<n//2 else .10}.get(s,.5)
        private=(i%t+i//t)%2==0 if s.startswith('primary') else rng.random()<p
        yield 0o600 if private else 0o640

if __name__=='__main__':
    for s,b,a in plan():
        print(s,b,a,sum(m==0o600 for m in targets(s,b)))
