import unittest
from run_benchmark import pack,restore,load
class Drill(unittest.TestCase):
    def test_census(self):
        self.assertEqual(len(load()),312)
    def test_tail(self):
        self.assertEqual(restore(list(pack([b'a',b'',b'b'],2))),{0:[b'a',b''],1:[b'b']})
    def test_truncation(self):
        (m,b),other=list(pack([b'a',b'b'],1))
        self.assertEqual(restore([(m,b[:-1]),other]),{1:[b'b']})
    def test_swap(self):
        (m,b),(n,c)=list(pack([b'a',b'b'],1))
        self.assertEqual(restore([(m,c),(n,b)]),{})
