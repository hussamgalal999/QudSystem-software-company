# Existing Qudron Runtime Inventory (verified from main)

Snapshot inspected: repository default branch `main`, commit `e1039f4a6ae1408a49e03677c8fef88bef5ea781`.

This inventory is a source-level reading of the repository, not a live deployment inspection. Presence in source/configuration does not prove a provider credential is configured or a service is running.

## Existing components

| Area | Existing source | Verified capability / boundary |
|---|---|---|
| Model routing | `ops/qudron-runtime/qudron_worker.py`, `MODEL_ROUTING_AND_PROVIDER_READINESS.md` | FAST, BALANCED, REASONING profiles; base URL, API key, model ID and token-price configuration. |
| Model protocol | `qudron_worker.py` | Current `call_llm` sends OpenAI-compatible `/chat/completions` requests and parses `choices[0].message.content`. This is not yet the native OpenAI Responses API contract. |
| Spend protection | `qudron_worker.py` | Budget reservations, daily/monthly caps, per-order CVPen cap, explicit token-price checks, and fail-closed behavior. |
| Global model-call concurrency | `qudron_worker.py`, `.env.example` | SQLite-backed shared model-call slots; default 16, configurable up to 32 in current code. |
| Queue workers | `qudron_worker.py` | Worker process count is bounded to 1–8 by current environment parsing. |
| Swarm engine | `swarm_engine.py` | Producer → parallel reviewers → finalizer; default task swarm is bounded and current general cap is 5 agents. |
| CVPen swarm | `qudron_worker.py`, `agent_registry.json` | Separate cap up to 10 CVPen agents and up to 8 parallel reviews. |
| Role registry | `agent_registry.json`, `mcp_gateway.py` | 36 specialist role definitions are exposed through MCP status/catalogue; role definitions are not 36 continuously running processes. |
| MCP gateway | `mcp_gateway.py`, `MCP_GATEWAY.md` | Streamable HTTP MCP endpoint with authenticated, bounded task intake and a restricted tool set. |
| Optional free provider sidecar | `AI_PROVIDER_STRATEGY.md`, runtime README and Compose files | FreeLLM is an optional sidecar behind a Compose profile; it is not evidence that a given upstream provider is currently available. |
| Alternative gateway candidates | `AI_PROVIDER_STRATEGY.md` | LiteLLM and other gateways are evaluated as candidates, not automatically active services. |
| Local inference | `AI_PROVIDER_STRATEGY.md` | Ollama/llama.cpp are recommended for small local models and limited tasks; not for frontier-scale models on the currently documented low-memory machines. |
| OpenDots integration | `OPENDOTS_INTEGRATION.md`, Compose and bootstrap scripts | Existing integration path for exposing the restricted Qudron MCP server to OpenDots. |

## Key architectural implications

1. Do not build a second model gateway or second swarm engine before auditing the existing implementation.
2. The first missing high-value adapter is a native OpenAI Responses API path; the existing generic path is Chat Completions-shaped.
3. Gemini API, Gemini CLI, Codex SDK/App Server, and Claude API should be added as explicit adapters or CLI workers with provider-specific tests, not by scraping browser chat sessions.
4. The current general swarm cap (5), CVPen cap (10), process worker cap (8), and model-call cap (16 default / 32 maximum) are different resource dimensions. They must not be conflated.
5. Raising any cap to 100 requires load tests and review of SQLite contention, queue throughput, provider quotas, memory pressure, subprocess limits, and verifier capacity.
6. Existing docs explicitly reject browser-cookie/session scraping and undocumented private endpoints. Preserve and strengthen that rule.
7. Existing MCP gateway is intentionally restricted. Do not expose unrestricted shell, filesystem, publishing, payment, or account-management tools to every worker.

## Next source-level implementation order

1. Add tests around the existing provider contract and error normalization.
2. Implement an opt-in native OpenAI Responses adapter without breaking the current OpenAI-compatible Chat Completions route.
3. Implement a Gemini API adapter using the official SDK/API.
4. Add Codex SDK/App Server integration as an isolated CLI worker.
5. Add Gemini CLI integration as an isolated worker and optional MCP extension.
6. Normalize streaming, tool calls, usage, cancellation, provider errors, and model capability metadata.
7. Only after adapter contract tests pass, extend routing and concurrency limits.

## Evidence links

- [Provider strategy](../../ops/qudron-runtime/AI_PROVIDER_STRATEGY.md)
- [Model routing readiness](../../ops/qudron-runtime/MODEL_ROUTING_AND_PROVIDER_READINESS.md)
- [MCP gateway](../../ops/qudron-runtime/MCP_GATEWAY.md)
- [Worker implementation](../../ops/qudron-runtime/qudron_worker.py)
- [Swarm engine](../../ops/qudron-runtime/swarm_engine.py)
- [Agent registry](../../ops/qudron-runtime/agent_registry.json)
- [Model routing tests](../../ops/qudron-runtime/tests/test_model_routing.py)
- [Swarm tests](../../ops/qudron-runtime/tests/test_swarm_engine.py)
