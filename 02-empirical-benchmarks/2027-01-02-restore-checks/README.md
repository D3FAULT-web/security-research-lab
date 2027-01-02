# The restore checks that disagree

RS2-20270102 · v1.0 · 2 January 2027

For this catalog, use quick_check plus foreign_key_check when broken references are the required fault class and index order is independently assured. Use integrity_check plus foreign_key_check when both classes must be caught. None of the four can establish that an otherwise valid value is the one intended. Compare against a separately trusted reference for that requirement.

![Elapsed time and separate fixture outcomes](benchmark_chart.png)

## Primary measurements

Warm local filesystem, fresh workers, one 12,210,176-byte SQLite reference catalog built from 143,041 real Unicode records. No failed checks in 128 measured calls. Intervals are paired-design block resamples, conditional on this host. p90 is descriptive.

| Arm | PRAGMAs | Median ms [95%] | p90 ms | CPU ms | M rows/s |
|---|---|---:|---:|---:|---:|
| Q | quick_check | 22.68 [21.99, 23.76] | 30.44 | 22.68 | 6.31 |
| QF | quick_check + foreign_key_check | 34.51 [32.77, 36.21] | 40.06 | 34.50 | 4.14 |
| I | integrity_check | 115.46 [112.95, 117.29] | 124.80 | 115.41 | 1.24 |
| IF | integrity_check + foreign_key_check | 136.69 [132.87, 139.53] | 144.37 | 136.63 | 1.05 |

Median within-block I minus QF was **80.76 ms** [78.62, 83.66], clearing the 10 ms margin. Adding FK cost 11.39 ms [10.49, 12.89] on Q and 21.29 ms [14.41, 23.73] on I. Effective throughput counts entries once per validation. All VmHWM measurements read 21,888 KiB in raw, so memory differences remain unresolved.

The first complete measurement (pilot) had flat 67,348 KiB process maxima, potentially inherited. We retained it and reran unchanged checks with a different memory counter (raw), then replicated (replay). I minus QF was 86.28 and 84.56 ms respectively in pilot and replay. No pooling. File temperature, guest load and interpreter overhead limit transfer.

## Secondary fixtures only

24 catalogs × five conditions × four arms. Counts for any injected change. Precision undefined when no alarms. All FPRs 0/24. These are related fixtures, not independent draws from an incident population.

| Arm | TP | FN | FP | TN | Precision | Recall | Alerts per 120 | Orphan / order / both / value detected out of 24 each |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Q | 0 | 96 | 0 | 24 | — | 0% | 0 | 0 / 0 / 0 / 0 |
| QF | 48 | 48 | 0 | 24 | 100% | 50% | 48 | 24 / 0 / 24 / 0 |
| I | 48 | 48 | 0 | 24 | 100% | 50% | 48 | 0 / 24 / 24 / 0 |
| IF | 72 | 24 | 0 | 24 | 100% | 75% | 72 | 24 / 24 / 24 / 0 |

The combined case counts a rejection once even when only one defect is reported. The named faults are narrow. Q was not tested on damaged pages. A reversed comparator is an extreme version change. This is not a test of arbitrary index corruption.

## When the choice flips

Assume o orphan-only and i order-only cases per 10,000 restores, no other errors, and 100 seconds of equivalent delay per miss. Add 10(o+i), 10i, 10o or zero ms respectively to Q, QF, I and IF medians. Expected alerts are 0, o, i and o+i per 10,000 under those assumptions. No review cost included. Minimize across all four. At (0,0), (10,0), (0,100), (100,100) the respective choices are Q, QF, I and IF. At (100,100), Q would cost 1,885.98 ms more per restore than IF, about 5.24 equivalent hours over 10,000.

Pairwise switch rates per 10,000 from differences of medians, with exploratory 95% resampling intervals from eight contiguous groups of four blocks to probe drift

| Upgrade | Fault rate | Threshold [95%] |
|---|---|---|
| Q → QF | o | 1.184 [1.013, 1.406] |
| I → IF | o | 2.123 [1.897, 2.471] |
| Q → I | i | 9.278 [9.000, 9.481] |
| QF → IF | i | 10.218 [9.854, 10.604] |

Multiply thresholds by 100 divided by loss in seconds. These modeled rates are not measured prevalence. At (10,10), raw favors QF by 2.18 ms over IF while replay favors IF by 1.43 ms. Near this boundary the ranking is too unstable to justify dropping a required control. The difference of medians for pricing differs from the median of paired differences for the primary hypothesis.

## Reproduction

Run from this directory on Linux with Python 3.12, SQLite and venv. Use a new output path. No network needed for measurements. Do not disable assertions.

~~~sh
python3.12 -m venv --without-pip /tmp/restore-env
export PATH="/tmp/restore-env/bin:$PATH"
sha256sum -c SHA256SUMS
python -B -m unittest -v
python -B generate_dataset.py
for series in pilot raw replay; do python -B verify.py "$series"; done
python -B run_benchmark.py fresh
python -B verify.py fresh
cmp raw/stress.csv fresh/stress.csv
~~~

Check fresh/summary.json for local rankings. Timings should vary. For optional chart regeneration use a Python environment with pip, install requirements.lock and DejaVu Sans, then run python render_visuals.py. See protocol.md, data-manifest.md, claims.md, raw/manifest.json, raw/results.csv, raw/stress.csv and raw/summary.json. A static chart keeps the paired intervals and coverage visible together.
