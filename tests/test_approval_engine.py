
import pytest

from src.engine.approval_engine import (
    create_approval_request,
    record_approval_decision,
    ApprovalResult,
)


def sample_recommendation():
    return {
        "action": "evaluate_auto_scaling_capacity",
        "action_type": "REMEDIATION",
        "requires_approval": True,
    }


def test_approval_request_starts_pending():
    result = create_approval_request(
        "INC-TEST-001",
        sample_recommendation(),
    )

    assert result.approval_status == "PENDING"
    assert result.safety_status == "APPROVAL_PENDING"
    assert result.execution_allowed is False


def test_approval_request_has_unique_id():
    first = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )
    second = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    assert first.approval_id != second.approval_id


def test_approved_decision_is_recorded():
    result = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    result = record_approval_decision(
        result, "APPROVED", "demo-operator"
    )

    assert result.approval_status == "APPROVED"
    assert result.approved_by == "demo-operator"
    assert result.approved_at is not None


def test_approval_never_enables_execution():
    result = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    result = record_approval_decision(
        result, "APPROVED", "demo-operator"
    )

    assert result.execution_allowed is False
    assert result.safety_status == "APPROVED_EXECUTION_NOT_ENABLED"


def test_rejected_decision_is_recorded():
    result = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    result = record_approval_decision(
        result, "REJECTED", "demo-operator"
    )

    assert result.approval_status == "REJECTED"
    assert result.safety_status == "REJECTED"
    assert result.execution_allowed is False


def test_read_only_action_does_not_need_approval():
    recommendation = {
        "action": "inspect_cloudwatch_cpu_metrics",
        "action_type": "READ_ONLY",
        "requires_approval": False,
    }

    result = create_approval_request(
        "INC-TEST-001", recommendation
    )

    assert result.approval_status == "NOT_REQUIRED"
    assert result.execution_allowed is False


def test_invalid_decision():
    result = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    with pytest.raises(ValueError):
        record_approval_decision(
            result, "MAYBE", "demo-operator"
        )


def test_missing_operator():
    result = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    with pytest.raises(ValueError):
        record_approval_decision(
            result, "APPROVED", ""
        )


def test_duplicate_decision_is_rejected():
    result = create_approval_request(
        "INC-TEST-001", sample_recommendation()
    )

    record_approval_decision(
        result, "APPROVED", "demo-operator"
    )

    with pytest.raises(ValueError):
        record_approval_decision(
            result, "REJECTED", "another-operator"
        )


def test_missing_incident_id():
    with pytest.raises(ValueError):
        create_approval_request(
            "", sample_recommendation()
        )


def test_missing_action():
    recommendation = sample_recommendation()
    recommendation["action"] = ""

    with pytest.raises(ValueError):
        create_approval_request(
            "INC-TEST-001", recommendation
        )


def test_invalid_action_type():
    recommendation = sample_recommendation()
    recommendation["action_type"] = "UNKNOWN"

    with pytest.raises(ValueError):
        create_approval_request(
            "INC-TEST-001", recommendation
        )


def test_remediation_must_require_approval():
    recommendation = sample_recommendation()
    recommendation["requires_approval"] = False

    with pytest.raises(ValueError):
        create_approval_request(
            "INC-TEST-001", recommendation
        )


def test_invalid_recommendation_type():
    with pytest.raises(ValueError):
        create_approval_request(
            "INC-TEST-001", "invalid"
        )


def test_invalid_approval_object():
    with pytest.raises(ValueError):
        record_approval_decision(
            "invalid", "APPROVED", "demo-operator"
        )
