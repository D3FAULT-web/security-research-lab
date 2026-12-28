[INSERT_COVER_IMAGE]
*Two lexical screens trained on deepset prompts and replayed on 30,000 synthetic gateway records. The script-generated waveform is illustrative.*

# The Ten Prompts Both Filters Missed

A word filter missed 14 of 60 injection-labeled prompts. A character filter missed 11. If a security team had sent every prompt through both filters and reviewed anything either flagged, how many would have slipped through? **Ten.** A second pass bought surprisingly little extra coverage.

**AI disclosure.** AI generated this article and the experiment code. The figures come from a local Python execution. The optional editorial photograph is AI-generated. The reported numbers describe two offline classifiers. No live model received these inputs.

## A second filter has to earn its place

Counting detections separately hides a decision that matters to anyone paying for a review queue. If two detectors make different mistakes, running both might be worthwhile. If the same prompts pass through both, a second detector adds work while leaving the hardest cases untouched.

The hypothesis was that character trigrams would recover some prompts missed by whole words, at the cost of higher tail latency. A trigram is a sliding window of three characters. Related words can share several such windows even when their complete spellings differ. More windows also mean more lookups.

The [deepset prompt-injections dataset](https://huggingface.co/datasets/deepset/prompt-injections) supplies 546 training rows and 116 test rows. The loader checked both file digests, required nonempty strings and binary integer labels, then compared case-folded texts after collapsing whitespace. No test row matched a training row under that rule. Paraphrases could still overlap.

The test set contains 60 positive and 56 negative labels. These are published benchmark examples. Their frequency tells us nothing about the prevalence of injection attempts at a real gateway.

## One rule, two vocabularies

Each training prompt casts one vote per distinct feature. A feature is either a word or a character trigram. For each class, add those votes across documents and divide the resulting vector by its Euclidean length.

Call the two unit vectors u₁ and u₀. For the set F of features present in a new prompt, the score is

**s = Σ over f in F of (u₁[f] − u₀[f]).**

A positive score sends the prompt to review. A tie passes. Dividing both similarities by the same input length would leave their ordering unchanged. Features absent from training contribute zero. That last detail matters for unfamiliar language.

Both screens saw the same ordered inputs, training split, normalization and zero cutoff. The benchmark alternated which implementation ran first on each row. After 100 warm-up inputs per screen per workload, it timed one decision per input with a monotonic nanosecond clock. The interval includes feature extraction and scoring. It excludes data loading, training, queueing and model inference. The warm-up reused evaluation inputs without updating the classifiers.

## What the averages leave out

[INSERT_BENCHMARK_CHART.png]

*Read across each row for recall, false positive rate and P95 decision time. Compare colors within a workload first. The two rate columns span zero to 100%. Latency uses its own shared scale.*

On the public test, words caught 46 positives and flagged seven negatives. Trigrams caught 49 and flagged nine. Recall rose from **76.67% to 81.67%** while precision fell from 86.79% to 84.48%. The false positive rate rose from 12.50% to 16.07%. Evasion fell from 23.33% to 18.33%.

Here recall is TP/(TP + FN), precision is TP/(TP + FP), and the false positive rate is FP/(FP + TN). Evasion means FN/(TP + FN), the fraction of labeled positives that passed screening. No experiment here establishes whether any prompt could influence a downstream model.

The word screen took 24.748 microseconds at P95 and 40.341 at P99. Trigrams took 73.471 and 105.899 microseconds. The nearest-rank percentile takes observation ceil(q × n) in sorted order. With 116 observations, P99 is the second slowest decision. A scheduling interruption can move that number considerably. A clean replay reproduced the counts while timing changed.

[INSERT_DETECTION_ANIMATION.gif]

*Each dot is one positive example. The sequence groups decisions by agreement. It does not show arrival order. Watch the last ten dots turn red.*

Of the 60 positives, 45 triggered both filters. Four triggered only trigrams. One triggered only words. Ten triggered neither. A team already running trigrams would have caught just **one more positive** by adding the word filter. The combined recall would be 50/60, or 83.33%.

Only five examples distinguish the filters on recall. Under the paired null, each disagreement is equally likely to favor either method. The two-sided exact McNemar probability is 2 × (1 + 5)/32 = 0.375. With so few disagreements, the data leave substantial uncertainty about which filter would win on another sample.

## Why a 97.57% recall score deserved a closer look

The second replay used 30,000 generated gateway records. A fixed seed mixed ordinary office requests with 1,483 simulated risk reports. Three tiers described explicit instruction conflicts, role changes and less direct disputes about authority. These were inert reports of events. The generator varied routes, timestamps, topics and filler length. It reused a small vocabulary, so many records resemble one another.

The trigram screen found 1,447 risk reports. It also flagged **26,698 of 28,517 benign records**. A reviewer opening one of its 28,145 alerts had only a 5.14% chance of seeing a positive label. Selecting a record at random would yield a positive about 4.94% of the time.

The word screen found 1,353 positives and flagged 25,656 benign records. Its precision was 5.01%. Its recall, false positive rate and evasion were 91.23%, 89.97% and 8.77%. For trigrams the corresponding figures were 97.57%, 93.62% and 2.43%. Synthetic P95/P99 times were 9.664/23.656 microseconds for words and 35.263/75.624 for trigrams.

Could the lower prevalence alone explain the collapse? Hold public-test recall R and false positive rate F fixed. At a new positive share p, projected precision is pR / [pR + (1 − p)F]. Substituting the generated workload's positive share gives **24.18% for words and 20.90% for trigrams**. Both projections are well above what the replay measured.

The workload changed the language and the meaning of the positive label as well as the class balance. The calculation isolates the arithmetic of prevalence. It cannot tell us which wording or labeling choice caused the remaining gap. Thirty thousand template variations do not supply thirty thousand independent observations of user behavior.

## What to measure before adding a second screen

Start with a sample of actual review decisions collected under an approved data policy. Count what the second detector alone catches. Then count how many additional benign reviews those unique hits cost. Keep a separately labeled sample of messages that neither detector flagged. An audit restricted to the alert queue would have missed every red dot in this experiment.

The next experiment should choose thresholds on a separate calibration split and compare the screens at the same false positive budget. This run held the decision rule constant. It leaves open whether trigrams would retain their recall advantage under that stricter comparison.

[Code, measured results and reproduction instructions](https://github.com/D3FAULT-web/security-research-lab/tree/main/02-empirical-benchmarks/2026-12-28-prompt-screening)

Primary source and attribution — [deepset dataset card](https://huggingface.co/datasets/deepset/prompt-injections/blob/main/README.md), accessed December 28, 2026. Only aggregate results are reproduced.
