"""Usage: python run_benchmark.py NEW_DIRECTORY"""
import csv, gzip, os, resource, sys, time, tempfile, platform, json
from pathlib import Path
from generate_dataset import design, records

def width(mode, period):
    if mode == 'single':
        return 1
    if mode == 'deadline' and period:
        return min(16, 1 + 2_000_000 // period)
    return 16

def commit(f):
    f.flush()
    os.fsync(f.fileno())

def trial(path, rate, mode):
    period = 10**9 // rate
    k = width(mode, period)
    data = records(320,256)
    warm = records(32,256)
    stamps = []
    with path.open('wb', buffering=8192) as f:
        for i in range(0,32,k):
            f.writelines(warm[i:i+k])
            commit(f)
        cpu = time.process_time_ns()
        start = time.perf_counter_ns()
        for i in range(0,320,k):
            delay = start + (i+k-1)*period - time.perf_counter_ns()
            if delay > 0:
                time.sleep(delay/1e9)
            f.writelines(data[i:i+k])
            commit(f)
            stamps.append(time.perf_counter_ns()-start)
        cpu = time.process_time_ns()-cpu
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if path.read_bytes() != b''.join(warm+data):
        raise ValueError('readback')
    return [cpu,peak,len(stamps),stamps[-1],0,' '.join(map(str,stamps))]

def child(fn):
    rd,wr = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(rd)
        try:
            fn(wr)
            os._exit(0)
        except BaseException:
            os._exit(2)
    os.close(wr)
    with os.fdopen(rd,'rb') as f:
        msg = f.read()
    if os.waitpid(pid,0)[1]:
        raise RuntimeError('child failed')
    return msg

def fault(path,data,mode):
    def write(wr):
        f = path.open('wb', buffering=8192)
        for i,item in enumerate(data,1):
            f.write(item)
            if mode == 'flush':
                f.flush()
            elif mode != 'early':
                if i % width(mode,0):
                    continue
                commit(f)
            os.write(wr,bytes([i]))
        os._exit(0)
    receipts = child(write)
    recovered = path.read_bytes()
    if not b''.join(data).startswith(recovered) or len(recovered)%len(data[0]):
        raise ValueError('partial or wrong prefix')
    return receipts[-1], len(recovered)//len(data[0])

def run(out):
    out.mkdir()
    (out/'host.json').write_text(json.dumps(dict(python=platform.python_version(),
        kernel=platform.release(), arch=platform.machine(),clock=time.get_clock_info('perf_counter').implementation),indent=2))
    with tempfile.TemporaryDirectory(dir=out) as d:
        path = Path(d)/'audit'
        with gzip.open(out/'primary.csv.gz','wt') as stream:
            w = csv.writer(stream)
            w.writerow('block order rate mode cpu_ns rss_kib calls elapsed_ns errors stamps_ns'.split())
            for row in design():
                path.touch()
                msg = child(lambda fd: os.write(fd,json.dumps(trial(path,*row[2:])).encode()))
                w.writerow([*row,*json.loads(msg)])
                path.unlink()
        with (out/'stress.csv').open('w') as stream:
            w = csv.writer(stream)
            w.writerow('size producers sent mode ack recovered'.split())
            for size in (64,512):
                for p in (1,4):
                    for n in range(17,33):
                        for m in ('early','flush','single','full','deadline'):
                            w.writerow([size,p,n,m,*fault(path,records(n,size,p),m)])
                            path.unlink()

if __name__ == '__main__':
    run(Path(sys.argv[1]))
