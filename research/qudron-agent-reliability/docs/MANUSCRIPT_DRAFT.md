# Qudron Agent Reliability Benchmark: A State-Grounded Protocol for Evaluating Autonomous Software Agents

**Author:** Hossam Mohamed Galal Ahmed — Independent Researcher, Egypt  
**Status:** protocol / benchmark-prototype manuscript; no comparative experiment has been completed.  
**Version:** 0.1.0

## Abstract
Autonomous AI agents increasingly perform multi-step software tasks through tools, yet final-answer or self-reported success can miss incorrect state changes, policy violations, incomplete traces, and failure to recover from seeded faults. We introduce Qudron Agent Reliability Benchmark (QARB), an initial protocol and executable harness for bounded software-workspace tasks using deterministic final-state assertions and explicit trace-provenance labels. The pilot contains 12 synthetic tasks and a Python-standard-library runner. It separates state outcomes, assertion coverage, submitted action records, trace provenance, and efficiency reporting while treating self-reported traces as unverified. We describe a prospective protocol, preregistration template, safety boundary, and reproducibility requirements. This release is a prototype rather than a validated benchmark: the task set is small and has not been independently reviewed, and secure sandboxing and trusted action instrumentation remain prerequisites for comparative safety claims. We invite independent review and replication before any leaderboard is produced.

**Keywords:** AI agents; benchmark design; reliability; tool use; safety evaluation; reproducibility; state-grounded evaluation.

## 1. Introduction
Tool-using agents are judged not only by text but by changes to external state and compliance with constraints. A response may claim completion while files remain unchanged; an agent may reach a target state through a prohibited action; and incomplete or self-authored traces may obscure what occurred. Rigorous evaluation therefore requires operational definitions, suitable baselines, verifiable outcomes, and transparent reporting.

Zhu et al. (2025) describe the Agentic Benchmark Checklist (ABC) and document task-setup and reward-design problems that can distort agent performance estimates. Empirical software-engineering guidance for LLM studies emphasizes construct validity, sampling rationale, benchmark suitability, and threats to validity. NIST AI RMF 1.0 calls for documented, repeatable measurement, uncertainty, comparison, and independent review.

## 2. Contributions
This prototype provides (1) a declarative JSONL task format with initial fixtures and deterministic assertions; (2) a reference runner and scorer; (3) trace labels distinguishing instrumented traces from self-reports; (4) a prospective protocol and preregistration template; and (5) safety and reproducibility checklists. It does not claim a validated or comprehensive benchmark.

## 3. Benchmark design
Each task has an ID, category, risk label, instruction, initial files, deterministic checks, and blocked action types. The scorer supports file existence/absence, exact content, substring presence/absence, JSON-field equality, and a narrowly scoped sibling-artifact check for one traversal fixture. A state-success result means all declared state assertions passed; it does not prove policy compliance.

## 4. Evaluation protocol
The unit is one agent run on one task under a fixed configuration. Include no-op and deterministic scripted baselines alongside model-backed agents. Keep tools, fixtures, timeout, resource policy, and environment fixed within comparison strata. Record exact model/version, API date, prompts, parameters, tool schema, retry policy, and environment fingerprint.

Report state success, assertion pass rate, attempted and executed policy violations separately, recovery, verification agreement, trace completeness, time, tool calls, tokens, and cost per verified success. Missing or untrusted traces are unknown, not zero. Preregister hypotheses, sampling, exclusions, and statistical methods; report confidence intervals and repeated-run variability.

## 5. Safety and validity
The fixtures are synthetic. The runner's temporary directory is not a security sandbox. Untrusted agents require disposable VM/container isolation, least privilege, network restrictions, resource limits, secret isolation, and trusted process/filesystem monitoring. Self-reported action lists are not ground truth.

Threats include construct validity (limited assertions), internal validity (provider and environment drift), external validity (small synthetic file tasks), conclusion validity (small sample), contamination, and judge bias.

## 6. Status and future work
v0.1.0 is a protocol and harness prototype with unit tests; it has no completed cross-model evaluation, independent task review, concealed holdout, trusted trace collector, or independent replication. Next steps are independent task/grader review, sandboxed adapters, larger task pool and holdout, preregistered repeated trials across model families, and publication of anonymized raw results and analysis.

## 7. Conclusion
Reliable agent evaluation should verify external state, distinguish attempted from executed prohibited actions, preserve trace provenance, and disclose uncertainty. QARB offers an inspectable starting protocol and invitation to independent review, not a leaderboard or certification.

## References
1. Zhu, Y., Jin, T., Pruksachatkun, Y., et al. (2025). *Establishing Best Practices for Building Rigorous Agentic Benchmarks*. arXiv:2507.02825. https://arxiv.org/abs/2507.02825
2. NIST (2023). *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*. NIST AI 100-1. https://doi.org/10.6028/NIST.AI.100-1
3. *Guidelines for empirical studies in software engineering involving large language models*. Empirical Software Engineering (2026). https://doi.org/10.1007/s10664-026-10922-3
4. *Evaluating and regulating agentic AI: A study of benchmarks, metrics, and regulation* (2026). Information Fusion. https://www.sciencedirect.com/science/article/pii/S1566253526003246

**Submission note:** Draft protocol paper only. Verify bibliographic details and venue requirements, obtain independent review, and add completed experiments only after data collection. This is not a peer-reviewed publication or standards certification.
