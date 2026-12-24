# Protocol recorded before measurement · 2026-12-24-R

Question: when does deferring tool schemas save context without exposing a revoked schema? Protect a new request from stale delivery. A trusted authority supplies a per-tenant grant epoch and a schema version. Discovery never authorizes execution. The experiment does not erase an earlier conversation.

Compare a fresh filtered catalog, a tenant-scoped search cache valid for ten logical ticks and the same cache keyed by both versions. Also hold back the version feed for three ticks as a failure control. Identical synthetic inputs. Two tenants, one principal each, 48 ticks per tenant, five paired seeds, 1/4/16/64 definitions per catalog. Revoke tool 0 at tick 12, restore it at 24, revoke it at 36. Change the schema at ticks 18 and 34. Mix exact and ambiguous group searches. Include repeated requests across changes. Validate tenant, grant and version independently at use time.

Count o200k_base tokens of compact JSON tool-context messages, including discovery calls, replies and retries. Divide all tokens, including denials, by successful authorized tasks. Record separately false denials, stale messages, revoked definitions, cross-tenant exposure and lookup time excluding tokenization. A fresh guard check blocks simulated use on denial. No model inference, billing or real service. A missing version or a delayed version may make a cache unsafe.

Adoption gate for this trace: zero exposed revoked or foreign definitions, zero outdated definitions, all eligible lookups successful and at least 25% fewer context tokens per success than fresh listing. A small catalog that loses the advantage and a delayed feed that breaks freshness both count against adoption. Report differences across seeds without claiming field prevalence.
