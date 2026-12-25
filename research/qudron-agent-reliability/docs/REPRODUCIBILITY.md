# Reproducibility Checklist

Before releasing results, disclose where safe:
- QARB version/commit, dataset and scorer hashes.
- Exact provider/model ID/version and API date window.
- Prompt templates and hashes; tool definitions, permissions, instrumentation.
- Host OS, runtime, container digest, dependencies, network and resource limits.
- Planned/completed/failed/timed-out/retried/excluded runs and reasons.
- Raw per-run outputs, normalized traces, grader results, analysis scripts.
- Statistical methods, denominators, confidence intervals, missing data and deviations.
- Independent replication status.
- Privacy/secret scan before release.

Never publish API keys, customer data, private prompts, or proprietary traces without authorization.
