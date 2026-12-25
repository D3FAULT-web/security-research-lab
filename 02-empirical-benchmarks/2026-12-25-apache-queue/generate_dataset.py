"""Inert web error events with correlated load and independent scenario labels."""
import random,json
from pathlib import Path

def events(seed=20261225):
    r=random.Random(seed)
    for block in range(600):
        storm=r.random()<.35
        campaign=r.choice(['probe','burst','mixed'])
        start=r.randrange(47)
        length={'probe':1,'burst':4,'mixed':3}[campaign] if r.random()<.55 else 0
        for i in range(50):
            attack=start<=i<start+length
            if attack:
                kind='deny' if campaign!='mixed' or i==start else 'missing'
            else:
                kind=r.choices(['worker','missing','deny','timeout'],[91,5,2,2] if storm else [50,32,10,8])[0]
            host=r.randrange(1,255)
            path=r.choice(['docs','assets','reports','public','archive'])
            msg={'worker':'mod_jk child workerEnv in error state 6',
                 'deny':f'[client 192.0.2.{host}] Directory index forbidden by rule: /{path}/',
                 'missing':f'[client 192.0.2.{host}] File does not exist: /{path}/{r.randrange(200)}',
                 'timeout':f'Upstream timeout on worker {r.randrange(8)}'}[kind]
            yield dict(seq=block*50+i,ms=block*60000+i*(100 if storm else 1100)+r.randrange(90),
                       level='error',message=msg,tier=campaign if attack else 'routine',storm=storm)

def generate():
    with Path('events.jsonl').open('w',encoding='utf8',newline='\n') as out:
        for row in events():
            print(json.dumps(row,sort_keys=True),file=out)
if __name__=='__main__':
    generate()
