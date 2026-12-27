# Security Research Lab

A portfolio of applied security research, reproducible experiments, and defensive engineering projects maintained by Oky Prasetyo. The work focuses on authorization boundaries, security telemetry, recovery, web and cloud-native security, and the design of review controls.

[GitHub](https://github.com/D3FAULT-web) · [Medium](https://medium.com/@okydwiprass10)

## Repository architecture

```text
security-research-lab/
├── 01-vulnerability-research/   # Advisory analysis and offline policy fixtures
├── 02-empirical-benchmarks/     # Public-data and synthetic replay experiments
└── .github/workflows/          # Path-scoped CI verification
```

[Security Frontiers](https://github.com/D3FAULT-web/security-frontiers) contains additional empirical security-control experiments. Standalone engineering systems have their own repositories and are listed separately below.

## 1. Vulnerability and protocol research

These studies analyze documented vulnerabilities and evaluate proposed defensive controls with offline fixtures. They do not claim to reproduce exploits or validate vendor patches against live systems.

| Study date | Study | Recorded lab result | Article | CI |
| --- | --- | --- | --- | --- |
| 2026-12-26 | [Same Window, New Document](./01-vulnerability-research/2026-12-26-firefox-navigation) — Firefox, CVE-2026-147063 | 16 policy combinations and 4 malformed inputs; 7 review decisions, 4 covered by an origin-only rule. | [GitHub manuscript](./01-vulnerability-research/2026-12-26-firefox-navigation/article.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51868069569) |
| 2026-12-25 | [When a CI Scanner Goes Silent](./01-vulnerability-research/2026-12-25-plumber-ci) — Plumber, GHSA-w2xj-4v44-6rqr | 15/15 synthetic inventory checks matched expectations; 7 required review. | [GitHub manuscript](./01-vulnerability-research/2026-12-25-plumber-ci/article.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51868069548) |
| 2026-12-24 | [When CAPZ Crosses a Namespace Boundary](./01-vulnerability-research/2026-12-24-capz-secret-boundary) — CVE-2026-153060 | 12/12 namespace fixtures matched expectations; 4 flagged for review. | [Medium](https://medium.com/@okydwiprass10/when-capz-crosses-a-namespace-boundary-d1123e10e460) · [Manuscript](./01-vulnerability-research/2026-12-24-capz-secret-boundary/article.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51868069548) |
| 2026-12-24 | [Kubernetes JSONPath data race](./01-vulnerability-research/2026-12-24-kubernetes-jsonpath-race) — CVE-2026-124275 | 10/10 fixtures matched expectations, including 2 benign denials. | [Medium](https://medium.com/@okydwiprass10/the-race-inside-a-kubernetes-table-read-2999ea5ccb3f) · [Manuscript](./01-vulnerability-research/2026-12-24-kubernetes-jsonpath-race/article.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51868069548) |
| 2026-12-24 | [Who Chooses the Runtime After Restore?](./01-vulnerability-research/2026-12-24-containerd-checkpoint-trust) — containerd, CVE-2026-156993 / GHSA-mg9q-2m7w-vv47 | 12 synthetic restore decisions; 6 out of scope, 4 rejected, 1 requiring local selection, 1 allowed. | [Medium](https://medium.com/@okydwiprass10/who-chooses-the-runtime-after-restore-6a32a89838ae) · [Manuscript](./01-vulnerability-research/2026-12-24-containerd-checkpoint-trust/Medium.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51868069548) |

## 2. Empirical security benchmarks

Reported results describe the specified datasets, labels and workload; they are not estimates of production detection accuracy.

| Study date | Benchmark | Dataset and main finding | Article | CI |
| --- | --- | --- | --- | --- |
| 2026-12-26 | [What One Ticket Hides](./02-empirical-benchmarks/2026-12-26-kev-rollup) | 1,867 CISA KEV records and 30,000 synthetic events. At 30 days, First lost 56 Known flags and promoted 59 Unknown records; Split preserved labels in both workloads. | [GitHub manuscript](./02-empirical-benchmarks/2026-12-26-kev-rollup/article.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51907012873) |
| 2026-12-25 | [Five Slots for Thirteen Denials](./02-empirical-benchmarks/2026-12-25-apache-queue) | Loghub Apache: 595 error rows and 30,000 synthetic events. Denial-first selected 24/32 real denials; a separate perfect-recognition carryover model served all 32. | [GitHub manuscript](./02-empirical-benchmarks/2026-12-25-apache-queue/Medium.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51737117575) |
| 2026-12-24 | [The SSH Failures Hidden in One Second](./02-empirical-benchmarks/2026-12-24-ssh-triage) | Loghub Linux 2K: 677 SSH PAM rows, plus 30,000 synthetic events. Failure-priority preserved 489/489 positive real groups under both tie orders; synthetic recall 83.95%, precision 57.52%. | [Medium](https://medium.com/@okydwiprass10/the-ssh-failures-hidden-in-one-second-772c51663b4d) · [Manuscript](./02-empirical-benchmarks/2026-12-24-ssh-triage/Medium.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51548002965) |
| 2026-12-23 | [What 97% Precision Hid in the Logs](./02-empirical-benchmarks/2026-12-23-fatal-alerts) | Loghub BGL 2,000 records plus 40,000 synthetic service events. On the BGL holdout, Bayes reached 97.14% precision but 73.91% recall, missing 12 of 46 alert-labeled records. | [Medium](https://medium.com/@okydwiprass10/blue-gene-l-and-40-000-synthetic-service-events-reveal-what-disappears-when-a-filter-quiets-an-19d32087ca53) · [Manuscript](./02-empirical-benchmarks/2026-12-23-fatal-alerts/article.md) | [Passed](https://github.com/D3FAULT-web/security-research-lab/actions/runs/51267491518) |

### Security Frontiers — security-control experiments

| Study date | Study | Recorded finding | CI |
| --- | --- | --- | --- |
| 2026-12-26 | [Can two valid policies produce an unintended grant?](https://github.com/D3FAULT-web/security-frontiers/blob/main/studies/2026-12-26-policy-snapshot/README.md) | 2,160 deterministic batch trials. At batch size 32, live reads yielded 32 unintended grants in 2,016 decisions for the single-switch deny fixture; pinned and retry reads yielded zero in that fixture. Pinning retained stale permits under revocation. | [Passed](https://github.com/D3FAULT-web/security-frontiers/actions/runs/51820400891) |
| 2026-12-25 | [Can a restore bring deleted records back?](https://github.com/D3FAULT-web/security-frontiers/blob/main/studies/2026-12-25-restore-gate/README.md) | 648 synthetic observations per run, with a separate repeat. Both checked controls blocked all 96 missing-event trials per arm; rolling back events and checkpoint together defeated both. | [Passed](https://github.com/D3FAULT-web/security-frontiers/actions/runs/51820400967) |
| 2026-12-24 | [When tool discovery costs more than the catalog](https://github.com/D3FAULT-web/security-frontiers/blob/main/studies/2026-12-24-tool-discovery/README.md) | 7,680 synthetic observations. At 64 tools, versioned discovery used 171.35 versus 4,499.40 context tokens per successful authorized lookup; at one tool, it cost more. No live model inference. | [Passed](https://github.com/D3FAULT-web/security-frontiers/actions/runs/51820400967) |

## 3. Standalone security engineering systems

These repositories contain scoped defensive tools and prototypes. Their tests establish behavior under documented inputs, not production readiness or fleet-wide effectiveness.

| Project date | System and purpose | Recorded verification | Walkthrough | CI |
| --- | --- | --- | --- | --- |
| 2026-12-26 | [Frame Ledger](https://github.com/D3FAULT-web/frame-ledger) — compares declared iframe sandbox grants in local HTML snapshots. | Four synthetic page pairs, four slot decisions and two reviews; no runtime browser policy evaluation. | [GitHub manuscript](https://github.com/D3FAULT-web/frame-ledger/blob/main/article.md) | [Passed](https://github.com/D3FAULT-web/frame-ledger/actions/runs/51946158472) |
| 2026-12-25 | [Pin Sentry](https://github.com/D3FAULT-web/pin-sentry) — local release gate for text bundles, dependency-pin policy and reviewed SHA-256 inventories. | A deliberately changed fixture produced four findings and an expected blocking exit. Heuristics are not comprehensive secret or CVE scanning. | [GitHub manuscript](https://github.com/D3FAULT-web/pin-sentry/blob/main/article.md) | [Passed](https://github.com/D3FAULT-web/pin-sentry/actions/runs/51783108000) |
| 2026-12-25 | [Honey Mesh](https://github.com/D3FAULT-web/honey-mesh) — local decoy telemetry correlation across sensors. | Synthetic 50,000-event demonstration: 200 addresses and 5,000 cases; no active probing or automated blocking. | [Medium](https://medium.com/@okydwiprass10/when-the-same-address-reaches-three-decoys-in-five-minutes-35967875656e) · [Manuscript](https://github.com/D3FAULT-web/honey-mesh/blob/main/article.md) | [Passed](https://github.com/D3FAULT-web/honey-mesh/actions/runs/51758862321) |
| 2026-12-24–26 | [IntentLock](https://github.com/D3FAULT-web/intentlock) — offline synthetic Bitcoin PSBT review and recovery prototype. | 29 recorded tests passed in the latest revision. Custodian design prevented a second MATCH in all 40 desk-only restores; restoring all evidence permitted 40/40 repeats. No signing or funds. | [Initial preflight](https://github.com/D3FAULT-web/intentlock/blob/8be47f01c43486393ca3627734ff8a6ff941be7d/README.md) · [Medium: preflight](https://medium.com/@okydwiprass10/the-recipient-was-right-the-change-went-somewhere-else-9385f40c6225) · [restore drill](https://medium.com/@okydwiprass10/when-a-backup-gives-a-bitcoin-approval-a-second-life-a62dc66f3b0c) · [custodian drill](https://medium.com/@okydwiprass10/a-treasury-desk-restored-its-backup-could-it-use-an-approval-twice-e0927ff4a42f) | [Passed](https://github.com/D3FAULT-web/intentlock/actions/runs/51820442249) |
| 2026-12-23 | [SignalWeave](https://github.com/D3FAULT-web/signalweave) — single-host authentication-event correlation with Python, SQLite and FastAPI. | A documented local unpaced run processed 50,000 synthetic events in 1.37 s, yielding 2,500 cases; 13 recorded pytest cases passed. | [Medium](https://medium.com/@okydwiprass10/the-login-that-succeeded-after-eight-accounts-failed-82f1c4811461) · [Manuscript](https://github.com/D3FAULT-web/signalweave/blob/main/SignalWeave.md) | [Passed](https://github.com/D3FAULT-web/signalweave/actions/runs/51759242827) |

## Evidence and verification

- Dates are study or project revision dates, not Medium publication timestamps. CAPZ is dated December 24 in its study directory and was added to the lab on December 25.
- Study links lead to methods, code, results and limitations. Medium links are included only where the public article was confirmed; a GitHub manuscript is not a claim that the article has appeared on Medium.
- CI links point to successful GitHub Actions runs on `main` observed on December 27, 2026. They are a record of specific checks and revisions, not a guarantee that later changes pass. The shared vulnerability matrix verified four studies; Firefox has a separate two-OS policy workflow.
- Pin Sentry's [initial failing run](https://github.com/D3FAULT-web/pin-sentry/actions/runs/51783022393) was followed by a successful repair. IntentLock's [December 26 failing PR run](https://github.com/D3FAULT-web/intentlock/actions/runs/51820132470) was followed by a fix and successful main-branch verification.
- Public-data benchmarks distinguish source labels from synthetic evidence. Metrics are reported with their workload and known limitations; timings depend on the host.
- Where provided, follow pinned input hashes, fixture generators, committed results and independent verifiers. Consult each study's cited primary sources for vulnerability facts.
- Use isolated execution and sanitized fixtures. Some Docker-based dashboards have no built-in authentication; read the deployment limits before use.

## Quickstart (local)

Clone the lab and choose a study. For example, to replay the KEV benchmark on Linux with Python 3.12 and DejaVu Sans fonts installed:

```bash
git clone https://github.com/D3FAULT-web/security-research-lab.git
cd security-research-lab/02-empirical-benchmarks/2026-12-26-kev-rollup
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python generate_dataset.py
python run_benchmark.py
python sensitivity.py
python render_visuals.py
python verify.py
```

Run replays in disposable checkouts, since some scripts overwrite recorded outputs. For other studies and systems, follow their own prerequisites and reproduction instructions.

## Responsible use

This work is intended for defensive engineering, detection validation, and authorized security research. A synthetic test result is not evidence of compromise, exploitation, or security in an untested deployment.
