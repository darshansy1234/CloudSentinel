
import pytest

from src.engine.risk_engine import (
    calculate_risk,
    classify_risk,
)


def test_high_risk_calculation():
    result = calculate_risk(
        severity="HIGH",
        dependency_impact=80,
        alert_frequency=60,
        historical_failure=40,
    )

    assert result.risk_score == 67.25
    assert result.risk_level == "HIGH"


def test_critical_risk():
    result = calculate_risk(
        severity="CRITICAL",
        dependency_impact=100,
        alert_frequency=100,
        historical_failure=100,
    )

    assert result.risk_score == 100
    assert result.risk_level == "CRITICAL"


def test_low_risk():
    result = calculate_risk(
        severity="LOW",
        dependency_impact=0,
        alert_frequency=0,
        historical_failure=0,
    )

    assert result.risk_score == 7
    assert result.risk_level == "LOW"


def test_invalid_severity():
    with pytest.raises(ValueError):
        calculate_risk(
            severity="UNKNOWN",
            dependency_impact=50,
            alert_frequency=50,
            historical_failure=50,
        )


def test_invalid_dependency_score():
    with pytest.raises(ValueError):
        calculate_risk(
            severity="HIGH",
            dependency_impact=150,
            alert_frequency=50,
            historical_failure=50,
        )


def test_risk_classification_boundaries():
    assert classify_risk(29) == "LOW"
    assert classify_risk(30) == "MEDIUM"
    assert classify_risk(50) == "HIGH"
    assert classify_risk(75) == "CRITICAL"
