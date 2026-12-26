# Evidence map

Accessed 2026-12-24. These sources inform the experiment. All measured numbers are local.

- **Protocol.** The [MCP tools specification, 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), Capabilities and Listing Tools, allows the available set to depend on request authorization. It does not prescribe our simulated client cache.
- **Prior work.** [Anthropic, Advanced tool use, Tool Search Tool](https://www.anthropic.com/research/advanced-tool-use) describes deferred loading. Its vendor measurements are excluded from this study.
- **Measurement.** [OpenAI tiktoken, README](https://github.com/openai/tiktoken) documents o200k_base. Local version 0.14.0 tokenizes each compact JSON message. No model or price is inferred.
- **Observations.** Run `python study.py`, then `python verify.py rerun`. In results/summary.csv lines 2–5, 6–9, 10–13 and 14–17 cover 1, 4, 16 and 64 tools. Lines 14–17 supply the README table. Filter results/events.csv by size, seed, tenant, mode and tick to inspect each trace. The grant calendar is independently checked in verify.py.
- **Inference.** The gate in PROTOCOL.md is a proposed adoption rule. Five seeded runs describe sensitivity on generated traces. They cannot establish population rates. A stale feed is a simulated failure condition, not a finding against a deployed product.
