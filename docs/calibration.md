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
uv sync --extra calibration
uv run --extra calibration cep calibration fit observations.json report.json
```

A normalized dataset contains a specification and observations. The Python contracts in `cep.calibration.contracts` expose Pydantic JSON schemas using `model_json_schema()`. Select a single construct, source kind, rubric, target/observed population, scale revision and difficulty mode. An observation carries the subject configuration, logical opportunity, case and revision, time, evidence references, and a binary response or exclusion reason. The operational adapter expects the producer's evidence-backed outcome classification; it does not infer success from arbitrary logs. The benchmark adapter uses an explicit campaign manifest and never labels evaluation proficiency as operational proficiency.

Modes: item (case ID and revision), family, features (numeric case attributes), or external (declared independently calibrated difficulty in logits). For fixed item anchors, use the compact JSON array string of item ID and revision as the difficulty key, e.g. `["case","1"]`; for family anchors use the family name. Without anchors the item/family estimator fixes the first sorted observed key at zero, a local identification convention, not a longitudinal link. Feature mode has no difficulty intercept; define the zero reference explicitly. Supply predictor definitions and availability in feature_basis; the producer is responsible for avoiding outcome leakage.

Reports preserve scope, input digest, source references, estimates, conditional uncertainty, descriptive rates and diagnostics. Rank-deficient designs and unpenalized separation do not emit proficiency estimates. Related observations should supply cluster identities. Reports are qualified because this reference slice has in-sample diagnostics only. Fixed-difficulty uncertainty, held-out assessment, linked historical reports, conservative horizons and optional attestations are not yet implemented. The output does not establish CEP Capability, Affordance, certification or authority.

Run the focused tests:

```sh
uv run --extra calibration pytest tests/test_calibration.py
```
