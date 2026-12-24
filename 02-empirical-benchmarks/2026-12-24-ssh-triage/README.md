# The SSH Failures Hidden in One Second

A paired replay of first, last and failure-priority summaries under second-resolution timestamp ties. See [the article](Medium.md), [results](results.csv) and [machine-readable trace](summary.json).

![Group recall under recorded and reversed tie order](benchmark_chart.png)

## Reproduce

Extract the archive at repository root so the hidden .github directory stays at root. From this study directory, use Python 3.12 on Linux with DejaVu Sans regular and bold (Ubuntu package fonts-dejavu-core), an English or C time locale and HTTPS access to the dataset.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate_dataset.py
python -m unittest -v
python run_benchmark.py
python render_visuals.py
```

The first test or benchmark fetches [Loghub Linux](https://github.com/logpai/loghub/tree/master/Linux) from the [structured CSV](https://raw.githubusercontent.com/logpai/loghub/master/Linux/Linux_2k.log_structured.csv). The original file is excluded from the package. For offline replay place the verified CSV beside the scripts. The reader checks its header, row count, line IDs, dates, host token, fields, selected PIDs and SHA-256. A changed source fails closed. Review upstream changes before changing the digest. See the [Loghub publication](https://arxiv.org/abs/2008.06448) and upstream terms before redistribution.

The simulator emits inert JSONL with a fixed seed. It contacts no hosts. The tier field is scoring metadata and never enters the policy. See Medium.md for the sampling model and its limitations. The run overwrites results and visuals. The article describes the packaged run only. The original editorial illustration is static. The timed section includes Python function calls, prefix matching and dictionary updates with a precomputed key. Pooled nearest-rank percentiles vary across hosts and replays. Counts should remain stable with the same inputs and Python version.

## Audit

Each row in results.csv scores one dataset, order and policy. Fractions range from zero to one. Empty tier counts mean the real dataset has no scenario labels. The summary records input hashes, platform, counts and cumulative hits by first appearance of each positive group using its final decision. The GIF uses that ordering. Tests check all lost pairs, the minute boundary and permutation invariance. The workflow at repository root runs on relevant pushes or manual dispatch and uploads artifacts without committing results.

## Cover assets

**cover_article.png** — Alt text: White title above teal and orange waveforms on a dark telemetry grid. Caption: Two records can share a timestamp and tell different parts of an SSH login story. The waveform is illustrative.

**editorial.png** — Alt text: Folded paper carries fine teal traces and red spikes across a dark workbench. Caption: A fold in the paper hides part of a signal. AI-generated editorial illustration.

[COVER_IMAGE_PROMPT]

Photograph a real security operations workbench in cinematic 16:9 widescreen. Low oblique macro view of a thermal printer feeding a long folding ribbon of ivory paper across a charcoal metal desk in the foreground. On the paper are only fine parallel teal pulse traces and occasional vivid vermilion spikes, like an analog event recorder. Folded layers partly conceal the spikes. Soft out-of-focus lights on dark server rack behind it. Tangible paper grain, raking light, editorial documentary photography, restrained composition. Absolutely no writing, digits, logos, people, watermarks or captions anywhere.
