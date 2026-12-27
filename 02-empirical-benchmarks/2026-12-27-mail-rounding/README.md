# When Rounding Hides Spam

Offline email security benchmark, 27 December 2026. A change in frequency precision altered 180 of 1,238 held-out decisions. A presence bitmap preserved every decision in both workloads.

![Four paths evaluated on held-out messages](benchmark_chart.png)

## Reproduce

Use Python 3.12 and DejaVu Sans regular and bold. From this directory run

```sh
python -m pip install --only-binary=:all: Pillow==12.2.0
python generate_dataset.py
python run_benchmark.py
python render_visuals.py
python -m unittest -v
```

The first command installs the rendering dependency. All subsequent steps work offline. The generator replaces events.jsonl with 30,000 synthetic gateway records using seed 271226. The benchmark writes results.csv and summary.json. Rendering regenerates the PNGs and GIF. Archive the original output before replay if you need its host-specific timing. The workflow at the repository root runs these checks on an isolated runner. No production systems or mail content are needed.

## Data and design

Hopkins, M., Reeber, E., Forman, G., & Suermondt, J. (1999). [Spambase](https://doi.org/10.24432/C53G6X), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Documentation](https://archive.ics.uci.edu/dataset/94/spambase) · [Source ZIP](https://archive.ics.uci.edu/static/public/94/spambase.zip).

spambase.data.gz repackages the original numeric file without changing its decompressed bytes. The generator checks its SHA-256, field count, ranges and labels. Derived events resample training frequencies with jitter and scaling. Each simulated 3,000-event cycle has 300 events with spam probability 25%, then 2,700 at 3%. These are design choices. Tier zero is legitimate. Positive tiers have equal conditional probability. The first byte of SHA-256 over the Python representation of the 54-frequency tuple assigns values below 64 to evaluation. Identical inputs cannot cross partitions.

Read [the article](article.md) for model equations, sensitivity analysis, latency boundaries, bootstrap and limitations. Results use ratios from zero to one. Flips count disagreements with Native. The evasion field measures misses. No active evasion is tested.

## Editorial assets

[COVER_IMAGE_PROMPT]

Create a cinematic 16:9 editorial photograph for an email telemetry study. A macro view of a fine luminous turquoise oscilloscope trace reflected on the dark glass of a physical lab instrument, with a second amber stair-stepped trace just underneath. Deep navy, shallow focus, subtle dust and authentic optical texture, quiet laboratory. No typography, no letters, no numbers, no logos, no people, no watermark.

Editorial alt text — A turquoise trace and a stepped amber trace glow on a laboratory oscilloscope.

Editorial caption — AI-generated editorial illustration of a signal and its rounded representation.

Generated cover alt text — When Rounding Hides Spam, above smooth and stepped waveforms on a navy grid.

Generated cover caption — Programmatic illustration for the UCI Spambase and synthetic gateway benchmark. The waves are illustrative.

The optional AI photograph is distributed in the companion ZIP. Insert editorial.png at the first marker, benchmark_chart.png at the second and detection_anim.gif at the third. Keep the disclosure and publish free of charge under [Medium’s AI policy](https://help.medium.com/hc/en-us/articles/22576852947223-Artificial-Intelligence-AI-content-policy).
