[INSERT_COVER_IMAGE]

*Two records can share a timestamp and tell different parts of an SSH login story. The waveform is illustrative.*

# The SSH Failures Hidden in One Second

The second and third rows of a public Linux log describe the same process, 19937, at 15:16:02 on June 14. One says `check pass; user unknown`. The next records an explicit authentication failure and a remote host.

Imagine an analyst looking at one summary for that process. If the system keeps the first message, the analyst sees a clue. If it keeps the last, the analyst sees the failure. Both summaries occupy one row. A dashboard tracking only the reduction in log volume would give them identical marks.

I replayed the sample twice. On the second pass I reversed the order of records sharing a second. **All 116 failure groups missed by the first-record policy became misses for the last-record policy.** No event was added or removed.

That result raises two separate questions. Can a summary preserve the evidence? And how much extra work would an analyst face if every preserved failure became an alert?

## A controlled change to the replay

My hypothesis was that an order-sensitive summary would lose failure evidence when several messages shared the same timestamp. A summary that remembers whether it has ever seen a failure should preserve that evidence under either ordering.

The primary input was the [Loghub Linux sample](https://github.com/logpai/loghub/blob/master/Linux/README.md), drawn from a Linux server’s system logs. I used the [structured 2,000-row CSV](https://raw.githubusercontent.com/logpai/loghub/master/Linux/Linux_2k.log_structured.csv). The loader checks the schema and file digest before scoring. It selected 677 records from the SSH PAM component.

I grouped records by host, process ID and fixed clock minute. The sample uses the host token `combo` in its Level column. The parser supplies a common calendar year because the source omits it. Each of the 526 groups received one final Boolean decision. A minute boundary can split a process, and a reused PID can merge unrelated activity. These groups are an explicit unit of analysis with no guarantee of matching complete sessions.

For the reference answer, a group was positive if it contained any of the sample’s explicit SSH failure templates E16 through E19. The policy saw only the key and message text. It tested whether the message began with `authentication failure;`.

I kept the window, inputs, prefix test and scoring rules fixed. First retained the first decision, Last overwrote it on each event, and Priority retained a positive decision once observed. Each replay began with empty state. The baseline sorted by second and then source position. The paired replay changed only that second sort key, reversing source position inside ties.

## The missing 116

[INSERT_BENCHMARK_CHART.png]

*Read each pair horizontally. Teal shows recorded order, orange reverses ties. Compare colors within a policy before comparing policies. The left panel measures evidence retention. The right panel measures recognition of simulated attacks.*

| Linux policy | Recorded hits / 489 | Reversed hits / 489 | Recorded recall |
|---|---:|---:|---:|
| First | 373 | 489 | 76.28% |
| Last | 489 | 373 | 100.00% |
| Priority | 489 | 489 | 100.00% |

I checked every missed group. Each had exactly two messages in the same second, with the unknown-user message first and the explicit failure second. The remaining 373 positive groups survived both orderings. The 37 negative groups produced no false positives under any policy.

That perfect precision deserves skepticism. The template labels and the prefix test describe the same kind of evidence. In this sample, a perfect score means that the summary retained all the explicit failures. **The logs provide no verdict about whether those failures were malicious.** An unknown-user message may also be useful to a human investigator even though this narrow test scores it as negative.

## Why one bit changes the result

Let xᵢ be one when message i matches the prefix and zero otherwise. For a group of n messages, First returns x₁ and Last returns xₙ. Priority returns max(x₁, …, xₙ). For binary inputs that is a logical OR. Reordering the terms or repeating a term leaves the result unchanged.

There is a useful analytical check. If each of the 116 mixed pairs were independently ordered by a fair coin, First would retain an expected 373 + 116/2 = 431 positives, or 88.14%. Last would have the same expectation. That is a model calculation. The experiment measured the two specific orderings in the chart. Neither tells us how often a particular collector reorders its messages.

## What happens when ordinary users mistype a password?

I generated 30,000 synthetic JSON events across 10,000 process groups using seed 20261224. Each group has two to four messages. The generator assigns 94% probability to ordinary activity and 2% each to three attack scenarios. The actual draw produced 9,408 routine groups and 592 attack groups.

Routine activity includes normal sessions, failed attempts followed by successful opens, and unknown-user noise. The three attack scenarios model a single failure following an unknown-user message, repeated failures, and partial telemetry where the explicit failure can be absent. Extra connection messages vary the position of the evidence. Rounded Gaussian delays are clipped to zero through three seconds. Each simulated PID stays in one minute to isolate message selection from boundary errors.

Here the reference is the assigned scenario. The policy never sees that label.

| Recorded order | TP | FP | FN | TN | Recall | Precision | FPR | Miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| First | 194 | 181 | 398 | 9,227 | 32.77% | 51.73% | 1.92% | 67.23% |
| Last | 385 | 0 | 207 | 9,408 | 65.03% | 100.00% | 0.00% | 34.97% |
| Priority | 497 | 367 | 95 | 9,041 | 83.95% | 57.52% | 3.90% | 16.05% |

Recall is TP/(TP+FN), precision is TP/(TP+FP), and the false-positive rate is FP/(FP+TN). I use **evasion rate** only as an operational name for the simulated positive miss fraction, FN/(TP+FN). Missing telemetry alone can produce a miss. This experiment cannot establish intentional evasion.

Compared with Last, Priority caught 112 more attack groups and flagged 367 more routine groups. That works out to about 3.28 additional false alerts per extra attack group found. Last looks especially clean because the generator places a successful open after an ordinary retry. Reverse the ties and Last generates 77 false positives. The apparent advantage depends on how the workload is constructed.

Priority recovered all 199 single-failure groups, all 194 bursts and 104 of 199 partial groups. The other 95 partial groups lacked the required signal. Changing the retention policy cannot restore an event that never arrived.

[INSERT_DETECTION_ANIMATION.gif]

*The counters accumulate final hits in order of first appearance of positive groups. Each bar spans the full positive population in its panel. Watch the gap between Last and Priority in the lower panel. Playback time represents progress through the sample, so it cannot tell you which policy executes faster.*

## The time cost of an update

I warmed up each policy once, then ran 21 timed passes in shuffled policy order. Each measurement covers a Python function call, message-prefix check and dictionary update with a precomputed key. I pooled per-event timings and selected the value at rank ceil(q × N) for each percentile q.

| Recorded order | Linux P95 / P99 | Simulation P95 / P99 |
|---|---:|---:|
| First | 278 / 524 ns | 279 / 380 ns |
| Last | 288 / 493 ns | 277 / 362 ns |
| Priority | 331 / 575 ns | 298 / 385 ns |

The simulated P99 gap between Priority and Last was 23 nanoseconds in this run. Timer overhead, interpreter behavior and scheduling can move numbers this small. Parsing, transport, key construction, state eviction and waiting for a window to close are outside the timer. A pipeline that waits until the minute ends can still delay an alert by nearly a minute. Repeating the replay also gives us no additional independent incidents.

## What I would change in a triage pipeline

I would keep a failure flag alongside a representative message and a pointer to the underlying records. Then I would evaluate paging rules separately, using locally reviewed cases to decide when an ordinary retry warrants escalation.

A useful regression test fits in two lines of telemetry. Feed the unknown-user message and the failure into the same group, swap their order, and check that the failure flag survives both times. Also check that a later successful login remains visible. The first check protects the evidence. The second gives an analyst context to interpret it.

The public sample covers one host and a narrow set of templates. The synthetic workload deliberately controls message order and prevalence. The strongest conclusion is correspondingly specific. A first- or last-record summary can change its verdict when equally timestamped records change places, even when the number of summaries stays exactly the same.

## Reproduce the study

[Loghub project and dataset documentation](https://github.com/logpai/loghub) · [Loghub paper](https://arxiv.org/abs/2008.06448)

GitHub study folder (target path for the accompanying package)

https://github.com/D3FAULT-web/security-research-lab/tree/main/02-empirical-benchmarks/2026-12-24-ssh-triage/
