
import os
import sys
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

# --------------------------------------------------
# TEST ENVIRONMENT
# --------------------------------------------------

os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_DEFAULT_REGION"] = "ap-south-1"
os.environ["AWS_EC2_METADATA_DISABLED"] = "true"

os.environ["INCIDENT_TABLE"] = "test-incidents"
os.environ["EVIDENCE_BUCKET"] = "test-evidence"
os.environ["SNS_TOPIC_ARN"] = "arn:aws:sns:ap-south-1:123456789012:test-topic"
os.environ["SQS_QUEUE_URL"] = "https://sqs.ap-south-1.amazonaws.com/123456789012/test-queue"

# Import Lambda handler
LAMBDA_PATH = Path(__file__).resolve().parents[1] / "src" / "lambda"
sys.path.insert(0, str(LAMBDA_PATH))

import handler


# --------------------------------------------------
# TEST 1: VALID INCIDENT VALIDATION
# --------------------------------------------------

def test_validate_valid_incident():
    data = {
        "incident_type": "HIGH_CPU",
        "resource_id": "i-test123",
        "severity": "HIGH"
    }

    result = handler.validate_incident(data)

    assert result["incident_type"] == "HIGH_CPU"
    assert result["resource_id"] == "i-test123"
    assert result["severity"] == "HIGH"
    assert result["incident_id"].startswith("INC-")


# --------------------------------------------------
# TEST 2: INVALID SEVERITY REJECTION
# --------------------------------------------------

def test_validate_invalid_severity():
    data = {
        "incident_type": "HIGH_CPU",
        "resource_id": "i-test123",
        "severity": "EXTREME"
    }

    with pytest.raises(ValueError):
        handler.validate_incident(data)


# --------------------------------------------------
# TEST 3: API GATEWAY QUEUES INCIDENT
# --------------------------------------------------

def test_api_gateway_queues_incident(monkeypatch):
    mock_send = Mock(return_value={"MessageId": "test-message-001"})

    monkeypatch.setattr(
        handler.sqs,
        "send_message",
        mock_send
    )

    event = {
        "requestContext": {
            "http": {
                "method": "POST",
                "path": "/incidents"
            }
        },
        "body": json.dumps({
            "incident_type": "HIGH_CPU",
            "resource_id": "i-test123",
            "severity": "HIGH"
        })
    }

    result = handler.lambda_handler(event, None)

    assert result["statusCode"] == 202

    response_body = json.loads(result["body"])

    assert response_body["status"] == "QUEUED"
    assert response_body["incident_id"].startswith("INC-")

    mock_send.assert_called_once()


# --------------------------------------------------
# TEST 4: EVENTBRIDGE QUEUES INCIDENT
# --------------------------------------------------

def test_eventbridge_queues_incident(monkeypatch):
    mock_send = Mock(return_value={"MessageId": "event-message-001"})

    monkeypatch.setattr(
        handler.sqs,
        "send_message",
        mock_send
    )

    event = {
        "source": "cloudsentinel.incidents",
        "detail": {
            "incident_type": "EC2_INSTANCE_FAILURE",
            "resource_id": "i-test456",
            "severity": "CRITICAL"
        }
    }

    result = handler.lambda_handler(event, None)

    assert result["status"] == "QUEUED"
    assert result["incident_id"].startswith("INC-")

    mock_send.assert_called_once()


# --------------------------------------------------
# TEST 5: SQS WORKER PROCESSES INCIDENT
# --------------------------------------------------

def test_sqs_processes_incident(monkeypatch):
    mock_process = Mock(return_value={"incident_id": "INC-TEST123"})

    monkeypatch.setattr(
        handler,
        "process_incident",
        mock_process
    )

    incident = {
        "incident_type": "HIGH_CPU",
        "resource_id": "i-test123",
        "severity": "HIGH"
    }

    event = {
        "Records": [
            {
                "eventSource": "aws:sqs",
                "body": json.dumps(incident)
            }
        ]
    }

    result = handler.lambda_handler(event, None)

    assert result["processed_count"] == 1
    assert result["message"] == "SQS incidents processed successfully"

    mock_process.assert_called_once_with(incident)


# --------------------------------------------------
# TEST 6: DYNAMODB, S3 AND SNS INTEGRATION
# --------------------------------------------------

def test_process_incident_aws_services(monkeypatch):
    mock_table = Mock()

    monkeypatch.setattr(
        handler.dynamodb,
        "Table",
        lambda table_name: mock_table
    )

    mock_s3 = Mock()
    monkeypatch.setattr(handler.s3, "put_object", mock_s3)

    mock_sns = Mock()
    monkeypatch.setattr(handler.sns, "publish", mock_sns)

    incident_data = {
        "incident_type": "EC2_INSTANCE_FAILURE",
        "resource_id": "i-test789",
        "severity": "CRITICAL",
        "description": "Test critical incident"
    }

    result = handler.process_incident(incident_data)

    assert result["severity"] == "CRITICAL"
    assert result["status"] == "DETECTED"
    assert result["incident_id"].startswith("INC-")

    mock_table.put_item.assert_called_once()
    mock_s3.assert_called_once()
    mock_sns.assert_called_once()


# --------------------------------------------------
# TEST 7: HEALTH ENDPOINT
# --------------------------------------------------

def test_health_endpoint():
    event = {
        "requestContext": {
            "http": {
                "method": "GET",
                "path": "/health"
            }
        }
    }

    result = handler.lambda_handler(event, None)

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["service"] == "CloudSentinel"
    assert body["status"] == "HEALTHY"
