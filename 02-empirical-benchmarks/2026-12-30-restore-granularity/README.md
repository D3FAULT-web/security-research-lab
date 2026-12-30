# Restore granularity | RS2-RG-1

How many small files should share a recovery unit? In this measured mirror, eight is the smallest-storage tested layout under a 5% single-member loss budget. The budget allows 15 missing files. A 32-file unit can exceed it by 17. One monolithic member saves another 42,007 bytes over eight but can leave zero accepted files.

![Recovery trade-off](Restore-Granularity.png)

| Files per member | Stored B | Worst missing | First ms | Warm ms | Warm CPU ms | p95 ms | MiB/s |
|---|---:|---:|---:|---:|---:|---:|---:|
|1|206507|1|4.601|4.729|4.717|9.264|79.5|
|8|137533|8|2.298|2.121|2.123|3.969|177.2|
|32|110893|32|1.766|1.740|1.740|3.878|216.0|
|All|95526|312|1.624|1.480|1.482|3.412|254.0|

Exact thresholds in missing files: 0 infeasible, 1–7 individual, 8–31 eight, 32–311 thirty-two, 312 all. Adding 4096 bytes per unit leaves the ranking intact. These are discrete choices. Intermediate sizes could improve it. Tolerating 10% still rules out 32. A complete snapshot requires another recovery mechanism.

The eight-file layout saved 68,974 bytes and a median paired 2.740 ms per restore (95% block bootstrap 2.166–3.143). Peaks tied at 17,356 KiB. Linux process high-water marks include interpreter, corpus preparation and possibly inherited peaks. They cannot resolve incremental memory here. Times exclude reading stored blocks, forming groups, catalog lookups and writing restored files. Input validation follows each timed call. Warm p95 pools 400 calls per arm for description only. First means first restore after packing. Fresh repeat warm medians in row order were 4.351, 2.245, 1.494 and 1.436 ms. No timing threshold is used to select a winner.

## Independent replay
Use a clean Linux directory. Only Python standard library is required. Reference runtime CPython 3.12.16, zlib 1.4, Linux x86_64. Different compressors may produce different bytes. CI uses Ubuntu 24.04 system Python for portability and checks its own regenerated fingerprints. Optional graphic uses Pillow==13.0.0 and DejaVu Sans regular/bold. Keep assertions enabled.

```sh
sha256sum -c checksums.sha256
python3 -m venv --without-pip /tmp/rg-env
export PATH="/tmp/rg-env/bin:$PATH"
python -B -m unittest -v
python -B verify.py
mkdir replay
cp *.py corpus.gz manifest.json replay/
cd replay
python -B run_benchmark.py
python -B verify.py --replay
cmp drills.csv ../drills.csv
cmp stress.csv ../stress.csv
```

The last two comparisons apply on the reference stack. To verify repeat, copy repeat/*.csv and repeat/*.json into a copy of the original study and run verify.py there. To render, run python render_visuals.py in the original with Pillow installed. A fresh clean repeat matched both deterministic CSVs. protocol.md was frozen before capture (SHA-256 3bbf25553ca7cab45653e4665c518feb2608a125d953fd283e6edc9fdba2925b).

## Data manifest
See claims.md for sources and license. On 2026-12-30 capture.py read /usr/share/zoneinfo, a local 2026c posix_only installation. Optional recapture in an empty directory requires this installation. The included corpus.gz is gzip JSON mapping names to base64 original bytes including zone1970.tab. manifest.json maps these names to [byte count, SHA-256]. All 312 listed keys parse as TZif, 394179 bytes total, zero missing or duplicate files. Alias trees and files outside this geographic table are excluded by scope. Binary, small and repetitive, these records favor shared compression. Exact identity against original bytes supplies the oracle. No learned labels or train/test split.

Arm 0 means all. results.csv identifies block, randomized position, layout and call (0 first, 1–10 warm). drills.csv records compressed lengths excluding index, digest and rejected file counts for both checks. stress.csv contains loss histograms and strict 5% exceedance counts out of 2500. generate_dataset.py is imported by the runner. Simulation uses fractional positions shared across arms in compressed payload space excluding the intact index. At 320 records with 10% noise, four one-byte faults breached the cap in 2488/2500 draws at eight and 0/2500 individually. At 3200 records neither breached. With one 4096-byte burst at 320 and 10% noise both breached 2372 times. The individual layout cannot guarantee the cap under bursts. See protocol.md for constraints and claims.md for exclusions.

Original study scripts and measurements released under CC0-1.0 (https://creativecommons.org/publicdomain/zero/1.0/). Source data remain public domain. AI assisted design, implementation and writing.
