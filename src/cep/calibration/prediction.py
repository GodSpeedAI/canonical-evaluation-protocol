"""Scoped point predictions from a fitted calibration report."""
from __future__ import annotations

import json
import math

from pydantic import Field, FiniteFloat

from cep.calibration.contracts import Contract, Ref, Report


class PredictionInput(Contract):
    construct_ref: Ref
    rubric: Ref
    subject: Ref
    configuration: Ref
    item: Ref
    item_revision: Ref
    family: Ref | None = None
    item_features: dict[str, FiniteFloat] = Field(default_factory=dict)
    context: dict[str, FiniteFloat] = Field(default_factory=dict)
    external_difficulty: FiniteFloat | None = None
    target_probability: FiniteFloat = Field(default=0.8, gt=0, lt=1)


class Prediction(Contract):
    report_id: str
    disposition: str
    probability: FiniteFloat | None = None
    difficulty: FiniteFloat | None = None
    estimated_difficulty_horizon: FiniteFloat | None = None
    horizon_within_observed_range: bool | None = None
    limitations: list[str]


def predict(report: Report, request: PredictionInput) -> Prediction:
    s = report.specification
    base = {"report_id": report.report_id}

    def unsupported(reason: str) -> Prediction:
        return Prediction(**base, disposition="unsupported", limitations=[reason])

    if report.disposition not in {"qualified", "calibrated"} or not s.prospective:
        return unsupported("No usable prospective calibration.")
    if (request.construct_ref, request.rubric) != (s.construct_ref, s.rubric):
        return unsupported("Construct or rubric differs.")
    coefficients = {(e.kind, e.identity): e.value for e in report.estimates}
    subject = json.dumps([request.subject, request.configuration], separators=(",", ":"))
    theta = coefficients.get(("proficiency", subject))
    support = report.diagnostics.get("subject_support", {}).get(subject)
    if theta is None or support is None:
        return unsupported("Subject configuration not represented in calibration.")
    try:
        if s.mode in {"item", "family"}:
            item = request.family if s.mode == "family" else json.dumps(
                [request.item, request.item_revision], separators=(",", ":"))
            difficulty = coefficients[("difficulty", item)]
        elif s.mode == "features":
            difficulty = sum(request.item_features[name]*coefficients[("difficulty_feature", name)]
                             for name in s.item_feature_names)
        else:
            if request.external_difficulty is None:
                return unsupported("External calibrated difficulty required.")
            difficulty = request.external_difficulty
        context_effect = sum(request.context[name]*coefficients[("context", name)]
                             for name in s.context_names)
        for field, values in (("item_features", request.item_features), ("context", request.context)):
            for name, (lo, hi) in support[field].items():
                if not lo <= values[name] <= hi:
                    return unsupported("Predictor outside represented marginal range.")
    except KeyError:
        return unsupported("Required item, context or difficulty predictor unavailable.")
    lo, hi = support["difficulty"]
    if not lo-1e-10 <= difficulty <= hi+1e-10:
        return unsupported("Difficulty outside represented subject range.")
    eta = theta-difficulty+context_effect
    if not math.isfinite(eta):
        return unsupported("Nonfinite linear predictor.")
    probability = (1/(1+math.exp(-eta))) if eta >= 0 else (math.exp(eta)/(1+math.exp(eta)))
    q = request.target_probability
    horizon = theta+context_effect-math.log(q/(1-q))
    return Prediction(**base, disposition="qualified", probability=probability,
                      difficulty=difficulty, estimated_difficulty_horizon=horizon,
                      horizon_within_observed_range=lo <= horizon <= hi,
                      limitations=[
                          "Conditional point estimate, not a guarantee or authority grant.",
                          "Marginal support checks do not establish joint support or invariance.",
                          "Prediction interval and anchor uncertainty unavailable in this reference slice.",
                          "Application must supply predictors available at the prediction point.",
                      ])
