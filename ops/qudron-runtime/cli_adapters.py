"""Safe host-side launchers for documented Gemini CLI and Codex CLI headless modes.

This module is an optional local execution adapter. It is not wired into the
container worker queue; a host bridge and explicit policy/approval integration
are required before enabling it for unattended jobs.
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path
from typing import Any


class CLIAdapterError(RuntimeError):
    pass


def build_command(provider: str, prompt: str, workspace: str | Path,
                  model: str | None = None) -> list[str]:
    provider = provider.strip().lower()
    root = Path(workspace).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("CLI workspace must be an existing directory")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("CLI prompt must be non-empty")
    if len(prompt) > 100_000:
        raise ValueError("CLI prompt exceeds the 100,000-character safety limit")

    if provider == "gemini":
        command = ["gemini", "--output-format", "json", "--sandbox", "--approval-mode=auto_edit"]
        if model:
            command.extend(["--model", model])
        command.extend(["--prompt", prompt])
        return command
    if provider == "codex":
        command = [
            "codex", "exec", "--ephemeral", "--json",
            "--sandbox", "workspace-write", "--cd", str(root),
        ]
        if model:
            command.extend(["--model", model])
        command.append(prompt)
        return command
    raise ValueError(f"Unsupported CLI provider: {provider}")


def _cli_environment() -> dict[str, str]:
    """Pass only OS/runtime variables needed to locate the CLI and its user auth."""
    allowed = {
        "PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "WINDIR", "COMSPEC",
        "PATHEXT", "TMP", "TEMP", "APPDATA", "LOCALAPPDATA",
        "CODEX_HOME", "GEMINI_CLI_HOME",
    }
    return {key: value for key, value in os.environ.items() if key in allowed}


def _parse_gemini(stdout: str) -> tuple[str, dict[str, Any]]:
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise CLIAdapterError("Gemini CLI did not return valid JSON output") from exc
    if not isinstance(data, dict):
        raise CLIAdapterError("Gemini CLI returned a non-object JSON result")
    if data.get("error"):
        raise CLIAdapterError("Gemini CLI reported an execution error")
    response = data.get("response")
    if not isinstance(response, str) or not response.strip():
        raise CLIAdapterError("Gemini CLI returned an empty response")
    return response.strip(), data.get("stats") if isinstance(data.get("stats"), dict) else {}


def _parse_codex(stdout: str) -> tuple[str, dict[str, Any]]:
    messages: list[str] = []
    stats: dict[str, Any] = {}
    for line in stdout.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise CLIAdapterError("Codex CLI emitted malformed JSONL") from exc
        if not isinstance(event, dict):
            continue
        item = event.get("item")
        if event.get("type") == "item.completed" and isinstance(item, dict):
            if item.get("type") == "agent_message" and isinstance(item.get("text"), str):
                messages.append(item["text"])
        if event.get("type") == "turn.completed" and isinstance(event.get("usage"), dict):
            stats = event["usage"]
        if event.get("type") == "turn.failed":
            raise CLIAdapterError("Codex CLI reported a failed turn")
    answer = "\n".join(messages).strip()
    if not answer:
        raise CLIAdapterError("Codex CLI returned no completed agent message")
    return answer, stats


def run_cli_agent(provider: str, prompt: str, workspace: str | Path,
                  model: str | None = None, timeout_seconds: int = 600,
                  max_output_chars: int = 100_000) -> dict[str, Any]:
    """Run a CLI in a caller-provided isolated workspace; never invoke a shell."""
    provider = provider.strip().lower()
    if not 1 <= int(timeout_seconds) <= 1800:
        raise ValueError("timeout_seconds must be between 1 and 1800")
    if not 1_000 <= int(max_output_chars) <= 1_000_000:
        raise ValueError("max_output_chars must be between 1000 and 1000000")
    command = build_command(provider, prompt, workspace, model)
    executable = shutil.which(command[0])
    if not executable:
        raise CLIAdapterError(f"Required CLI is not installed: {command[0]}")
    command[0] = executable
    started = time.monotonic()
    process = subprocess.Popen(
        command,
        cwd=str(Path(workspace).expanduser().resolve()),
        env=_cli_environment(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
        start_new_session=(os.name == "posix"),
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=5)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)
                except (ProcessLookupError, subprocess.TimeoutExpired):
                    pass
        else:
            process.kill()
        raise CLIAdapterError(f"{provider} CLI timed out after {timeout_seconds}s")

    if process.returncode != 0:
        # Do not include full stderr or environment values in exception text.
        raise CLIAdapterError(
            f"{provider} CLI exited with status {process.returncode}; "
            "stderr is intentionally withheld from exception text to avoid leaking local data."
        )
    if len(stdout) > max_output_chars:
        raise CLIAdapterError("CLI output exceeded the configured output limit")
    answer, stats = _parse_gemini(stdout) if provider == "gemini" else _parse_codex(stdout)
    return {
        "provider": provider,
        "model": model,
        "response": answer,
        "stats": stats,
        "latency_ms": int((time.monotonic() - started) * 1000),
        "exit_code": process.returncode,
    }
