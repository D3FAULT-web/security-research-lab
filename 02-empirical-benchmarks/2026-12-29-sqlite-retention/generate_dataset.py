"""Frozen public input and independent synthetic stress cells."""
import hashlib, json, random, base64, zlib, zoneinfo, io
from pathlib import Path

def digest(b):
    return hashlib.sha256(b).digest()

def freeze():
    root=Path('/usr/share/zoneinfo')
    assert (root/'tzdata.zi').read_text().splitlines()[0]=='# version 2026c'
    files={}
    for p in sorted(root.glob('*/*')):
        if p.parts[-2] in ('posix','right') or p.is_symlink(): continue
        for f in ([p] if p.is_file() else sorted(p.rglob('*'))):
            if f.is_file() and not f.is_symlink():
                b=f.read_bytes()
                zoneinfo.ZoneInfo.from_file(io.BytesIO(b))
                files[str(f.relative_to(root))]=digest(b).hex()
    blobs={v:base64.b64encode((root/k).read_bytes()).decode() for k,v in files.items()}
    Path('tz.b64').write_bytes(base64.b64encode(zlib.compress(json.dumps(blobs,sort_keys=True).encode(),9)))
    Path('inventory.json').write_text(json.dumps(files,indent=1,sort_keys=True)+'\n')

def real():
    data=json.loads(zlib.decompress(base64.b64decode(Path('tz.b64').read_bytes(),validate=True)))
    assert set(data)==set(json.loads(Path('inventory.json').read_text()).values())
    out=[]
    for key,s in sorted(data.items()):
        b=base64.b64decode(s,validate=True)
        assert digest(b).hex()==key and b.startswith(b'TZif')
        zoneinfo.ZoneInfo.from_file(io.BytesIO(b))
        out.append(b)
    return out

def sample(cell,seed,pct):
    r=random.Random(seed)
    if cell=='tz':
        items=real()
        r.shuffle(items)
    else:
        n,size={'small':(256,128),'large':(1024,2048)}[cell]
        items=[r.randbytes(size) for _ in range(n)]
    rows=[(i,digest(b),b) for i,b in enumerate(items)]
    k=len(rows)*pct//100
    dead=set(r.sample(range(len(rows)),k) if cell=='tz' else range(k))
    return rows,dead

if __name__=='__main__':
    import sys
    if '--freeze' in sys.argv: freeze()
    print(len(real()),sum(map(len,real())))
