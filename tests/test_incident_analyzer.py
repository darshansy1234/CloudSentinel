
import pytest

from src.engine.incident_analyzer import analyze_incident


def sample_incident():
    return {
        "incident_id": "INC-TEST-001",
        "incident_type": "HIGH_CPU",
        "resource_id": "i-test001",
        "resource_type": "EC2",
        "severity": "HIGH",
        "alert_frequency": 60,
        "historical_failure": 40,
    }


def test_complete_incident_analysis():
    result = analyze_incident(sample_incident())

    assert result.overall_status == "ANALYZED"
    assert result.incident_id == "INC-TEST-001"
    assert result.dependency_analysis["affected_count"] == 6
    assert result.risk_analysis["risk_level"] == "HIGH"
    assert result.root_cause_analysis[
        "probable_root_cause"
    ] == "High compute utilization"


def test_incident_analysis_has_all_engines():
    result = analyze_incident(sample_incident())

    assert "dependency_analysis" in result.to_dict()
    assert "risk_analysis" in result.to_dict()
    assert "root_cause_analysis" in result.to_dict()


def test_missing_incident_type():
    incident = sample_incident()
    incident["incident_type"] = ""

    with pytest.raises(ValueError):
        analyze_incident(incident)


def test_missing_resource_id():
    incident = sample_incident()
    incident["resource_id"] = ""

    with pytest.raises(ValueError):
        analyze_incident(incident)


def test_invalid_severity():
    incident = sample_incident()
    incident["severity"] = "UNKNOWN"

    with pytest.raises(ValueError):
        analyze_incident(incident)


def test_unsupported_incident_type():
    incident = sample_incident()
    incident["incident_type"] = "UNKNOWN_EVENT"

    with pytest.raises(ValueError):
        analyze_incident(incident)


def test_invalid_alert_frequency():
    incident = sample_incident()
    incident["alert_frequency"] = 150

    with pytest.raises(ValueError):
        analyze_incident(incident)


def test_invalid_resource_type():
    incident = sample_incident()
    incident["resource_type"] = "UNKNOWN_RESOURCE"

    with pytest.raises(ValueError):
        analyze_incident(incident)
