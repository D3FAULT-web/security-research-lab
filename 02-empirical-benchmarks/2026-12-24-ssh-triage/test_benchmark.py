import unittest
from collections import defaultdict
from itertools import permutations
from run_benchmark import prepare, real, replay, synthetic, POLICIES


class TriageTests(unittest.TestCase):
    def test_pairs(self):
        events = real()
        stream, truth, _ = prepare(events, False, True)
        first = replay(stream, "First")
        groups = defaultdict(list)
        for t,h,p,m,_ in events:
            groups[h,p,t//60].append((t,m))
        lost = [groups[k] for k in truth if truth[k] and not first[k]]
        self.assertEqual(len(lost),116)
        for (a,x),(b,y) in lost:
            self.assertEqual(a,b)
            self.assertEqual(x,"check pass; user unknown")
            self.assertTrue(y.startswith("authentication failure;"))
        self.assertEqual(replay(stream,"Priority"),truth)
        rev, labels, _ = prepare(events, True, True)
        self.assertEqual(labels,truth)
        self.assertEqual(replay(rev,"Last"),first)
        self.assertEqual(replay(rev,"First"),truth)

    def test_invariance(self):
        for seq in permutations(["session closed","authentication failure; user=test","user unknown"]):
            self.assertTrue(replay([(1,m) for m in seq],"Priority")[1])

    def test_boundary(self):
        stream, truth, _ = prepare([(59,"h",1,"authentication failure;","failure"),
                                     (60,"h",1,"closed","other")], False, True)
        self.assertEqual(len(truth),2)
        for p in POLICIES:
            self.assertEqual(replay(stream,p),truth)

    def test_simulation(self):
        events = synthetic()
        s,t,_ = prepare(events,False,False)
        r,u,_ = prepare(events,True,False)
        self.assertEqual(len(t),10000)
        self.assertEqual(t,u)
        self.assertEqual(replay(s,"Priority"), replay(r,"Priority"))


if __name__ == "__main__":
    unittest.main()
