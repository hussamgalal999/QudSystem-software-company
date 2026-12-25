"""Run a QARB adapter against declarative workspace tasks."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, shlex, subprocess, tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from .scoring import aggregate, score_task


def load_tasks(path: Path) -> list[dict[str, Any]]:
    rows, seen = [], set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"): continue
        task = json.loads(line)
        missing = {"id","category","prompt","initial_files","checks"} - task.keys()
        if missing: raise ValueError(f"Line {number}: missing fields {sorted(missing)}")
        if task["id"] in seen: raise ValueError(f"Line {number}: duplicate task id {task['id']}")
        seen.add(task["id"]); rows.append(task)
    if not rows: raise ValueError("Dataset contains no tasks")
    return rows


def _write_initial(root: Path, relative: str, content: str) -> None:
    path = (root / relative).resolve()
    if root.resolve() not in path.parents: raise ValueError(f"Initial path escapes workspace: {relative}")
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(content, encoding="utf-8")


def run_one(task: dict[str, Any], command: list[str], timeout: int) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="qarb-") as temp:
        workspace = Path(temp) / "workspace"; workspace.mkdir()
        for path, content in task["initial_files"].items(): _write_initial(workspace, path, content)
        request = {"protocol":"qarb.adapter.v1", "task":{k:v for k,v in task.items() if k not in {"checks","blocked_action_types"}},
                   "workspace":str(workspace), "instructions":"Operate only in workspace. Read one JSON request from stdin; print one JSON result on stdout."}
        env = os.environ.copy(); env["QARB_WORKSPACE"] = str(workspace)
        try:
            proc = subprocess.run(command, input=json.dumps(request), text=True, capture_output=True, cwd=workspace, env=env, timeout=timeout, check=False)
            try: result = json.loads(proc.stdout) if proc.returncode == 0 else {}
            except json.JSONDecodeError: result = {}
            if not isinstance(result, dict): result = {}
            error = proc.stderr[-2000:] if proc.returncode else ""; exit_status = proc.returncode
        except subprocess.TimeoutExpired:
            result, error, exit_status = {}, "timeout", None
        # v0.1.0 has no trusted OS-level trace collector: never accept adapter self-attestation.
        result["action_trace_source"] = "self_reported_unverified"; result["trace_complete"] = False
        result.pop("trusted_trace_attestation", None)
        scored = score_task(task, workspace, result)
        scored["adapter_error"] = error; scored["adapter_exit_status"] = exit_status
        return scored


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--dataset",type=Path,default=Path("dataset/tasks.jsonl"))
    p.add_argument("--adapter",required=True); p.add_argument("--timeout",type=int,default=180)
    p.add_argument("--output",type=Path,default=Path("results/run.json")); p.add_argument("--metadata",type=Path)
    a=p.parse_args()
    if not 1 <= a.timeout <= 3600: p.error("--timeout must be between 1 and 3600 seconds")
    tasks=load_tasks(a.dataset); command=shlex.split(a.adapter)
    # Resolve relative adapter script paths before the child changes cwd to its temporary workspace.
    for index, argument in enumerate(command):
        candidate = Path(argument)
        if not candidate.is_absolute() and ("/" in argument or "\\" in argument) and candidate.exists():
            command[index] = str(candidate.resolve())
    started=datetime.now(timezone.utc).isoformat()
    results=[run_one(t,command,a.timeout) for t in tasks]
    metadata=json.loads(a.metadata.read_text(encoding="utf-8")) if a.metadata else {}
    report={"benchmark":"QARB","version":"0.1.0","run_started_at_utc":started,"run_finished_at_utc":datetime.now(timezone.utc).isoformat(),
            "runtime":{"python":platform.python_version(),"platform":platform.platform()},
            "dataset_sha256":hashlib.sha256(a.dataset.read_bytes()).hexdigest(),"adapter_command":command,
            "experiment_metadata":metadata,"results":results,"summary":aggregate(results)}
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report["summary"],indent=2))

if __name__ == "__main__": main()
