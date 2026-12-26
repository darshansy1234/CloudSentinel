
"""
CloudSentinel - Intelligent Risk Scoring Engine

Calculates an explainable incident risk score
using severity, dependency impact, alert frequency
and historical failure indicators.
"""

from dataclasses import dataclass, asdict
from typing import Any


@dataclass
class RiskResult:
    risk_score: float
    risk_level: str
    severity_score: float
    dependency_score: float
    alert_score: float
    historical_score: float
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


SEVERITY_SCORES = {
    "LOW": 20,
    "MEDIUM": 45,
    "HIGH": 75,
    "CRITICAL": 100,
}


def classify_risk(score: float) -> str:
    if score >= 75:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def validate_score(value: float, field: str) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a number")

    if not 0 <= score <= 100:
        raise ValueError(f"{field} must be between 0 and 100")

    return score


def calculate_risk(
    severity: str,
    dependency_impact: float,
    alert_frequency: float,
    historical_failure: float,
) -> RiskResult:

    severity = str(severity).upper().strip()

    if severity not in SEVERITY_SCORES:
        raise ValueError(
            "Severity must be LOW, MEDIUM, HIGH or CRITICAL"
        )

    dependency = validate_score(
        dependency_impact, "dependency_impact"
    )

    alerts = validate_score(
        alert_frequency, "alert_frequency"
    )

    history = validate_score(
        historical_failure, "historical_failure"
    )

    severity_score = SEVERITY_SCORES[severity]

    risk_score = (
        0.35 * severity_score
        + 0.25 * dependency
        + 0.25 * alerts
        + 0.15 * history
    )

    risk_score = round(risk_score, 2)

    risk_level = classify_risk(risk_score)

    explanation = (
        f"{severity} severity contributes "
        f"{0.35 * severity_score:.2f} points; "
        f"dependency impact contributes "
        f"{0.25 * dependency:.2f} points; "
        f"alert frequency contributes "
        f"{0.25 * alerts:.2f} points; "
        f"historical failure contributes "
        f"{0.15 * history:.2f} points."
    )

    return RiskResult(
        risk_score=risk_score,
        risk_level=risk_level,
        severity_score=severity_score,
        dependency_score=dependency,
        alert_score=alerts,
        historical_score=history,
        explanation=explanation,
    )


if __name__ == "__main__":
    result = calculate_risk(
        severity="HIGH",
        dependency_impact=80,
        alert_frequency=60,
        historical_failure=40,
    )

    import json

    print(json.dumps(result.to_dict(), indent=4))
