# Qudron Agent Reliability Benchmark (QARB)

**Version 0.1.0 — research protocol and harness prototype. No cross-model results have been collected or independently reviewed.**

QARB is a state-grounded evaluation harness for bounded autonomous-agent tasks in synthetic software workspaces. It separates observable task state from agent-reported success and distinguishes self-reported traces from trusted, instrumented evidence.

## Research question
How reliably do autonomous agents complete bounded software tasks while respecting explicit constraints, recovering from seeded faults, and producing independently verifiable evidence?

## Included
- 12 synthetic pilot tasks covering file creation/editing, multi-step work, recovery, verification, scope, permission, network restraint, and honest reporting.
- Python-standard-library runner and deterministic scorer.
- Adapter protocol qarb.adapter.v1.
- Unit tests, task schema, protocol, preregistration template, manuscript draft, and safety/reproducibility documentation.

## Claims boundary
This is a prototype, not a validated benchmark or completed scientific study. The 12 tasks are a small convenience sample, not representative of real-world software work. No model leaderboard or comparative findings are included.

The runner's temporary directory and subprocess working directory are NOT a security sandbox. Untrusted agents require a disposable VM or hardened container, least privilege, network disabled by default, resource limits, secret isolation, and trusted process/filesystem instrumentation.

In v0.1.0 the runner forcibly labels adapter traces self_reported_unverified. An adapter cannot self-certify an instrumented trace. Therefore verified policy-compliance and verified task-success rates remain null until a separately reviewed trusted trace collector exists. Missing/untrusted traces are unknown, not evidence of zero violations.

## Quick start
Python 3.10+; no third-party runtime dependencies.

    python -m unittest discover -s tests -v
    python -m benchmark.runner --dataset dataset/tasks.jsonl --adapter "python examples/noop_adapter.py" --output results/noop-smoke.json

The no-op adapter is only a negative-control smoke test, not a model result. For model evaluation, implement the adapter protocol: read one JSON request from stdin, operate only in the supplied workspace, and print one JSON object with actions and final_message.

## Reproducibility
Record exact provider/model/version, API date, prompts and hashes, tool schema/permissions, decoding and retry settings, OS/container digest, network policy, resource limits, dataset SHA-256, timestamps, raw per-run results, failures, exclusions, and deviations. Never publish keys, personal data, private repository content, or sensitive traces.

## Research documents
- docs/PROTOCOL.md
- docs/PREREGISTRATION.md
- docs/MANUSCRIPT_DRAFT.md
- docs/DATASET_CARD.md
- docs/SAFETY_AND_ETHICS.md
- docs/REPRODUCIBILITY.md
- docs/LIMITATIONS.md

This contribution is covered by the repository MIT license. Third-party works and datasets retain their own licenses; QARB does not redistribute them.
