"""Executable statistical and semantic checks for RFC-0001."""
import json
import math

import pytest

from cep.calibration.adapters import BenchmarkManifest, BenchmarkResult, benchmark_observation
from cep.calibration.contracts import Dataset, Observation, Specification

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
from cep.calibration.estimator import calibrate, difficulty_horizon


def dataset(mode="item", *, separated=False, confounded=False, contextual=False):
    rng = np.random.default_rng(23)
    rows = []
    for subject, theta in (("A", -0.7), ("B", 0.7)):
        for i, b in enumerate((0., 1., 2.)):
            for repeat in range(150):
                x = float(subject == "B") if confounded else float(repeat % 2)
                p = 1/(1+math.exp(-(theta-b+(.6*x if (confounded or contextual) else 0.))))
                y = 1 if separated else int(rng.random() < p)
                item = f"i{i}" if mode == "item" else f"i{i}-{repeat}-{subject}"
                rows.append(Observation(
                    opportunity=f"{subject}-{i}-{repeat}", subject=subject, configuration="v1",
                    item=item, item_revision="1", family=f"f{i}", source_kind="operational",
                    construct_ref="resolution", rubric="r1", time="2026-01-01",
                    source_refs=[f"evidence:{subject}-{i}-{repeat}"], response=y,
                    item_features={"complexity":b}, context={"intervention":x},
                    external_difficulty=b, feature_timing="pre_outcome",
                ))
    spec = Specification(
        construct_ref="resolution", question="resolve cases", rubric="r1",
        source_kind="operational", target_population="test cases", observed_population="synthetic",
        window="synthetic", scale_id="local", scale_revision="1", mode=mode,
        feature_basis="predeclared synthetic predictors",
        external_basis="fixed simulated logit difficulty" if mode == "external" else None,
        item_feature_names=["complexity"] if mode == "features" else [],
        context_names=["intervention"] if (confounded or contextual) else [],
    )
    return Dataset(specification=spec, observations=rows)


@pytest.mark.parametrize("mode", ["item", "family", "features", "external"])
def test_recovery(mode):
    report = calibrate(dataset(mode))
    assert report.disposition == "qualified"
    theta = {json.loads(e.identity)[0]:e.value for e in report.estimates if e.kind=="proficiency"}
    assert theta["B"] > theta["A"]
    assert abs((theta["B"]-theta["A"])-1.4) < .4
    assert report.capability_established is False
    assert report.eligible == 900
    assert report.uncertainty_method != "unavailable"


def test_separation_and_confounded_context():
    report = calibrate(dataset(separated=True))
    assert report.disposition == "descriptive_only"
    assert report.identification["separation"] is True
    report = calibrate(dataset(confounded=True))
    assert report.disposition == "unsupported"
    assert not report.estimates


def test_disconnected_and_duplicate():
    d = dataset()
    rows = [r for r in d.observations if (r.subject=="A" and r.item=="i0") or
            (r.subject=="B" and r.item=="i1")]
    assert calibrate(Dataset(specification=d.specification, observations=rows)).disposition == "unsupported"
    with pytest.raises(ValueError, match="duplicate"):
        Dataset(specification=d.specification, observations=[rows[0], rows[0]])


def test_horizon_and_semantics():
    assert difficulty_horizon(2,.8) == pytest.approx(.6137056389)
    assert difficulty_horizon(2,.8,.5) == pytest.approx(1.1137056389)
    result = BenchmarkResult(result_id="r", case_id="case", answer_id="a",
        benchmark_family="SettlementBench", score=100, status="pass", critical_failures=[],
        warnings=[], generated_at="2026-01-01", metrics={})
    manifest = BenchmarkManifest(result_id="r", opportunity="o", subject="judge",
        configuration="v1", item_revision="1", construct_ref="correct failure detection",
        rubric="judge-r1", source_refs=["evidence"])
    row = benchmark_observation(result, manifest)
    assert row.response == 1
    assert row.source_kind == "benchmark_evaluation"
    with pytest.raises(ValueError, match="mismatch"):
        Dataset(specification=dataset().specification, observations=[row])


def test_predictor_timing():
    d = dataset("features")
    with pytest.raises(ValueError, match="pre-outcome"):
        Dataset(specification=d.specification, observations=[
            d.observations[0].model_copy(update={"feature_timing":"post_outcome"})
        ])


def test_fixed_progression_and_unlinked_rejection():
    from cep.calibration.progression import compare_fixed
    d = dataset()
    a = calibrate(d)
    b = calibrate(Dataset(specification=d.specification.model_copy(update={"window":"later"}),
                          observations=d.observations))
    key = '["A","v1"]'
    assert compare_fixed(a,b,key,key).disposition == "unsupported"
    anchors = {json.dumps([f"i{i}","1"],separators=(",",":")):float(i) for i in range(3)}
    fixed = d.specification.model_copy(update={"fixed_difficulties":anchors})
    a = calibrate(Dataset(specification=fixed, observations=d.observations))
    later = fixed.model_copy(update={"window":"later"})
    b = calibrate(Dataset(specification=later, observations=[
        row.model_copy(update={"opportunity":row.opportunity+"-later"}) for row in d.observations
    ]))
    change = compare_fixed(a,b,key,'["B","v1"]',elapsed=1,time_unit="quarter")
    assert change.disposition == "qualified"
    assert change.change > 0 and change.velocity == change.change
    assert change.interval_95 is not None


def test_exclusions_and_penalized_separation():
    d = dataset(separated=True)
    spec = d.specification.model_copy(update={"penalty":1.0})
    result = calibrate(Dataset(specification=spec, observations=d.observations))
    assert result.disposition == "qualified"
    assert result.identification["separation"] is True
    assert result.uncertainty_method == "unavailable"
    row = d.observations[0].model_copy(update={"response":None,"exclusion":"unobserved"})
    result = calibrate(Dataset(specification=spec, observations=[row]))
    assert result.disposition == "descriptive_only"
    assert result.exclusion_counts == {"unobserved":1}


def test_contextual_prediction_and_support():
    from cep.calibration.prediction import PredictionInput, predict
    report = calibrate(dataset("features", contextual=True))
    assert report.disposition == "qualified"
    beta = next(e.value for e in report.estimates if e.kind=="context")
    assert beta == pytest.approx(.6, abs=.4)
    request = PredictionInput(construct_ref="resolution", rubric="r1", subject="A",
        configuration="v1", item="unseen-case", item_revision="1",
        item_features={"complexity":1.}, context={"intervention":1.})
    result = predict(report, request)
    assert result.disposition == "qualified"
    assert 0 < result.probability < 1
    assert result.estimated_difficulty_horizon is not None
    assert predict(report, request.model_copy(update={"item_features":{"complexity":100.}})).disposition == "unsupported"
    assert predict(report, request.model_copy(update={"configuration":"unknown"})).disposition == "unsupported"


def test_material_crossing_residuals_and_clusters():
    d = dataset("family")
    rows = []
    for r in d.observations:
        if r.family == "f2":
            continue
        i = int(r.opportunity.rsplit("-",1)[1])
        high = (r.subject=="A") == (r.family=="f0")
        rows.append(r.model_copy(update={"response":int(i < (135 if high else 15))}))
    assert calibrate(Dataset(specification=d.specification, observations=rows)).disposition == "unsuitable"
    clustered = [r.model_copy(update={"cluster":r.subject}) for r in d.observations]
    report = calibrate(Dataset(specification=d.specification, observations=clustered))
    assert report.disposition == "qualified"
    assert report.uncertainty_method == "unavailable"
