"""Independent row reconstruction plus exact bootstrap replay."""
import csv,gzip,json,statistics,hashlib,subprocess,sys,tempfile,shutil
from pathlib import Path
from generate_dataset import plan,targets,cases
if not __debug__:
    raise RuntimeError('Assertions required')
p=hashlib.sha256(Path(__file__).with_name('protocol.md').read_bytes()).hexdigest()
assert p==Path(__file__).with_name('protocol.sha256').read_text().split()[0]==json.load(open('environment.json'))['protocol']
summary=json.load(open('summary.json'))
trials=list(csv.DictReader(open('trials.csv')))
results=list(csv.DictReader(open('results.csv')))
assert len(results)==len(trials)==len(list(plan()))==400
total=0
with gzip.open('raw.csv.gz','rt') as f:
    stream=csv.DictReader(f)
    for j,(s,b,a) in enumerate(plan()):
        t,r=trials[j],results[j]
        for entry in (t,r):
            assert [entry[k] for k in ('case','block','arm')]==[s,str(b),a]
        expected=list(targets(s,b))
        records=[list(map(int,next(stream).values())) for _ in expected]
        for i,(tid,k,g,x,y,e,d) in enumerate(records):
            assert (tid,k,g)==(j,i,expected[i]) and d>0 and e==0
            assert x in (384,416,438) and y in (384,416,438)
            if a in ('locked','promote') or (a=='explicit' and s!='tight'):
                assert y==g and x in (384,g)
            if a=='private' or (a=='explicit' and s=='tight'):
                assert x==y==384
        assert sum(max(x,y)>g for _,_,g,x,y,_,_ in records)==int(r['extra'])
        assert sum(y<g for _,_,g,x,y,_,_ in records)==int(r['blocked'])
        assert sum(y!=g for _,_,g,x,y,_,_ in records)==int(r['wrong'])
        assert float(r['files_s'])==len(records)*1e9/int(t['wall_ns'])
        total+=len(records)
    assert next(stream,None) is None
for s in cases:
    scores={}
    for a,q in summary[s]['arms'].items():
        group=[r for r in results if r['case']==s and r['arm']==a]
        for key in ('n','extra','blocked','wrong','failed','mask_changed','private'):
            assert sum(int(r[key]) for r in group)==q[key]
        speed=statistics.median(float(r['files_s']) for r in group)
        assert speed==q['files_s']
        if q['wrong']==q['failed']==q['extra']==0:
            scores[a]=speed
    assert sorted(scores,key=scores.get,reverse=True)==summary[s]['eligible']
with tempfile.TemporaryDirectory() as tmp:
    for name in ('raw.csv.gz','trials.csv','analysis.py','generate_dataset.py'):
        shutil.copy(Path(__file__).with_name(name) if name.endswith(".py") else name,tmp)
    subprocess.run([sys.executable,'-B','analysis.py'],cwd=tmp,check=True)
    for name in ('results.csv','summary.json'):
        assert Path(name).read_bytes()==(Path(tmp)/name).read_bytes()
print('Verified',total,'creations, 400 trials, rankings and exact replay')
