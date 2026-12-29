from generate_dataset import sample,Path,digest
import csv,sqlite3 as sql,time,resource,random,shutil,tempfile,sys,platform,json,subprocess
methods=['off','on','rebuild']
cells=['tz','small','large']

def connect(path):
    c=sql.connect(path)
    c.execute('pragma page_size=4096')
    assert c.execute('pragma journal_mode=delete').fetchone()==('delete',)
    c.execute('pragma synchronous=full')
    return c

def trial(folder,m,rows,dead):
    db=folder/'active'
    dst=folder/'snapshot'
    shutil.copyfile(folder/'initial',db)
    c=connect(db)
    assert c.execute('pragma secure_delete='+str(int(m=='on'))).fetchone()==(int(m=='on'),)
    ids=[(i,) for i in sorted(dead)]
    cpu=time.process_time_ns()
    start=time.perf_counter_ns()
    c.execute('begin immediate')
    c.executemany('delete from archive where id=?',ids)
    c.commit()
    mid=time.perf_counter_ns()
    if m=='rebuild':
        c.execute('vacuum into ?', (str(dst),))
    else:
        d=connect(dst)
        c.backup(d)
        d.close()
    c.close()
    end=time.perf_counter_ns()
    used=time.process_time_ns()-cpu
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    check=sql.connect(dst)
    assert check.execute('pragma integrity_check').fetchall()==[('ok',)]
    live=[x for x in rows if x[0] not in dead]
    assert check.execute('select * from archive order by id').fetchall()==live
    check.close()
    content=dst.read_bytes()
    hits=[i for i,key,b in rows if i in dead and key in content]
    dst.unlink()
    return dict(method=m,n=len(rows),deleted=len(dead),hits=len(hits),hit_ids=' '.join(map(str,hits)),
                restored=len(live),size=len(content),delete_ns=mid-start,total_ns=end-start,cpu_ns=used,
                peak_kib=rss,sha256=digest(content).hex())

def block(cell,pct,seed):
    rows,dead=sample(cell,seed,pct)
    order=methods.copy()
    random.Random(seed+999999).shuffle(order)
    with tempfile.TemporaryDirectory(dir='.') as td:
        path=Path(td)
        c=connect(path/'initial')
        c.execute('pragma secure_delete=off')  # explicit replay of observed build default
        c.execute('create table archive(id integer primary key, content_id blob, payload blob)')
        c.executemany('insert into archive values(?,?,?)',rows)
        c.commit()
        c.close()
        raw=(path/'initial').read_bytes()
        assert all(key in raw for _,key,_ in rows)
        return [dict(cell=cell,pct=pct,seed=seed,position=j,**trial(path,m,rows,dead)) for j,m in enumerate(order)]

if __name__=='__main__':
    if len(sys.argv)==4:
        print(json.dumps(block(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
    else:
        assert __debug__ and not sys.flags.optimize
        out=Path(sys.argv[1])
        out.mkdir(exist_ok=False)
        (out/'env.json').write_text(json.dumps(dict(python=platform.python_version(),sqlite=sql.sqlite_version,
             kernel=platform.release(),machine=platform.machine(),options=[x[0] for x in sql.connect(':memory:').execute('pragma compile_options') if '/' not in x[0]]),indent=2))
        jobs=[(c,p,291226+1000*i+10*p+k) for i,c in enumerate(cells) for p in (10,80) for k in range(33)]
        random.Random(291226).shuffle(jobs)
        jobs.sort(key=lambda x:x[2]%100==26)
        jobs.reverse()
        with (out/'results.csv').open('w') as f:
            w=None
            for c,p,s in jobs:
                records=json.loads(subprocess.check_output([sys.executable,'-I', '-c',
                   "import sys,runpy;sys.path.insert(0,'.');runpy.run_path('run_benchmark.py',run_name='__main__')",c,str(p),str(s)]))
                if s%100==26: continue
                if not w:
                    w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
                    w.writeheader()
                w.writerows(records)
                f.flush()
