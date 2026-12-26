
"""
CloudSentinel - Human Approval Safety Gate

Controls whether a recommended remediation action
has received explicit human approval.

This module does not execute AWS actions.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any
import uuid


VALID_APPROVAL_STATUSES = {
    "PENDING",
    "APPROVED",
    "REJECTED",
}


@dataclass
class ApprovalResult:
    approval_id: str
    incident_id: str
    action: str
    approval_status: str
    approved_by: str | None
    approved_at: str | None
    execution_allowed: bool
    safety_status: str
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def create_approval_request(
    incident_id: str,
    recommendation: dict[str, Any],
) -> ApprovalResult:

    if not isinstance(recommendation, dict):
        raise ValueError("recommendation must be a dictionary")

    incident_id = str(incident_id).strip()

    if not incident_id:
        raise ValueError("incident_id is required")

    action = str(
        recommendation.get("action", "")
    ).strip()

    if not action:
        raise ValueError("recommendation action is required")

    action_type = str(
        recommendation.get("action_type", "")
    ).strip().upper()

    if action_type not in {"READ_ONLY", "REMEDIATION"}:
        raise ValueError("Invalid action_type")

    requires_approval = recommendation.get("requires_approval")

    if not isinstance(requires_approval, bool):
        raise ValueError("requires_approval must be boolean")

    if action_type == "REMEDIATION" and not requires_approval:
        raise ValueError(
            "Remediation actions must require human approval"
        )

    if action_type == "READ_ONLY" and requires_approval:
        raise ValueError(
            "Read-only actions cannot use remediation approval"
        )

    if not requires_approval:
        return ApprovalResult(
            approval_id=str(uuid.uuid4()),
            incident_id=incident_id,
            action=action,
            approval_status="NOT_REQUIRED",
            approved_by=None,
            approved_at=None,
            execution_allowed=False,
            safety_status="READ_ONLY_NOT_EXECUTED",
            explanation=(
                "Approval is not required for this read-only action. "
                "This module does not execute actions."
            ),
        )

    return ApprovalResult(
        approval_id=str(uuid.uuid4()),
        incident_id=incident_id,
        action=action,
        approval_status="PENDING",
        approved_by=None,
        approved_at=None,
        execution_allowed=False,
        safety_status="APPROVAL_PENDING",
        explanation=(
            "Human approval is pending. "
            "No AWS action has been executed."
        ),
    )


def record_approval_decision(
    approval: ApprovalResult,
    decision: str,
    approved_by: str,
) -> ApprovalResult:

    if not isinstance(approval, ApprovalResult):
        raise ValueError("approval must be an ApprovalResult")

    decision = str(decision).strip().upper()
    approved_by = str(approved_by).strip()

    if decision not in {"APPROVED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED or REJECTED")

    if not approved_by:
        raise ValueError("approved_by is required")

    if approval.approval_status != "PENDING":
        raise ValueError("Approval request is not pending")

    approval.approval_status = decision
    approval.approved_by = approved_by
    approval.approved_at = datetime.now(
        timezone.utc
    ).isoformat()

    # Approval is recorded, but execution remains disabled.
    approval.execution_allowed = False

    if decision == "APPROVED":
        approval.safety_status = "APPROVED_EXECUTION_NOT_ENABLED"
        approval.explanation = (
            "Human approval recorded successfully. "
            "AWS execution remains disabled until a separate "
            "execution safety controller is implemented."
        )
    else:
        approval.safety_status = "REJECTED"
        approval.explanation = (
            "Human approval was rejected. "
            "No AWS action was executed."
        )

    return approval


if __name__ == "__main__":
    import json

    sample_recommendation = {
        "action": "evaluate_auto_scaling_capacity",
        "action_type": "REMEDIATION",
        "requires_approval": True,
    }

    request = create_approval_request(
        incident_id="INC-CLOUDSENTINEL-001",
        recommendation=sample_recommendation,
    )

    print("PENDING APPROVAL:")
    print(json.dumps(request.to_dict(), indent=4))

    approved = record_approval_decision(
        approval=request,
        decision="APPROVED",
        approved_by="demo-operator",
    )

    print("\nAFTER APPROVAL:")
    print(json.dumps(approved.to_dict(), indent=4))
