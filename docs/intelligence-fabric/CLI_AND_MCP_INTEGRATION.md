# CLI and MCP Integration Plan

Status: design only. Requires implementation and local validation on the user's machines.

## Gemini CLI
Preferred options:
1. Use Gemini API directly for high-volume orchestrated model requests.
2. Use Gemini CLI as a local coding/research worker when its interactive terminal capabilities are useful.
3. Expose Qudron tools through a documented MCP server.
4. Package reusable Qudron workflows as a Gemini CLI extension with context instructions, MCP server configuration, and slash commands.

Do not assume CLI subscription authentication grants API quota. Respect the installed CLI's supported auth and usage limits.

## Codex CLI
Preferred options:
1. Use Codex SDK to start, continue, and resume local coding threads programmatically.
2. Use Codex App Server for custom clients that need authentication, conversation history, approvals, and streamed agent events.
3. Use codex exec for bounded non-interactive jobs where supported.
4. Give each worker a separate worktree/branch and explicit writable root.
5. Capture diffs, test logs, exit status, and artifact hashes.

Do not run multiple workers against the same mutable worktree.

## MCP tool fabric
Expose narrowly scoped tools such as:
- qudron.task.create / task.get / task.cancel
- qudron.memory.search / memory.propose / memory.approve
- qudron.workspace.read / workspace.write_scoped
- qudron.git.diff / git.create_branch / git.open_pr
- qudron.test.run / test.report
- qudron.evidence.record / evidence.verify
- qudron.policy.check / approval.request

Every tool must have:
- strict JSON schema
- authentication and authorization
- per-tool timeout and resource limits
- audit event
- idempotency behavior for writes
- explicit error contract

Use allowlists; do not expose unrestricted shell, filesystem, browser, or GitHub write access to every agent.

## Browser and DOM automation
A browser worker may inspect rendered DOM/accessibility trees for authorized testing and user-directed web workflows. It must not:
- scrape private chat transcripts to emulate a model API
- harvest cookies, tokens, or session credentials
- bypass paywalls, quotas, CAPTCHA, or access controls
- automate prohibited scraping or bulk extraction

For AI model access, use the provider API/SDK. Browser automation is for UI interaction, not model inference transport.

## Local execution
- Run each CLI worker in a disposable workspace.
- Set cwd, environment allowlist, timeout, CPU/memory limits, and network policy.
- Do not inherit all parent environment variables.
- Store stdout/stderr as redacted artifacts.
- Kill the full process group on cancellation.
- Validate exit code and resulting repository state independently.
