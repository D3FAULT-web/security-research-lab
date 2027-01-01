import os, sys, time, threading, stat, tempfile, resource, subprocess, json, csv
import errno, gzip, hashlib, platform
from pathlib import Path
from generate_dataset import cases, targets, plan

flags=os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_CLOEXEC
lock=threading.Lock()

def create(path, goal, arm):
    if arm in ('scoped','locked'):
        if arm=='locked':
            lock.acquire()
        try:
            old=os.umask(0o077 if goal==0o600 else 0o027)
            try:
                return os.open(path,flags,0o666)
            finally:
                os.umask(old)
        finally:
            if arm=='locked':
                lock.release()
    return os.open(path,flags,goal if arm=='explicit' else 0o600)

def measure(path,goal,arm):
    start=time.perf_counter_ns()
    first=last=error=-1
    try:
        fd=create(path,goal,arm)
        try:
            first=stat.S_IMODE(os.fstat(fd).st_mode)
            if arm=='promote' and goal==0o640:
                os.fchmod(fd,goal)
            last=stat.S_IMODE(os.fstat(fd).st_mode)
        finally:
            os.close(fd)
        error=0
    except OSError as e:
        error=e.errno
    return goal,first,last,error,time.perf_counter_ns()-start

def batch(root,goals,t,arm,mask,prefix):
    os.umask(mask)
    rows=[None]*len(goals)
    ready=threading.Barrier(t+1)
    def lane(k):
        ready.wait()
        for i in range(k,len(rows),t):
            rows[i]=measure(root+'/'+prefix+str(i),goals[i],arm)
    threads=[threading.Thread(target=lane,args=(k,)) for k in range(t)]
    for th in threads:
        th.start()
    start=time.perf_counter_ns()
    cpu=time.process_time_ns()
    ready.wait()
    for th in threads:
        th.join()
    wall=time.perf_counter_ns()-start
    cpu=time.process_time_ns()-cpu
    end=os.umask(0o077)
    if None in rows:
        raise RuntimeError('missing creation')
    return [wall,cpu,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,end,rows]

def trial(s,b,a):
    t,n,m,_=cases[s]
    with tempfile.TemporaryDirectory(dir='/tmp') as root:
        if stat.S_IMODE(os.stat(root).st_mode)!=0o700:
            raise RuntimeError('staging permissions')
        try:
            os.getxattr(root,'system.posix_acl_default')
        except OSError as e:
            if e.errno not in (errno.ENODATA,errno.ENOTSUP):
                raise
        else:
            raise RuntimeError('default ACL')
        warm=batch(root,[0o600,0o640]*16,t,a,m,'w')
        if any(r[3] for r in warm[-1]):
            raise RuntimeError('warmup failure')
        return batch(root,list(targets(s,b)),t,a,m,'r')

if __name__=='__main__':
    if len(sys.argv)==4:
        print(json.dumps(trial(sys.argv[1],int(sys.argv[2]),sys.argv[3])))
    else:
        fs=subprocess.check_output(['stat','-f','-c','%T','/tmp'],text=True).strip()
        # Linux CI may use a different filesystem. Preserve its identity.
        meta=dict(kernel=platform.release(),arch=platform.machine(),python=platform.python_version(),
                  cpus=len(os.sched_getaffinity(0)),fs=fs,
                  protocol=hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest())
        Path('environment.json').write_text(json.dumps(meta,indent=2))
        with gzip.GzipFile('raw.csv.gz','wb',mtime=0) as f, open('trials.csv','w') as out:
            writer=csv.writer(out,lineterminator='\n')
            writer.writerow('case block arm wall_ns cpu_ns rss_KiB end_mask'.split())
            f.write(b'trial,index,goal,first,last,errno,ns\n')
            for j,(s,b,a) in enumerate(plan()):
                wall,cpu,rss,end,rows=json.loads(subprocess.check_output(
                  [sys.executable,'-B',__file__,s,str(b),a],timeout=30))
                writer.writerow([s,b,a,wall,cpu,rss,end])
                f.write(''.join(','.join(map(str,[j,i,*r]))+'\n' for i,r in enumerate(rows)).encode())
        subprocess.run([sys.executable,'-B','analysis.py'],check=True)
