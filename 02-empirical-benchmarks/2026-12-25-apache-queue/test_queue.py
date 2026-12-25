import unittest
from run_benchmark import primary,batches,score,rank,POLICIES,secondary
from spill import replay

class QueueTests(unittest.TestCase):
    def test_rotation(self):
        self.assertEqual(rank(['x','x','y','z'],'Exact',4),[0,2,3,1])
    def test_caps(self):
        rows=primary()
        for shift in range(50):
            bs=batches(rows,shift)
            ceiling=sum(min(5,y.count('denial')) for _,y in bs)
            for p in POLICIES:
                s,*_=score(bs,p,5)
                self.assertEqual(s['tp']+s['fp'],60)
                self.assertLessEqual(s['tp'],ceiling)
                if p=='Denial first':
                    self.assertEqual(s['tp'],ceiling)
    def test_conservation(self):
        pending=0
        for entry in replay(primary())['trace']:
            pending+=entry['arrivals']-entry['carried_service']
            self.assertEqual(entry['pending'],pending)
        self.assertEqual(pending,0)
    def test_snapshot(self):
        for rows,expected in [(primary(),[1,10,10,24]),(secondary()[0],[81,259,168,545])]:
            self.assertEqual([score(batches(rows),p,5)[0]['tp'] for p in POLICIES],expected)
