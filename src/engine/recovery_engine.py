
from dataclasses import dataclass, asdict
from typing import Any


RECOVERY_RULES = {
    "HIGH_CPU": {
        "actions": [
            {
                "action": "inspect_cloudwatch_cpu_metrics",
                "action_type": "READ_ONLY",
                "description": "Inspect CPU utilization metrics and alarm history.",
                "requires_approval": False,
            },
            {
                "action": "evaluate_auto_scaling_capacity",
                "action_type": "REMEDIATION",
                "description": "Evaluate whether additional application capacity is required.",
                "requires_approval": True,
            },
        ]
    },
    "HIGH_MEMORY": {
        "actions": [
            {
                "action": "inspect_memory_metrics",
                "action_type": "READ_ONLY",
                "description": "Inspect memory utilization and application logs.",
                "requires_approval": False,
            },
            {
                "action": "review_application_restart",
                "action_type": "REMEDIATION",
                "description": "Evaluate whether restarting the affected application service is appropriate.",
                "requires_approval": True,
            },
        ]
    },
    "INSTANCE_UNREACHABLE": {
        "actions": [
            {
                "action": "inspect_ec2_status_checks",
                "action_type": "READ_ONLY",
                "description": "Inspect EC2 system and instance status checks.",
                "requires_approval": False,
            },
            {
                "action": "review_instance_reboot",
                "action_type": "REMEDIATION",
                "description": "Evaluate whether an EC2 instance reboot is safe and necessary.",
                "requires_approval": True,
            },
        ]
    },
    "DATABASE_CONNECTION": {
        "actions": [
            {
                "action": "inspect_database_connections",
                "action_type": "READ_ONLY",
                "description": "Inspect database connection metrics and application errors.",
                "requires_approval": False,
            },
            {
                "action": "review_database_connectivity",
                "action_type": "REMEDIATION",
                "description": "Review network and database connectivity configuration before making changes.",
                "requires_approval": True,
            },
        ]
    },
    "S3_ACCESS_DENIED": {
        "actions": [
            {
                "action": "inspect_s3_access_errors",
                "action_type": "READ_ONLY",
                "description": "Inspect S3 access errors and relevant CloudTrail events.",
                "requires_approval": False,
            },
            {
                "action": "review_iam_and_bucket_policy",
                "action_type": "REMEDIATION",
                "description": "Review IAM permissions and bucket policy for the affected request.",
                "requires_approval": True,
            },
        ]
    },
}


@dataclass
class RecoveryResult:
    incident_id: str
    incident_type: str
    resource_id: str
    risk_level: str
    recommendations: list[dict[str, Any]]
    approval_required: bool
    execution_allowed: bool
    safety_status: str
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def recommend_recovery(
    incident: dict[str, Any],
    analysis: dict[str, Any] | None = None,
) -> RecoveryResult:

    if not isinstance(incident, dict):
        raise ValueError("incident must be a dictionary")

    incident_type = str(
        incident.get("incident_type", "")
    ).strip().upper()

    resource_id = str(
        incident.get("resource_id", "")
    ).strip()

    if not incident_type:
        raise ValueError("incident_type is required")

    if not resource_id:
        raise ValueError("resource_id is required")

    if incident_type not in RECOVERY_RULES:
        raise ValueError(
            f"Unsupported incident type: {incident_type}"
        )

    risk_level = str(
        incident.get("severity", "MEDIUM")
    ).strip().upper()

    if analysis is not None:
        if not isinstance(analysis, dict):
            raise ValueError("analysis must be a dictionary")

        risk_analysis = analysis.get("risk_analysis", {})

        if not isinstance(risk_analysis, dict):
            raise ValueError("risk_analysis must be a dictionary")

        risk_level = str(
            risk_analysis.get("risk_level", risk_level)
        ).strip().upper()

    valid_risk_levels = {
        "LOW", "MEDIUM", "HIGH", "CRITICAL"
    }

    if risk_level not in valid_risk_levels:
        raise ValueError("Invalid risk level")

    recommendations = RECOVERY_RULES[incident_type]["actions"]

    # Return independent copies so callers cannot mutate the rule registry.
    recommendations = [
        dict(action) for action in recommendations
    ]

    approval_required = any(
        action["requires_approval"]
        for action in recommendations
    )

    return RecoveryResult(
        incident_id=str(
            incident.get("incident_id", "LOCAL-SIMULATION")
        ),
        incident_type=incident_type,
        resource_id=resource_id,
        risk_level=risk_level,
        recommendations=recommendations,
        approval_required=approval_required,
        execution_allowed=False,
        safety_status="APPROVAL_REQUIRED",
        explanation=(
            "Recovery recommendations generated. "
            "No AWS action was executed. "
            "Human review and explicit approval are required "
            "before any remediation."
        ),
    )


if __name__ == "__main__":
    sample_incident = {
        "incident_id": "INC-CLOUDSENTINEL-001",
        "incident_type": "HIGH_CPU",
        "resource_id": "i-cloudsentinel-test001",
        "severity": "HIGH",
    }

    result = recommend_recovery(sample_incident)

    import json

    print(json.dumps(result.to_dict(), indent=2))
