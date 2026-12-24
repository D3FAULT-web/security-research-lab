import unittest
from study import Discovery, run, summarize


class TestDiscovery(unittest.TestCase):
    def test_revocation(self):
        for mode, leaked in [('ttl',1),('lag3',1),('fresh',0),('epoch',0)]:
            lab = Discovery(16,mode)
            lab.task(11,'a',0,False)
            self.assertEqual(lab.task(12,'a',0,False)['revoked'],leaked)

    def test_isolation_and_refresh(self):
        lab = Discovery(4,'epoch')
        self.assertEqual(lab.task(17,'a',2,False)['hits'],0)
        self.assertEqual(lab.task(17,'a',2,False)['hits'],1)
        self.assertEqual(lab.task(17,'b',2,False)['hits'],0)
        self.assertEqual(lab.task(18,'a',2,False)['stale'],0)

    def test_retry(self):
        rec = Discovery(16,'epoch').task(0,'b',3,True)
        self.assertEqual((rec['calls'],rec['ok']),(2,1))

    def test_full_trace(self):
        data = run()
        self.assertEqual(len(data),7680)
        for r in data:
            self.assertFalse(r['foreign'])
            if r['mode'] in ('epoch','fresh'):
                self.assertEqual((r['revoked'],r['stale'],r['ok']),(0,0,r['eligible']))
        self.assertEqual(len(summarize(data)),16)
