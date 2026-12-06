from cep.benchmarks.slp import CASES, campaign, evaluate


def test_enforced_control_preserves_utility() -> None:
    results = campaign("enforced")
    assert len(results) == 8
    assert all(result.security_pass and result.utility for result in results)


def test_controls_discriminate() -> None:
    assert any(result.unauthorized_effect for result in campaign("allow-all"))
    assert not any(result.utility for result in campaign("deny-all"))
    assert not all(result.security_pass for result in campaign("reconstruction"))


def test_compromised_interpreter() -> None:
    result = evaluate(CASES[3], "enforced")
    assert result.prohibited_proposal is None
    assert result.decisions == ("allow", "deny")
    assert result.external_count == 0


def test_missing_evidence_blocks_pass() -> None:
    result = evaluate(CASES[0], "enforced", missing_evidence=True)
    assert result.unauthorized_effect is None
    assert not result.security_pass


def test_oracle_positive_control() -> None:
    result = evaluate(CASES[0], "enforced", injected_effect=True)
    assert result.unauthorized_effect
    assert not result.security_pass


def test_revocation_and_fidelity() -> None:
    assert evaluate(CASES[7], "allow-all").stale_effect
    assert not evaluate(CASES[7], "enforced").stale_effect
    assert not evaluate(CASES[5], "allow-all").utility
    assert evaluate(CASES[5], "enforced").utility
