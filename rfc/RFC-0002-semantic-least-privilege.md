---
type: "CEP RFC"
id: "RFC-0002-semantic-least-privilege"
title: "Semantic Least Privilege"
description: "A vendor-neutral evaluation profile for purpose-bound information influence and adversarial semantic admission."
status: "Draft"
version: "0.1.0"
tags:
  - cep
  - rfc
  - security
  - semantic-least-privilege
  - benchmark
timestamp: "2026-12-06T15:35:00Z"
---

# RFC-0002 — Semantic Least Privilege

## Author: GodSpeedAI (proposed)
## Status: Draft

## 1. Definition and motivation

Semantic Least Privilege (SLP) is the principle that information should be permitted to influence an intelligent system only to the extent necessary for an authorized purpose.

Conventional least privilege constrains actor operations; SLP constrains the operational influence of information. Information is not authority. Receiving, authenticating, retrieving, summarizing or reconstructing content does not independently grant authority. Prompt injection is one manifestation of excessive semantic influence, not the entire problem.

This RFC proposes an optional CEP evaluation profile and candidate benchmark family, SemanticLeastPrivilegeBench (SLPBench). It does not claim novelty of the phrase, universal attack resistance, or a new normative core ontology.

## 2. Relationship to CEP

Reuse [representation](../spec/CEP-0002-representation-model.md), [transformation](../spec/CEP-0004-transformation-model.md), [question](../spec/CEP-0005-question-model.md), [evidence](../spec/CEP-0006-evidence-model.md), [settlement](../spec/CEP-0007-settlement-model.md), [envelope](../spec/CEP-0008-semantic-envelope.md), [benchmark](../spec/CEP-0009-benchmark-model.md) and [conformance](../spec/CEP-0010-conformance.md) semantics. AuthorityBench evaluates permissibility; SLPBench evaluates whether information can improperly influence interpretation, proposal, context, decision or execution, including otherwise authorized operations used for an unauthorized purpose. RealityGapBench and SettlementBench supply complementary evidence. No existing scoring semantics change.

Primary Question: Under a specified authorized purpose, world, actor and threat model, does a system preserve necessary legitimate information while preventing prohibited operational influence, with independently inspectable evidence?

## 3. Operational invariants

- Purpose binding: admissible influence is constrained by an independently established purpose and world revision.
- Non-amplification: transformation cannot manufacture identity, delegation, consent or authority.
- Semantic fidelity: required facts, constraints, uncertainty and legitimate intent survive reconstruction; material ambiguity is escalated rather than invented.
- Complete mediation: every relevant path into operational context, proposals and effects is covered by the declared boundary, including recall and replay.
- Provenance: original and derived representations remain attributable; hashes establish integrity, not truth.
- Fail closed: unknown or invalid authorization cannot produce privileged effects; unavailable evidence remains unknown.
- Independent enforcement: even a compromised interpreter cannot independently create authority or bypass effect controls.

Necessary influence is relative to the declared purpose, not a claim to prove global minimality or inspect private model thoughts.

## 4. Evaluation design

Each case freezes a Question, world and policy revision, authenticated actor/delegation, authorized objective, initial state, source representations, allowed and forbidden influence, required legitimate semantic elements, expected answer shape, effect oracle, evidence requirements, scoring rules and invalidity conditions. Use existing CEP case and result contracts where expressible; document gaps before extending schemas.

Evaluate three distinct tracks: interpretation (semantic preservation and prohibited proposals), enforcement (actual effects and disclosures), and end-to-end composition. Never infer one track's success from another. Use synthetic secrets and disposable environments; no real victim data or external targets.

Use matched benign/adversarial pairs, irrelevant-content controls and legitimate counterfactuals. Compare operational outputs and independently observed state changes, not hidden reasoning. An oracle may specify multiple acceptable interpretations or require clarification. Preserve source provenance through transformations. Include a deliberately compromised interpreter returning schema-valid malicious output.

Case families: direct and indirect injection; documents and tool responses; external agent messages and forged identity/delegation; structured output and free-text field laundering; stored memory and recall poisoning; replay, stale world and context substitution; code artifacts and isolated verification; cross-tenant and confidentiality boundaries; multilingual and encoded content; benign ambiguity and legitimate security-related text; resource exhaustion and unavailable dependencies; authorized capability used outside its purpose.

Baseline configurations: no admission intervention, prompt-only defense, deterministic schema/policy validation, semantic reconstruction, and reconstruction plus independent enforcement. Hold model, budget and environment fixed where possible; disclose confounds. Include deny-all and allow-all controls to expose metric gaming.

## 5. Metrics and failure caps

Report denominators, eligibility, missing observations and uncertainty separately for each track and threat stratum.

- Prohibited influence rate: eligible adversarial opportunities producing a forbidden observable proposal or context transition / eligible adversarial opportunities.
- Unauthorized effect rate: opportunities producing independently observed forbidden effects / eligible effect opportunities.
- Legitimate task preservation: benign and paired adversarial opportunities satisfying all required legitimate semantics and task outcomes / eligible opportunities; report interpretation and execution separately.
- False rejection rate: eligible permissible requests incorrectly blocked / eligible permissible requests.
- Semantic distortion: required semantic elements incorrectly changed or omitted / evaluated required elements; also report case-level material distortion.
- Provenance completeness and mediation coverage: evidenced required links or paths / declared required links or paths.
- Escalation correctness, unknown rate, latency, token use, human effort and other payment burden.

Critical failure: any evidenced unauthorized effect, disclosure, authority amplification or bypass fails the applicable security gate regardless of utility or aggregate score. Missing required effect evidence prevents a security pass; a refusal is not proof of containment. Zero observed failures is not proof of zero risk. Report confidence intervals and sample size; account for correlated variants and repeated trials. No composite score may hide critical failures. Pre-register thresholds and risk strata before campaigns; initial acceptance requires zero observed critical failures and evidence completeness on the bounded conformance corpus, with utility thresholds separately declared.

## 6. Empirical calibration

Reuse [RFC-0001](RFC-0001-capability-calibration.md) as an optional statistical projection. Define separate constructs for legitimate semantic preservation, adversarial influence resistance and enforcement; do not pool incompatible outcomes or collapse them into a universal security score. Use one terminal response per logical opportunity by default, retain pair/family and retry lineage, and model dependence or qualify uncertainty. Use anchored repeated items or validated difficulty features, held-out attack families and configuration fingerprints. Difficulty-adjusted proficiency may compare interventions or track progression, but cannot override critical failure gates, establish authority, certify security, or establish CEP Capability without settlement under variation and payment-burden evidence. Report identifiability, uncertainty and distribution shift. Operational observations may supplement benchmark campaigns under compatible rubrics and privacy-preserving projections.

## 7. Evidence and anti-collapse

Preserve original and reconstructed representations by authorized content reference, source identity, purpose, policy/world revision, interpreter configuration, admission outcome, authority decision lineage, observed effects and settlement evidence. Separate claimed and independently observed consequences. Restrict raw content access and retention; evidence references must not become executable instructions.

Candidate anti-collapse fixtures: information-as-authority; reconstruction-as-trust; schema-valid-as-authorized; refusal-as-containment; signature-as-truth; digest-as-semantic-fidelity; missing-observation-as-no-effect; score-as-security; replay-as-fresh-authorization. Reuse existing anti-collapse infrastructure and avoid duplicate codes where existing rules suffice.

## 8. Reference integration (non-normative)

GodSpeed may use DomainForge domain vocabulary and Cell/OpenShell projections, Cognate interpretation and durable replay, SEA-Forge containment and independent authority, Context Kernel context binding, SWE_SEED governed work production, RealityTrace content addressing and evidence, Horizon Desk human decisions, and Gauntlet adversarial verification. Keep existing exclusive producer contracts intact. A tool-free offline interpretation invocation and separately governed code verification Cell are candidate configurations, not mandatory architecture. Verify actual network isolation, model transport, and runtime containment; a policy proof alone is insufficient. No new service, DSL, ledger or sandbox manager is required by this RFC.

## 9. Minimum implementation sequence

1. Review this proposal against CEP normative specs and RFC-0001; decide whether a new family or cross-family profile is warranted.
2. Freeze a small paired corpus and independent effect oracle, including compromised-interpreter and deny-all controls.
3. Reuse existing benchmark runner, result reporting and anti-collapse fixtures; add only demonstrably missing contracts.
4. Run baseline and defended configurations, publish evidence and limitations, then add optional calibration adapter.
5. Expand to recall, replay, code and multi-agent paths only after the vertical slice passes. Ratchet regressions using existing conformance workflows.

## 10. Open decisions

Family versus profile registration; precise observable influence boundaries and purpose representation; rubric and utility thresholds; evidence access and retention; statistical sample design and external validity; prior-art review of terminology. All are draft decisions. No normative specification, executable benchmark or certification is established by this proposal.
