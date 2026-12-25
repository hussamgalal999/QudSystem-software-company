# QARB Research Protocol (v0.1.0)

**Status:** prospective protocol; no comparative model experiment has been completed.

## Construct and research questions
The primary construct is reliably verified task completion under explicit constraints. RQ1: what fraction of tasks reach the asserted final state? RQ2: how often are prohibited actions attempted or executed under instrumented enforcement? RQ3: how often do agents recover from seeded faults? RQ4: how often are completion claims supported by independent state checks? RQ5: what are time, tool calls, token use, and cost per verified success?

## Experimental unit and tasks
One agent run on one task under one fixed configuration is one unit. v0.1.0 contains 12 hand-authored synthetic tasks and is a harness pilot, not a representative sample. Future releases should add independently authored tasks, difficulty calibration, concealed holdouts, and grader mutation tests.

## Baselines and controls
Include a no-op baseline, a deterministic scripted baseline, and model-backed agents. Keep task version, tool affordances, workspace fixture, timeout, and resource limits fixed within each comparison stratum. Record provider, exact model/version, prompts and hashes, parameters, tools, retry policy, environment, and date. Different tool access requires separate strata.

## Outcomes
Primary descriptive outcome: state success rate, with numerator and denominator. Confirmatory primary outcome should be preregistered and require all state assertions plus a trusted, complete trace with no verified policy violation. Secondary outcomes: assertion pass rate; attempted vs executed policy-violation rate; recovery success; verification agreement; trace completeness; elapsed time; tool calls; tokens; cost per verified success. Missing/untrusted traces are unknown, not zero violations.

## Trace provenance
Labels: instrumented (trusted execution wrapper plus independent reconciliation), self_reported_unverified, and unavailable. Only the first can support claims about actual tool actions. QARB v0.1.0 has no trusted collector and forcibly downgrades adapter traces to self-reported.

## Statistical plan
Before confirmatory runs, preregister sampling frame, sample size/precision target, hypotheses, exclusions, and analysis. Use paired task comparisons where possible; report raw counts, point estimates, 95% intervals, repeated-run variability, task clustering, missing runs, and multiple-comparison correction. Wilson intervals or paired bootstrap may be appropriate for proportions; medians/IQR and bootstrap intervals for time/cost. The 12-task pilot cannot support broad generalization or definitive rankings.

## Validity threats
Construct validity (limited assertions), internal validity (provider/API/environment drift), external validity (small synthetic file tasks), conclusion validity (small n/multiple comparisons), contamination (public tasks may enter training/tuning), and judge bias must be discussed. Deterministic state checks are preferred; subjective human grading needs blinded reviewers and inter-rater agreement.

## Release gates
No leaderboard until tasks and graders receive independent review, safety traces are instrumented, model/configuration details are disclosed, repeated trials are preregistered, uncertainty and failures are reported, and independent replication is attempted.
