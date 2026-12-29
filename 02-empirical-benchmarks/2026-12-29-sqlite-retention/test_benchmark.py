import unittest
from generate_dataset import sample,real
from run_benchmark import block
from verify import interval,check

class TestStudy(unittest.TestCase):
    def test_public(self):
        blobs=real()
        self.assertEqual(len(set(blobs)),435)
        self.assertEqual(sum(map(len,blobs)),454798)

    def test_purge(self):
        for cell in ('tz','small','large'):
            a=sample(cell,42,80)
            self.assertEqual(a,sample(cell,42,80))
            self.assertNotEqual(a,sample(cell,43,80))
            self.assertEqual(len(a[1]),len(a[0])*8//10)

    def test_snapshot(self):
        for x in block('tz',80,440):
            self.assertEqual(x['restored'],87)
            if x['method']=='off': self.assertGreater(x['hits'],0)
            if x['method']=='rebuild': self.assertEqual(x['hits'],0)
            self.assertLessEqual(x['hits'],x['deleted'])

    def test_interval(self):
        self.assertEqual(interval([-1]*32),[-1]*3)

    def test_truncated(self):
        with self.assertRaises(AssertionError): check([])
