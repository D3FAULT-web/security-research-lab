# When tool discovery costs more than the catalog

**2026-12-24-R · Measured client simulation · No live inference**

Should an agent load every eligible schema, or look tools up as it goes? With the small, synthetic invoice schemas in this study, the versioned strategy used 171.35 context tokens per successful authorized lookup at 64 tools, versus 4,499.40 for a fresh list. With just one tool it used 179 versus 63. The experiment also found that a three-tick delay in cache version updates exposed revoked definitions even when the final guard refused execution.

![Measured cost across four catalog sizes](results/cost.svg)

## Reproduce

Use Python 3.12 in a clean environment. The first run needs the public tokenizer vocabulary. For an isolated rerun, prefill the tiktoken cache on a connected staging host and transfer that cache with the packages. No model API, credentials or MCP endpoint are used.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python study.py
python verify.py rerun
python -m unittest -v
python plot.py rerun
```

After installation, the single demo command is `python study.py`. It writes to `rerun/`. Use `python verify.py` to audit the committed measurements. Timing varies by machine. The Python version, platform and tokenizer are recorded in [environment.txt](results/environment.txt).

## Decision

| 64 tools, 480 attempts per arm | Eligible completions | Tokens per success | Revoked definitions returned | Outdated versions returned |
|---|---:|---:|---:|---:|
| Fresh list | 400/400 | 4,499.40 | 0 | 0 |
| Search with ten-tick TTL | 373/400 | 180.36 | 4 | 9 |
| Search with current versions | 400/400 | 171.35 | 0 | 0 |
| Search with delayed versions | 377/400 | 178.77 | 3 | 3 |

A tick is one request per tenant. Counts are returned definitions, which can overlap, not affected users. Ten ticks is a stress parameter. The versioned arm retained the same TTL. At 64 tools the TTL arm spent fewer total tokens than the versioned arm, yet completed fewer authorized tasks. Ranking purely by aggregate tokens rewards dropped work.

For this workload, pilot versioned discovery at the tested sizes 4, 16 and 64 only if the revision feed is current. Keep a fresh list for the single-tool case. The exact crossover between one and four remains unmeasured. A small saving never overrides a privacy failure. If revisions cannot be trusted, bypass the cache and fetch a fresh authorization-filtered list or withhold context if the authority is unavailable. Check authorization again immediately before use.

## Method and limitations

Read [the protocol](PROTOCOL.md) and [evidence map](claims.md). Two simulated tenants, each with one principal, issue 48 requests per seed. Five paired seeds and four catalog sizes run against four strategies. The same trace is replayed for all strategies. Group discovery returns at most two eligible candidates. A miss retries with the exact identifier. The router knows its target. A compact JSON array, discovery descriptor, query and reply are counted independently when sent. The version counters live in the client and do not enter model context. An already populated cache can still deliver tokens to a new request. Every request starts a fresh model context.

The [raw events](results/events.csv) distinguish authorized requests from successful completions. Hits count discovery calls. The [summary](results/summary.csv) divides tokens for all attempts by successful eligible lookups, with min/max ratios by seed. The ns column times in-memory resolution and message assembly only. The p95 is the 456th ordered observation out of 480. No network round trips, server-side prefix caching, model accuracy, prior conversation history, output tokens, billing or execution are measured. Revocation cannot remove a schema from earlier transcripts. The favorable arm assumes a coherent source of revisions. For real systems scope the cache by principal and grant set as well as tenant, policy version, schema version and normalized request. Evaluate delivery races and use an atomic authorization snapshot before considering a pilot.

No third-party datasets are bundled. All events are synthesized by study.py. Review the dependency licenses before redistribution.
