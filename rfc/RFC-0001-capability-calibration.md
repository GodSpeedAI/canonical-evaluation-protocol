---
type: "CEP RFC"
id: "RFC-0001-capability-calibration"
title: "Empirical Capability Calibration"
description: "An optional, vendor-neutral Item Response Theory measurement profile for operational and benchmark outcomes."
status: "Draft"
version: "0.1.0"
tags:
  - cep
  - rfc
  - capability
  - measurement
  - item-response-theory
  - privacy
timestamp: "2026-11-30T18:20:00Z"
---

# RFC-0001 — Empirical Capability Calibration

## Title: Empirical Capability Calibration
## Author: GodSpeedAI (proposed)
## Status: Draft

## Description

Introduce an optional statistical measurement profile within CEP using Item Response Theory (IRT). Estimate the capability of a purposeful system, the difficulty of its work, and changes in both over time from question-bound, evidence-backed outcomes. The same methodology applies to benchmark campaigns and ordinary operational activity.

Organizations SHOULD be able to use the profile with their existing CEP records or adapt existing operational records into CEP-compatible observations. No new execution substrate, mandatory service, centralized dataset, or authority mechanism is proposed.

## 1. Motivation

A count of completed tasks or an average success rate describes the work that was attempted. It does not account for changes in the difficulty of that work. A system that succeeds on 80% of increasingly difficult cases may be improving even if its raw success rate is unchanged.

IRT provides a statistical relationship between the competence of an evaluated subject, the difficulty of an item, and the probability of an observed outcome. It enables organizations to calibrate dissimilar but related evaluations onto a common scale, track capability progression, compare alternative configurations, and estimate which work is becoming feasible.

CEP already represents questions, transformations, observations, outcomes, context, evidence, settlement, and capabilities. These are natural inputs to IRT. Calibration is a derived measurement of these records, not another operational system.

The objective is to make a class of measurement used in educational assessment and frontier AI capability indices available to organizations of any size, across human, machine, and hybrid systems.

## 2. Scope and relationship to CEP

This proposal extends the measurement surface of [CEP-0009 — Benchmark Model](../spec/CEP-0009-benchmark-model.md) and complements [CapabilityBench](../benchmarks/capability/BENCHMARK.md). It uses the existing [Evidence Model](../spec/CEP-0006-evidence-model.md), [Settlement Model](../spec/CEP-0007-settlement-model.md), and [Semantic Envelope](../spec/CEP-0008-semantic-envelope.md).

The profile is independent of model provider, domain, tool protocol, deployment topology, storage implementation, and whether the evaluated subject is human or artificial. The same measurement interface SHOULD accommodate:

- A person, Expert, agent, foundation model, or versioned configuration.
- A recursively composed reasoning system, including isolated sub-model calls, blind criticism, verification, decomposition, and context retrieval.
- A registered capability, skill, tool, MCP operation, workflow, or cognitive intervention.
- A business process, team, application, organization, or human-machine system.

A registered operation can be evaluated directly as a subject, or represented as a contextual intervention in the evaluation of a larger system. The choice depends on the measurement Question. No organizational hierarchy is assumed.

A calibrated estimate is an empirical representation of capability for a declared scope. Existing CEP semantics, scoring rules, settlement rules, authority decisions, and conformance requirements remain unchanged.

## 3. Measurement representation

An evaluation response is a normalized projection of existing records. The following names are provisional logical fields, not a new normative wire schema.

| Element | Meaning |
|---|---|
| Subject reference | Identity of the evaluated entity or composition |
| Configuration reference | Version or fingerprint of the configuration actually evaluated |
| Item reference | Task, transformation, required outcome, or evaluation criterion, with a revision |
| Item family | Related work sharing an evaluation Question and measurement construct |
| Attempt reference | Unique logical evaluation opportunity and execution lineage |
| Question and rubric references | What is measured and how observed outcomes map to responses |
| Outcome | Binary or ordered response derived from the rubric |
| Context reference | Relevant execution conditions, resources, interventions, and constraints |
| Evidence and settlement references | Existing records supporting outcome classification |
| Time context | Evaluation time, window, and applicable state or world revision |

These elements MAY be resolved by references rather than copied into a new store. A producer SHOULD reuse existing CEP identities, envelopes, result records, and operational evidence. No raw prompt, private trace, or customer data is required in the statistical input when referenced or derived fields suffice.

Item identity should be stable across comparable instances. Repeated operational cases MAY share a calibrated item or item family if they represent the same evaluation demand under the declared rubric. Materially different cases SHOULD retain their distinguishing characteristics. A parameterized item model MAY estimate difficulty from case features instead of assigning an unconstrained parameter to every unique case.

### 3.1 Operational and benchmark observations

A calibration campaign MAY use controlled benchmark results, historical operational records, ongoing operational outcomes, or a mixture.

A producer SHOULD derive responses from existing outcome and settlement records as part of normal operation. Explicit benchmark exercises are useful for linking scales, testing unfamiliar work, or evaluating alternative configurations, but are not the exclusive source of measurement data.

An item MAY represent a real task, a desired consequence, or a separately scored criterion. A rubric SHALL identify the outcome measured and its mapping to response categories. The same criterion should be applied across compared subjects and periods.

For a binary success construct, an evidenced success is encoded as 1 and an evidenced failure as 0. A settled unsuccessful consequence can therefore supply a valid failure response. Unattempted work, unknown outcomes, and unresolved evidence are represented separately. An abstention, timeout, refusal, or human intervention is scored according to the declared Question and rubric, not by a universal default. Retries and correlated substeps retain lineage so they are not mistaken for independent attempts.

For ordered outcomes, a rubric MAY distinguish degrees of achievement, such as failure, partial fulfillment, assisted fulfillment, and independent fulfillment, where this ordering is meaningful for the construct. Assistance and recovery may alternatively be recorded as contextual variables.

### 3.2 Context and composition

Context MAY describe model route, version, available knowledge, domain representation, tools, skill versions, recursive reasoning strategy, blind-critic invocation, verification, budgets, operating environment, or human assistance.

A change in context can be represented either as a different subject configuration or as an explanatory variable. A configuration-level estimate measures the performance of the composition, not a sum of component scores. An intervention-level estimate measures an association with performance while accounting for task difficulty and other modeled conditions.

A deterministic component can be evaluated against an appropriate outcome rubric; the profile does not assume that every subject is stochastic or a language model.

## 4. Statistical model

### 4.1 Reference model: binary Rasch / one-parameter logistic IRT

The initial reference implementation SHOULD use the Rasch model.

For subject configuration s and item i:

```text
Y_si ~ Bernoulli(p_si)
logit(p_si) = theta_s - b_i
p_si = 1 / (1 + exp(-(theta_s - b_i)))
```

- theta_s: latent capability of the evaluated configuration.
- b_i: calibrated difficulty of the item.
- p_si: estimated probability of the specified successful outcome.

Capability and difficulty share a log-odds scale. When theta equals b, the expected success probability is 0.5. A one-logit increase in capability multiplies the success odds for a fixed item by exp(1), approximately 2.718.

For a target success probability q strictly between zero and one:

```text
difficulty_at_q = theta_s - log(q / (1 - q))
```

For example, a subject with theta = 2.0 has estimated success probability 0.881 on an item with b = 0, 0.731 on b = 1, and 0.5 on b = 2. Its 80% difficulty horizon is about 0.614 logits. These are mathematical examples, not measured CEP results.

This makes it possible to express not only an index but also the range of work associated with a chosen reliability level.

### 4.2 Explanatory IRT

A supported extension MAY include contextual or item-feature covariates:

```text
logit(p_sit) = theta_s - b_i + x_sit * beta
```

Here x_sit is a vector of measured contextual conditions and beta is a vector of estimated associations. An implementation MAY also represent difficulty as a function of observed item characteristics, include subject or item random effects, or model interactions and time-varying capability.

This supports estimation of the relationship between outcomes and interventions such as better domain context, a specialized skill, independent criticism, or verification. A contextual association is not a causal effect unless the evaluation design supports that interpretation. Paired or randomized comparisons can strengthen intervention estimates; ordinary operational observations remain useful for descriptive and predictive calibration.

### 4.3 Further model families

The profile MAY support a two-parameter logistic model with item discrimination, partial-credit or graded-response models for ordered outcomes, hierarchical models for sparse observations, and multidimensional IRT when task families measure distinct competencies.

The report SHALL identify the model family and parameterization. Do not silently compare scales from different model families. These extensions are not initial implementation dependencies.

## 5. Calibration, comparability, and progression

A calibration dataset consists of eligible responses and their subject, item, context, and outcome relationships.

The estimator SHALL declare its identification convention (such as mean item difficulty fixed to zero, or a versioned anchor set). Independent calibrations have no inherently comparable origin. Related task families and configurations can share a scale through sufficient overlapping responses or common anchor items; disconnected scales remain separately identified.

An implementation SHOULD support incomplete subject-by-item matrices and use regularization or a documented prior when extreme or sparse response patterns make unregularized estimates unstable. It SHOULD report uncertainty, coverage, model fit, and material departures from assumptions, including dependency between observations, nonrandom task selection, item drift, and differential item functioning.

Operational selection matters: a process that avoids difficult work may appear more successful without being more capable. Record opportunities, assignment or routing conditions where available, and the observation population. Scope predictions to represented work and distinguish missing or unobserved work from failures.

A calibration revision SHALL identify the input snapshot, estimator version, model, rubric, anchor set, and evaluation window. New items and subjects MAY be added without discarding the historical scale when they can be linked through anchors. When calibration changes, either re-estimate history on a common scale or preserve the linking transformation and its uncertainty.

An index MAY use an affine display scale:

```text
index = origin + scale_factor * theta
```

Both constants SHALL be declared. An example display convention is origin = 100 and scale_factor = 20; the canonical estimate remains in logits. Index ratios do not represent ratios of intelligence.

Capability progression is the change in a linked estimate over time. Reports MAY estimate a trend, a change point, or the ratio of recent to historical slopes when supported by the observations. Growth is not synonymous with growth caused by a particular intervention.

## 6. Outputs and application

A calibration report SHOULD expose:

- A stable report and calibration identity, construct, population, scope, and time window.
- Subject/configuration capability estimates and item/family difficulty estimates, with uncertainty.
- Response counts, eligible and excluded observation counts, coverage and material limitations.
- Model specification, anchor or linking method, estimator version, and input manifest or commitment.
- Expected success probabilities and difficulty horizons for declared reliability thresholds.
- Optional linked historical trends and contextual effect estimates.
- Provenance and references to the supporting CEP artifacts.

Applications MAY project these reports into existing capability catalogs, Expert views, recursive reasoning configurations, workflow dashboards, or business performance views. They MAY use the estimates to inform task allocation, capability composition, model routing, improvement priorities, and the exploration of newly reachable work.

Cost, latency, throughput, and resource use can accompany the capability estimate as complementary operational metrics. They need not be collapsed into one score.

A small business can start with a single operational construct, such as handling customer exceptions. As its normal work accumulates, it can estimate its capability trajectory and difficulty horizon, compare versions of its workflows, and assess whether newly difficult cases are becoming achievable. Organizations need not share a universal cross-industry scale to use the same mathematical protocol.

## 7. Recommended privacy-preserving proofs

Zero-knowledge proofs (ZKPs) are RECOMMENDED for capability attestations that cross organizational or trust boundaries when revealing underlying evidence, individual responses, or undisclosed credential attributes would expose sensitive information. ZKPs are not required to calculate, store, or locally use capability estimates. The base measurement profile SHALL remain usable without cryptographic proof infrastructure.

A deployment SHOULD begin with the least complex proof appropriate to its disclosure objective.

### 7.1 Selective-disclosure attestation (recommended initial mechanism)

An authorized issuer MAY attest to a calibration report using an established selective-disclosure signature and proof suite, such as a standards-compatible BBS scheme. A holder can derive a proof that disclosed attributes were authenticated by the issuer without revealing the remaining credential attributes.

The disclosed attributes SHOULD bind the statement to its construct, scope, calibration or report identity, method version, time window, and issuer. Relevant uncertainty, coverage, or limitations SHOULD accompany a disclosed numerical claim so the verifier can interpret it.

Example: a business discloses an authenticated capability estimate and its uncertainty for a class of claims processing, while withholding customer-specific results, prompts, proprietary workflows, and individual traces.

A verifier checks issuer trust, proof validity, statement binding, applicable freshness and revocation policy, and disclosure scope. A deployment SHOULD bind presentations to a verifier challenge or equivalent anti-replay mechanism when freshness is relevant.

### 7.2 Optional predicate and computation proofs

When a verifier requires proof of a predicate without disclosure of its underlying value, a deployment MAY use an appropriate range-proof or general-purpose ZKP scheme. For example, prove that an authenticated, scope-bound capability estimate meets a stated threshold without revealing the estimate itself. The predicate proof SHALL bind to the authenticated claim or to an appropriately bound commitment.

When the verifier requires independent verification of a statistical computation over private inputs, a deployment MAY prove that a specified deterministic computation was applied to committed response records and produced the claimed result. Such a proof SHALL specify the statement, input commitment, algorithm and numerical encoding, relevant calibration parameters, and verification parameters. A fixed-point calculation, approximation, or bounded solver requires explicit precision and tolerance rules.

Selective disclosure alone does not prove that an undisclosed score satisfies a numeric predicate or that an estimator was run correctly. Computation proofs establish the encoded relation, not the independent truth or completeness of the underlying observations.

### 7.3 Integration and trust model

Proofs SHOULD be separate, optional attestations or projections referencing the canonical report. Reuse CEP envelope integrity, provenance, and omission semantics. An implementation SHALL identify the proof mechanism and the statement it establishes; a hash, signature, or redacted document alone SHALL NOT be labeled a zero-knowledge proof.

No change to the existing authority or execution model is proposed. Proof validity neither grants authority nor changes the measurement result. The issuer and evidence collection process remain relevant trust dependencies. Keep private inputs local when practicable, disclose only necessary attributes, and consider linkage, small-cohort leakage, and dictionary attacks on low-entropy commitments.

## 8. Initial implementation proposal

Implement an optional calibration module in CEP's existing Python reference implementation. Prefer an established numerical optimization library rather than a bespoke optimizer.

1. Define a minimal observation adapter for CEP benchmark result records and operational outcome exports. Retain the existing record references and rubric.
2. Fit a binary Rasch model and produce a versioned JSON calibration report. Support anchors, incomplete response matrices, and explicit uncertainty.
3. Provide a local command-line entry point for ingesting a normalized observation dataset and calculating or scoring a calibration. Existing applications can consume its report without a new service.
4. Add small deterministic synthetic datasets and reference fixtures, including a sparse operational example and a linked historical calibration.
5. Document an optional BBS-based selective-disclosure attestation path using a maintained standards-compatible library. No custom cryptographic primitive or mandatory proof dependency.

Later additions can include ordinal models, covariates, richer linking and diagnostics, and separate computation-proof profiles, without making those prerequisites for the initial measurement capability.

## 9. Proposed acceptance checks

- Recover the ordering of known synthetic subject abilities and item difficulties within stated tolerances; verify the 50% midpoint and reliability-horizon formula.
- Demonstrate that changing the mix of item difficulties can change raw success rates without an equivalent change in linked capability.
- Link two calibration windows through anchors; report uncertainty and refuse an unsupported cross-scale comparison.
- Ingest ordinary outcome records and benchmark records through the same observation projection; preserve lineage and distinguish unobserved from failed responses.
- Demonstrate an estimated contextual association on synthetic data with known effects.
- Preserve existing CEP benchmark scoring and conformance behavior.
- For the optional proof example, verify a valid selective disclosure and reject a tampered claim, wrong issuer, or invalid proof. Confirm that withheld attributes are absent from the presentation.

## 10. References and lineage

- Georg Rasch. *Probabilistic Models for Some Intelligence and Attainment Tests* (1960). Foundational one-parameter IRT model.
- Susan E. Embretson and Steven P. Reise. *Item Response Theory for Psychologists* (2000). IRT models, estimation, and interpretation.
- Paul De Boeck and Mark Wilson, editors. *Explanatory Item Response Models: A Generalized Linear and Nonlinear Approach* (2004). Item and subject covariates.
- Epoch AI, *A Rosetta Stone for AI Benchmarks*. Benchmark linking and latent capability measurement.
- METR, *Measuring AI Ability to Complete Long Tasks*. Human task-duration horizons and success probabilities.
- W3C, *Data Integrity BBS Cryptosuites v1.0*. Selective disclosure and derived proofs; select a version appropriate to the deployment.

## 11. Decision requested

Adopt empirical capability calibration as an optional CEP measurement profile with the binary Rasch model as the initial reference implementation, operational outcomes as first-class measurement inputs, and recommended privacy-preserving proofs for sensitive cross-boundary attestations. Defer final schema identifiers, numerical library selection, and cryptographic suite bindings to implementation review.

This RFC proposes a methodology. It does not change existing normative specifications or claim that a calibration implementation already exists.
