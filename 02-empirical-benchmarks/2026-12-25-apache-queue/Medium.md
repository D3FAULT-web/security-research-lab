[INSERT_COVER_IMAGE]

*Five review slots meet a burst of thirteen directory denials. The cover waveform is illustrative.*

# Five Slots for Thirteen Denials

The fourth batch broke my review queue. It contained 50 Apache errors, 13 of them directory-index denials. I gave the reviewer five slots. Even with a rule that found every denial in the batch, eight would disappear from the shortlist.

Two batches later, the queue had five slots and no new denials.

That gap made me reconsider what to benchmark. I started by comparing how four rules ranked web errors. I ended up asking what happened to the sixth item when the next batch arrived.

## What counts as a hit?

I used the [Loghub Apache sample](https://github.com/logpai/loghub/tree/master/Apache), a [2,000-row structured file](https://raw.githubusercontent.com/logpai/loghub/master/Apache/Apache_2k.log_structured.csv) from a Linux web server. The [Loghub paper](https://arxiv.org/abs/2008.06448) describes the collection. The loader verifies the file digest, column order, line numbers, timestamps, levels and template IDs.

Filtering to error severity left 595 records. Of those, 539 were worker-state errors. The target was E4, a directory listing denied by a server rule. It appeared 32 times. The sample provides no way to tell whether a visitor had malicious intent. A hit here means a reviewer gets to see a denial.

My hypothesis was that taking turns across message families would expose more denials than taking the first five errors. I also expected an explicit denial rule to show how much room a better ranker had left.

I preserved file order and divided the errors into 11 batches of 50 and a final batch of 45. Each received five slots, rounding the last allowance up. All four methods filled the same 60 slots. They received only message strings, without template IDs or scenario labels.

- **FIFO** takes the first five entries.
- **Exact** gives each distinct message a turn before taking a second entry from any one message.
- **Family** applies the same rotation after grouping client messages by error phrase and worker messages by prefix. Different addresses and paths can now share a turn.
- **Denial first** moves messages containing the directory-denial phrase to the front. It preserves arrival order within each priority level. The phrase identifies the reference evidence directly, so this is a deliberately favorable control.

## The cost of a fresh start

[INSERT_BENCHMARK_CHART.png]

*Read down each panel. The bars use the same recall scale, but the left denominator counts real denials and the right counts simulated attack events. Compare policies within a panel.*

FIFO surfaced one denial in 60 reviews. Exact and Family surfaced ten each. They tied in total while disagreeing about where to spend slots. In batch seven, Family found one denial and Exact found none. In batch nine, Exact found two and Family found one.

Denial first surfaced 24. That was the best possible result under the independent batch constraint. If batch b contains dᵦ denials and has kᵦ slots, its maximum contribution is min(dᵦ, kᵦ). Sum those maxima and divide by the total number of denials to get the recall ceiling.

Here, the fourth batch alone accounts for the entire shortfall. The ceiling is (32 − 8) / 32 = **75%**. Improving the text matcher cannot lift that ceiling.

I rotated the input by zero through 49 rows, wrapping displaced rows to the end and keeping batch sizes fixed. FIFO found between zero and eight denials. Family found 10 to 17. Denial first found 24 to 29. These are sensitivity checks on the same file. A rotation changes the boundary and creates an artificial join.

For a second check, I resampled paired batch differences in hits 2,000 times with replacement. Family gained nine hits over FIFO in file order. The middle 95% of bootstrap totals ran from four to 14. With twelve batches and clustered errors, that interval describes sensitivity to reweighting these batches. It provides little basis for predicting another server.

## Give the sixth item somewhere to go

[INSERT_DETECTION_ANIMATION.gif]

*Each column shows incoming denials. Coral marks excess above five. The counters update at batch completion. Watch the pending count through batches four to eight. Playback speed has no relationship to processing time.*

I ran a separate capacity calculation using the observed denial counts. Keep outstanding denials in arrival order, add new ones, then serve up to five. Any remaining slots can go to other errors. If Q is the previous backlog, the next backlog is max(0, Q + dᵦ − kᵦ).

The pending count went from eight to seven, then two, one and zero. By the end, all 32 denials had reached review. Nineteen got a slot immediately, eight waited one batch and five waited two. The trade was real. Other errors had 28 slots left instead of 36. Some fresh denials also waited behind older ones.

This calculation assumes perfect recognition of the evidence and a queue that can retain every pending denial. Batch distance says nothing about wall-clock delay. A quiet server could take hours to fill its next batch.

## What if a denial is routine?

The second workload comprised 30,000 inert JSON events in 600 blocks. A seeded draw made 35% of blocks worker-heavy in expectation. Independently, each block had a 55% chance of receiving one simulated episode. The generator picked uniformly among a single denial, four consecutive denials, and a denial followed by two missing-file events. Routine traffic also generated denials. No requests were sent.

The draw yielded 867 attack-labeled events. Each policy filled 3,000 slots. Denial first selected 545 attack events and 2,455 routine events. Its **62.86% recall** came with **18.17% precision**. The generator deliberately associates denials with attacks, so the ranking advantage depends on that assumption.

The two rotation rules now diverged. Exact recovered 259 attack events and Family recovered 168. But for single-event probes, Family found 46 of 112 and Exact found 42. The aggregate advantage came from bursts and mixed episodes. Counting every event gives a four-event burst four opportunities to influence the result. An analyst responsible for cases might prefer a separate episode-level measure.

## What the clock measured

A positive decision means selected for review. Recall is TP / (TP + FN), precision is TP / (TP + FP), and FPR is FP / (FP + TN). The requested evasion rate is the missed-positive fraction FN / (TP + FN). In this experiment, a miss can come entirely from the review budget. It provides no evidence of intentional evasion.

| Source and rule | Recall | Precision | FPR | Miss rate | P95 / P99, µs |
|---|---:|---:|---:|---:|---:|
| Apache FIFO | 3.12% | 1.67% | 10.48% | 96.88% | 0.521 / 0.841 |
| Apache Exact | 31.25% | 16.67% | 8.88% | 68.75% | 7.111 / 27.721 |
| Apache Family | 31.25% | 16.67% | 8.88% | 68.75% | 30.966 / 99.450 |
| Apache Denial first | 75.00% | 40.00% | 6.39% | 25.00% | 6.239 / 27.191 |
| Simulation FIFO | 9.34% | 2.70% | 10.02% | 90.66% | 0.571 / 0.961 |
| Simulation Exact | 29.87% | 8.63% | 9.41% | 70.13% | 9.124 / 36.255 |
| Simulation Family | 19.38% | 5.60% | 9.72% | 80.62% | 35.754 / 130.267 |
| Simulation Denial first | 62.86% | 18.17% | 8.43% | 37.14% | 7.011 / 31.999 |

I warmed up each policy once per batch and timed 31 more passes in shuffled policy order on Python 3.12.16. Each observation covers one ranking call over preloaded strings, including grouping where needed. File parsing, queue waiting, network transport and analyst work are excluded. P95 and P99 use the sorted observation at rank ceil(q × N), with 372 samples per policy for Apache and 18,600 for the simulation. The Apache P99 rests near the fourth slowest call. Treat these timings as a local snapshot.

## What I would put on the dashboard

Start by counting how many eligible items leave each batch without a slot. Then track how many are still waiting at the next review and the age of the oldest item. Keep references to the original events so a reviewer can recover the surrounding activity.

Before enabling carryover, set a maximum wait in minutes and reserve capacity for unrelated errors. Replay those constraints on local incident labels. This study measured an unrestricted queue on one short sample. It did not establish a safe expiry time or a production staffing ratio.

The most useful number in my replay was eight. It told me exactly how many decisions the system had to postpone or discard when the burst arrived.

[Experiment code, recorded results and visualizations](https://github.com/D3FAULT-web/security-research-lab/tree/main/02-empirical-benchmarks/2026-12-25-apache-queue)
