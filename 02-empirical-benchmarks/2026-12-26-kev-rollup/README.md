# What One Ticket Hides

A defensive audit of label preservation in ticket exports. On 26 December 2026, the 30-day First replay changed 115 assignments while moving the positive count by only three. See [the article](article.md) and [cover notes](COVER.md).

![Known flags lost and Unknown records promoted by policy](benchmark_chart.png)

## Reproduce offline after installation

Use Python 3.12 on Linux with DejaVu Sans and its bold face installed (fonts-dejavu-core). From this directory run

```sh
python -m pip install --only-binary=:all: -r requirements.txt
python generate_dataset.py
python run_benchmark.py
python sensitivity.py
python render_visuals.py
python verify.py
```

The generator writes events.jsonl with seed 20261226. The benchmark writes results.csv and summary.json including fixture hashes, counts, ratios and nanosecond timings. Timings vary with the machine. Preserve a copy before rerunning for comparisons. The sensitivity script writes offsets.csv. The verifier checks both fixture fingerprints, recomputes grouped counts independently, compares CSV and JSON, and decodes all frames. Use ordinary Python with assertions enabled.

## Evidence and limits

The included kev.csv is a five-column projection of the [official CISA mirror](https://github.com/cisagov/kev-data/blob/develop/known_exploited_vulnerabilities.csv), distributed under [CC0 1.0](https://github.com/cisagov/kev-data/blob/develop/LICENSE). Original Git blob ec537d5d88fca959982a3e1bd4fbedaf0fff76d3. To rebuild the projection from an archived copy, pass the original CSV path as the only argument to run_benchmark.py. Different revisions fail closed. No network calls are needed for data.

The positive class is an existing Known field or synthetic evidence flag. Unknown is the reference negative for label preservation only. The benchmark measures errors in copying ticket metadata to member records. Split is a lossless control. See article.md for formulas, ordering, bucket boundaries and latency scope. No live endpoint data or executable payloads are used.

The root workflow uses read-only checkout, a hosted Ubuntu runner and a ten-minute limit. It replays on scoped main pushes, same-repository pull requests and manual dispatch. The separately supplied editorial photograph is optional and independent of the generated telemetry cover.
