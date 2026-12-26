
import pytest

from src.engine.root_cause_engine import analyze_root_cause


def test_high_cpu_root_cause():
    result = analyze_root_cause("HIGH_CPU", 80, "CRITICAL")

    assert result.incident_type == "HIGH_CPU"
    assert result.probable_root_cause == "High compute utilization"
    assert result.dependency_impact == 80
    assert result.risk_level == "CRITICAL"


def test_high_memory_root_cause():
    result = analyze_root_cause("HIGH_MEMORY", 50, "HIGH")

    assert result.probable_root_cause == "High memory utilization"
    assert len(result.possible_reasons) > 0


def test_instance_unreachable_root_cause():
    result = analyze_root_cause(
        "INSTANCE_UNREACHABLE", 20, "LOW"
    )

    assert result.probable_root_cause == (
        "EC2 instance connectivity failure"
    )


def test_database_connection_root_cause():
    result = analyze_root_cause(
        "DATABASE_CONNECTION", 60, "HIGH"
    )

    assert result.probable_root_cause == (
        "Database connectivity failure"
    )


def test_s3_access_denied_root_cause():
    result = analyze_root_cause(
        "S3_ACCESS_DENIED", 40, "MEDIUM"
    )

    assert result.probable_root_cause == (
        "S3 authorization failure"
    )


def test_unknown_incident_type():
    with pytest.raises(ValueError):
        analyze_root_cause("UNKNOWN_EVENT", 50, "HIGH")


def test_invalid_dependency_score():
    with pytest.raises(ValueError):
        analyze_root_cause("HIGH_CPU", 150, "HIGH")


def test_invalid_risk_level():
    with pytest.raises(ValueError):
        analyze_root_cause("HIGH_CPU", 50, "UNKNOWN")


def test_invalid_dependency_type():
    with pytest.raises(ValueError):
        analyze_root_cause("HIGH_CPU", "invalid", "HIGH")
