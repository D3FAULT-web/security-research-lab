from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
import sqlite3
from generate_dataset import build,stress,primary,compare
from run_benchmark import check,ARMS

class Restore(TestCase):
    def test_primary(self):
        rows,h=primary()
        self.assertEqual(len(set(r[0] for r in rows)),143041)
        self.assertEqual(h,'be4fecdb1e443150870aed25aefa85d2653fe48708a141f02ccc7c0441bc92c4')
    def test_seed(self):
        self.assertEqual(stress(512,0),stress(512,0))
        self.assertNotEqual(stress(512,1),stress(512,0))
    def test_oracle(self):
        with TemporaryDirectory() as t:
            rows=stress(512,1)
            for case in ['clean','orphan','order','both','semantic']:
                p=Path(t)/case
                build(p,rows,case,True,1)
                db=sqlite3.connect(p)
                db.create_collation('lab',compare)
                data=db.execute('SELECT * FROM entry NOT INDEXED ORDER BY id').fetchall()
                self.assertEqual(sum(r[1]=='XX' for r in data),int(case in ('orphan','both')))
                self.assertEqual(sum(r[3] for r in data),int(case=='semantic'))
                first=db.execute('SELECT name FROM entry INDEXED BY by_name ORDER BY name COLLATE lab LIMIT 1').fetchone()[0]
                self.assertEqual(first,(max if case in ('order','both') else min)(r[2] for r in rows))
                db.close()
                before=p.read_bytes()
                for a in ARMS:
                    check(p,a)
                self.assertEqual(before,p.read_bytes())
    def test_refuse_overwrite(self):
        with TemporaryDirectory() as t:
            with self.assertRaises(AssertionError):
                build(Path(t),[])
