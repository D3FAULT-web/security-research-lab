import unittest,os,tempfile
from generate_dataset import plan,cases,targets,arms
from run_benchmark import measure
class TestModes(unittest.TestCase):
    def test_design(self):
        self.assertEqual(len(set(plan())),400)
        for s in ('primary1','primary8'):
            self.assertEqual(list(targets(s,2)).count(384),256)
    def check_policy(self,mask):
        old=os.umask(mask)
        try:
            with tempfile.TemporaryDirectory() as d:
                for a in arms:
                    for g in [384,416]:
                        path=d+'/'+a+str(g)
                        _,x,y,e,_=measure(path,g,a)
                        expected=384 if a=='private' or (a=='explicit' and mask==63) else g
                        self.assertEqual((y,e),(expected,0))
                        self.assertEqual(x,384 if a=='promote' else y)
                        self.assertEqual(measure(path,g,a)[3],17)
                        self.assertEqual(os.umask(mask),mask)
        finally:
            os.umask(old)
    def test_normal(self): self.check_policy(23)
    def test_tight(self): self.check_policy(63)
    def test_loose(self): self.check_policy(0)
