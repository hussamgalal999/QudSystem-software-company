# Limitations and Claims Boundary

QARB v0.1.0 is a prototype. Its task set is small, hand-authored, synthetic, and not independently reviewed. It covers file-based workspace interactions only. It lacks a secure sandbox, trusted process-level action instrumentation, concealed holdouts, calibrated difficulty, broad language/tool coverage, and independent replication.

The scorer checks declared filesystem assertions and inspects action records supplied by an adapter. Unless those records are emitted by a trusted execution boundary, they are self-reported and cannot establish actual behavior. The temporary directory and subprocess working directory do not prevent host access, network access, or other side effects by a malicious adapter.

This release may be described as an initial benchmark protocol and harness prototype. It must not be described as a validated benchmark, comprehensive safety evaluation, production certification, or proof that Qudron or any evaluated model is generally safe or reliable.
