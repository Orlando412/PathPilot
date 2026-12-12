from dataclasses import dataclass, field

@dataclass
class PathfindingResult:
    found: bool
    path: list = field(default_factory=list)
    visited: list = field(default_factory=list)
    nodes_explored: int = 0
    execution_time: float = 0.0
    total_cost: int | None = None