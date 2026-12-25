# Qudron Intelligence Fabric — Architecture v0.1

Status: design proposal; not yet implemented or load-tested.

## Goals
- Route work across authorized model providers and local CLI agents.
- Separate planning, execution, verification, and policy enforcement.
- Support bounded concurrency from one worker to 100 logical workers.
- Preserve auditable evidence, reproducibility, and human control.
- Keep provider credentials and user data within their approved trust boundaries.

## Non-goals
- Do not scrape authenticated chat websites or extract browser cookies/session tokens.
- Do not impersonate provider APIs or bypass subscriptions, quotas, CAPTCHA, access controls, or terms.
- Do not treat a ChatGPT web session as an OpenAI API credential.
- Do not claim 100 logical roles means 100 simultaneous model calls or processes.
- Do not allow agents to silently modify their own policies, permissions, or production deployment.

## Logical architecture

1. **Control Plane**
   - Task intake, identity, policy evaluation, budget reservation, scheduler, cancellation.
   - Durable task state machine: queued → leased → running → verifying → succeeded/failed/cancelled.
2. **Intelligence Gateway**
   - Provider registry and capability discovery.
   - Model routing by task type, quality target, latency, context, price, availability, and data policy.
   - Per-provider rate limits, circuit breakers, retry budgets, usage accounting.
3. **Agent Runtime**
   - Planner/decomposer, specialist workers, CLI workers, browser workers, tool workers.
   - Each worker receives a scoped task contract and least-privilege capability token.
4. **Tool Fabric**
   - MCP servers, approved REST APIs, local process adapters, Git operations, sandboxed terminal, controlled browser.
   - Tool allowlists and schema validation; no arbitrary tool discovery at execution time without policy approval.
5. **Collective Memory**
   - Episodic task records, semantic knowledge, procedural playbooks, decisions, and evidence.
   - Provenance, timestamps, source confidence, retention, redaction, access controls.
6. **Verification Plane**
   - Independent state checks, tests, diff review, security review, policy checks, evidence validation.
   - Worker self-report is never sufficient proof of completion.
7. **Improvement Lab**
   - Offline evaluation, experiment proposals, benchmark runs, regression analysis, canary releases.
   - Improvements are proposed as versioned changes and require approval before production rollout.

## Hierarchical execution

CEO/Coordinator
→ Domain orchestrators
→ Planner and task decomposer
→ Bounded worker pools
→ Independent verifier and critic
→ Integration/release controller
→ Human approval for high-impact actions

Workers must not share a writable working tree. Use isolated workspaces/branches and merge through an integration controller after tests and review.

## Task contract
Every task includes:
- task_id, parent_id, objective, acceptance_criteria
- allowed_tools, denied_actions, workspace_scope
- data_classification, network_policy, secret_scope
- budget_tokens, budget_usd, deadline, retry_limit
- required_evidence, verifier_profile, approval_level

## Scheduling and reliability
- Durable queue and transactional task ledger.
- Lease expiry and heartbeat for worker recovery.
- Idempotency keys for side-effecting tools.
- Exponential backoff with jitter for transient provider errors.
- Bounded retries; never retry non-idempotent side effects blindly.
- Backpressure when provider quota, queue age, or verifier capacity is exceeded.
- Per-provider circuit breaker and global kill switch.
- Cancellation propagated to child tasks and subprocess groups.
- Checkpoints after meaningful state transitions.

## Memory model
- Shared memory is append-only evidence and approved knowledge, not unrestricted shared scratch space.
- Separate private worker context from shared project memory.
- Every memory item carries source, owner, timestamp, confidence, sensitivity, and expiry.
- Conflicting claims remain explicitly contested until adjudicated.
- Never store API keys, session cookies, passwords, or private user data in semantic memory.

## Safety boundaries
- Isolated disposable containers/VMs for untrusted code and agents.
- Network disabled by default; explicit egress allowlists.
- Secrets injected at runtime, never into prompts or logs.
- Read-only by default; write scopes are task-specific.
- Human approval for publishing, purchases, account changes, production deploys, destructive operations, and external messages.
- Immutable audit records for tool calls, policy decisions, artifacts, and approvals.

## Concurrency model
A 100-role roster is a logical organization, not a promise of 100 simultaneous LLM requests. Runtime concurrency is controlled independently for:
- model API requests
- local CLI processes
- browser sessions
- sandbox jobs
- verification jobs

Ramp: 1 → 5 → 10 → 25 → 50 → 100 only after passing quality, cost, safety, and recovery gates at each stage.

## Service-level measurements
Track:
- task success verified by external state
- policy violation rate (unknown if trusted trace unavailable)
- verifier disagreement and false-accept rate
- p50/p95 latency
- cost per verified success
- retry and timeout rates
- queue age and worker utilization
- recovery after process/provider failure
- human approval and rejection rates

## Status
This document specifies a target architecture. No runtime, provider connection, or 100-worker deployment is claimed by this document.
