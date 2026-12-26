
import pytest

from src.engine.dependency_engine import (
    analyze_dependencies,
    get_downstream_resources,
)


def test_ec2_dependency_analysis():
    result = analyze_dependencies("EC2")

    assert result.root_resource == "EC2"
    assert result.affected_count == 6
    assert result.dependency_score == 100
    assert result.risk_level == "CRITICAL"


def test_dependency_resources_are_sorted():
    result = analyze_dependencies("EC2")

    assert result.affected_resources == sorted(
        result.affected_resources
    )


def test_rds_circular_dependency():
    result = analyze_dependencies("RDS")

    assert "RDS" not in result.affected_resources
    assert "APPLICATION" in result.affected_resources


def test_unknown_resource():
    with pytest.raises(ValueError):
        analyze_dependencies("UNKNOWN")


def test_resource_with_no_dependencies():
    result = analyze_dependencies("EBS")

    assert result.affected_count == 0
    assert result.dependency_score == 0
    assert result.risk_level == "LOW"


def test_custom_dependency_graph():
    graph = {
        "SERVICE_A": ["SERVICE_B"],
        "SERVICE_B": ["SERVICE_C"],
        "SERVICE_C": [],
    }

    affected = get_downstream_resources("SERVICE_A", graph)

    assert affected == ["SERVICE_B", "SERVICE_C"]


def test_dependency_score_is_capped():
    graph = {
        "ROOT": [f"NODE_{i}" for i in range(10)],
        **{f"NODE_{i}": [] for i in range(10)},
    }

    result = analyze_dependencies("ROOT", graph)

    assert result.dependency_score == 100
    assert result.risk_level == "CRITICAL"
