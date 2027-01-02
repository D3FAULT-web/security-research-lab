import csv, hashlib, json, os, platform, random, resource, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
from generate_dataset import primary, stress, build, compare, SEED, CASES

ARMS=['Q','QF','I','IF']
def check(path,arm):
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.create_collation('lab',compare)
    db.executescript('PRAGMA cache_size=-8192; PRAGMA mmap_size=0; PRAGMA threads=0;')
    cpu=time.process_time_ns()
    start=time.perf_counter_ns()
    ans=db.execute('PRAGMA '+('quick_check' if arm[0]=='Q' else 'integrity_check')).fetchall()
    fk=db.execute('PRAGMA foreign_key_check').fetchall() if arm.endswith('F') else []
    elapsed=time.perf_counter_ns()-start
    cost=time.process_time_ns()-cpu
    db.close()
    return [elapsed,cost,int(Path('/proc/self/status').read_text().split('VmHWM:')[1].split()[0]),int(ans!=[('ok',)]),len(fk)]

def run(out,tmp):
    rows,digest=primary()
    assert digest=='be4fecdb1e443150870aed25aefa85d2653fe48708a141f02ccc7c0441bc92c4'
    p=tmp/'catalog.db'
    build(p,rows)
    meta=dict(python=platform.python_version(),sqlite=sqlite3.sqlite_version,os=platform.system(),
              machine=platform.machine(),ucd_sha256=digest,bytes=p.stat().st_size,
              db_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),categories=len({r[1] for r in rows}),
              seed=SEED,rows=len(rows),missing_names=0x110000-len(rows))
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    rng=random.Random(SEED)
    with (out/'results.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('block position arm wall_ns cpu_ns rss_kib structural fk_rows'.split())
        for b in range(-1,32):
            for j,a in enumerate(rng.sample(ARMS,4)):
                p.read_bytes()
                vals=json.loads(subprocess.check_output([sys.executable,__file__,'worker',str(p),a]))
                w.writerow([b,j,a,*vals])
                assert vals[-2:]==[0,0]
    with (out/'stress.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('size rep case arm structural fk_rows'.split())
        for n in (512,8192):
            for rep in range(12):
                data=stress(n,rep)
                for c in CASES:
                    s=tmp/'test.db'
                    build(s,data,c,True,rep)
                    for a in rng.sample(ARMS,4):
                        w.writerow([n,rep,c,a,*check(s,a)[-2:]])
                    s.unlink()
    from analyze import summarize
    (out/'summary.json').write_text(json.dumps(summarize(out),indent=2)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='worker':
        print(json.dumps(check(Path(sys.argv[2]),sys.argv[3])))
    else:
        out=Path(sys.argv[1])
        out.mkdir()
        with tempfile.TemporaryDirectory() as d:
            run(out,Path(d))
