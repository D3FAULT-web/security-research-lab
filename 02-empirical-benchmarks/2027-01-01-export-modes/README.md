# Two permission checks per export

EM1 v1.0.0 • 1 January 2027 • Linux filesystem controls

A service creates private files (0600) and files readable by its group (0640). Which policy meets both contracts as threads overlap? The controls operate on new empty files inside a disposable 0700 directory. The measured outcome is the mode returned by fstat, including the first observable mode before descriptor promotion. There were no real readers.

**Use explicit creation modes under a stable 0027 mask.** If 0077 must stay in place, create at 0600 and use fchmod on the open descriptor for approved group handoffs. Verify the resulting mode before release. A common lock also worked in this closed process, provided every mask user cooperates. Always-private meets a private-only contract. Avoid scoped mask changes in concurrent handlers.

![Throughput and group read errors](benchmark_chart.png)

## Primary acquisition

Each row covers 24 fresh processes and 12,288 files, half per class. Throughput and costs are medians of block statistics. Times include two fstat checks. The reported p95 is the median block p95. Every eight-thread arm had median peak RSS 13,440 KiB. Zero syscall failures.

|Eight threads, 0027|Extra group reads|Missing group reads|Files/s|CPU µs/file|p95 µs|
|---|---:|---:|---:|---:|---:|
|Explicit mode|0|0|29,296|60.0|956|
|Locked mask|0|0|26,176|37.9|1,216|
|Private then promote|0|0|25,782|74.5|986|
|Unlocked mask|617|560|25,100|70.3|975|
|Always private|0|6,144|28,697|59.0|818|

Unlocked scoped changes passed with one thread. At eight, all 24 blocks showed extra group read (7–39 each). The ending mask differed from its starting value in 13 blocks. At this mix the observed counts scale to about 5,021 over-permissive files and 4,557 failed handoffs per 100,000. For local unit costs E per excess grant and B per blocked handoff, budget 5021 E + 4557 B for this scenario. No actual disclosure or monetary loss was measured.

Explicit led locked by 11.9% in eight-thread median throughput, but the paired 95% interval ran from −21.7% to +28.5%. One thread gave 157,689 files/s for explicit versus 154,009 for promotion, with a relative interval of −18.6% to +24.4%. Neither lower bound clears +10%. Locked consumed less median CPU at eight threads, a descriptive observation. A second full acquisition found 586 extra and 554 missing group bits at eight threads with unlocked changes. No pooled speed estimate.

## Secondary stress only

|Workload|Unlocked extra / missing|Effect on explicit creation|
|---|---:|---|
|Rare private|1 / 1|Passed, only nine private files|
|Midpoint drift|227 / 214|Passed|
|0077 start|218 / 200|All 2,088 shared files lost group read|
|0000 start|209 / 173|Passed|

A mask can strip a requested bit. Under 0077, both the locked switch and promotion passed. Locked ranked first there and promotion led on repeat. Neither established a useful speed lead. The rare workload also changed leaders and provided too few private cases for a reliable safety claim. Results apply to these specific masks. A mask stripping owner bits needs separate handling.

## Reproduction

Linux, CPython 3.12.16 standard library only. Use an isolated host with tmpfs at /tmp and no default ACL for comparable measurements. A different CI filesystem provides functional checks only. Run from the study directory. Keep the two archived acquisitions unchanged.

~~~sh
work=$(mktemp -d)
python3 -m venv --without-pip "$work/env"
export PATH="$work/env/bin:$PATH"
sh check.sh
mkdir "$work/new"
cp *.py protocol.* "$work/new/"
(cd "$work/new" && python -B run_benchmark.py && python -B verify.py)
~~~

The verifier checks assignments, cardinality, errors, mode contracts, outcomes and speed ordering independently, then repeats the bootstrap and compares CSV and JSON bytes. A fresh measurement should vary. CI does not demand a race or a particular ranking. Optional chart rendering uses Pillow 13.0.0 (requirements-visuals.txt) and system DejaVu Sans regular and bold with python render_visuals.py.

See [protocol](protocol.md), [data and licensing](manifest.md), [source evidence](claims.md) and [summary](summary.json). AI assisted design, code, analysis and writing. This benchmark changes the calling process mask in disposable workers. Do not import its trial runner into a service.
