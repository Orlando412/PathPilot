from algorithms.pathfinding_result import PathfindingResult
from analytics.analytics_manager import AnalyticsManager


def test_record_result():
    manager = AnalyticsManager()

    result = PathfindingResult(
        found=True,
        path=[(0, 0), (0, 1), (0, 2)],
        visited=[(0, 0), (0, 1), (0, 2)],
        nodes_explored=3,
        execution_time=0.001,
        total_cost=2
    )

    record = manager.record_result("BFS", result)

    assert record["algorithm"] == "BFS"
    assert record["execution_time"] == 0.001
    assert record["nodes_explored"] == 3
    assert record["path_length"] == 2
    assert record["total_cost"] == 2
    assert record["path_found"] is True


def test_get_algorithm_results():
    manager = AnalyticsManager()

    result = PathfindingResult(found=False)

    manager.record_result("BFS", result)
    manager.record_result("A*", result)

    assert len(manager.get_algorithm_results("BFS")) == 1


def test_clear_results():
    manager = AnalyticsManager()

    result = PathfindingResult(found=False)

    manager.record_result("BFS", result)
    manager.clear_results()

    assert len(manager.get_results()) == 0