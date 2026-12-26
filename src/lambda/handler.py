
import base64
import json
import logging
import os
import uuid
from datetime import datetime, timezone

import boto3

from src.engine.recovery_workflow import run_recovery_workflow

logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")
sns = boto3.client("sns")
sqs = boto3.client("sqs")

TABLE_NAME = os.environ.get("INCIDENT_TABLE")
APPROVAL_TABLE_NAME = os.environ.get("APPROVAL_TABLE")
APPROVAL_AUDIT_TABLE_NAME = os.environ.get("APPROVAL_AUDIT_TABLE")
BUCKET_NAME = os.environ.get("EVIDENCE_BUCKET")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN")
SQS_QUEUE_URL = os.environ.get("SQS_QUEUE_URL")

ALLOWED_SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }


def validate_incident(data):
    if not isinstance(data, dict):
        raise ValueError("Incident must be a JSON object")

    severity = str(data.get("severity", "MEDIUM")).upper()

    if severity not in ALLOWED_SEVERITIES:
        raise ValueError("Invalid incident severity")

    return {
        **data,
        "severity": severity,
        "incident_id": data.get(
            "incident_id",
            f"INC-{uuid.uuid4().hex[:12].upper()}"
        )
    }


def enqueue_incident(data):
    if not SQS_QUEUE_URL:
        raise RuntimeError("SQS_QUEUE_URL is missing")

    incident = validate_incident(data)

    result = sqs.send_message(
        QueueUrl=SQS_QUEUE_URL,
        MessageBody=json.dumps(incident)
    )

    logger.info(
        "Queued incident %s, message %s",
        incident["incident_id"],
        result.get("MessageId")
    )

    return incident


def save_approval_requests(approval_requests):
    """
    Persist generated approval requests in DynamoDB.

    This function records approval requests only.
    It never executes AWS remediation actions.
    """

    if not approval_requests:
        return 0

    if not APPROVAL_TABLE_NAME:
        raise RuntimeError("APPROVAL_TABLE is missing")

    table = dynamodb.Table(APPROVAL_TABLE_NAME)
    saved_count = 0

    for approval in approval_requests:

        if not isinstance(approval, dict):
            raise ValueError("Invalid approval request")

        if not approval.get("approval_id"):
            raise ValueError("Approval ID is missing")

        if not approval.get("incident_id"):
            raise ValueError("Approval incident ID is missing")

        if approval.get("execution_allowed") is not False:
            raise ValueError(
                "Unsafe approval request: execution must remain disabled"
            )

        table.put_item(
            Item=approval
        )

        saved_count += 1

    logger.info(
        "Saved %s approval requests to DynamoDB",
        saved_count
    )

    return saved_count


def process_incident(data):
    incident_data = validate_incident(data)

    incident = {
        "incident_id": incident_data["incident_id"],
        "incident_type": str(
            incident_data.get("incident_type", "UNKNOWN")
        ).upper(),
        "resource_id": str(
            incident_data.get("resource_id", "UNKNOWN")
        ),
        "severity": incident_data["severity"],
        "status": "DETECTED",
        "detected_at": datetime.now(timezone.utc).isoformat(),
        "description": str(
            incident_data.get(
                "description",
                "No description provided"
            )
        )
    }

    workflow_data = None
    approval_count = 0

    # Stage 1: Analyze incident and generate recovery workflow.
    try:
        workflow = run_recovery_workflow(incident_data)
        workflow_data = workflow.to_dict()

        analysis_data = workflow_data["incident_analysis"]

        incident["workflow_status"] = workflow_data["workflow_status"]

        incident["risk_level"] = (
            analysis_data["risk_analysis"]["risk_level"]
        )

        incident["dependency_score"] = str(
            analysis_data["dependency_analysis"]["dependency_score"]
        )

        incident["probable_root_cause"] = (
            analysis_data["root_cause_analysis"]["probable_root_cause"]
        )

        incident["analysis_json"] = json.dumps(analysis_data)

        incident["recovery_workflow_json"] = json.dumps(
            workflow_data
        )

        # Stage 2: Save individual approval requests.
        approval_count = save_approval_requests(
            workflow_data.get("approval_requests", [])
        )

        incident["approval_request_count"] = approval_count

    except ValueError as error:
        logger.warning(
            "Advanced analysis unavailable for incident %s: %s",
            incident["incident_id"],
            str(error)
        )

        incident["workflow_status"] = "ANALYSIS_UNAVAILABLE"

    # Stage 3: Store incident in DynamoDB.
    if TABLE_NAME:
        dynamodb.Table(TABLE_NAME).put_item(
            Item=incident
        )

    # Stage 4: Store evidence in S3.
    if BUCKET_NAME:
        evidence = {
            "incident": incident,
            "recovery_workflow": workflow_data
        }

        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=f"incidents/{incident['incident_id']}.json",
            Body=json.dumps(evidence, indent=2),
            ContentType="application/json"
        )

    # Stage 5: Send HIGH and CRITICAL alerts.
    if SNS_TOPIC_ARN and incident["severity"] in [
        "HIGH",
        "CRITICAL"
    ]:
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=f"CloudSentinel {incident['severity']} Incident",
            Message=json.dumps(incident, indent=2)
        )

    logger.info(
        "Processed incident %s with workflow status %s",
        incident["incident_id"],
        incident["workflow_status"]
    )

    return incident


def get_incidents(limit=100):
    if not TABLE_NAME:
        raise RuntimeError("INCIDENT_TABLE is missing")

    limit = max(1, min(int(limit), 100))

    result = dynamodb.Table(TABLE_NAME).scan(
        Limit=limit
    )

    items = result.get("Items", [])

    items.sort(
        key=lambda item: item.get("detected_at", ""),
        reverse=True
    )

    return {
        "incidents": items,
        "count": len(items),
        "returned": len(items),
        "has_more": "LastEvaluatedKey" in result,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def process_sqs_records(event):
    records = event.get("Records", [])

    for record in records:
        if record.get("eventSource") != "aws:sqs":
            raise ValueError("Unsupported event source")

        body = json.loads(record.get("body", "{}"))

        if (
            isinstance(body, dict)
            and body.get("source") == "cloudsentinel.incidents"
        ):
            body = body.get("detail", {})

        process_incident(body)

    return {
        "message": "SQS incidents processed successfully",
        "processed_count": len(records)
    }


def handle_api_gateway(event):
    http = event.get("requestContext", {}).get("http", {})

    method = http.get("method")
    path = http.get("path")

    if method == "GET" and path == "/health":
        return response(200, {
            "service": "CloudSentinel",
            "status": "HEALTHY"
        })

    if method == "GET" and path == "/incidents":
        query = event.get("queryStringParameters") or {}
        limit = query.get("limit", 100)

        try:
            return response(200, get_incidents(limit))
        except ValueError:
            return response(400, {"error": "Invalid limit"})

    if method == "POST" and path == "/incidents":
        body = event.get("body")

        if event.get("isBase64Encoded") and isinstance(body, str):
            body = base64.b64decode(body).decode("utf-8")

        if isinstance(body, str):
            body = json.loads(body)

        incident = enqueue_incident(body)

        return response(202, {
            "message": "Incident accepted and queued successfully",
            "incident_id": incident["incident_id"],
            "status": "QUEUED"
        })

    return response(404, {"error": "Route not found"})


def lambda_handler(event, context):
    logger.info(
        "Received event: %s",
        json.dumps(event)
    )

    if event.get("Records"):
        return process_sqs_records(event)

    try:
        if "requestContext" in event:
            return handle_api_gateway(event)

        if event.get("source") == "cloudsentinel.incidents":
            incident = enqueue_incident(
                event.get("detail", {})
            )

            return {
                "message": "EventBridge incident queued successfully",
                "incident_id": incident["incident_id"],
                "status": "QUEUED"
            }

        incident = process_incident(event)

        return response(200, {
            "message": "Incident processed successfully",
            "incident": incident
        })

    except (ValueError, json.JSONDecodeError) as error:
        logger.warning(
            "Invalid request: %s",
            str(error)
        )

        return response(400, {
            "error": str(error)
        })

    except Exception:
        logger.exception(
            "CloudSentinel processing failed"
        )

        return response(500, {
            "error": "Internal incident processing error"
        })
