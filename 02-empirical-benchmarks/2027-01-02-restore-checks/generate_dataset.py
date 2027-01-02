"""Build disposable catalogs only. No external inputs."""
import hashlib, random, sqlite3, unicodedata as u
from pathlib import Path

SEED = 270102
CASES = ('clean','orphan','order','both','semantic')

def primary():
    assert u.unidata_version == '15.0.0'
    rows = [(i, u.category(chr(i)), n, u.combining(chr(i)))
            for i in range(0x110000) if (n := u.name(chr(i), None))]
    assert len(rows)==143041 and len({r[2] for r in rows})==len(rows)
    assert all(u.lookup(n)==chr(i) and len(c)==2 and 0<=k<=255 for i,c,n,k in rows)
    raw = ''.join('%d\t%s\t%s\t%d\n'%r for r in rows).encode()
    return rows, hashlib.sha256(raw).hexdigest()

def stress(n,rep):
    rng = random.Random(SEED+n+rep)
    return [(i,rng.choice(['Aa']*9+['Bb']),f'item-{rng.getrandbits(48):012x}-{i}',0)
            for i in range(n)]

def compare(a,b):
    return (a>b)-(a<b)

def build(path,rows,case='clean',synthetic=False,rep=0):
    assert case in CASES and (synthetic or case=='clean')
    assert not Path(path).exists()
    db=sqlite3.connect(path)
    db.create_collation('lab',lambda a,b: -compare(a,b) if case in ('order','both') else compare(a,b))
    db.executescript('''PRAGMA foreign_keys=OFF;
    CREATE TABLE category(code TEXT PRIMARY KEY NOT NULL);
    CREATE TABLE entry(id INTEGER PRIMARY KEY, kind TEXT NOT NULL REFERENCES category(code),
    name TEXT NOT NULL, weight INTEGER NOT NULL);''')
    db.executemany('INSERT INTO category VALUES (?)',[(c,) for c in sorted({r[1] for r in rows})])
    db.executemany('INSERT INTO entry VALUES (?,?,?,?)',rows)
    if case in ('both','orphan'):
        db.execute("UPDATE entry SET kind='XX' WHERE id=?",(rep,))
    if case=='semantic':
        db.execute('UPDATE entry SET weight=1 WHERE id=?',(rep,))
    db.execute('CREATE INDEX by_kind ON entry(kind)')
    db.execute('CREATE UNIQUE INDEX by_name ON entry(name COLLATE '+('lab' if synthetic else 'binary')+')')
    db.commit()
    assert db.execute('SELECT count(*) FROM entry').fetchone()[0]==len(rows)
    db.close()

if __name__=='__main__':
    rows,h=primary()
    print(len(rows),h)
