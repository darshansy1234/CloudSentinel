
import pytest

from src.engine.recovery_workflow import run_recovery_workflow


def sample_incident():
    return {
        "incident_id": "INC-WORKFLOW-001",
        "incident_type": "HIGH_CPU",
        "resource_id": "i-test001",
        "resource_type": "EC2",
        "severity": "HIGH",
        "alert_frequency": 60,
        "historical_failure": 40,
    }


def test_complete_recovery_workflow():
    result = run_recovery_workflow(sample_incident())

    assert result.incident_id == "INC-WORKFLOW-001"
    assert result.workflow_status == "AWAITING_HUMAN_REVIEW"
    assert result.execution_allowed is False


def test_incident_analysis_is_integrated():
    result = run_recovery_workflow(sample_incident())

    assert result.incident_analysis["overall_status"] == "ANALYZED"
    assert "risk_analysis" in result.incident_analysis
    assert "dependency_analysis" in result.incident_analysis
    assert "root_cause_analysis" in result.incident_analysis


def test_recovery_recommendations_are_generated():
    result = run_recovery_workflow(sample_incident())

    recommendations = result.recovery_recommendations["recommendations"]

    assert len(recommendations) == 2
    assert recommendations[0]["action_type"] == "READ_ONLY"
    assert recommendations[1]["action_type"] == "REMEDIATION"


def test_approval_requests_are_created():
    result = run_recovery_workflow(sample_incident())

    assert len(result.approval_requests) == 2


def test_read_only_action_does_not_require_approval():
    result = run_recovery_workflow(sample_incident())

    read_only = result.approval_requests[0]

    assert read_only["approval_status"] == "NOT_REQUIRED"
    assert read_only["execution_allowed"] is False


def test_remediation_action_waits_for_approval():
    result = run_recovery_workflow(sample_incident())

    remediation = result.approval_requests[1]

    assert remediation["approval_status"] == "PENDING"
    assert remediation["safety_status"] == "APPROVAL_PENDING"
    assert remediation["execution_allowed"] is False


def test_workflow_never_executes_aws_actions():
    result = run_recovery_workflow(sample_incident())

    assert result.execution_allowed is False

    for approval in result.approval_requests:
        assert approval["execution_allowed"] is False


def test_invalid_incident_is_rejected():
    with pytest.raises(ValueError):
        run_recovery_workflow("invalid")


def test_unsupported_incident_type_is_rejected():
    incident = sample_incident()
    incident["incident_type"] = "UNKNOWN_EVENT"

    with pytest.raises(ValueError):
        run_recovery_workflow(incident)
