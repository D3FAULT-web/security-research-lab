import csv
import json
import unittest
from pathlib import Path
from PIL import Image
from generate_dataset import parse, split
from run_benchmark import bitmap, presence, rounded, quantile


class Checks(unittest.TestCase):
    def test_schema(self):
        for row in [[], ['nan']*57+['1'], ['0']*57+['X'], ['101']*57+['0']]:
            with self.assertRaises(ValueError):
                parse(row)

    def test_groups(self):
        a,b = split()
        self.assertFalse({x for x,y in a} & {x for x,y in b})
        self.assertEqual((len(a),len(b)), (3363,1238))

    def test_boundary(self):
        self.assertEqual(rounded([0,.499,.5]), (False,False,True))
        self.assertEqual(quantile(range(1,101),.95),95)
        for group in split():
            for x,y in group:
                self.assertEqual(presence(x),bitmap(x))

    def test_results(self):
        data = json.loads(Path('summary.json').read_text())
        with open('results.csv') as f:
            table = list(csv.DictReader(f))
        expected = [(365,43),(219,9),(405,72),(365,43),
                    (1264,1983),(381,337),(1122,2716),(1264,1983)]
        self.assertEqual(len(data['results']),8)
        self.assertEqual(len(table),8)
        for i,r in enumerate(data['results']):
            self.assertEqual(table[i],{k:str(v) for k,v in r.items()})
            self.assertEqual((r['tp'],r['fp']),expected[i])
            self.assertEqual(r['tp']+r['fn'],455 if i<4 else 1572)
            self.assertEqual(r['fp']+r['tn'],783 if i<4 else 28428)
            self.assertAlmostEqual(r['recall']+r['evasion_rate'],1)
            self.assertAlmostEqual(r['precision'],r['tp']/sum(expected[i]))
            self.assertAlmostEqual(r['fpr'],r['fp']/(r['fp']+r['tn']))
            self.assertTrue(0 < r['p95_us'] <= r['p99_us'])
        self.assertLess(data['rounded_minus_native_recall_ci95'][1],0)

    def test_art(self):
        for path,size,n in [('cover_article.png',(1600,900),1),
                            ('benchmark_chart.png',(1400,870),1),
                            ('detection_anim.gif',(920,520),30)]:
            with Image.open(path) as im:
                self.assertEqual(im.size,size)
                self.assertEqual(im.n_frames,n)
                for i in range(n):
                    im.seek(i)
                    im.load()
