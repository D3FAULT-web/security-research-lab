import unittest,tempfile,shutil
from pathlib import Path
from generate_dataset import records,design
from run_benchmark import width,fault
from verify import verify

class Tests(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(set(design())),144)
        self.assertEqual([width('deadline',t) for t in (2000000,62500)], [2,16])
    def test_identity(self):
        r=records(32,64,4)
        self.assertEqual(len(set(r)),32)
        self.assertEqual(sum(map(len,r)),2048)
        self.assertEqual(records(17,64,4),r[:17])
    def test_exit(self):
        with tempfile.TemporaryDirectory() as d:
            for m,ack,got in [('early',17,0),('flush',17,17),('single',17,17),('full',16,16),('deadline',16,16)]:
                self.assertEqual(fault(Path(d)/'audit',records(17,64),m),(ack,got))
    def test_modified_result(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'raw'
            shutil.copytree('raw',base)
            p=base/'results.csv'
            p.write_text(p.read_text().replace('500,','501,',1))
            with self.assertRaises(AssertionError):
                verify(base)
