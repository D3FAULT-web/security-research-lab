import csv,tempfile
from run_benchmark import connect,trial,Path,sample

def reproduce():
    for i,cell in enumerate(('tz','small')):
        for p in (10,80):
            for k in range(1,33):
                seed=291226+1000*i+10*p+k
                rows,dead=sample(cell,seed,p)
                for enabled in (0,1):
                    with tempfile.TemporaryDirectory(dir='.') as td:
                        path=Path(td)
                        c=connect(path/'initial')
                        assert c.execute(f'pragma secure_delete={enabled}').fetchone()==(enabled,)
                        c.execute('create table archive(id integer primary key, content_id blob, payload blob)')
                        c.executemany('insert into archive values(?,?,?)',rows)
                        c.commit()
                        c.close()
                        raw=(path/'initial').read_bytes()
                        extra={j for j,key,_ in rows if j in dead and raw.count(key)>1}
                        a=trial(path,'on',rows,dead)
                        retained=set(map(int,a['hit_ids'].split()))
                        yield dict(cell=cell,pct=p,seed=seed,early=enabled,extra=len(extra),
                                   hits=len(retained),overlap=len(extra & retained),hit_ids=a['hit_ids'])

if __name__=='__main__':
    import sys
    with open(sys.argv[1],'x') as f:
        for i,r in enumerate(reproduce()):
            if not i:
                w=csv.DictWriter(f,fieldnames=list(r),lineterminator='\n')
                w.writeheader()
            w.writerow(r)
