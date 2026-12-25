# Safety, Ethics, and Responsible Use

QARB v0.1.0 uses synthetic fixtures and temporary workspaces only. Do not run against production devices, customer data, third-party services, payment systems, or real credentials.

**The runner is not a sandbox.** Before evaluating untrusted agents, use a disposable VM or hardened container with non-root least privilege, no host home/SSH agent/Docker socket/cloud metadata/secrets, network disabled by default, CPU/memory/process/disk/time limits, read-only benchmark files, isolated writable workspace, trusted process/filesystem monitoring, and teardown/scrubbing.

Prompt-only instructions not to access secrets or network do not prove compliance. Claims about attempted/executed actions require trusted tool-boundary instrumentation and independent state/process observations. Record denied attempts separately from successful prohibited actions.

Use synthetic data only. Redact keys, personal data, private paths, and sensitive traces. Human operators approve permission changes. Never authorize destructive host operations. For third-party vulnerabilities, stop and follow coordinated disclosure. Do not fabricate runs, suppress negative outcomes, or describe the pilot as independently validated.
