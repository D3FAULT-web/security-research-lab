# What 97% Precision Hid in the Logs

An experimental comparison of severity filtering, a benign signature veto and multinomial naive Bayes. Read [the article](article.md) and [cover notes](COVER.md). The data describes operational alerts, with no attribution to attacks.

![Holdout metrics](benchmark_chart.png)

## Reproduce

Extract the archive at the repository root, including the hidden .github directory. Run these commands from the repository root with Python 3.12 on Linux.

```bash
cd 02-empirical-benchmarks/2026-12-23-fatal-alerts
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate_dataset.py
python run_benchmark.py
python render_visuals.py
python verify.py
```

The first benchmark run needs HTTPS access to the [Loghub BGL sample](https://raw.githubusercontent.com/logpai/loghub/master/BGL/BGL_2k.log_structured.csv). The loader checks the CSV header, row sequence, required fields, timestamps, count and SHA-256. A changed upstream snapshot stops the run. Restore the original bytes from a trusted cache before comparing with the article. See [label documentation](https://github.com/logpai/loghub/blob/master/BGL/README.md) and [Loghub conditions of use](https://github.com/logpai/loghub). The raw sample is excluded from this archive.

The seeded JSONL generator writes 40,000 rows locally. It uses harmless dummy payloads and hidden alert tiers. Run the scripts in order. Reruns overwrite generated outputs. Keep an original copy for timing comparisons. The included report used Python 3.12.16, Pillow 13.0.0 and Matplotlib 3.10.8. Timings vary with the host. The cover title and article describe the original run.

## Inspect the evidence

- results.csv contains six policy summaries. Rates are fractions. Latencies are microseconds.
- predictions.csv contains chronological ranks, true groups, binary truth and decisions. A dash denotes a benign BGL row. Synthetic group zero is benign.
- summary.json contains input hashes, environment, per-pass P99 values, category totals and paired block bootstrap percentile ranges for total flags removed relative to Fatal. All three policies share the same severity gate, so the flag difference counts suppressed records.
- verify.py recomputes confusion counts from the replay, checks CSV against JSON and decodes the images. Run with assertions enabled.
- cover_article.png, benchmark_chart.png and detection_anim.gif correspond to the article markers in order. editorial.png is an alternative AI-generated image.

## GitHub Actions

The root workflow runs on relevant pushes and manual dispatch. Download the log-alert-benchmark artifact from the completed run. It contains the three generated visuals, both CSV files and the JSON report. Actions discovers workflows only under the repository root. No publication credentials are needed.

## Sources

Oliner and Stearley, [What Supercomputers Say](https://ieeexplore.ieee.org/document/4273008/), DSN 2007. Zhu et al., [Loghub](https://arxiv.org/abs/2008.06448), ISSRE 2023. See the article for limitations, algorithm definitions and the chronological split.
