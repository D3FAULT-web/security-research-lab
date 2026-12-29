# When a restored SQLite snapshot still carries expired IDs

**Decision for a populated database with secure_delete previously OFF:** use VACUUM INTO for a separate export if even one retained whole content ID is unacceptable. Verify the finished copy before release. All 192 primary snapshots restored correctly. Only the rebuild passed the byte rule in all 64 layouts. This is a single-host lab measurement on public data.

![Deleted ID counts and elapsed time](benchmark_chart.png)

## Primary observations

32 randomized blocks per purge. Time includes committed deletion and snapshot. Intervals in the table cover the mean percentage of targeted IDs found across layouts. P95 is a descriptive second-largest observation, with few tail samples.

|Target|Method|Files with hits|Mean hit % [95%]|Mean / p95 ms|CPU ms|Mean KiB|Live rows/s|
|---|---|---:|---:|---:|---:|---:|---:|
|10%|OFF backup|32/32|82.92 [81.25,84.59]|21.92 / 41.20|5.48|606.63|17885|
|10%|ON at purge|9/32|0.80 [0.36,1.31]|22.31 / 51.82|5.57|606.63|17570|
|10%|Rebuild|0/32|0 [0,0]|26.34 / 81.12|6.75|545.50|14881|
|80%|OFF backup|32/32|82.53 [81.94,83.14]|26.98 / 57.48|6.08|607.38|3225|
|80%|ON at purge|30/32|0.66 [0.55,0.75]|27.59 / 56.11|7.43|607.38|3154|
|80%|Rebuild|0/32|0 [0,0]|25.55 / 46.71|5.19|127.00|3405|

Zero bootstrap spread reflects identical outcomes. Even with 0/32 failures the one-sided 95% binomial upper bound is 8.94% per cell under independent draws from the same layout process. Mean process peak was 16.96–17.20 MiB across primary arms, including earlier work in each process. Do not attribute small RAM differences to the method.

## What changes the choice?

For internal copies where retention of residual bytes is expressly permitted, OFF is a simple baseline. ON at purge substantially reduced matches but failed the export rule. Rebuild removes the dependence on having enabled the setting during ingestion in this fixture. For a new database, test ON from creation before relying on page backup. That arm has exploratory evidence only.

Paired local ON minus rebuild was −4.03 ms [−11.83, 2.53] at 10% and +2.04 ms [−4.54, 8.96] at 80%. Neither met the precision goal. Serial transfer adds 1000 × MiB / rate to elapsed ms. At 10%, mean time favors ON locally and rebuild below 14.81 MiB/s. The switch is unstable since the local interval spans zero. At 1 MiB/s rebuilding saves 55.66 ms [47.00, 62.79]. At 80% it saves 480.38 KiB per export and 48.95 ms [42.32, 56.03] at 10 MiB/s. These are modeled links. A faster unsafe choice still fails the gate. Costs of disclosure in money were not measured.

## Separate synthetic stress results

|Payload × count|Target|OFF hits|Late ON hits|Rebuild hits|Probes per method|Local ON minus rebuild ms [95%]|
|---|---|---:|---:|---:|---:|---:|
|128 B × 256|10%|800|768|0|800|0.92 [−1.74,4.26]|
|128 B × 256|80%|5856|768|0|6528|−0.49 [−3.85,2.78]|
|2048 B × 1024|10%|3200|0|0|3264|2.46 [−7.64,11.68]|
|2048 B × 1024|80%|26112|0|0|26208|32.68 [23.99,41.79]|

Both controls qualified on large blobs. At 10% the local result was inconclusive and 10 MiB/s favored rebuild by 42.30 ms [32.20,51.53]. At 80% rebuild also won locally. Small-blob 80% has a descriptive 64.34 MiB/s crossover with late ON disqualified. No reliable local advantage for late ON emerged.

## Failed expectation and follow-up

A smoke test assuming zero late-ON matches failed (seed 440, 80%, IDs 1 and 2). The test now checks restore and control behavior. Eligibility is computed from actual observations. No main trials dropped or threshold changed. See ablation.md. In 64 public layouts all 84 retained late-ON IDs had multiple original occurrences. Enabling ON before insertion yielded zero extra copies and zero hits. Small synthetic trials moved from 1,536 hits to zero. This does not identify the internal cause or prove secure physical deletion.

## Replay

Run from this folder on Linux with CPython 3.12.16 and SQLite 3.55.0 for exact comparison. Standard library only. Recorded kernel and build flags are in evidence/env.json. Measurement used ext4 on a shared x86_64 AMD EPYC 9V74 guest. The measured build defaulted to OFF. Replay sets that initial value explicitly for portability. A fresh process starts each block. Files are copied into warm cache, with no guarantee of physical disk flush beyond SQLite and OS behavior. Unit tests and the follow-up overlapped part of measurement, increasing potential timing noise. The chart uses optional Pillow 13.0.0 with DejaVu Sans.

```sh
python3 -m venv --without-pip .venv
. .venv/bin/activate
sha256sum -c checksums.sha256
python -m unittest -v
python generate_dataset.py
python verify.py evidence
python independent.py
python run_benchmark.py replay
python verify.py replay --write
python ablation.py replay/ablation.csv
python crosscheck.py replay
# Optional in a separate environment with requirements.txt installed
python3 render_visuals.py
```

Use a fresh output directory per replay. verify.py recalculates estimates and rankings from CSV. Summary arrays are mean, lower, upper, followed by the export decision for delta_ms. crosscheck.py checks ablation linkage and compares all output hashes on matching SQLite versions. Different builds and storage can change outcomes. CI uses hosted Python 3.12 for portability. No Docker service required.

See protocol.md, manifest.md and claims.md for provenance and assumptions. No conclusions about WAL, journals, free disk space, historical backups, partial identifiers, crash recovery, virtual tables, encrypted databases or live production traffic. AI assisted implementation, analysis and writing.
