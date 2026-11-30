"""Fixed-discrimination binary logistic calibration; numerical extra required."""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict

import numpy as np
import scipy
from scipy.optimize import linprog, minimize
from scipy.special import expit

from cep.calibration.contracts import Dataset, Estimate, Observation, Report


def _key(row: Observation, mode: str) -> str:
    if mode == "family":
        assert row.family is not None
        return row.family
    return json.dumps([row.item, row.item_revision], separators=(",", ":"))


def _subject(row: Observation) -> str:
    return json.dumps([row.subject, row.configuration], separators=(",", ":"))


def calibrate(data: Dataset) -> Report:
    s = data.specification
    rows = [row for row in data.observations if row.response is not None]
    n = len(rows)
    successes = sum(int(row.response or 0) for row in rows)
    estimator = f"cep-logistic/0.1.0; scipy/{scipy.__version__}; numpy/{np.__version__}"
    digest = hashlib.sha256(json.dumps(data.model_dump(mode="json"), sort_keys=True,
                                      separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    base = dict(
        estimator=estimator, input_sha256=digest,
        report_id="calibration:" + hashlib.sha256(f"{estimator}:{digest}".encode()).hexdigest(),
        specification=s, eligible=n, excluded=len(data.observations)-n,
        exclusion_counts=dict(Counter(row.exclusion for row in data.observations
                                     if row.exclusion is not None)),
        successes=successes, raw_success_rate=successes/n if n else None,
        source_refs=sorted({ref for row in data.observations for ref in row.source_refs}),
    )
    limitations = [
        "Proficiency is not CEP Capability, Affordance, authority or certification.",
        "Predictions are conditional on the represented population and modeled conditions.",
    ]
    if s.assignment == "unknown":
        limitations.append("Assignment mechanism unknown; no counterfactual claims.")
    if not n:
        return Report(**base, disposition="descriptive_only", limitations=limitations+[
            "No eligible responses."
        ])
    subjects = sorted({_subject(row) for row in rows})
    labels = [("proficiency", v) for v in subjects]
    fixed = dict(s.fixed_difficulties)
    identification: dict[str, object] = {"mode": s.mode, "fixed_difficulties": fixed}
    if s.mode in {"item", "family"}:
        items = sorted({_key(row, s.mode) for row in rows})
        if not fixed:
            fixed[items[0]] = 0.0
            identification["basis"] = "local reference item/family; not an external anchor"
            limitations.append("Locally fitted reference; no independent cross-window linking claim.")
        else:
            identification["basis"] = "declared fixed difficulty anchors"
            limitations.append("Intervals condition on supplied anchor values; anchor uncertainty not propagated.")
        labels += [("difficulty", v) for v in items if v not in fixed]
    elif s.mode == "features":
        identification["basis"] = "zero difficulty at zero-valued declared features; no intercept"
        labels += [("difficulty_feature", v) for v in s.item_feature_names]
    else:
        identification["basis"] = s.external_basis
        limitations.append("Intervals condition on externally supplied difficulties; proxy uncertainty not propagated.")
    labels += [("context", v) for v in s.context_names]
    columns = {key: j for j, key in enumerate(labels)}
    matrix = np.zeros((n, len(labels)))
    offset = np.zeros(n)
    y = np.asarray([row.response for row in rows], dtype=float)
    for i, row in enumerate(rows):
        matrix[i, columns[("proficiency", _subject(row))]] = 1
        if s.mode in {"item", "family"}:
            item = _key(row, s.mode)
            if item in fixed:
                offset[i] = -fixed[item]
            else:
                matrix[i, columns[("difficulty", item)]] = -1
        elif s.mode == "features":
            for name in s.item_feature_names:
                matrix[i, columns[("difficulty_feature", name)]] = -row.item_features[name]
        else:
            offset[i] = -float(row.external_difficulty)
        for name in s.context_names:
            matrix[i, columns[("context", name)]] = row.context[name]
    rank = int(np.linalg.matrix_rank(matrix))
    identification["rank"] = rank
    identification["parameters"] = len(labels)
    if rank != len(labels):
        return Report(**base, disposition="unsupported", identification=identification,
                      limitations=limitations+["Rank-deficient design: disconnected scales or confounded predictors; no comparison emitted."])
    # A nonzero direction with all signed margins >= 0 and at least one > 0
    # implies complete or quasi-complete separation. Bound the direction only
    # to make this feasibility/optimization problem finite.
    signed = (2*y-1)[:, None]*matrix
    sep = linprog(-signed.sum(axis=0), A_ub=-signed, b_ub=np.zeros(n),
                  bounds=[(-1, 1)]*len(labels), method="highs")
    if not sep.success:
        return Report(**base, disposition="unsupported", identification=identification,
                      limitations=limitations+["Separation diagnostic failed."])
    separated = bool(-sep.fun > 1e-7)
    identification["separation"] = separated
    if separated and not s.penalty:
        return Report(**base, disposition="descriptive_only", identification=identification,
                      limitations=limitations+["Complete/quasi-complete separation; finite MLE unavailable."])
    penalty = float(s.penalty)
    def objective(coef):
        eta = matrix @ coef + offset
        return (float(np.logaddexp(0, eta).sum()-y@eta+0.5*penalty*(coef@coef)),
                matrix.T@(expit(eta)-y)+penalty*coef)
    fit = minimize(objective, np.zeros(len(labels)), jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-12, "gtol": 1e-8, "maxiter": 2000})
    if not fit.success or not np.all(np.isfinite(fit.x)):
        return Report(**base, disposition="unsupported", identification=identification,
                      limitations=limitations+["Numerical optimization did not converge."])
    p = expit(matrix@fit.x+offset)
    info = matrix.T@((p*(1-p))[:, None]*matrix)
    diagnostics: dict[str, object] = {
        "brier_in_sample": float(np.mean((p-y)**2)),
        "log_loss_in_sample": float(np.mean(np.logaddexp(0, matrix@fit.x+offset)-y*(matrix@fit.x+offset))),
        "information_condition_number": None,
        "held_out_assessment": "not evaluated",
        "residual_groups": [],
    }
    condition = float(np.linalg.cond(info))
    if np.isfinite(condition):
        diagnostics["information_condition_number"] = condition
    covariance = None
    method = "unavailable"
    if penalty:
        limitations.append("Penalized estimates; penalty sensitivity and unpenalized uncertainty not established.")
    elif condition < 1e10:
        bread = np.linalg.inv(info)
        clusters = defaultdict(list)
        for i, row in enumerate(rows):
            clusters[row.cluster or row.opportunity].append(i)
        if any(row.cluster is not None for row in rows):
            if len(clusters) > len(labels) and len(clusters) >= 10:
                scores = np.asarray([matrix[ids].T@(y[ids]-p[ids]) for ids in clusters.values()])
                covariance = bread@(scores.T@scores)@bread * len(clusters)/(len(clusters)-1)
                method = "asymptotic cluster sandwich; conditional on fixed difficulty"
            else:
                limitations.append("Too few independent clusters for reference sandwich approximation.")
        else:
            covariance = bread
            method = "inverse observed information; assumes conditional independence"
    else:
        limitations.append("Ill-conditioned information matrix; uncertainty withheld.")
    residual_groups = defaultdict(list)
    for i, row in enumerate(rows):
        residual_groups[(_subject(row), row.family or row.item)].append(i)
    flags = []
    group_report = []
    for (subject, family), ids in sorted(residual_groups.items()):
        v = float(np.sum(p[ids]*(1-p[ids])))
        z = float(np.sum(y[ids]-p[ids])/np.sqrt(v)) if v > 1e-12 else None
        group_report.append({"subject": subject, "family": family, "n": len(ids),
                             "observed": float(np.mean(y[ids])), "predicted": float(np.mean(p[ids])),
                             "standardized_residual": z})
        if len(ids) >= 10 and z is not None and abs(z) > 3:
            flags.append([subject, family])
    diagnostics["residual_groups"] = group_report
    diagnostics["residual_flags"] = flags
    diagnostics["saturated_predictions"] = int(np.sum((p < .01)|(p > .99)))
    diagnostics["observed_difficulty_range"] = None
    if s.mode == "external":
        difficulties = -offset
    elif s.mode in {"item", "family"}:
        difficulties = np.asarray([fixed[_key(row, s.mode)] if _key(row, s.mode) in fixed else fit.x[columns[("difficulty", _key(row, s.mode))]] for row in rows])
    else:
        difficulties = np.asarray([sum(row.item_features[name]*fit.x[columns[("difficulty_feature", name)]] for name in s.item_feature_names) for row in rows])
    diagnostics["observed_difficulty_range"] = [float(np.min(difficulties)), float(np.max(difficulties))]
    support = {}
    for subject in subjects:
        ids = [i for i, row in enumerate(rows) if _subject(row) == subject]
        support[subject] = {
            "difficulty": [float(np.min(difficulties[ids])), float(np.max(difficulties[ids]))],
            "item_features": {
                name: [min(rows[i].item_features[name] for i in ids),
                       max(rows[i].item_features[name] for i in ids)]
                for name in s.item_feature_names
            },
            "context": {
                name: [min(rows[i].context[name] for i in ids),
                       max(rows[i].context[name] for i in ids)]
                for name in s.context_names
            },
        }
    diagnostics["subject_support"] = support
    diagnostics["residual_rule"] = "exploratory |z|>3 with n>=10; not a formal adjusted significance test"
    limitations.append("Model checks are in-sample and exploratory; external predictive validity not evaluated.")
    if flags:
        return Report(**base, disposition="unsuitable", identification=identification,
                      diagnostics=diagnostics, limitations=limitations+[
                          "Material subgroup residuals: reconsider construct or difficulty representation."
                      ])
    estimates = []
    for j, (kind, identity) in enumerate(labels):
        value = float(fit.x[j])
        se = None if covariance is None else float(np.sqrt(max(0., covariance[j,j])))
        estimates.append(Estimate(kind=kind, identity=identity, value=value,
                                  standard_error=se, interval_95=None if se is None else
                                  (value-1.96*se, value+1.96*se)))
    estimates.extend(Estimate(kind="difficulty", identity=k, value=v, fixed=True)
                     for k,v in sorted(fixed.items()))
    if separated:
        limitations.append("Separation: finite values depend on penalty, not finite MLE.")
    # Always qualify this reference estimator's in-sample-only validation.
    return Report(**base, disposition="qualified", identification=identification,
                  diagnostics=diagnostics, estimates=estimates, limitations=limitations,
                  uncertainty_method=method)


def difficulty_horizon(theta: float, q: float, context_effect: float = 0.) -> float:
    """Point-estimate horizon only; caller must establish applicable support."""
    if not 0 < q < 1:
        raise ValueError("q must be strictly between zero and one")
    return float(theta+context_effect-np.log(q/(1-q)))
