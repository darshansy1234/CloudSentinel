
import pytest

from src.engine.recovery_engine import recommend_recovery, RECOVERY_RULES


def sample_incident():
    return {
        "incident_id": "INC-TEST-001",
        "incident_type": "HIGH_CPU",
        "resource_id": "i-test001",
        "severity": "HIGH",
    }


def test_high_cpu_recommendations():
    result = recommend_recovery(sample_incident())

    actions = [item["action"] for item in result.recommendations]

    assert "inspect_cloudwatch_cpu_metrics" in actions
    assert "evaluate_auto_scaling_capacity" in actions


def test_all_supported_incident_types():
    for incident_type in RECOVERY_RULES:
        incident = sample_incident()
        incident["incident_type"] = incident_type

        result = recommend_recovery(incident)

        assert result.incident_type == incident_type
        assert len(result.recommendations) >= 1


def test_read_only_action_does_not_require_approval():
    result = recommend_recovery(sample_incident())

    read_only_actions = [
        action for action in result.recommendations
        if action["action_type"] == "READ_ONLY"
    ]

    assert read_only_actions
    assert all(
        action["requires_approval"] is False
        for action in read_only_actions
    )


def test_remediation_requires_approval():
    result = recommend_recovery(sample_incident())

    remediation_actions = [
        action for action in result.recommendations
        if action["action_type"] == "REMEDIATION"
    ]

    assert remediation_actions
    assert all(
        action["requires_approval"] is True
        for action in remediation_actions
    )


def test_execution_is_always_blocked():
    result = recommend_recovery(sample_incident())

    assert result.execution_allowed is False


def test_approval_is_required():
    result = recommend_recovery(sample_incident())

    assert result.approval_required is True
    assert result.safety_status == "APPROVAL_REQUIRED"


def test_incident_id_is_preserved():
    result = recommend_recovery(sample_incident())

    assert result.incident_id == "INC-TEST-001"


def test_resource_id_is_preserved():
    result = recommend_recovery(sample_incident())

    assert result.resource_id == "i-test001"


def test_analysis_risk_level_overrides_severity():
    incident = sample_incident()

    analysis = {
        "risk_analysis": {
            "risk_level": "CRITICAL"
        }
    }

    result = recommend_recovery(incident, analysis)

    assert result.risk_level == "CRITICAL"


def test_invalid_incident_type():
    incident = sample_incident()
    incident["incident_type"] = "UNKNOWN_EVENT"

    with pytest.raises(ValueError):
        recommend_recovery(incident)


def test_missing_resource_id():
    incident = sample_incident()
    incident["resource_id"] = ""

    with pytest.raises(ValueError):
        recommend_recovery(incident)


def test_missing_incident_type():
    incident = sample_incident()
    incident["incident_type"] = ""

    with pytest.raises(ValueError):
        recommend_recovery(incident)


def test_invalid_risk_level():
    incident = sample_incident()
    incident["severity"] = "EXTREME"

    with pytest.raises(ValueError):
        recommend_recovery(incident)


def test_invalid_analysis_type():
    with pytest.raises(ValueError):
        recommend_recovery(sample_incident(), analysis="invalid")


def test_recommendations_are_independent_copies():
    first = recommend_recovery(sample_incident())
    first.recommendations[0]["action"] = "modified_action"

    second = recommend_recovery(sample_incident())

    assert second.recommendations[0]["action"] == (
        "inspect_cloudwatch_cpu_metrics"
    )
