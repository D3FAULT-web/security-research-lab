# Security Research Lab

Applied cybersecurity research, empirical detection benchmarks, and defensive engineering labs — focused on web security, offensive/defensive automation, cloud-native isolation, and AI-driven defense.

[![GitHub Repository](https://img.shields.io/badge/Lab-D3FAULT--web-081621?style=flat-square&logo=github)](https://github.com/D3FAULT-web/security-research-lab)
[![Medium Publications](https://img.shields.io/badge/Medium-@okydwiprass10-081621?style=flat-square&logo=medium)](https://medium.com/@okydwiprass10)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-46e2cb?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Docker Ready](https://img.shields.io/badge/Docker-Self--Hosted-8ebaff?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)

---

## Repository Architecture

This monorepo houses reproducible vulnerability analyses and data-driven security benchmarks. Standalone open-source tools engineered under the same initiative are maintained in dedicated repositories (linked in Section 03 below).

```text
security-research-lab/
├── 01-vulnerability-research/   # CVE root-cause dissections, protocol edge-cases & Sigma/Semgrep detection labs
├── 02-empirical-benchmarks/     # Reproducible detection & latency experiments (public datasets + synthetic stress logs)
└── .github/workflows/           # Path-scoped CI pipelines for automated benchmark & verification runs
```

---

## Research & Systems Catalog

### 01 · Vulnerability & Protocol Research

| Date | Research Topic | Focus & Target | Lab & Artifacts |
| :--- | :--- | :--- | :--- |
| 2026-12-24 | **Who Chooses the Runtime After Restore?** | `containerd` (`CVE-2026-156993` / `GHSA-mg9q-2m7w-vv47`), standalone vs. CRI boundary, Sigma policy verification | [View Study](./01-vulnerability-research/2026-12-24-containerd-checkpoint-trust) |

### 02 · Empirical Security Benchmarks

| Date | Benchmark Title | Datasets & Scale | Code & Results |
| :--- | :--- | :--- | :--- |
| 2026-12-23 | **What 97% Precision Hid in the Logs** | Loghub BGL (2,000 real records) + 40,000 synthetic service events | [View Benchmark](./02-empirical-benchmarks/2026-12-23-fatal-alerts) |
| 2026-12-24 | **The SSH Failures Hidden in One Second** | Loghub Linux 2K (677 SSH PAM rows) + 30,000 synthetic SSH events | [View Benchmark](./02-empirical-benchmarks/2026-12-24-ssh-triage) |
| 2026-12-24 | **When Tool Discovery Costs More Than the Catalog** | 7,680 simulated requests, schema costs and grant freshness | [Study and data](./02-empirical-benchmarks/2026-12-24-tool-discovery) |

### 03 · Standalone Security Engineering Systems

| Date | System | Stack & Capabilities | Repository & Walkthrough |
| :--- | :--- | :--- | :--- |
| 2026-12-23 | **SignalWeave** | Self-hosted authentication threat correlation engine (`Python 3.12`, `AsyncIO`, `SQLite`, `FastAPI`, `HTMX`, `Docker`) — 50,000 events in 1.37s | [GitHub](https://github.com/D3FAULT-web/signalweave) · [Medium](https://medium.com/@okydwiprass10/the-login-that-succeeded-after-eight-accounts-failed-82f1c4811461) |

---

## Research Standards & Verification

1. **Primary-Source Grounding:** Every vulnerability study cites verified primary advisories (NVD, GitHub Security Advisories, vendor release notes, or RFCs) and separates `[VERIFIED FACT]` from `[REPRODUCTION ANALYSIS]`.
2. **Reproducible Telemetry:** Empirical benchmarks pair SHA-256-verified public datasets (such as Loghub or CISA feeds) with deterministic, seed-locked synthetic generators to expose edge cases without fabricating metrics.
3. **Isolated Execution:** Lab containers default to `network_mode: none`, non-root users, and dropped Linux capabilities (`cap_drop: [ALL]`).

---

## Quickstart (Local Environment)

```bash
git clone https://github.com/D3FAULT-web/security-research-lab.git
cd security-research-lab

python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1

# Navigate into any study directory and install its local requirements:
cd 02-empirical-benchmarks/2026-12-24-ssh-triage
pip install -r requirements.txt
python generate_dataset.py
python -m unittest -v
```

---

## Responsible Use

All code, rules, and simulations in this repository are published strictly for defensive engineering, detection validation, and authorized security research.
