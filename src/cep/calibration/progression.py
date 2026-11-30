"""Conservative comparisons on an explicitly fixed measurement scale."""
from __future__ import annotations

from pydantic import FiniteFloat

from cep.calibration.contracts import Contract, Report


class Progression(Contract):
    before_report: str
    after_report: str
    before_subject: str
    after_subject: str
    disposition: str
    change: FiniteFloat | None = None
    interval_95: tuple[FiniteFloat, FiniteFloat] | None = None
    elapsed: FiniteFloat | None = None
    time_unit: str | None = None
    velocity: FiniteFloat | None = None
    limitations: list[str]


def compare_fixed(before: Report, after: Report, before_subject: str, after_subject: str,
                  *, elapsed: float | None = None, time_unit: str | None = None) -> Progression:
    """Compare fixed-anchor scores only; never link independently centered reports."""
    if elapsed is not None and (elapsed <= 0 or not time_unit):
        raise ValueError("positive elapsed time and explicit unit required")
    if elapsed is None and time_unit is not None:
        raise ValueError("time unit requires elapsed time")
    base = dict(before_report=before.report_id, after_report=after.report_id,
                before_subject=before_subject, after_subject=after_subject,
                elapsed=elapsed, time_unit=time_unit)
    a, b = before.specification, after.specification
    basis = ("construct_ref", "question", "rubric", "source_kind", "scale_id", "scale_revision",
             "mode", "target_population", "external_basis", "feature_basis",
             "fixed_difficulties", "prospective")
    if (any(getattr(a, k) != getattr(b, k) for k in basis) or a.mode == "features" or
            a.context_names or b.context_names or a.window == b.window or
            before.input_sha256 == after.input_sha256):
        return Progression(**base, disposition="unsupported",
                           limitations=["Different or unverified fixed calibration basis/windows."])
    if a.mode in {"item", "family"} and (not a.fixed_difficulties or
            any(e.kind=="difficulty" and not e.fixed for report in (before, after)
                for e in report.estimates)):
        return Progression(**base, disposition="unsupported",
                           limitations=["All item difficulties must be fixed to the declared shared scale."])
    if any(r.disposition not in {"qualified", "calibrated"} for r in (before, after)):
        return Progression(**base, disposition="unsupported",
                           limitations=["A contributing report is not usable."])
    ea = next((e for e in before.estimates if e.kind=="proficiency" and e.identity==before_subject), None)
    eb = next((e for e in after.estimates if e.kind=="proficiency" and e.identity==after_subject), None)
    if ea is None or eb is None:
        return Progression(**base, disposition="unsupported",
                           limitations=["Missing subject estimate."])
    change = eb.value-ea.value
    interval = None
    limitations = [
        "Conditional on the declared fixed difficulty basis; no anchor drift/invariance proof.",
        "Interpret only for represented populations; ordering and elapsed time are supplied by caller.",
        "Not a CEP Capability or Affordance update.",
    ]
    if ea.standard_error is not None and eb.standard_error is not None:
        # Approximate Bonferroni interval: two marginal 97.5% normal intervals.
        # No independence assumption between the estimates is required.
        radius = 2.241402728*(ea.standard_error+eb.standard_error)
        interval = (change-radius, change+radius)
        limitations.append("Approximate conservative 95% interval conditional on anchors and model; anchor uncertainty excluded.")
    else:
        limitations.append("Change uncertainty unavailable.")
    return Progression(**base, disposition="qualified", change=change, interval_95=interval,
                       velocity=change/elapsed if elapsed is not None else None,
                       limitations=limitations)
