import base64,gzip,json,hashlib
from pathlib import Path
root=Path('/usr/share/zoneinfo')
assert (root/'tzdata.zi').read_text().splitlines()[0]=='# version 2026c'
tab=(root/'zone1970.tab').read_bytes()
names=sorted(x.split('\t')[2] for x in tab.decode().splitlines() if x and not x.startswith('#'))
assert len(set(names))==len(names)
files={n:(root/n).read_bytes() for n in names}
files['zone1970.tab']=tab
Path('corpus.gz').write_bytes(gzip.compress(json.dumps({n:base64.b64encode(b).decode() for n,b in files.items()}).encode(),mtime=0))
Path('manifest.json').write_text(json.dumps({n:[len(b),hashlib.sha256(b).hexdigest()] for n,b in files.items()},indent=1)+'\n')
