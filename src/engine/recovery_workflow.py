
"""
CloudSentinel - Recovery Approval Workflow

Connects:
1. Incident Analyzer
2. Recovery Recommendation Engine
3. Human Approval Safety Gate

No AWS remediation action is executed.
"""

from dataclasses import dataclass, asdict
from typing import Any

from src.engine.incident_analyzer import analyze_incident
from src.engine.recovery_engine import recommend_recovery
from src.engine.approval_engine import create_approval_request


@dataclass
class RecoveryWorkflowResult:
    incident_id: str
    incident_analysis: dict[str, Any]
    recovery_recommendations: dict[str, Any]
    approval_requests: list[dict[str, Any]]
    workflow_status: str
    execution_allowed: bool
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def run_recovery_workflow(
    incident: dict[str, Any],
) -> RecoveryWorkflowResult:

    if not isinstance(incident, dict):
        raise ValueError("incident must be a dictionary")

    # Stage 1: Analyze the incident.
    analysis = analyze_incident(incident)
    analysis_data = analysis.to_dict()

    # Stage 2: Generate recovery recommendations.
    recovery = recommend_recovery(
        incident=incident,
        analysis=analysis_data,
    )
    recovery_data = recovery.to_dict()

    # Stage 3: Create approval requests.
    approval_requests = []

    for recommendation in recovery.recommendations:
        approval = create_approval_request(
            incident_id=analysis.incident_id,
            recommendation=recommendation,
        )

        approval_requests.append(approval.to_dict())

    return RecoveryWorkflowResult(
        incident_id=analysis.incident_id,
        incident_analysis=analysis_data,
        recovery_recommendations=recovery_data,
        approval_requests=approval_requests,
        workflow_status="AWAITING_HUMAN_REVIEW",
        execution_allowed=False,
        explanation=(
            "Incident analysis and recovery recommendations completed. "
            "Approval requests have been created. "
            "No AWS remediation action was executed."
        ),
    )


if __name__ == "__main__":
    import json

    sample_incident = {
        "incident_id": "INC-CLOUDSENTINEL-001",
        "incident_type": "HIGH_CPU",
        "resource_id": "i-cloudsentinel-test001",
        "resource_type": "EC2",
        "severity": "HIGH",
        "alert_frequency": 60,
        "historical_failure": 40,
    }

    result = run_recovery_workflow(sample_incident)

    print(json.dumps(result.to_dict(), indent=4))
