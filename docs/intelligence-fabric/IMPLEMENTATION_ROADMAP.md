# Qudron Intelligence Fabric — Implementation Roadmap

Status: proposed work breakdown. No stage is complete until code, tests, and evidence exist.

## Phase 0 — Repository and runtime discovery
- Map current Qudron task runtime, MCP gateway, auth, worker registry, storage, and tests.
- Identify existing queue and persistence components before adding dependencies.
- Inventory Gemini CLI, Codex CLI, and model provider integrations already present.
- Produce architecture decision records (ADRs) and a threat model.

Acceptance:
- File-level architecture map with source links.
- No duplicate scheduler, memory, or tool gateway introduced without justification.
- Baseline tests and current branch/commit recorded.

## Phase 1 — Provider abstraction
- Define typed normalized request/response/event contracts.
- Implement OpenAI Responses adapter using official SDK.
- Implement Gemini API adapter using official SDK.
- Add Claude adapter only with explicit API credential.
- Add provider health, usage, rate limits, timeout, cancellation, and structured errors.

Acceptance:
- Contract tests with mock servers.
- No credentials in logs or test fixtures.
- Quota and billing errors handled without infinite retry.
- Provider selection is policy-driven and observable.

## Phase 2 — CLI worker adapters
- Codex SDK/App Server adapter.
- Gemini CLI process adapter and MCP extension.
- Separate workspace per job.
- Process-group cancellation and artifact capture.

Acceptance:
- Integration tests on Windows and Linux where available.
- Workspace escape tests.
- Timeout, cancellation, crash, and resume tests.
- No shared mutable worktree between parallel workers.

## Phase 3 — Durable orchestration
- Durable task ledger and queue.
- Worker leases, heartbeats, idempotency keys.
- Bounded concurrency and backpressure.
- Retry budgets, circuit breakers, checkpoints, cancellation propagation.

Acceptance:
- Crash/restart recovery tests.
- Duplicate delivery does not duplicate side effects.
- Provider outage does not create retry storm.
- Queue drains safely under cancellation.

## Phase 4 — Shared memory and evidence
- Append-only evidence log.
- Project memory with provenance and access controls.
- Memory proposals and approval workflow.
- Independent verifier interface.

Acceptance:
- Conflicting claims are retained and adjudicated, not overwritten.
- Sensitive data redaction tests.
- Evidence references immutable artifact hashes.
- Worker self-attestation cannot become trusted evidence.

## Phase 5 — Self-improvement laboratory
- Offline benchmark runs.
- Prompt/tool/model configuration experiments.
- A/B and canary evaluation.
- Regression detection and rollback.

Acceptance:
- Agents cannot directly modify production policy or deploy themselves.
- All improvements have a version, rationale, benchmark results, reviewer, and rollback plan.
- No self-modification without human approval.

## Phase 6 — Concurrency ramp
1 → 5 → 10 → 25 → 50 → 100 logical workers.

At each gate, measure:
- verified task success and verifier false accepts
- safety/policy failures and unknown evidence
- p50/p95 latency and queue age
- API quota, token spend, cost per verified success
- CPU/RAM, subprocess count, sandbox capacity
- cancellation latency and crash recovery

Advance only when thresholds are agreed and met. Start with one provider and a mock provider before multi-provider load.

## Initial issue sequence
1. ADR: provider adapter contract.
2. Inventory existing Qudron provider and CLI integrations.
3. Implement OpenAI Responses adapter.
4. Implement Gemini API adapter.
5. Implement Codex CLI SDK/App Server worker.
6. Implement Gemini CLI worker + MCP extension.
7. Add durable worker lease and idempotency layer.
8. Add evidence ledger and independent verifier.
9. Add model routing and quota-aware scheduling.
10. Add load-test harness and staged concurrency gates.

## Required human approvals
- API key and provider account connection.
- Any external publication or message.
- Production deployment.
- Destructive filesystem/Git operations.
- Changes to permission policies, network allowlists, or secret scopes.
