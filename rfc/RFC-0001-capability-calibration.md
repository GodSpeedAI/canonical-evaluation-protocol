---
type: "CEP RFC"
id: "RFC-0001-capability-calibration"
title: "Empirical Capability Calibration"
description: "An optional, vendor-neutral statistical measurement profile for operational and benchmark outcomes using Item Response Theory and explanatory logistic models."
status: "Draft"
version: "0.2.0"
tags:
  - cep
  - rfc
  - capability
  - measurement
  - item-response-theory
  - privacy
timestamp: "2026-11-30T19:05:00Z"
---

# RFC-0001 — Empirical Capability Calibration

## Title: Empirical Capability Calibration
## Author: GodSpeedAI (proposed)
## Status: Draft

## Description

Introduce an optional statistical measurement profile within CEP using Item Response Theory (IRT) and explanatory binary logistic models. Estimate difficulty-adjusted proficiency, the difficulty of work, expected outcome probabilities, and changes in these quantities over time from question-bound, evidence-backed records. These measurements inform the existing CEP evaluation of Capability.

The same methodology applies to benchmark campaigns and ordinary operational activity. Organizations SHOULD be able to use their existing CEP records or adapt existing operational records into CEP-compatible observations. No new execution substrate, mandatory service, centralized dataset, or authority mechanism is proposed.

## 1. Motivation

A count of completed tasks or an average success rate describes the work attempted. It does not account for changes in the difficulty of that work. A system that succeeds on 80% of increasingly difficult cases may be improving even if its raw success rate is unchanged.

IRT provides a statistical relationship between the proficiency of an evaluated subject, the difficulty of an item, and the probability of a specified outcome. It enables organizations to calibrate related evaluations onto a shared scale, compare configurations, track progression, and estimate which work is becoming feasible.

CEP already represents questions, transformations, observations, outcomes, context, evidence, settlement, and capabilities. Calibration is a mathematical projection of these records, not another operational system. Existing semantic descriptions of transformation families, prerequisites, constraints, and variation can also supply candidate explanatory features for unique operational cases.

The objective is to make a class of measurement used in educational assessment and frontier AI capability indices accessible to organizations of any size, across human, machine, deterministic, and hybrid systems. Each organization can establish scales appropriate to its own work. Neither a universal intelligence score nor an extensive dedicated benchmark program is a prerequisite for adoption.

## 2. Scope and relationship to CEP

Define a cross-cutting optional measurement profile using [CEP-0008 — Semantic Envelope](../spec/CEP-0008-semantic-envelope.md) §18 and its extension mechanism, and the CEP-Profile conformance mechanism in [CEP-0010 — Conformance](../spec/CEP-0010-conformance.md) §7.13. The profile complements [CEP-0009 — Benchmark Model](../spec/CEP-0009-benchmark-model.md) and [CapabilityBench](../benchmarks/capability/BENCHMARK.md) without requiring ordinary operational cases to become formal benchmark cases.

It reuses the existing [Ontology](../spec/CEP-0001-ontology.md), [Evidence Model](../spec/CEP-0006-evidence-model.md), and [Settlement Model](../spec/CEP-0007-settlement-model.md). CEP-0008's Semantic Trace and Semantic Exhaust are natural sources of historical observations. The profile defines three logical contracts: observation projection, calibration specification, and calibration report. These are data representations, not independent services, ledgers, or new core ontology entities.

The profile is independent of model provider, domain, tool protocol, deployment topology, and storage implementation. Subjects MAY include:

- A person, Expert, agent, foundation model, or versioned configuration.
- A recursively composed reasoning system, including isolated sub-model calls, blind criticism, verification, decomposition, and context retrieval.
- A registered capability, skill, tool, MCP operation, workflow, or cognitive intervention.
- A business process, team, application, organization, deterministic component, or human-machine system.

A registered operation can be evaluated directly as a subject or represented as an intervention in the evaluation of a larger system. The choice depends on the measurement Question. No organizational hierarchy is assumed.

### 2.1 Empirical proficiency and CEP Capability

Empirical proficiency is the estimated latent propensity of a specified subject configuration to achieve a rubric-defined outcome, adjusted for modeled difficulty and context. It is a calibrated indicator relevant to capability evaluation, not a replacement for the CEP Capability entity.

CEP-0001 §20 defines Capability as persistent reduction in payment burden for repeated settlement under variation. Its required settlement history, variation context, before/after payment burden, affordance deltas, confidence, decay and refresh conditions remain intact. CEP-0007 §26 and CEP-0009 §44 likewise remain governing.

A workflow can improve its success probability while becoming much more expensive. It can also maintain its proficiency while reducing payment burden. A success-only proficiency estimate captures the first performance change, but not the second efficiency change. Both can inform a broader Capability evaluation.

Reports SHALL distinguish empirical proficiency, observed performance, payment burden, and CEP Capability. An estimate alone SHALL NOT establish Capability, Affordance, authority, certification, or production readiness. Existing scoring, settlement, authority, and conformance semantics are unchanged.

## 3. Observation projection

An evaluation response is a normalized projection of existing records. The following names are provisional logical fields rather than a normative wire schema.

| Element | Meaning |
|---|---|
| Subject/configuration reference | Identity and version or fingerprint of the arrangement actually evaluated |
| Item reference and revision | Task, transformation, required outcome, or evaluation criterion; retain distinct case identity even in a shared family |
| Item family | Related work under a declared construct and rubric |
| Opportunity/attempt reference | Unique logical statistical observation unit and execution lineage |
| Source kind | Operational outcome or benchmark evaluation; other sources require an explicit mapping |
| Construct, Question and rubric | What is measured and how outcomes map to responses |
| Response and eligibility | Binary outcome or explicit exclusion/unobserved status; reason where applicable |
| Time context | Outcome time, window, applicable state or world revision |
| Source references | Evidence, settlement, result, or other artifacts supporting the classification |
| Context and difficulty features | Relevant conditions, resource bounds, interventions, item characteristics or external difficulty |
| Cluster/opportunity information | Related observations and assignment/eligibility information where available |

The first nine elements through source references SHALL be resolvable for eligible observations, with item family required when family-based difficulty is used. The remaining elements are required where the chosen model or intended inference depends on them. Fields MAY be resolved by reference rather than copied into a new store.

CEP-0009 §§25–28 already describes system configuration, case, result, score, runner, adapter and provenance identity. However, the current executable [benchmark-result schema](../schemas/benchmark-result.schema.json) does not contain all of these fields. An adapter SHALL join available result, case, answer, system and run records or accept a supplied campaign manifest with explicit mappings and versions. Missing essential identities or unresolvable provenance make that response ineligible for calibration; report the reason. Do not invent identities or modify every existing producer schema merely to support the profile.

No raw prompt, private trace, or customer record is required in statistical input when an authorized, evidence-bearing projection suffices.

### 3.1 Operational and benchmark response semantics

Controlled benchmarks, historical operational records, ongoing operational outcomes, or a mixture MAY supply observations. Normal operations SHOULD be a first-class source. Dedicated evaluations can strengthen scale linking, explore unfamiliar work, or compare alternatives, but are not the only source of information.

An operational outcome measures performance of the underlying activity. A benchmark evaluation may instead measure competence at evaluating that activity. For example, correctly identifying a failed transformation can be a successful SettlementBench answer while the underlying operation failed. Likewise, CapabilityBench measures evaluation of capability claims, not necessarily performance of the activity being evaluated.

The adapter SHALL distinguish these constructs and SHALL NOT convert benchmark pass status into operational success by default. Responses may be pooled only when a declared construct and compatible rubric justify that pooling. Preserve existing critical-failure and scoring semantics. A rubric SHALL specify whether a benchmark invalid answer is an observed failure for the construct or an unusable observation.

For a binary construct, evidenced success maps to 1 and evidenced failure to 0. Settlement can support either outcome. Unattempted work, unknown consequences, missing evidence, and excluded responses remain distinguishable. Abstention, refusal, timeout, human intervention and blocked attempts are interpreted under the declared Question and rubric, not a universal default.

Ordered response categories MAY be supported in future models when their ordering is defensible for the same construct. Assistance, intervention, and recovery MAY alternatively be represented as contextual variables.

### 3.2 Statistical unit and dependence

The calibration specification SHALL declare the observation unit and the policy for duplicate, retried, nested, and correlated observations.

Default: one terminal rubric-defined response per logical evaluation opportunity. Retries, recursive sub-model invocations, critic calls, verification events and intermediate transformations retain lineage and are not automatically independent responses. They can inform context or separately defined constructs. A corrected record supersedes rather than duplicates its prior observation.

When repeated or related observations are included, preserve relevant cluster identifiers and use justified cluster-aware uncertainty estimation, or explicitly qualify/withhold the affected uncertainty claims. Replicating an identical deterministic input does not create new information about performance under variation.

### 3.3 Context, composition, and difficulty features

Context MAY describe model route, version, available knowledge, domain representation, tools, skill versions, recursive reasoning strategy, blind-critic invocation, verification, budgets, operating environment, or human assistance.

A change in context can be represented as a different subject configuration or an explanatory variable. A configuration estimate measures the composition, not a sum of component scores. An intervention coefficient measures an association conditional on modeled variables; it cannot be separately estimated where the intervention is confounded with the configuration or other predictors.

Difficulty features MAY derive from existing domain representations, transformation families, prerequisites, constraints, exception categories, input characteristics, or independently measured work demands. A shared family label does not establish equivalent difficulty. Family assignments, feature definitions, units, transformations, missing-value treatment and relevant versions SHALL be recorded when used.

For prospective predictions, features and contextual inputs SHALL be obtainable at the declared prediction point, or explicitly modeled as a planned or hypothetical condition. Post-outcome variables SHALL NOT leak into a purported pre-outcome estimate. Retrospective explanatory analyses may use later information only under an explicitly retrospective Question.

A deterministic component is a valid subject. Estimated probabilities can describe its performance over a specified distribution of inputs and conditions rather than randomness in the component itself.

## 4. Statistical foundation

### 4.1 One binary logistic measurement model

The initial reference implementation SHOULD support a single generalized binary logistic likelihood with interchangeable difficulty representations:

```text
Y_r ~ Bernoulli(p_r)
logit(p_r) = theta_s(r) - d_r + x_r^T beta
p_r = 1 / (1 + exp(-(theta_s(r) - d_r + x_r^T beta)))
```

Here r indexes an eligible response, s(r) identifies its evaluated configuration, theta is its empirical proficiency, d is the modeled difficulty, and x and beta are optional contextual predictors and coefficients. The product x^T beta is an inner product. This equation specifies marginal response probabilities; the independent-response likelihood assumes conditional independence. Related observations require the treatment in §3.2.

Initial difficulty representations:

| Mode | Representation | Application |
|---|---|---|
| Repeated items | d = b_i | Shared benchmark or reusable evaluation items |
| Item families | d = b_f | Recurring classes of operational work |
| Item features | d = z_i^T gamma | Unique cases with measurable shared characteristics |
| External difficulty | d = g(w_i) | Independently specified and validated difficulty proxy or calibrated offset |

z contains item features; gamma contains estimated difficulty coefficients. w is an external work-demand measure and g maps it to the model's difficulty units. If g contains estimated coefficients, those coefficients are subject to the same identification and estimation checks. An example is a declared transformation of human baseline task duration, inspired by METR's methodology. A raw proxy is not automatically a calibrated logit-scale difficulty.

These modes share the observation projection, design-matrix machinery, binary likelihood, numerical optimizer and report contract. A deployment need only use the mode appropriate to its observations. Do not assign a free difficulty parameter to every one-off case with no information to estimate it. More complex combined or hierarchical difficulty representations remain optional.

### 4.2 Rasch reference case and difficulty horizons

With repeated items and no contextual term, the generalized model reduces to the fixed-discrimination binary Rasch model:

```text
logit(p_si) = theta_s - b_i
p_si = 1 / (1 + exp(-(theta_s - b_i)))
```

In this parameterization, proficiency and difficulty share a log-odds scale. When theta equals b, success probability is 0.5. A one-logit increase in proficiency multiplies the odds of the specified successful outcome for an unchanged item by exp(1), approximately 2.718.

For q strictly between zero and one, holding the modeled context x fixed:

```text
estimated_difficulty_at_q = theta_s + x^T beta - log(q / (1 - q))
```

Without context, a subject with theta = 2.0 has estimated success probabilities 0.881 at b = 0, 0.731 at b = 1, and 0.5 at b = 2. Its estimated 80% difficulty horizon is 0.614 logits. These are mathematical examples, not measured CEP results.

This is a model-based expected difficulty horizon, not a guarantee of operational reliability. Its applicability is limited to the represented difficulty range and context unless extrapolation is justified. An optional conservative decision horizon MAY use a declared lower confidence or credible bound on predicted success, with relevant parameter, linking and model uncertainty accounted for. If a supported boundary cannot be determined, report it as unavailable. Neither horizon establishes a spendable or authorized CEP Affordance.

### 4.3 Contextual inference

Explanatory IRT can estimate how work characteristics and contextual conditions relate to outcomes. Changing the representation of a task, introducing a skill, adding independent criticism, or improving verification can be measured either through configuration comparisons or through a separately identified contextual coefficient.

A contextual coefficient SHALL NOT be reported as separately identified when the necessary independent variation is absent. Regularization does not resolve perfect confounding. Observational associations are not causal effects absent a suitable design. Paired, matched, randomized or other justified designs MAY strengthen causal inference, without becoming mandatory for descriptive or predictive operational measurement.

### 4.4 Optional extensions

Two-parameter IRT can estimate differing item discrimination; ordinal partial-credit or graded-response models can represent ordered outcomes; hierarchical and mixed-effects models can account for sparse groups and dependence; multidimensional IRT can represent distinct correlated constructs.

These are permitted extensions, not initial requirements. Prefer meaningful separate construct scales before increasing model complexity. Declare the model and parameterization, including its identification and unit conventions. Fixed-discrimination Rasch logits do not automatically equal latent units under models with free discrimination.

## 5. Calibration specification and validity

The calibration specification SHALL identify:

- Construct, Question, rubric and target population.
- Response eligibility, observation unit and inclusion/exclusion rules.
- Model, difficulty representation, covariate definitions and identification convention.
- Scale identity, revision, anchors or external reference basis.
- Reproducible input snapshot/manifest, estimation method, regularization or prior, numerical tolerances and software version.
- Uncertainty method and applicable identification, adequacy and comparison checks.

These are logical requirements. A small organization can supply a local dataset and a compact specification with defaults. Do not require it to operate a statistical infrastructure or collect every conceivable contextual field.

### 5.1 Identification, estimation and overlap

For Rasch, shifting theta and b by the same constant leaves the likelihood unchanged. Fix a reference item, the mean difficulty of a declared anchor set, or an equivalent identification convention. For explanatory models, impose additional constraints needed to remove redundant intercepts or predictors. For example, reference-code categories and avoid estimating a context coefficient already absorbed by a configuration effect.

Before reporting an empirically supported comparison, an estimator SHALL check the applicable observation/anchor connectivity, constrained design-matrix rank, and complete or quasi-complete separation. A connected observation graph alone does not guarantee finite maximum-likelihood estimates. Independently fixed, valid difficulty anchors may supply the necessary linking information without repeated evaluation of every item.

Incomplete matrices are supported. Use a documented penalty or prior when appropriate to stabilize estimation. Distinguish estimates informed by observed responses from materially prior- or penalty-dependent estimates, using diagnostics or sensitivity analysis where relevant. Numerical convergence and finite regularized estimates do not establish empirical identification.

Disconnected or otherwise unlinked populations SHALL remain separate scales unless an explicit supported link exists. Weak links require qualified comparisons and wider uncertainty; unsupported contrasts SHALL be withheld. No universal minimum observation count is prescribed: information, design, construct and intended decision determine adequacy. Local descriptive results remain useful when calibration is unsupported.

### 5.2 Population, selection and missingness

A report SHALL distinguish target population, observed/attempted population, and applicable assignment, eligibility and inclusion rules, with unknown mechanisms explicitly represented. Opportunity logging is recommended where available, not a universal prerequisite.

Operational routers may allocate different cases to different configurations. If task selection, eligibility or routing is materially unresolved or comparisons lack support, restrict predictions and comparisons to adequately represented conditions; label extrapolation and unsupported contrasts. Adjustment for measured difficulty does not automatically remove selection bias or permit counterfactual comparisons.

Report eligible and excluded counts and known reasons; preserve unobserved work separately from failure. Raw success rate with its denominator and scope SHOULD remain a descriptive baseline.

### 5.3 Model adequacy and uncertainty

A shared scale SHALL have a defensible construct and basic adequacy assessment. Initial diagnostics SHOULD include predictive calibration or held-out prediction where feasible, residual patterns by task family or relevant subgroup, and detection of saturation or systematic differential performance. If data do not support a check, identify it as unevaluated rather than passed.

Declare the applicable diagnostic criteria and report material failures. When a single construct fails materially, prefer partitioning into defensible task families or revising the difficulty representation before adopting a larger model. Do not present an unsuitable fit as a valid shared calibration.

Report parameter uncertainty and distinguish it from predicted-outcome uncertainty. Use documented standard errors, resampling or other justified methods, accounting for estimated item difficulty, covariate parameters, linked scales and relevant dependencies. If a needed uncertainty component cannot be estimated, qualify or withhold the affected claims; do not report unjustified precision. For fixed, known Rasch item difficulty and independent binary observations, the per-item Fisher information for theta is p(1-p), maximized at p = 0.5. This can guide optional informative evaluation near an estimated boundary, not mandate adaptive testing or risk-taking in production.

### 5.4 Longitudinal scale identity and progression

A scale revision SHALL preserve its identification convention, anchor identities/versions and parameter basis. A report SHALL identify the applicable scale revision, input snapshot, estimator version and time window.

Distinguish:

- Fixed-anchor scoring of new configurations on an existing scale; recommended for ordinary incremental evaluation.
- Joint recalibration of historical and current observations on a shared basis.
- Linking independently fitted scales by supported common anchors or overlapping observations, with linking uncertainty.

Preserve original reports and the linking mapping or jointly re-estimated history. Independently recentering every evaluation period does not create longitudinal comparability. Inspect anchor drift and measurement invariance; shared item IDs alone do not establish comparability. Distinguish changes to the item or rubric from changes to subject configuration or modeled context. Do not silently delete regressions or restrict history to improving configurations.

A display index MAY use index = origin + scale_factor * theta, with declared constants and a positive scale factor. Ratios of index scores do not represent ratios of intelligence.

Progression is the difference between linked proficiency estimates. Velocity is progression per declared time interval. Acceleration is change in velocity, optionally estimated via a trend or change-point model. A ratio of recent to historical slopes MAY be reported only if the denominator is sufficiently distinguishable from zero and its interpretation is meaningful; otherwise report slope differences or omit the ratio. Include relevant uncertainty. Growth is not evidence of a particular causal mechanism.

## 6. Calibration report and application

The report SHALL preserve:

- Report, profile and calibration identities, construct, Question/rubric, population, scope, configuration versions and time window.
- Model, scale and anchor/linking basis, estimation method, input manifest or commitment, provenance and source references.
- Observation counts, descriptive baseline, exclusions, coverage, assignment limitations and diagnostic results.
- Empirical proficiency and relevant difficulty estimates where supported, with uncertainty method, intervals or explicit unavailable reasons.
- A measurement validity disposition and any unsupported contrasts or predictions.

The following provisional measurement-level dispositions are not CEP conformance classes:

| Disposition | Meaning |
|---|---|
| calibrated | Estimate supported for its declared construct and scope |
| qualified | Usable with explicit limitations or materially prior-dependent components |
| separate_scales | Estimates available on unlinked scales; no cross-scale ranking |
| unsupported | Requested estimate or comparison is unidentified or inadequately supported |
| unsuitable | Model or construct fails material adequacy checks |
| descriptive_only | Report observed results without a defensible latent calibration |

Dispositions MAY apply per estimate or contrast within a report, so useful local measurements are not discarded because another comparison is unavailable. Material limitations SHALL accompany the affected claim. These conditions do not change the underlying evidence or CEP conformance result.

Optional outputs include estimated outcome probabilities, difficulty horizons, linked trends, contextual associations and complementary metrics such as cost, latency, throughput, intervention frequency, recovery performance and orchestration burden. Keep these quantities distinct unless a separately declared metric justifies aggregation.

Applications MAY project these reports into existing capability catalogs, Expert views, recursive reasoning configurations, workflow dashboards or business performance views. They MAY inform task allocation, model routing, composition, improvement priorities and exploration of newly reachable work within existing governance and recovery constraints.

A business can start with a single operational construct, such as handling customer exceptions. Existing case categories may supply family-based difficulty; richer domain features can be added when useful. As ordinary work accumulates, the organization can track proficiency, burden and supported difficulty horizons, compare versions, and assess which work is becoming feasible. No universal cross-industry scale is required.

## 7. Recommended privacy-preserving attestation

Calibration remains local-first and independent of cryptographic proof infrastructure. Privacy-preserving attestations are RECOMMENDED when organizations need to share selected measurement claims without exposing private operational evidence. Genuine zero-knowledge proofs are RECOMMENDED when the disclosure objective benefits from holder-controlled selective disclosure with cryptographic unlinkability, hidden-value predicates, or verification of private computations.

Mechanism selection SHOULD follow the actual disclosure requirement:

| Requirement | Suitable mechanism |
|---|---|
| Authenticate a limited public report while retaining private evidence locally | Conventional digital signature |
| Holder-controlled selective disclosure | SD-JWT or BBS, according to trust and linkage requirements |
| Selective disclosure with cryptographic unlinkability of derived proofs | BBS |
| Prove a predicate of an authenticated hidden value | Appropriately bound predicate or range proof |
| Verify a specified computation over committed private inputs | Computation proof |

A conventional signature is not a zero-knowledge proof. SD-JWT uses signed salted disclosure commitments and does not generally provide the same unlinkability as BBS; do not describe them as equivalent ZKP systems.

### 7.1 Recommended initial genuine ZKP mechanism

BBS-derived selective-disclosure presentations are the RECOMMENDED initial ZKP option. An authorized issuer authenticates a calibration credential; the holder derives a proof of possession of the signature that reveals selected signed attributes and conceals others. This gives a genuine zero-knowledge disclosure capability without proving the entire statistical estimator.

For example, an organization may disclose an issuer-authenticated claims-resolution proficiency estimate, its uncertainty and calibration scope, while withholding customer-specific results, internal configuration details, private evidence references and proprietary workflows.

The disclosed statement SHALL bind to the applicable construct, scope, method/version and calibration basis, with enough time, issuer, identity, validity and limitation information to interpret the claim. Relevant uncertainty and coverage SHALL accompany numerical claims. Use disclosure-appropriate identifiers; stable report IDs, precise timestamps and unique scores can create linkage even if the proof is cryptographically unlinkable. Avoid unnecessary correlation surfaces.

The verifier checks issuer trust, proof validity, statement binding, relevant freshness/revocation policy and disclosure scope. Bind presentations to a verifier challenge and intended audience or domain when replay or cross-context misuse is material.

Use maintained libraries and pin the implemented cryptographic suite and version. W3C Data Integrity BBS Cryptosuites v1.0 was a Candidate Recommendation Draft in the cited September 2026 revision; its status and underlying CFRG specification MUST be checked when selecting an implementation. Do not claim finalized standard conformance from a draft-compatible implementation.

### 7.2 Optional predicate and computation proofs

A predicate proof MAY establish that a committed or authenticated value satisfies a declared threshold without revealing the value. It SHALL bind the predicate to the authenticated claim or an appropriately bound commitment, including units, scale, scope and threshold interpretation.

A future computation-proof profile MAY demonstrate that a specified computation applied to committed private records produced a claimed result. Start with bounded deterministic scoring against fixed calibration parameters rather than joint nonlinear estimation. Specify the statement, input commitment, algorithm, numerical encoding, precision/tolerance and verification parameters. Proof of an optimizer's execution is not automatically proof of estimation adequacy or optimality.

Selective disclosure does not prove an undisclosed numeric predicate or correct execution of the estimator. Computation proofs establish the encoded mathematical relation, not the independent truth, representativeness, or completeness of inputs.

### 7.3 Integration and trust

Attestations SHOULD be separate optional projections of the canonical report using existing envelope integrity, provenance and omission semantics. A proof SHALL identify its mechanism, version, statement and trust dependencies. Hashes, signatures, redactions and commitments alone SHALL NOT be labeled ZKPs.

Keep underlying records local when practicable. Consider small-cohort disclosure, stable identifier linkage, low-entropy commitment attacks and issuer/evidence quality. Proof validity does not change measurement validity, grant authority or alter execution policy. No proof dependency is required for the base measurement profile.

## 8. Initial implementation proposal

Implement an optional local Python calibration module and CLI in the existing CEP reference implementation, not a new subsystem.

1. Define the observation projection, calibration specification and report contracts; reuse existing Pydantic/JSON Schema facilities and CEP envelope extensions. Provide thin adapters for benchmark records plus campaign manifests, and ordinary operational outcome exports. Accept a normalized dataset directly.
2. Implement the binary logistic likelihood with the Rasch reference case and the family, feature and external-difficulty modes in §4.1. A small design-matrix builder and shared estimator suffice. Support optional context covariates, fixed anchors, incomplete observations, regularization, identification checks and justified uncertainty.
3. Prefer optional NumPy/SciPy dependencies (for example a calibration extra), with explicit identification constraints and established numerical optimization routines. Do not implement a custom optimizer or make numerical libraries mandatory for existing CEP users.
4. Emit versioned JSON reports and, where appropriate, transport them using the existing Semantic Envelope profile mechanism. Support local descriptive fallback and a readable account of limitations; reuse existing records rather than requiring a new database or execution recorder.
5. Provide deterministic synthetic fixtures and a representative operational example with distinct cases, including linked revisions. Document a practical path from existing exports to the first useful measurement.

Separately document conventional signed report attestation and the recommended optional BBS-derived presentation using a maintained library. Treat cryptographic validation as a distinct optional integration; it does not block the statistical profile. Exact schema IDs, dependency versions and cryptographic suite bindings remain implementation decisions.

Defer complex hierarchical, ordinal and multidimensional implementations, sophisticated causal models, dynamic IRT, adaptive testing, federation, automatic item discovery and proofs of joint estimator execution. Keep the reference implementation local, portable and independent of any specific agent or organizational topology.

### 8.1 Protocol and application responsibilities

CEP standardizes construct identification, observation semantics, scale and model declarations, validity/uncertainty reporting, provenance and optional attestation binding. The measurement application chooses its business Question, outcome rubric, features, anchors, target population, decision thresholds, evidence collection design and trusted issuers. The statistical tool should automate diagnostics and report limitations rather than shift unnecessary analytical work onto small organizations.

## 9. Proposed acceptance checks

Base measurement profile:

- Recover known synthetic proficiency and difficulty relationships within declared tolerances; verify midpoint, odds ratio and context-conditioned horizon calculations.
- Demonstrate that changing task difficulty mix can change raw success without equivalent change in linked proficiency.
- Detect disconnected/rank-deficient comparisons and complete/quasi-complete separation, even if regularization yields finite values; distinguish prior-dependent estimates and descriptive fallback.
- Fit unique operational cases using family and feature difficulty, and score against a validated external difficulty basis, without a free parameter per unique case.
- Recover an identifiable contextual association on synthetic data and withhold the separate coefficient when perfectly confounded with subject configuration.
- Reject prospective outcome leakage and distinguish unknown assignment from observed failure.
- Adapt benchmark and operational records; reject missing essential identity/provenance, preserve critical failures, and prevent correctly detected operational failure from becoming an operational success.
- Deduplicate logical attempts and demonstrate appropriate handling of retries, nested steps and clustered responses.
- Score a new configuration against fixed anchors, link supported historical scales, detect a materially drifting anchor or qualify the link, and preserve uncertainty; refuse unsupported links.
- Flag material shared-construct inadequacy, systematic family residuals and saturation rather than presenting an unqualified aggregate estimate.
- Preserve CEP Capability and Affordance semantics: a higher proficiency at much higher cost does not alone establish capability compounding, and reduced burden at unchanged proficiency remains visible in complementary metrics.
- Preserve existing benchmark scoring, schema validation and anti-collapse behavior.

Optional attestation checks, independently of base measurement acceptance:

- Verify a conventional signature over the declared report statement and reject tampering.
- For BBS, verify a valid derived presentation; reject altered attributes, an invalid proof, an untrusted issuer, and mismatched challenge/domain where applicable. Confirm withheld attributes are absent and document linkage limitations.
- If predicate or computation proofs are implemented, reject mismatched commitments, claims, scale/units or verification parameters and test numerical boundaries against the specified relation.

## 10. References and lineage

Foundational and explanatory measurement:

- Georg Rasch (1960), *Probabilistic Models for Some Intelligence and Attainment Tests*.
- Gerhard H. Fischer (1981), *On the Existence and Uniqueness of Maximum-Likelihood Estimates in the Rasch Model*. Psychometrika 46, 59–77. https://doi.org/10.1007/BF02293919
- Susan E. Embretson and Steven P. Reise (2000), *Item Response Theory for Psychologists*.
- Paul De Boeck and Mark Wilson, eds. (2004), *Explanatory Item Response Models: A Generalized Linear and Nonlinear Approach*. https://doi.org/10.1007/978-1-4757-3990-9
- Paul De Boeck et al. (2011), *The Estimation of Item Response Models with the lmer Function from the lme4 Package in R*. Journal of Statistical Software 39(12). https://doi.org/10.18637/jss.v039.i12

Contemporary applications (methodological precedents, not mandatory CEP scoring policies):

- Anson Ho, Jean-Stanislas Denain, David Atanasov, Samuel Albanie and Rohin Shah (2025), *A Rosetta Stone for AI Benchmarks*. https://arxiv.org/abs/2512.00193
- Epoch AI, *Epoch Capabilities Index methodology*. https://epoch.ai/data/eci-documentation/methodology
- Anthropic (2026), *Claude Mythos Preview System Card*, §2.3.6, adapted Epoch Capabilities Index. https://www.anthropic.com/system-cards
- Artificial Analysis (2026), *Progress Index methodology*. https://artificialanalysis.ai/methodology/progress-index
- Thomas Kwa et al. (2025), *Measuring AI Ability to Complete Long Tasks*. https://arxiv.org/abs/2503.14499

Privacy and cryptography:

- IETF (2025), RFC 9901, *Selective Disclosure for JSON Web Tokens (SD-JWT)*. https://www.rfc-editor.org/rfc/rfc9901
- W3C (2026), *Data Integrity BBS Cryptosuites v1.0*, Candidate Recommendation Draft, 10 September 2026. https://www.w3.org/TR/2026/CRD-vc-di-bbs-20260910/
- IRTF CFRG, *The BBS Signature Scheme*, Internet-Draft series; pin the applicable version at implementation. https://datatracker.ietf.org/doc/draft-irtf-cfrg-bbs-signatures/
- Benedikt Bünz et al. (2018), *Bulletproofs: Short Proofs for Confidential Transactions and More*. https://eprint.iacr.org/2017/1066

## 11. Decision requested

Adopt Empirical Capability Calibration as an optional cross-cutting CEP measurement profile. Retain Rasch as the reference case of one generalized binary logistic estimator with interchangeable difficulty representations and optional context covariates. Make operational outcomes first-class inputs, standardize measurement validity and interpretation, and recommend BBS selective disclosure as the initial genuine ZKP option when appropriate.

This RFC proposes a methodology, not a new operational architecture. It does not modify existing normative specifications or claim that a calibration implementation already exists.

### Revision history

- v0.1.0: Initial proposal.
- v0.2.0: Revised following independent adversarial review of blob 2f8c844c3db549909caf75b3fad6c18f72e33c51. Preserves CEP Capability semantics; generalizes difficulty modeling; strengthens identification, response provenance, construct validity, longitudinal comparison and practical fallback; adopts requirement-driven attestation with a recommended genuine ZKP path.
