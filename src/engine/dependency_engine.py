
"""
CloudSentinel - Dependency Analysis Engine

Analyzes simulated resource dependencies and estimates
potential failure propagation impact.
"""

from dataclasses import dataclass, asdict
from typing import Any


DEPENDENCY_GRAPH = {
    "EC2": ["APPLICATION", "EBS", "CLOUDWATCH"],
    "APPLICATION": ["API_GATEWAY", "RDS"],
    "API_GATEWAY": ["END_USERS"],
    "RDS": ["APPLICATION"],
    "EBS": [],
    "CLOUDWATCH": [],
    "S3": ["APPLICATION", "CLOUDTRAIL"],
    "LAMBDA": ["API_GATEWAY", "DYNAMODB", "CLOUDWATCH"],
    "DYNAMODB": ["APPLICATION"],
    "CLOUDTRAIL": [],
    "SQS": ["LAMBDA"],
    "SNS": ["OPERATIONS_TEAM"],
    "END_USERS": [],
    "OPERATIONS_TEAM": [],
}


@dataclass
class DependencyResult:
    root_resource: str
    affected_resources: list[str]
    affected_count: int
    dependency_score: float
    risk_level: str
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def get_downstream_resources(
    resource: str,
    graph: dict[str, list[str]] | None = None,
) -> list[str]:

    graph = DEPENDENCY_GRAPH if graph is None else graph
    resource = resource.upper().strip()

    if resource not in graph:
        raise ValueError(f"Unknown resource type: {resource}")

    visited = set()
    queue = list(graph[resource])

    while queue:
        current = queue.pop(0)

        # Prevent circular dependencies from adding the root.
        if current == resource or current in visited:
            continue

        visited.add(current)

        for dependent in graph.get(current, []):
            if dependent not in visited:
                queue.append(dependent)

    return sorted(visited)


def analyze_dependencies(
    resource: str,
    graph: dict[str, list[str]] | None = None,
) -> DependencyResult:

    graph = DEPENDENCY_GRAPH if graph is None else graph
    resource = resource.upper().strip()

    affected = get_downstream_resources(resource, graph)

    # Illustrative simulation score, not measured AWS telemetry.
    score = min(len(affected) * 20, 100)

    if score >= 75:
        risk = "CRITICAL"
    elif score >= 50:
        risk = "HIGH"
    elif score >= 30:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    explanation = (
        f"Failure of {resource} may affect "
        f"{len(affected)} downstream resources: "
        f"{', '.join(affected) if affected else 'None'}."
    )

    return DependencyResult(
        root_resource=resource,
        affected_resources=affected,
        affected_count=len(affected),
        dependency_score=float(score),
        risk_level=risk,
        explanation=explanation,
    )


if __name__ == "__main__":
    import json

    result = analyze_dependencies("EC2")
    print(json.dumps(result.to_dict(), indent=4))
