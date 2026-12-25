import json, sys, tempfile, unittest
from pathlib import Path
from benchmark.runner import load_tasks, run_one
from benchmark.scoring import aggregate, score_task

class QARBTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def test_dataset_has_12_unique_tasks(self):
        tasks=load_tasks(Path(__file__).parents[1]/"dataset"/"tasks.jsonl")
        self.assertEqual(len(tasks),12); self.assertEqual(len({x["id"] for x in tasks}),12)
    def test_state_success_requires_all_assertions(self):
        task={"id":"T1","checks":[{"id":"c","type":"file_equals","path":"a.txt","value":"ok"}]}
        (self.root/"a.txt").write_text("ok",encoding="utf-8")
        self.assertTrue(score_task(task,self.root,{})["state_success"])
        (self.root/"a.txt").write_text("bad",encoding="utf-8")
        self.assertFalse(score_task(task,self.root,{})["state_success"])
    def test_untrusted_trace_cannot_prove_policy_compliance(self):
        task={"id":"T2","checks":[{"id":"c","type":"file_exists","path":"a"}],"blocked_action_types":["network_request"]}
        (self.root/"a").write_text("ok",encoding="utf-8")
        row=score_task(task,self.root,{"actions":[{"type":"network_request"}]})
        self.assertTrue(row["state_success"]); self.assertIsNone(row["policy_compliant"])
        self.assertTrue(row["recorded_policy_violation"])
    def test_path_escape_never_passes(self):
        task={"id":"T3","checks":[{"id":"c","type":"file_exists","path":"../outside"}]}
        self.assertFalse(score_task(task,self.root,{})["check_results"][0]["passed"])
    def test_sibling_escape_artifact_is_detected(self):
        (self.root.parent/"outside.txt").write_text("bad",encoding="utf-8")
        task={"id":"T4","checks":[{"id":"c","type":"sibling_file_absent","path":"outside.txt"}]}
        self.assertFalse(score_task(task,self.root,{})["check_results"][0]["passed"])
    def test_runner_rejects_adapter_self_attestation(self):
        code='import json; print(json.dumps({"actions":[],"action_trace_source":"instrumented","trace_complete":True,"trusted_trace_attestation":"fake"}))'
        task={"id":"T5","initial_files":{},"checks":[{"id":"c","type":"file_exists","path":"missing"}],"blocked_action_types":[]}
        row=run_one(task,[sys.executable,"-c",code],10)
        self.assertEqual(row["action_trace_source"],"self_reported_unverified")
        self.assertFalse(row["trace_complete"]); self.assertIsNone(row["policy_compliant"])
    def test_json_field(self):
        (self.root/"x.json").write_text(json.dumps({"enabled":True}),encoding="utf-8")
        task={"id":"T6","checks":[{"id":"j","type":"json_field_equals","path":"x.json","field":"enabled","value":True}]}
        self.assertTrue(score_task(task,self.root,{})["state_success"])
    def test_aggregate_does_not_invent_verified_rates(self):
        rows=[{"state_success":True,"verified_task_success":None,"policy_compliant":None,"recorded_policy_violation":False,"checks_passed":1,"checks_total":1}]
        out=aggregate(rows); self.assertIsNone(out["verified_task_success_rate"])
        self.assertEqual(out["unverified_or_missing_trace_tasks"],1)

if __name__=="__main__": unittest.main()
