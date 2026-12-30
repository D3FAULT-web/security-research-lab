import csv,json,statistics as st,random,hashlib,sys
from pathlib import Path
from run_benchmark import load,pack
def read(n):
    with open(n+'.csv') as f:
        return list(csv.reader(f))[1:]
def check():
    s=json.loads(Path('summary.json').read_text())
    assert hashlib.sha256(Path('corpus.gz').read_bytes()).hexdigest()=='ff0c4ad30881d70b4ebacd3179627e06067ee2c4505aa022b0eb4d2290eb1915'
    data=load()
    assert len(data)==s['files']==s['unique']==len(set(data))==312 and sum(map(len,data))==s['bytes']==394179
    r=[list(map(int,x)) for x in read('results')]
    assert len(r)==1760 and len({(b,k,i) for b,_,k,i,*_ in r})==1760
    rng=random.Random(301226)
    for b in range(40):
        order=rng.sample([1,8,32,0],4)
        assert [(x[1],x[2],x[3]) for x in r if x[0]==b]==[(j,k,i) for j,k in enumerate(order) for i in range(11)]
    costs={}
    for k in (1,8,32,0):
        d=[x for x in read('drills') if int(x[0])==k]
        a=s['arms'][str(k)]
        step=k or 312
        assert len(d)==a['members']==(311//step+1)
        for i,(_,j,size,count,lost,sha) in enumerate(d):
            assert i==int(j) and int(count)==int(lost)==min(step,312-step*i) and len(bytes.fromhex(sha))==32
        assert max(int(x[4]) for x in d)==a['worst']==step
        costs[step]=sum(int(x[2])+40 for x in d)
        assert costs[step]==a['stored']
        def means(arm,col):
            return [sum(x[col] for x in r if x[0]==i and x[2]==arm and x[3]>0)/10 for i in range(40)]
        wall=means(k,4)
        assert st.median(wall)==a['wall_ns'] and st.median(means(k,5))==a['cpu_ns']
        assert a['MiB_s']==394179e9/1048576/a['wall_ns']
        z=[x for x in r if x[2]==k]
        assert max(x[6] for x in z)==a['peak_KiB']
        assert st.median(x[4] for x in z if x[3]==0)==a['first_ns']
        assert sorted(x[4] for x in z if x[3])[379]==a['p95_ns']
        dif=[u-v for u,v in zip(wall,means(1,4))]
        rng=random.Random(301226)
        boot=sorted(st.median([dif[int(rng.random()*40)] for _ in dif]) for _ in range(4000))
        assert [boot[100],st.median(dif),boot[-101]]==a['delta_ns']
    for overhead in [0,4096]:
        winners=[min((costs[x]+overhead*((311//x)+1),x) for x in costs if 100*x<=cap*312)[1] for cap in [.5,1,3,5,10,100]]
        print(overhead,winners)
        assert winners==[1,1,8,8,8,312]
    rows=read('stress')
    assert len(rows)==len(set(tuple(x[:5]) for x in rows))==64
    for n,noise,k,hits,span,size,ex,hist in rows:
        h=json.loads(hist)
        assert sum(h.values())==2500 and sum(v for x,v in h.items() if int(x)*20>int(n))==int(ex)
    if '--replay' in sys.argv:
        from run_benchmark import stress
        assert rows==[list(map(str,row)) for row in stress()]
        for k in [1,8,32,0]:
            assert [(len(b),m[8:].hex()) for m,b in pack(data,k)]==[(int(x[2]),x[-1]) for x in read('drills') if int(x[0])==k]
    print('Verified')
if __name__=='__main__':
    check()
