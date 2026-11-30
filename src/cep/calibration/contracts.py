"""Logical contracts for RFC-0001; no numerical dependencies."""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StringConstraints, model_validator

Ref = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Mode = Literal["item", "family", "features", "external"]
Source = Literal["operational", "benchmark_evaluation"]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Observation(Contract):
    opportunity: Ref
    subject: Ref
    configuration: Ref
    item: Ref
    item_revision: Ref
    family: Ref | None = None
    source_kind: Source
    construct_ref: Ref
    rubric: Ref
    time: Ref
    source_refs: list[Ref] = Field(min_length=1)
    response: Literal[0, 1] | None = None
    exclusion: Ref | None = None
    cluster: Ref | None = None
    item_features: dict[str, FiniteFloat] = Field(default_factory=dict)
    context: dict[str, FiniteFloat] = Field(default_factory=dict)
    feature_timing: Literal["pre_outcome", "planned", "post_outcome", "unknown"] = "unknown"
    external_difficulty: FiniteFloat | None = None

    @model_validator(mode="after")
    def check_response(self) -> Observation:
        if (self.response is None) == (self.exclusion is None):
            raise ValueError("provide exactly one of response or exclusion")
        return self


class Specification(Contract):
    construct_ref: Ref
    question: Ref
    rubric: Ref
    source_kind: Source
    target_population: Ref
    observed_population: Ref
    window: Ref
    scale_id: Ref
    scale_revision: Ref
    mode: Mode
    assignment: Ref = "unknown"
    eligibility: Ref = "one terminal response per logical opportunity"
    prospective: bool = True
    feature_basis: Ref | None = None
    external_basis: Ref | None = None
    item_feature_names: list[Ref] = Field(default_factory=list)
    context_names: list[Ref] = Field(default_factory=list)
    fixed_difficulties: dict[str, FiniteFloat] = Field(default_factory=dict)
    penalty: FiniteFloat = Field(default=0.0, ge=0.0)

    @model_validator(mode="after")
    def check_specification(self) -> Specification:
        if self.mode == "features" and not self.item_feature_names:
            raise ValueError("feature mode requires item_feature_names")
        if self.mode != "features" and self.item_feature_names:
            raise ValueError("item features are only predictors in feature mode")
        if self.mode == "external" and not self.external_basis:
            raise ValueError("external mode requires a validated difficulty basis in logit units")
        if (self.item_feature_names or self.context_names) and not self.feature_basis:
            raise ValueError("declare feature definitions, versions and availability at prediction point")
        if self.fixed_difficulties and self.mode not in {"item", "family"}:
            raise ValueError("fixed difficulties apply to item/family mode")
        for names in (self.item_feature_names, self.context_names):
            if len(names) != len(set(names)):
                raise ValueError("duplicate predictor names")
        return self


class Dataset(Contract):
    profile_version: Literal["0.1.0"] = "0.1.0"
    specification: Specification
    observations: list[Observation]

    @model_validator(mode="after")
    def check_observations(self) -> Dataset:
        s = self.specification
        seen: set[str] = set()
        for row in self.observations:
            if row.opportunity in seen:
                raise ValueError("duplicate logical opportunity; resolve retries/corrections first")
            seen.add(row.opportunity)
            if (row.construct_ref, row.rubric, row.source_kind) != (
                s.construct_ref, s.rubric, s.source_kind
            ):
                raise ValueError("response construct_ref, rubric or source kind mismatch")
            if row.response is None:
                continue
            if s.mode == "family" and row.family is None:
                raise ValueError("family mode requires item family")
            if s.mode == "external" and row.external_difficulty is None:
                raise ValueError("missing external difficulty")
            if any(name not in row.item_features for name in s.item_feature_names):
                raise ValueError("missing item feature")
            if any(name not in row.context for name in s.context_names):
                raise ValueError("missing contextual predictor")
            if s.prospective and (s.item_feature_names or s.context_names or s.mode == "external") and row.feature_timing not in {"pre_outcome", "planned"}:
                raise ValueError("prospective prediction requires pre-outcome or planned predictors")
        return self


class Estimate(Contract):
    kind: Literal["proficiency", "difficulty", "difficulty_feature", "context"]
    identity: str
    value: FiniteFloat
    standard_error: FiniteFloat | None = None
    interval_95: tuple[FiniteFloat, FiniteFloat] | None = None
    fixed: bool = False


class Report(Contract):
    profile_version: Literal["0.1.0"] = "0.1.0"
    estimator: str
    input_sha256: str
    report_id: str
    specification: Specification
    disposition: Literal["calibrated", "qualified", "unsupported", "unsuitable", "descriptive_only"]
    eligible: int
    excluded: int
    exclusion_counts: dict[str, int]
    successes: int
    raw_success_rate: float | None
    source_refs: list[str]
    identification: dict[str, object] = Field(default_factory=dict)
    diagnostics: dict[str, object] = Field(default_factory=dict)
    estimates: list[Estimate] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    uncertainty_method: str = "unavailable"
    capability_established: Literal[False] = False
