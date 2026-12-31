# When can an audit writer issue a receipt?

AA1 v1.0.0 • 31 December 2026 • Linux, one warm writer, generated traffic and actual disk synchronization calls.

**No tested policy met the 5 ms median-of-trial-p95 budget.** Both runs selected groups of 16 at 40 ms for these finite bursts. None met 1 ms. At 16,000/s both grouped policies use identical batches. Treat the numerical tie-break as timing variation. No policy demonstrated sustained 16,000/s capacity.

![First run with block bootstrap intervals](benchmark_chart.png)

|Offered/s|Receipt rule|First p95 ms [95% interval]|Repeat p95 ms|First completed/s|CPU ms/1k|Syncs/1k|
|---:|---|---:|---:|---:|---:|---:|
|500|Each|61.57 [34.31,101.75]|61.62|464|229.0|1000|
|500|2 ms deadline|18.04 [12.72,48.13]|14.72|500|131.4|500|
|500|16|33.05 [32.79,33.89]|33.75|498|26.7|62.5|
|16000|Each|513.79 [428.19,605.89]|553.97|566|200.6|1000|
|16000|2 ms deadline|21.60 [17.64,35.57]|24.05|7763|11.8|62.5|
|16000|16|16.61 [11.99,32.37]|23.17|8632|13.9|62.5|

Columns except repeat describe first-run medians. All six first-run median peak child RSS values were 7,472 KiB. No failed trials. Each run has 24 blocks, 144 writer processes and 46,080 measured events. The repeat is a same-host reproducibility check, kept separate. The bootstrap assumes exchangeable blocks. Adjacent trials may share storage conditions. Each interval describes the median trial p95, never an individual receipt guarantee.

## Operating limits

At 500/s the deadline rule pairs arrivals exactly 2 ms apart. Relative to single sync, the median paired p95 difference was −39.95 ms [−78.84, −3.27]. Full groups cut requests by 93.75% versus single but the first record waits 30 ms just to fill. For a budget between 18.05 and 33.05 ms only deadline passes by first-run point estimates. Its interval crosses that range and even 40 ms. At 40 ms full batches pass in both runs with intervals below budget. Charging per late record changes the picture. Full batches yielded 7,040 of 7,680 receipts over 5 ms versus 2,855 with pairs, or 4,185 extra late receipts for 3,360 fewer sync calls. A single sync per event avoids holding a partial group and suits callers unable to retain pending records, at a substantial queueing cost here.

At 16,000/s a batch fills in 0.9375 ms. Full groups reduced median paired p95 by 491.89 ms [421.47,572.71] against single. The first run completed about 7,368 fewer events/s than offered at the full-group median. A sustained deployment needs a separate capacity test. For irregular arrivals use a real timer and a shutdown policy. This experiment uses predetermined groups based on periodic arrivals, with no dynamic coalescing when behind. It includes scheduler delay and backlog, excludes IPC delivery, uses a warm file and charges time through the last sync. Counting from the first event at zero can slightly inflate short-run throughput.

## Separate exit stress test

64 controlled exits per rule per run. Early receipts lost 1,056 acknowledged records across 64 cases, worst 32. Flush-only and each sync lost zero with none pending. Both grouped rules lost zero acknowledged records with 480 pending per rule, up to 15 per exit. A sender must retain these and handle duplicate retries. The exit grid was byte-identical on repetition. These are conditional counts across constructed cases, never annual failure estimates. An exit leaves the OS running. Flush-only cannot be certified for a power cut from this evidence. See [claims](claims.md), [manifest](manifest.md) and [protocol](protocol.md).

## Clean reproduction

Linux with CPython 3.12.16, standard library only. Run in this folder on a local filesystem with enough free space. CI uses Ubuntu 24.04 system Python 3.12 and checks invariants rather than matching host speed.

```sh
set -eu
sha256sum -c checksums.sha256
python3 -m venv --without-pip .venv
. .venv/bin/activate
python -B -m unittest -v
python -B verify.py raw
python -B verify.py repeat
python -B run_benchmark.py fresh
python -B analyze.py fresh
python -B verify.py fresh
```

Use a new output directory per collection. The two archived collections used raw as their output name in separate directories. To rebuild either summary in a copy, run python -B analyze.py on the copied directory. generate_dataset.py emits the order and supplies inputs directly. Optional figure rendering uses python render_visuals.py in a separate environment with requirements-visuals.txt and system DejaVu Sans. It reads raw/summary.json. No Docker service or network required. AI assisted implementation, analysis and writing.
