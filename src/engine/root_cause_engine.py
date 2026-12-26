
"""
CloudSentinel - Root Cause Analysis Engine

Identifies possible root causes using incident
type, severity and dependency analysis.
"""

from dataclasses import dataclass, asdict
from typing import Any


ROOT_CAUSE_RULES = {
    "HIGH_CPU": {
        "cause": "High compute utilization",
        "possible_reasons": [
            "Unexpected workload increase",
            "Resource-intensive application process",
            "Insufficient compute capacity",
        ],
        "checks": [
            "Review EC2 CPUUtilization metrics",
            "Inspect application and system logs",
            "Check recent workload changes",
        ],
    },
    "HIGH_MEMORY": {
        "cause": "High memory utilization",
        "possible_reasons": [
            "Memory leak in application",
            "Excessive concurrent requests",
            "Insufficient available memory",
        ],
        "checks": [
            "Review memory utilization metrics",
            "Inspect application process memory",
            "Check CloudWatch Agent metrics",
        ],
    },
    "INSTANCE_UNREACHABLE": {
        "cause": "EC2 instance connectivity failure",
        "possible_reasons": [
            "Instance operating system failure",
            "Network configuration issue",
            "Instance status check failure",
        ],
        "checks": [
            "Review EC2 instance status checks",
            "Inspect security group and network ACL rules",
            "Review system and instance logs",
        ],
    },
    "DATABASE_CONNECTION": {
        "cause": "Database connectivity failure",
        "possible_reasons": [
            "Database connection limit reached",
            "Network connectivity issue",
            "Database service unavailable",
        ],
        "checks": [
            "Review database connection metrics",
            "Check database availability",
            "Inspect application database configuration",
        ],
    },
    "S3_ACCESS_DENIED": {
        "cause": "S3 authorization failure",
        "possible_reasons": [
            "IAM policy does not allow the requested action",
            "Bucket policy denies access",
            "Incorrect role or identity permissions",
        ],
        "checks": [
            "Review IAM identity policies",
            "Inspect S3 bucket policy",
            "Review CloudTrail access-denied events",
        ],
    },
}


@dataclass
class RootCauseResult:
    incident_type: str
    probable_root_cause: str
    possible_reasons: list[str]
    recommended_checks: list[str]
    dependency_impact: float
    risk_level: str
    confidence: str
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def analyze_root_cause(
    incident_type: str,
    dependency_score: float = 0,
    risk_level: str = "LOW",
) -> RootCauseResult:

    incident_type = str(incident_type).upper().strip()
    risk_level = str(risk_level).upper().strip()

    if incident_type not in ROOT_CAUSE_RULES:
        raise ValueError(
            f"Unsupported incident type: {incident_type}"
        )

    try:
        dependency_score = float(dependency_score)
    except (TypeError, ValueError):
        raise ValueError("dependency_score must be a number")

    if not 0 <= dependency_score <= 100:
        raise ValueError(
            "dependency_score must be between 0 and 100"
        )

    if risk_level not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
        raise ValueError("Invalid risk level")

    rule = ROOT_CAUSE_RULES[incident_type]

    if dependency_score >= 75:
        confidence = "MEDIUM"
    elif dependency_score >= 40:
        confidence = "LOW"
    else:
        confidence = "LOW"

    explanation = (
        f"The incident type suggests {rule['cause']}. "
        f"Dependency impact is {dependency_score:.2f}/100. "
        "The listed reasons are hypotheses and require "
        "AWS metrics and logs for confirmation."
    )

    return RootCauseResult(
        incident_type=incident_type,
        probable_root_cause=rule["cause"],
        possible_reasons=rule["possible_reasons"],
        recommended_checks=rule["checks"],
        dependency_impact=dependency_score,
        risk_level=risk_level,
        confidence=confidence,
        explanation=explanation,
    )


if __name__ == "__main__":
    import json

    result = analyze_root_cause(
        incident_type="HIGH_CPU",
        dependency_score=80,
        risk_level="CRITICAL",
    )

    print(json.dumps(result.to_dict(), indent=4))
