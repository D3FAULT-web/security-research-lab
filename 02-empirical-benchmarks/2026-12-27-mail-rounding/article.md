[INSERT_COVER_IMAGE]

*AI-generated editorial illustration. Two traces on a laboratory display illustrate the difference between a signal and its rounded representation.*

# When Rounding Hides Spam

A filter sent 408 emails to review. After a change to the format of its inputs, it sent just 228. Precision climbed to 96%. A team watching only the review queue would have missed the most important number. Another 146 spam messages had slipped through.

**AI disclosure.** AI generated this article, the experiment code and the editorial illustration. The figures come from an executed offline benchmark. The chart and animation were drawn programmatically from the results. This article is intended for free access.

## The queue tells half the story

Of the 180 alerts that disappeared, 34 had been false alarms. The other 146 were correct detections. That accounting is possible because the experiment retained a label for every message, including the ones the detector passed over.

The change was small enough to fit in a column definition. The original feature recorded a percentage. A simulated export rounded that percentage to a whole number before the detector saw it. A value of 0.32% became zero. The detector had learned to ask whether the value was positive. The export silently changed the question.

This is a controlled test of a possible telemetry migration. It makes no claim that a particular mail product performs this conversion.

## One hypothesis, four paths

The hypothesis was that switching to whole percentages during inference would reduce recall for a classifier trained on the presence of rare features. A second prediction followed from the model itself. Storing one bit per feature before export should preserve every decision.

The source was [UCI Spambase](https://archive.ics.uci.edu/dataset/94/spambase), a 1999 collection of 4,601 labeled emails. The experiment validated all 57 numeric fields, then used the 48 word frequencies and six character frequencies. It excluded three statistics about capital letters. Identical 54-feature vectors stayed together in a deterministic hash split. Training used 3,363 rows. The untouched evaluation partition contained 455 spam and 783 legitimate messages.

Each path saw those same messages in the same order. Native tested whether each frequency exceeded zero. Rounded applied half-up rounding in percentage points before that test. Refit learned from rounded training data and used rounded inputs. Bitmap packed the original presence flags into a 54-bit integer and decoded them for the original classifier. Only Refit changed the fitted parameters. All four used the training class proportions and the same zero log-odds threshold.

For a class c, the model estimates each feature’s probability as p = (k + 1)/(n + 2), where k of n messages in that class contain it. This is Bernoulli naive Bayes with Laplace smoothing. A present feature contributes log(p_spam / p_legitimate) to the prior log odds. An absent one contributes log((1 − p_spam)/(1 − p_legitimate)). Turning a small positive value into zero replaces one term with the other. Its direction depends on what the model learned.

## A better-looking queue with worse coverage

[INSERT_BENCHMARK_CHART.png]

*Programmatically generated from the held-out messages. Read down each column. All bars use the same 0–100% scale. A shorter bar is desirable only in the false positive column.*

Native detected 365 of 455 spam messages and flagged 43 legitimate ones. Rounded detected 219 and flagged nine legitimate messages. Recall fell from 80.22% to 48.13%, while precision rose from 89.46% to 96.05%. The false positive rate fell from 5.49% to 1.15%.

The paired recall change was −32.09 percentage points. A 5,000-draw percentile bootstrap sampled groups of identical positive feature vectors with replacement, keeping the two decisions together. The central 95% interval ran from −36.78 to −27.45 points. It captures variation within this holdout with the model fixed. It says little about a different organization’s inbox.

Refit caught 405 spam messages, 40 more than Native. It also flagged 72 legitimate messages, 29 more than Native. Its precision was 84.91%. If a missed spam message costs M and an unnecessary review costs R, Refit beats Native on this sample when 40M exceeds 29R. That simple comparison assumes equal costs within each class and no queue saturation.

Bitmap changed zero decisions. This is a useful migration test for a model that consumes presence alone. A model that uses magnitudes would need a different contract.

## The cost of keeping the bits

The benchmark timed encoding and scoring one row at a time with a monotonic performance counter. Each path warmed up on 100 rows and made three measured passes. The nearest-rank P95 and P99 are the observations at ranks ceil(0.95N) and ceil(0.99N) after sorting.

On this Linux Python 3.12.16 run, Native took 4.817 and 5.878 microseconds at those percentiles. Rounded took 5.488 and 9.674. Refit took 5.528 and 6.430. Bitmap took 13.400 and 126.200. The bitmap path includes packing and unpacking in Python. Its long tail deserves a repeat on the intended runtime. The fixed execution order, scheduling noise and tiny intervals make these poor estimates of service latency. No network, parsing, queueing or disk time was included.

## When most messages are legitimate

[INSERT_DETECTION_ANIMATION.gif]

*Programmatic replay of 30,000 synthetic gateway events. Watch the amber bar and check the denominator in each frame. Each tier is a separate sample, so the animation does not track individual messages over time.*

The generator resampled training vectors by class. It introduced Gaussian frequency jitter, periodic bursts of spam and three positive tiers with frequency multipliers of 1.00, 0.65 and 0.35. These are inert numeric stress conditions. There are no message bodies. The generator produced 1,572 positives in total.

Rounded detected 251 of 554, 126 of 495 and four of 523 positives across the three tiers. Refit recovered 488, 392 and 242 respectively. Its overall synthetic recall was 71.37%, below Native’s 80.41%. The ordering seen on the real holdout reversed. This stress test deliberately attenuates the very measurements that rounding removes. It cannot estimate how often that happens in live mail.

Precision also depends on prevalence. With 28,428 legitimate events, Native accumulated 1,983 false positives against 1,264 true positives. Only 38.93% of its alerts were correct. A comparison with the real holdout mixes a different class balance with a different data-generating process.

## What to measure during a migration

Recall is TP/(TP + FN), precision is TP/(TP + FP), and the false positive rate is FP/(FP + TN). The exported evasion rate is FN/(TP + FN), the complement of recall. It measures a miss fraction here. No adversary attempted to bypass a deployed system.

For a shadow migration, keep the old decision beside the new one for each event. Sample the messages that both paths allow as well as the disagreements. Without labels from the allowed population, the team can count alerts but cannot estimate recall. Where the detector depends only on presence, test exact agreement before accepting a smaller representation.

Spambase reflects the vocabulary of its original contributors, including personal and workplace signals. Exact grouping cannot remove all related messages. These labels describe spam, not necessarily phishing or malware. The result worth carrying forward is the paired test. A quieter queue alone cannot establish that a migration is safe.

**Reproduction package**

https://github.com/D3FAULT-web/security-research-lab/tree/main/02-empirical-benchmarks/2026-12-27-mail-rounding

**Data credit**  
Hopkins, M., Reeber, E., Forman, G., & Suermondt, J. (1999). [Spambase](https://doi.org/10.24432/C53G6X). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The replay uses a subset of features and transformed, resampled training records.
