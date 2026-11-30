---
type: "CEP Guide"
id: "cep-calibration-guide"
title: "Empirical Calibration"
description: "Local reference calibration usage and boundaries."
status: "Draft"
version: "0.1.0"
tags:
  - cep
  - calibration
timestamp: "2026-11-30T19:25:00Z"
---

# Empirical Calibration

This initial implementation is a bounded reference slice of [RFC-0001](../rfc/RFC-0001-capability-calibration.md). It is not a claim of full profile conformance.

Install the optional numerical dependencies:

```sh
uv sync --locked --extra calibration
uv run --extra calibration cep calibration fit observations.json report.json
```

A normalized dataset contains a specification and observations. The JSON field construct_ref identifies the evaluation construct. The Python contracts in `cep.calibration.contracts` expose Pydantic JSON schemas using `model_json_schema()`. Select a single construct, source kind, rubric, target/observed population, scale revision and difficulty mode. An observation carries the subject configuration, logical opportunity, case and revision, time, evidence references, and a binary response or exclusion reason. The operational adapter expects the producer's evidence-backed outcome classification; it does not infer success from arbitrary logs. The benchmark adapter uses an explicit campaign manifest and never labels evaluation proficiency as operational proficiency.

Modes: item (case ID and revision), family, features (numeric case attributes), or external (declared independently calibrated difficulty in logits). For fixed item anchors, use the compact JSON array string of item ID and revision as the difficulty key, e.g. `["case","1"]`; for family anchors use the family name. Without anchors the item/family estimator fixes the first sorted observed key at zero, a local identification convention, not a longitudinal link. Feature mode has no difficulty intercept; define the zero reference explicitly. Supply predictor definitions and availability in feature_basis; prospective predictors (including external difficulty) require observation feature_timing of pre_outcome or planned. The producer remains responsible for truthful feature timing and avoiding outcome leakage.

Reports preserve scope, input digest, source references, estimates, conditional uncertainty, descriptive rates and diagnostics. Rank-deficient designs and unpenalized separation do not emit proficiency estimates. Related observations should supply cluster identities. Reports are qualified because this reference slice has in-sample diagnostics only. Fixed-difficulty uncertainty, held-out assessment, general independent-scale linking and conservative horizons are not yet implemented. Fixed-anchor scoring and qualified same-scale comparison are supported. The output does not establish CEP Capability, Affordance, certification or authority.

Run the focused tests:

```sh
uv run --extra calibration pytest tests/test_calibration.py
```

## Optional attestations

The separate Node.js 22+ reference package under `attestation/` uses Digital Bazaar's BBS signatures 3.0.0 with the BLS12-381-SHA-256 suite. It does not claim W3C Verifiable Credential or finalized cryptosuite conformance. No cryptographic dependency is installed by the Python calibration extra.

```sh
cd attestation
npm ci --ignore-scripts
npm test
```

The issuer reviews a report and issues a credential with `issue`. The holder invokes `present` with a verifier-supplied challenge and audience; the verifier calls `verifyPresentation` with its independently trusted public key, expected issuer, challenge and audience. The derived proof omits the input commitment and private note by default. Disclosed scope, subject and other attributes may permit correlation; cryptographic proof randomization does not provide application-level anonymity. The application manages key custody, freshness, challenge uniqueness and revocation. A signed report and BBS presentation authenticate the issuer's assertion, not the estimator's execution or the truth of underlying evidence. Predicate and computation proofs are not implemented.

The reference package also supports conventional exact-byte Ed25519 signatures over reports.

## Runnable example and fixed-scale comparison

```sh
uv run --extra calibration cep calibration fit examples/calibration/operations.json reports/calibration/operations.json
```

The example uses synthetic, uniquely identified operational cases and a fixed difficulty basis. It demonstrates ordinary operational calibration, not actual business performance.

To compare two reports with an explicitly shared fixed scale:

```sh
uv run cep calibration compare-fixed before.json after.json '["workflow","v1"]' '["workflow","v2"]' change.json --elapsed 1 --time-unit quarter
```

The comparison refuses independently centered reports and different fixed bases. It is conditional on unchanged difficulty calibration, with no independent anchor drift proof. General independent-scale linking, automatic trend fitting and propagation of anchor uncertainty are deferred. A qualified change is not itself a CEP Capability update.

### Predict a specified outcome

```sh
uv run cep calibration predict reports/calibration/operations.json examples/calibration/prediction.json reports/calibration/prediction.json
```

The prediction command uses the calibrated proficiency, difficulty and context coefficients. It refuses unknown configurations and out-of-range difficulty or predictor values, and reports a conditional point estimate and point-estimate difficulty horizon. Marginal range checks are not proof of joint support. It does not produce a predictive interval or conservative decision horizon.
