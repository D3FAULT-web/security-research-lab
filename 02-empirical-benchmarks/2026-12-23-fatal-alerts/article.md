[INSERT_COVER_IMAGE: cover_article.png]

*Blue Gene/L and 40,000 synthetic service events reveal what disappears when a filter quiets an alert queue. Cover waveform is illustrative.*

# What 97% Precision Hid in the Logs

**Oky Prasetyo · @okydwiprass10 · December 23, 2026**

An engineer looking at the filtered queue would have had a good day. Of the 35 messages that made it through, 34 carried an alert label. Only one was a false alarm.

An engineer investigating Lustre mount failures would have seen an empty queue.

Eleven records in the test window carried the same alert category, `KERNMNTF`. The classifier discarded every one. That single category accounted for 11 of its 12 misses. The remaining miss was the only `APPOUT` alert in the window.

That split is the most useful result of this benchmark. Precision measures the quality of the queue you can see. A breakdown by alert family tells you which work never reached it.

## The test I wanted to run

My working hypothesis was that a filter trained on message text could reduce false positives while retaining at least 95% of the alerts caught by a severity rule. I also wanted to know whether a simpler list of recurring benign messages could achieve the same result.

This was an exploratory comparison. I inspected severity and label counts before implementing the filters. The 95% target is an operational yardstick, and the holdout needs independent replication before anyone uses it to approve a deployment.

The primary source was [Loghub’s Blue Gene/L collection](https://github.com/logpai/loghub/blob/master/BGL/README.md), specifically the [2,000-row structured CSV](https://raw.githubusercontent.com/logpai/loghub/master/BGL/BGL_2k.log_structured.csv). I downloaded it on December 23, 2026. Its records describe a supercomputer at Lawrence Livermore National Laboratory. A dash in the label field means a non-alert. Every other tag identifies an alert category. These are operational labels. They cannot tell us whether an attacker was present or whether several messages describe one incident.

I sorted by the full time field and trained on the earliest 1,200 rows. The final 800 span August 2, 2005 through January 3, 2006. The public sample is sparse, so elapsed time between adjacent records says little about production traffic.

## Three ways to decide what reaches an analyst

**Fatal** forwards every record whose severity is exactly `FATAL`. It establishes the maximum recall available to the other two policies, which both apply the same gate.

**Veto** learns a list of messages it can suppress. It combines the component with the ordered lowercase alphabetic runs in the message, dropping numbers and punctuation. A signature enters the list after at least three benign fatal examples and zero positive fatal examples. The list stays frozen during testing.

**Bayes** uses the same tokens, including repeated words, but treats them as a bag. It fits a multinomial naive Bayes model on fatal training records. Let A and B denote the alert and benign classes. For each word w, the model estimates

    P(w | c) = (count(w, c) + 1) / (total tokens in c + vocabulary size)

The extra count keeps rare words from forcing a probability to zero. For a message x, the score is

    score(x) = ln(N_A / N_B) + Σ ln[P(w | A) / P(w | B)]

Here N counts training records in each class, and the sum runs over known token occurrences. Unseen words contribute nothing. A score of zero or higher forwards the message. This makes the role of the training mix especially important when little of a new message looks familiar.

I withheld alert tags, event identifiers, supplied templates, node IDs and timestamps from all three decision functions. Each policy saw the same ordered records within each dataset. Training started over for the second dataset.

## The queue shrank by 92 messages

[INSERT_BENCHMARK_CHART.png]

*Read teal as recall and amber as precision. Both bars use the full 0–100% range. Compare the false-positive and missed-alert counts in the same row before moving to the latency column.*

| BGL policy | Precision | Recall | FPR | Evasion rate | P95 µs | P99 µs |
|---|---:|---:|---:|---:|---:|---:|
| Fatal | 36.22% | 100% | 10.74% | 0% | 0.110 | 0.140 |
| Veto | 36.22% | 100% | 10.74% | 0% | 2.684 | 3.405 |
| Bayes | 97.14% | 73.91% | 0.13% | 26.09% | 3.715 | 4.647 |

The baseline forwarded 127 records. Bayes removed 80 false alarms and 12 true alerts. Veto incurred the cost of tokenizing fatal messages without changing a single decision. Repeated benign signatures from the training window gave it no useful coverage here.

The arithmetic offers a practical decision rule. If reviewing one false positive costs one unit, Bayes saved 80 units. It broke even if each additional missed alert cost 80 / 12, or roughly 6.67 units on average. A team that assigns a higher cost to a missed alert would prefer the baseline under that simple model. Correlated messages and different incident severities can change the calculation substantially.

[INSERT_DETECTION_ANIMATION.gif]

*Each step adds 20 holdout records in timestamp order. The left bars count accumulated false positives and the right bars count misses. Watch where the red Bayes bar grows while the other two stay at zero. Both axes count records. Playback speed has no relation to wall-clock arrival time.*

The training set contained zero examples tagged `KERNMNTF`. That makes the result consistent with a coverage gap. It does not establish the cause. The model also caught all 17 `APPSEV` examples despite seeing no training examples with that tag. The model sees words, and category novelty alone cannot predict its mistakes.

To check sensitivity to the mix of records, I divided the holdout into 40 contiguous blocks of 20. Each of 2,000 paired bootstrap draws sampled 40 blocks with replacement, keeping all three decisions together. The middle 95% of the resulting Bayes queue reductions ranged from 51 to 142 records. That interval counts all suppressed flags, including mistakes. It describes variation within this sample and cannot bound performance at another site.

## A second stream changes the comparison

I generated 40,000 JSON events with a fixed seed of 231226. Routine events have a 94% sampling probability. Three alert tiers receive 3%, 2% and 1%. Higher tiers have larger inert payloads, more ambiguous wording and a lower probability of fatal severity. Gaussian noise varies payload lengths and service duration. Starting at zero-based record 26,000, a 32% random branch attempts wording substitutions on selected phrases.

The models use only severity, component and message text. They never see the tier, raw payload or duration. This tests a decision function under vocabulary drift. The payload sizes affect the input file but do not measure parser throughput.

| Service policy | Precision | Recall | FPR | Evasion rate | P95 µs | P99 µs |
|---|---:|---:|---:|---:|---:|---:|
| Fatal | 36.38% | 87.69% | 9.42% | 12.31% | 0.100 | 0.210 |
| Veto | 40.99% | 87.69% | 7.75% | 12.31% | 1.422 | 1.633 |
| Bayes | 100% | 70.63% | 0% | 29.37% | 1.852 | 2.063 |

Of 926 labeled alerts in 16,000 test events, 114 never passed the severity gate. Veto removed 251 false positives without adding misses. Bayes produced zero false positives but caught only 34 of 152 tier-three alerts. The severity rule caught 98 of those same 152.

The generator deliberately creates overlapping messages. Its results describe a controlled stress case, and the synthetic precision figure should stay separate from any production estimate.

## What the stopwatch measured

Precision is TP / (TP + FP). Recall is TP / (TP + FN). The false-positive rate is FP / (FP + TN). Here **evasion rate** means FN / (TP + FN), exactly one minus recall. No adversarial bypass was attempted. All counts use individual events.

After an untimed prediction pass, I rotated policy order across ten timed passes. Each observation brackets one Python decision with a monotonic nanosecond counter. P95 and P99 select the sorted observation at one-based rank ceil(p × n). These are pooled per-call percentiles. They include timer overhead and any tokenization inside the decision. They exclude disk access, JSON decoding, training and queue delivery.

The first run measured a BGL Bayes P99 of 4.647 microseconds. A clean rerun produced 4.837 microseconds with identical decisions. Sub-microsecond baseline measurements are particularly sensitive to clock overhead. Do not use these figures to size a production ingestion pipeline.

## What I would ship first

I would keep the severity stream available and run Bayes in shadow mode. For every suppressed message, retain the original decision and sample it for independent review. Report coverage by alert family, including families with zero forwarded events. An audit limited to the visible queue would have missed the entire Lustre finding.

Before enabling suppression, repeat the test on a later, independent stream with incident-level labels and a cost agreed with the on-call team. On this sample, neither filter met both goals. One kept every alert and saved no work. The other made the queue look excellent while removing an entire failure category.

### Sources and reproducibility

- Adam J. Oliner and Jon Stearley, [What Supercomputers Say](https://ieeexplore.ieee.org/document/4273008/), DSN 2007.
- Jieming Zhu and colleagues, [Loghub](https://arxiv.org/abs/2008.06448), ISSRE 2023.
- The companion repository contains the input checksum, generator, per-event predictions, bootstrap summaries and rendering code. All reported benchmark numbers come from the accompanying runs.
