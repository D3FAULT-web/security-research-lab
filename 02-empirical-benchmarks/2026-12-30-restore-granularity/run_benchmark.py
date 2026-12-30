import gzip,hashlib,base64,json,sys,struct,io,platform,zlib,resource,csv,subprocess
from pathlib import Path
from zoneinfo import ZoneInfo
from time import perf_counter_ns,process_time_ns
from statistics import median,mean
from bisect import bisect_right
from generate_dataset import SEED,Random,synthetic,starts
arms=[1,8,32,0]
def digest(b):
    return hashlib.sha256(b).digest()

def load():
    obj=json.loads(gzip.decompress(Path('corpus.gz').read_bytes()))
    files={k:base64.b64decode(v,validate=True) for k,v in obj.items()}
    assert {k:[len(b),digest(b).hex()] for k,b in files.items()}==json.loads(Path('manifest.json').read_text())
    keys=sorted(x.split('\t')[2] for x in files.pop('zone1970.tab').decode().splitlines() if x and not x.startswith('#'))
    assert keys==list(files)
    for b in files.values():
        assert b.startswith(b'TZif') and ZoneInfo.from_file(io.BytesIO(b))
    return list(files.values())

def pack(data,k):
    k=k or len(data)
    for i in range(0,len(data),k):
        b=gzip.compress(b''.join(struct.pack('>I',len(x))+x for x in data[i:i+k]),6,mtime=0)
        yield struct.pack('>Q',len(b))+digest(b),b

def restore(groups):
    out={}
    for i,(meta,b) in enumerate(groups):
        if b is None or len(b)!=int.from_bytes(meta[:8],'big') or digest(b)!=meta[8:]:
            continue
        raw=gzip.decompress(b)
        p=0
        items=[]
        while p<len(raw):
            size=struct.unpack_from('>I',raw,p)[0]
            p+=4
            items.append(raw[p:p+size])
            p+=size
        assert p==len(raw)
        out[i]=items
    return out

def timed():
    data=load()
    groups=list(pack(data,int(sys.argv[2])))
    rows=[]
    for i in range(14):
        c=process_time_ns()
        t=perf_counter_ns()
        actual=restore(groups)
        w=perf_counter_ns()-t
        cpu=process_time_ns()-c
        assert sum(actual.values(),[])==data
        del actual
        if not 0<i<4:
            rows.append([max(0,i-3),w,cpu,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss])
    print(json.dumps(rows))

def stress():
    for n in (320,3200):
        for noise in (10,90):
            d=synthetic(n,noise)
            draws=list(starts(n,noise))
            for a in arms:
                ends=[]
                total=0
                for _,b in pack(d,a):
                    total+=len(b)
                    ends.append(total)
                for hits in (1,4):
                    for span in (1,4096):
                        counts={}
                        for row in draws:
                            bad=set()
                            for x in row[:hits]:
                                p=int(x*total)
                                bad.update(range(bisect_right(ends,p),bisect_right(ends,min(total-1,p+span-1))+1))
                            loss=len(bad)*(a or n)
                            counts[loss]=counts.get(loss,0)+1
                        yield [n,noise,a,hits,span,total+40*len(ends),sum(v for l,v in counts.items() if l*20>n),json.dumps(counts,sort_keys=True)]

def write(name,fields,rows):
    with open(name,'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

def main():
    data=load()
    faults=[]
    for a in arms:
        g=list(pack(data,a))
        good=restore(g)
        assert sum(good.values(),[])==data
        for i,(m,b) in enumerate(g):
            mid=len(b)//2
            for bad in [None,b[:mid]+bytes([b[mid]^1])+b[mid+1:]]:
                actual=restore(g[:i]+[(m,bad)]+g[i+1:])
                assert actual=={j:v for j,v in good.items() if j!=i}
            faults.append([a,i,len(b),len(good[i]),len(data)-sum(map(len,actual.values())),digest(b).hex()])
    write('drills.csv','arm member compressed files lost sha256',faults)
    rows=[]
    rng=Random(SEED)
    for block in range(40):
        order=rng.sample(arms,4)
        for rank,a in enumerate(order):
            calls=json.loads(subprocess.check_output([sys.executable,'-B',__file__,'time',str(a)]))
            rows.extend([[block,rank,a]+r for r in calls])
    write('results.csv','block rank arm call wall_ns cpu_ns rss_KiB',rows)
    write('stress.csv','records noise arm hits span stored over5 histogram',stress())
    summary={'python':platform.python_version(),'zlib':zlib.ZLIB_RUNTIME_VERSION,'system':platform.system()+' '+platform.machine(),'files':len(data),'unique':len(set(data)),'bytes':sum(map(len,data)),'arms':{}}
    for a in arms:
        def metric(k,col):
            return [mean(r[col] for r in rows if r[0]==i and r[2]==k and r[3]) for i in range(40)]
        times=metric(a,4)
        diff=[x-y for x,y in zip(times,metric(1,4))]
        rng=Random(SEED)
        boot=sorted(median(rng.choices(diff,k=40)) for _ in range(4000))
        sub=[r for r in rows if r[2]==a]
        f=[r for r in faults if r[0]==a]
        summary['arms'][a]=dict(stored=sum(r[2]+40 for r in f),members=len(f),worst=max(r[4] for r in f),wall_ns=median(times),cpu_ns=median(metric(a,5)),first_ns=median(r[4] for r in sub if not r[3]),p95_ns=sorted(r[4] for r in sub if r[3])[379],peak_KiB=max(r[6] for r in sub),MiB_s=summary['bytes']*1e9/2**20/median(times),delta_ns=[boot[100],median(diff),boot[3899]])
    Path('summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':
    timed() if len(sys.argv)>1 else main()
