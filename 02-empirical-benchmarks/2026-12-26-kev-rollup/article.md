[INSERT_COVER_IMAGE]
Caption — Each pulse shows how many CISA ransomware flags disappeared when the same 30-day grouping rule started on a different day.

# What One Ticket Hides

Three Internet Explorer findings landed in the same 30-day batch. On January 28, 2022, CISA added CVE-2014-1776. On February 15 it added CVE-2019-0752. Ten days later it added CVE-2017-0222.

Read the ransomware field in the December 2026 snapshot and you get a revealing sequence. Unknown. Known. Unknown.

A ticket that keeps the first value loses the middle finding’s evidence. So does a ticket that keeps the last. An analyst who opens the ticket might see all three records. An export that flattens the ticket to one label cannot tell them apart.

I measured how often that distinction matters across 1,867 entries in the [CISA Known Exploited Vulnerabilities catalog](https://github.com/cisagov/kev-data). In the main replay, keeping the first label dropped 56 of 366 Known flags. It also assigned Known to 59 other records. A dashboard that counted only positives would show 369 instead of 366. **A net change of three concealed 115 incorrect assignments.**

## What the experiment measures

My hypothesis was that small changes in the aggregate count could mask substantial errors in individual records. The alternative worth testing was whether separating conflicting labels would give up most of the reduction in ticket volume.

I froze the CSV obtained on December 26, 2026. The latest date added was December 23. The code checks the source blob, required columns, unique CVE identifiers, dates, product names and allowed campaign values. The public fixture contains just five fields.

A positive means the catalog field knownRansomwareCampaignUse reads Known. Unknown means evidence is unspecified. All these vulnerabilities are in KEV. An Unknown entry still deserves remediation. This retrospective replay uses snapshot values throughout and cannot reconstruct what analysts knew on the day of entry.

I ordered records by date added, breaking ties by CVE string. Each group used the exact vendor and product strings and a fixed time bucket. For day number d since January 1, 1970, width w and offset s, the bucket is floor((d − s) / w). I held ordering, inputs and scoring constant across policies. The primary comparison uses w = 30 and s = 0. I also ran 1, 7, 90 and 365 days.

First and Last keep the corresponding label. Any sets the ticket flag if any member is Known. Split adds the observed flag to the grouping key, so conflicting values get separate tickets. At batch close, each original record inherits its ticket’s flag. This last step models a flattened export. A system that preserves child attributes already avoids that particular loss.

## The price of one shared label

[INSERT_BENCHMARK_CHART.png]

Caption — Amber counts Known records that lost their flag. Teal counts Unknown records that inherited Known. Read both bars together, then check the ticket count at right.

| Policy | Tickets | Recall | Precision | FPR | Evasion rate | P95 / P99 update (ns) |
|---|---:|---:|---:|---:|---:|---:|
| First | 1,269 | 84.70% | 84.01% | 3.93% | 15.30% | 201 / 261 |
| Last | 1,269 | 84.43% | 83.29% | 4.13% | 15.57% | 200 / 290 |
| Any | 1,269 | 100% | 69.58% | 10.66% | 0% | 261 / 380 |
| Split | 1,316 | 100% | 100% | 0% | 0% | 201 / 280 |

Any is a defensible answer to “Does this ticket contain a Known finding?” Transferring that answer to every child promoted 160 Unknown records. In a mixed group with k Known and u Unknown members, a single shared bit must mislabel either k or u records. Even the best single-bit choice costs at least min(k, u) errors.

Split adds exactly one ticket per mixed group. Here 47 extra tickets bought exact preservation, a 3.70% increase over 1,269. That perfect score follows from preserving a field already present at ingestion. It says nothing about predicting future ransomware activity.

Recall is TP/(TP + FN), precision is TP/(TP + FP), and FPR is FP/(FP + TN). A false positive here means an unsupported promotion relative to the snapshot. Evasion rate is the fraction of original positives lost, FN/(TP + FN). No adversary was involved.

I timed key construction and dictionary update with a monotonic nanosecond clock after one warm-up. P95 and P99 are nearest ranks over seven pooled passes per condition. They include timer overhead and exclude parsing, final expansion, queue dwell and network time. Small differences on this Python host provide little basis for choosing a policy.

## A calendar can change the score

[INSERT_DETECTION_ANIMATION.gif]

Caption — The highlighted bar moves through all 30 possible whole-day offsets. The height counts missing Known flags under First. Each frame reuses the complete catalog.

The loss ranged from 30 to 57 under First and 40 to 62 under Last. Split required 47 to 51 extra tickets. Those are exhaustive ranges over boundary choices, not confidence intervals. Adjacent frames share the same records. An evaluation run on one convenient start date could substantially understate the loss.

## When a host produces many events

I generated 30,000 inert endpoint observations at 30-second intervals. Ten-event bursts share a host and a simulated campaign state. The generator mixes routine activity with three increasing evidence tiers, uses Gaussian variation for byte counts and marks the top two tiers positive. It models a busy host that can produce both routine and flagged activity. Its 789 positives are synthetic.

With daily host grouping, Any preserved all positives but promoted 9,861 other events. Split needed 1,755 tickets against 1,424. The stream spans just over ten days, so the three longest windows collapse to the same partition. Treat them as a saturation check. The generator cannot estimate a real endpoint fleet’s incident rate.

## A practical export test

Keep the parent field named “contains a Known finding.” Store the source status alongside each child ID. Export the three Internet Explorer records and verify the middle one alone carries Known. If the destination accepts only one status per ticket, split mixed groups at that boundary.

Finally, reconcile IDs in both directions. Count every lost flag and every newly assigned flag separately. A total that moves by three is easy to dismiss. The 115 records behind it are what an analyst has to explain.

[Study files and reproduction instructions](https://github.com/D3FAULT-web/security-research-lab/tree/main/02-empirical-benchmarks/2026-12-26-kev-rollup)

[Official CSV](https://github.com/cisagov/kev-data/blob/develop/known_exploited_vulnerabilities.csv) · [CISA data license](https://github.com/cisagov/kev-data/blob/develop/LICENSE)
