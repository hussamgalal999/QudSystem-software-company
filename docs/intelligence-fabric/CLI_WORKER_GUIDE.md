# Qudron Local CLI Workers — Gemini CLI and Codex CLI

Status: host-side adapter prototype. The command builder and parser are implemented and covered by mock tests. The adapter is not yet connected to the durable Qudron job queue or deployed as a local bridge.

## Why host-side
Gemini CLI and Codex CLI are authenticated user-installed applications. They should run in a host-controlled worker process with their own local authentication and isolated workspaces, not be assumed to exist inside the Qudron Docker image.

## Supported headless contracts

### Gemini CLI
Official headless mode uses `-p` / `--prompt` and supports machine-readable JSON output. The documented JSON response contains `response`, `stats`, and optional `error` fields.

Example:
```bash
gemini --output-format json --sandbox --approval-mode=auto_edit --prompt "Review the staged change"
```

References:
- https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/headless.md
- https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/cli-reference.md

### Codex CLI
Official non-interactive mode is `codex exec`. JSONL output is available with `--json`; `--sandbox workspace-write` grants only workspace-scoped writes. The adapter uses `--ephemeral` to avoid persisting rollout files for one-shot tasks.

Example:
```bash
codex exec --ephemeral --json --sandbox workspace-write --cd ./isolated-worktree "Implement the assigned task"
```

References:
- https://learn.chatgpt.com/docs/non-interactive-mode
- https://learn.chatgpt.com/docs/cli/reference

## Current implementation
- `cli_adapters.py` builds fixed argument vectors for `gemini` and `codex`.
- No `shell=True`; user prompts are passed as a single argument.
- Workspace path must exist.
- Gemini uses `--sandbox` and JSON output.
- Codex uses `exec --ephemeral --json --sandbox workspace-write --cd <workspace>`.
- CLI process receives an environment allowlist; API keys such as `OPENAI_API_KEY` and `GEMINI_API_KEY` are not inherited.
- Timeouts are bounded and process groups are terminated on POSIX.
- Output parsers reject malformed or empty final responses.
- Exception text withholds raw stderr to reduce accidental local-data leakage.

## Required integration before production use
1. Add a host-side bridge service with authenticated mTLS or short-lived scoped token.
2. Add a durable lease/heartbeat protocol to claim a job from Qudron.
3. Create a disposable git worktree or temporary workspace for each task.
4. Apply per-task tool, network, filesystem, CPU, memory, and wall-clock limits.
5. Require explicit task policy and approval tier before any CLI is invoked.
6. Record command metadata, CLI version, model selection, workspace commit, exit status, and artifact hashes. Do not store raw secrets or unredacted stderr.
7. Verify resulting repository state independently; CLI's final message is not proof of completion.
8. Add cancellation propagation and cleanup of child processes/worktrees.
9. Run Windows and Linux integration tests with locally installed CLIs and user-authorized authentication.
10. Keep the bridge disabled until the operator explicitly enables it.

## Security warning
Do not use `--yolo`, `--dangerously-bypass-approvals-and-sandbox`, or unrestricted shell permissions for unattended workers. The Codex CLI documentation explicitly warns that bypassing approvals and sandboxing is dangerous. Keep Gemini sandbox mode enabled. Never mount browser cookies or copy authentication tokens into worker prompts.

## Current limits
- No real Gemini CLI or Codex CLI process was started by CI; tests use mocked subprocesses.
- No CLI authentication was read or tested.
- The host bridge, queue lease integration, and end-to-end local execution remain future work.
