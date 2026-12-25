"""Capacity counterfactual on the observed Apache evidence only."""
from run_benchmark import primary,batches
import json,math

def replay(rows):
    queue=[]
    trace=[]
    delays=[]
    for b,(msgs,labels) in enumerate(batches(rows),1):
        slots=math.ceil(len(msgs)/10)
        new=labels.count('denial')
        queue.extend([b]*new)
        selected=queue[:slots]
        queue=queue[slots:]
        delays.extend(b-i for i in selected)
        trace.append(dict(batch=b,arrivals=new,local=min(slots,new),carried_service=len(selected),pending=len(queue)))
    return dict(trace=trace,delay_batches=delays)

if __name__=='__main__':
    with open('capacity.json','w') as f:
        json.dump(replay(primary()),f,indent=2)
