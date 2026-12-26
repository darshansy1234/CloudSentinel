
"""
CloudSentinel - Unified Incident Analyzer

Integrates:
1. Dependency Analysis Engine
2. Risk Scoring Engine
3. Root Cause Analysis Engine

Produces one unified incident analysis report.
"""

from dataclasses import dataclass, asdict
from typing import Any

from src.engine.dependency_engine import analyze_dependencies
from src.engine.risk_engine import calculate_risk
from src.engine.root_cause_engine import analyze_root_cause


@dataclass
class IncidentAnalysis:
    incident_id: str
    incident_type: str
    resource_id: str
    severity: str
    dependency_analysis: dict[str, Any]
    risk_analysis: dict[str, Any]
    root_cause_analysis: dict[str, Any]
    overall_status: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def analyze_incident(incident: dict[str, Any]) -> IncidentAnalysis:

    if not isinstance(incident, dict):
        raise ValueError("Incident must be a dictionary")

    incident_type = str(
        incident.get("incident_type", "")
    ).upper().strip()

    resource_id = str(
        incident.get("resource_id", "")
    ).strip()

    severity = str(
        incident.get("severity", "")
    ).upper().strip()

    if not incident_type:
        raise ValueError("incident_type is required")

    if not resource_id:
        raise ValueError("resource_id is required")

    if severity not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
        raise ValueError("Invalid incident severity")

    # Map the incoming AWS resource identifier to
    # a resource type understood by the dependency graph.
    resource_type = str(
        incident.get("resource_type", "EC2")
    ).upper().strip()

    dependency = analyze_dependencies(resource_type)

    # Optional signals are illustrative inputs.
    # They must be calibrated using real monitoring data
    # before being treated as predictive measurements.
    alert_frequency = incident.get("alert_frequency", 50)
    historical_failure = incident.get("historical_failure", 30)

    risk = calculate_risk(
        severity=severity,
        dependency_impact=dependency.dependency_score,
        alert_frequency=alert_frequency,
        historical_failure=historical_failure,
    )

    root_cause = analyze_root_cause(
        incident_type=incident_type,
        dependency_score=dependency.dependency_score,
        risk_level=risk.risk_level,
    )

    incident_id = str(
        incident.get("incident_id", "LOCAL-SIMULATION")
    )

    return IncidentAnalysis(
        incident_id=incident_id,
        incident_type=incident_type,
        resource_id=resource_id,
        severity=severity,
        dependency_analysis=dependency.to_dict(),
        risk_analysis=risk.to_dict(),
        root_cause_analysis=root_cause.to_dict(),
        overall_status="ANALYZED",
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

    result = analyze_incident(sample_incident)

    print(json.dumps(result.to_dict(), indent=4))
