"""Thin adapters: source identity and interpretation remain explicit."""
from __future__ import annotations

from typing import Literal

from pydantic import Field

from cep.calibration.contracts import Contract, Observation, Ref


class BenchmarkManifest(Contract):
    result_id: Ref
    opportunity: Ref
    subject: Ref
    configuration: Ref
    item_revision: Ref
    construct_ref: Ref
    rubric: Ref
    source_refs: list[Ref] = Field(min_length=1)
    family: Ref | None = None
    invalid_policy: Literal["failure", "exclude"] = "exclude"
    partial_policy: Literal["failure", "exclude"] = "exclude"


class BenchmarkResult(Contract):
    # The existing benchmark-result schema remains unchanged.
    result_id: Ref
    case_id: Ref
    answer_id: Ref
    benchmark_family: Ref
    score: float = Field(ge=0, le=100)
    status: Literal["pass", "partial", "fail", "invalid", "blocked"]
    critical_failures: list[str]
    warnings: list[str]
    generated_at: Ref
    metrics: dict[str, float]


def benchmark_observation(result: BenchmarkResult, manifest: BenchmarkManifest) -> Observation:
    """Measure evaluation proficiency, never the underlying operational success."""
    if result.result_id != manifest.result_id:
        raise ValueError("manifest does not identify result")
    response = None
    exclusion = None
    if result.critical_failures or result.status == "invalid":
        if manifest.invalid_policy == "failure":
            response = 0
        else:
            exclusion = "invalid benchmark answer"
    elif result.status == "pass":
        response = 1
    elif result.status == "fail" or (
        result.status == "partial" and manifest.partial_policy == "failure"
    ):
        response = 0
    else:
        exclusion = f"benchmark status: {result.status}"
    return Observation(
        opportunity=manifest.opportunity, subject=manifest.subject,
        configuration=manifest.configuration, item=result.case_id,
        item_revision=manifest.item_revision, family=manifest.family,
        source_kind="benchmark_evaluation", construct_ref=manifest.construct_ref, rubric=manifest.rubric,
        time=result.generated_at, source_refs=[result.result_id, *manifest.source_refs],
        response=response, exclusion=exclusion,
    )


def operational_observation(record: dict) -> Observation:
    """Normalize a source-projected outcome; callers supply the evidenced rubric classification."""
    row = Observation.model_validate(record)
    if row.source_kind != "operational":
        raise ValueError("operational adapter requires operational outcome")
    return row
