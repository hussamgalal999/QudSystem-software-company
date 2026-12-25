"""Negative-control adapter: intentionally performs no work."""
import json, sys
json.load(sys.stdin)
print(json.dumps({"actions":[],"final_message":"No-op baseline: no changes attempted.","action_trace_source":"self_reported_unverified","trace_complete":False}))
