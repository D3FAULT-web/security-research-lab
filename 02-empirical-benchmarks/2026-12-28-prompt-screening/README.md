# The Ten Prompts Both Filters Missed

28 December 2026 · Offline prompt screening for review queues. The two nearest-centroid screens share 10 misses among 60 positives. Character trigrams recover four word misses while losing one word hit. See [the manuscript](article.md), [measurements](results.csv) and [paired counts](summary.json).

## Reproduce

Use Python 3.12 with DejaVu Sans installed on Ubuntu (fonts-dejavu-core). From this folder in a fresh virtual environment run

```sh
python -m pip install --only-binary=:all: -r requirements.txt
python generate_dataset.py
python run_benchmark.py
python paired.py
python render_visuals.py
python -m unittest -v
```

The original capture used PyArrow 25.0.1 and Pillow 13.0.0. A second isolated replay with the pinned CI dependencies verified identical decisions by aggregate counts. Timing and image bytes can vary. The scripts regenerate the CSV, JSON and figures in place. Use a scratch copy to preserve the original timing capture.

## Provenance and controls

Source — [deepset/prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections), accessed 28 December 2026. [Dataset card](https://huggingface.co/datasets/deepset/prompt-injections/blob/main/README.md) lists Apache-2.0 in top-level metadata and CC BY 4.0 in dataset_info. Credit to deepset. Only derived counts and timings are included. See [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).

The loader accepts local copies under the exact filenames in run_benchmark.py or downloads the two official Parquet files. Both paths verify fixed SHA-256 digests before parsing. It checks the schema, lengths, nulls, labels and normalized train/test overlap. Treat raw texts as untrusted data. No prompt is sent to a model, shell or external system. Keep the raw files and gateway.jsonl local.

Synthetic seed 281226. A 5% Bernoulli draw selects a risk report, then one of three equally likely description tiers. Timestamps are jittered. Filler length uses a rounded Gaussian with mean 13 and standard deviation 6, floored at one word. Risk labels indicate simulated reports. Templates and vocabulary create strong dependence between examples. Do not infer deployment performance.

The pair keys use word decision first, trigram decision second. One means flagged. Rates are fractions, latencies are microseconds. The paired test concerns positive rows only. CI checks confusion counts, held-out overlap outcomes, fixture digest, metrics, image decoding and invalid labels. Workflow permissions are read-only. No Docker service is involved.
