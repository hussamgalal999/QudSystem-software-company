import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cli_adapters


class FakeProcess:
    def __init__(self, command, **kwargs):
        self.command = command
        self.kwargs = kwargs
        self.pid = 12345
        self.returncode = 0

    def communicate(self, timeout=None):
        if self.command[0].endswith("gemini"):
            return json.dumps({"response": "gemini ok", "stats": {"tokens": 12}}), ""
        return (
            json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "codex ok"}})
            + "\n" + json.dumps({"type": "turn.completed", "usage": {"input_tokens": 8}}),
            "",
        )

    def wait(self, timeout=None):
        return self.returncode


class CLIAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_gemini_command_uses_headless_json_and_sandbox(self):
        command = cli_adapters.build_command("gemini", "inspect repo", self.workspace)
        self.assertEqual(command[:2], ["gemini", "--output-format"])
        self.assertIn("--output-format", command)
        self.assertIn("json", command)
        self.assertIn("--sandbox", command)
        self.assertIn("--approval-mode=auto_edit", command)

    def test_codex_command_uses_ephemeral_json_and_workspace_write_sandbox(self):
        command = cli_adapters.build_command("codex", "fix tests", self.workspace)
        self.assertEqual(command[:3], ["codex", "exec", "--ephemeral"])
        self.assertIn("--json", command)
        self.assertIn("workspace-write", command)
        self.assertIn(str(self.workspace.resolve()), command)

    def test_workspace_and_prompt_are_required(self):
        with self.assertRaises(ValueError):
            cli_adapters.build_command("gemini", "prompt", self.workspace / "missing")
        with self.assertRaises(ValueError):
            cli_adapters.build_command("codex", " ", self.workspace)

    def test_unknown_provider_is_rejected(self):
        with self.assertRaises(ValueError):
            cli_adapters.build_command("browser_dom", "prompt", self.workspace)

    def test_gemini_headless_json_is_parsed(self):
        answer, stats = cli_adapters._parse_gemini('{"response":"hello","stats":{"tokens":2}}')
        self.assertEqual(answer, "hello")
        self.assertEqual(stats["tokens"], 2)

    def test_codex_jsonl_extracts_completed_agent_message(self):
        events = [
            {"type": "item.completed", "item": {"type": "agent_message", "text": "done"}},
            {"type": "turn.completed", "usage": {"input_tokens": 4}},
        ]
        answer, stats = cli_adapters._parse_codex("\n".join(json.dumps(x) for x in events))
        self.assertEqual(answer, "done")
        self.assertEqual(stats["input_tokens"], 4)

    def test_cli_environment_excludes_provider_secrets(self):
        with patch.dict("os.environ", {"PATH": "/bin", "OPENAI_API_KEY": "secret",
                                       "GEMINI_API_KEY": "secret2", "HOME": "/tmp/home"}, clear=True):
            env = cli_adapters._cli_environment()
        self.assertEqual(env, {"PATH": "/bin", "HOME": "/tmp/home"})

    def test_run_cli_agent_executes_without_shell_and_parses_result(self):
        with patch.object(cli_adapters.shutil, "which", return_value="/usr/bin/gemini"):
            with patch.object(cli_adapters.subprocess, "Popen", side_effect=FakeProcess) as popen:
                result = cli_adapters.run_cli_agent("gemini", "do task", self.workspace)
        self.assertEqual(result["response"], "gemini ok")
        self.assertFalse(popen.call_args.kwargs["shell"])
        self.assertEqual(popen.call_args.kwargs["cwd"], str(self.workspace.resolve()))


if __name__ == "__main__":
    unittest.main()
