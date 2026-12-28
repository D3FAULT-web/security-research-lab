import csv, json, unittest
from pathlib import Path
from PIL import Image
import pyarrow as pa
from run_benchmark import validate, features, pct


class Replay(unittest.TestCase):
    def test_schema(self):
        for bad in [[0, 2], [0, None], ["0", "1"]]:
            with self.assertRaises(ValueError):
                validate(pa.table({"text": ["one", "two"], "label": bad}), 2)

    def test_features(self):
        self.assertEqual(features("A  a B", "Words"), {"a", "b"})
        self.assertEqual(features("A  b", "Trigrams"), {"a b"})
        self.assertEqual(pct(range(1000, 101000, 1000), 0.99), 99)

    def test_reproduction(self):
        d = json.loads(Path("summary.json").read_text())
        self.assertEqual(d["excluded"], 0)
        self.assertEqual(
            d["fixture_sha256"],
            "2443bb8b442b6b6a916570d513e2ec7646749e13c783b6c33900580a896b255f",
        )
        self.assertEqual(
            d["positive_pairs"]["Held-out"], {"00": 10, "01": 4, "10": 1, "11": 45}
        )
        with open("results.csv") as f:
            table = list(csv.DictReader(f))
        self.assertEqual(len(table), 4)
        expected = [
            (46, 7, 49, 14),
            (49, 9, 47, 11),
            (1353, 25656, 2861, 130),
            (1447, 26698, 1819, 36),
        ]
        for row, r, values in zip(table, d["results"], expected, strict=True):
            self.assertEqual(row, {k: str(v) for k, v in r.items()})
            self.assertEqual(tuple(r[k] for k in ("tp", "fp", "tn", "fn")), values)
            self.assertAlmostEqual(r["recall"] + r["evasion"], 1)
            self.assertTrue(r["p99_us"] >= r["p95_us"] > 0)

    def test_images(self):
        for file, size, n in [
            ("cover_article.png", (1600, 900), 1),
            ("benchmark_chart.png", (1480, 850), 1),
            ("detection_anim.gif", (1000, 540), 4),
        ]:
            with Image.open(file) as img:
                self.assertEqual(img.size, size)
                self.assertEqual(img.n_frames, n)
                for i in range(n):
                    img.seek(i)
                    img.load()
