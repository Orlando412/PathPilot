from dataclasses import dataclass, field

@dataclass
class PathfindingResult:
    found: bool
    path: list = field(default_factory=list)
    visited: list = field(default_factory=list)
    nodes_explored: int = 0
    execution_time: float = 0.0
    total_cost: int | None = None

    @property
    def path_length(self):
        if not self.found:
            return 0

        return max(0, len(self.path) - 1)
