
import os
import sys
from pathlib import Path
from unittest.mock import Mock

# Configure environment BEFORE importing handler.
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_DEFAULT_REGION"] = "ap-south-1"
os.environ["AWS_EC2_METADATA_DISABLED"] = "true"

os.environ["INCIDENT_TABLE"] = "test-incidents"
os.environ["APPROVAL_TABLE"] = "test-approvals"
os.environ["APPROVAL_AUDIT_TABLE"] = "test-approval-audit"
os.environ["EVIDENCE_BUCKET"] = "test-evidence"
os.environ["SNS_TOPIC_ARN"] = (
    "arn:aws:sns:ap-south-1:123456789012:test-topic"
)
os.environ["SQS_QUEUE_URL"] = (
    "https://sqs.ap-south-1.amazonaws.com/"
    "123456789012/test-queue"
)

LAMBDA_PATH = Path(__file__).resolve().parents[1] / "src" / "lambda"
sys.path.insert(0, str(LAMBDA_PATH))

import handler


def test_save_approval_requests_success(monkeypatch):
    mock_table = Mock()

    monkeypatch.setattr(handler, "APPROVAL_TABLE_NAME", "test-approvals")
    monkeypatch.setattr(
        handler.dynamodb,
        "Table",
        lambda name: mock_table
    )

    approvals = [
        {
            "approval_id": "APP-001",
            "incident_id": "INC-001",
            "action": "evaluate_auto_scaling_capacity",
            "approval_status": "PENDING",
            "execution_allowed": False,
        },
        {
            "approval_id": "APP-002",
            "incident_id": "INC-001",
            "action": "inspect_instance_health",
            "approval_status": "NOT_REQUIRED",
            "execution_allowed": False,
        },
    ]

    result = handler.save_approval_requests(approvals)

    assert result == 2
    assert mock_table.put_item.call_count == 2


def test_save_approval_requests_rejects_execution_enabled(monkeypatch):
    mock_table = Mock()

    monkeypatch.setattr(handler, "APPROVAL_TABLE_NAME", "test-approvals")
    monkeypatch.setattr(
        handler.dynamodb,
        "Table",
        lambda name: mock_table
    )

    approvals = [
        {
            "approval_id": "APP-003",
            "incident_id": "INC-001",
            "execution_allowed": True,
        }
    ]

    try:
        handler.save_approval_requests(approvals)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "execution must remain disabled" in str(error)

    mock_table.put_item.assert_not_called()


def test_save_approval_requests_rejects_missing_table(monkeypatch):
    monkeypatch.setattr(handler, "APPROVAL_TABLE_NAME", None)

    approvals = [
        {
            "approval_id": "APP-004",
            "incident_id": "INC-001",
            "execution_allowed": False,
        }
    ]

    try:
        handler.save_approval_requests(approvals)
        assert False, "Expected RuntimeError"
    except RuntimeError as error:
        assert "APPROVAL_TABLE is missing" in str(error)


def test_save_empty_approval_list():
    assert handler.save_approval_requests([]) == 0
