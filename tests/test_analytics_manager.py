from algorithms.pathfinding_result import PathfindingResult
from analytics.analytics_manager import AnalyticsManager
from simulation.environment import Environment


def create_environment():
    environment = Environment(10, 10)
    environment.set_start_position(0, 0)
    environment.set_end_position(9, 9)
    return environment


def test_record_result():
    manager = AnalyticsManager()
    environment = create_environment()

    result = PathfindingResult(
        found=True,
        path=[(0, 0), (0, 1), (0, 2)],
        visited=[(0, 0), (0, 1), (0, 2)],
        nodes_explored=3,
        execution_time=0.001,
        total_cost=2
    )

    record = manager.record_result("BFS", result, environment)

    assert record["algorithm"] == "BFS"
    assert record["execution_time"] == 0.001
    assert record["nodes_explored"] == 3
    assert record["path_length"] == 2
    assert record["total_cost"] == 2
    assert record["path_found"] is True


def test_get_algorithm_results():
    manager = AnalyticsManager()
    environment = create_environment()

    result = PathfindingResult(found=False)

    manager.record_result("BFS", result, environment)
    manager.record_result("A*", result, environment)

    assert len(manager.get_algorithm_results("BFS")) == 1


def test_clear_results():
    manager = AnalyticsManager()
    environment = create_environment()

    result = PathfindingResult(found=False)

    manager.record_result("BFS", result, environment)
    manager.clear_results()

    assert len(manager.get_results()) == 0
    assert len(manager.get_current_comparison()) == 0


def test_current_comparison():
    manager = AnalyticsManager()
    environment = create_environment()

    bfs_result = PathfindingResult(found=True)
    dfs_result = PathfindingResult(found=True)

    manager.record_result("BFS", bfs_result, environment)
    manager.record_result("DFS", dfs_result, environment)

    comparison = manager.get_current_comparison()

    assert len(comparison) == 2
    assert comparison[0]["algorithm"] == "BFS"
    assert comparison[1]["algorithm"] == "DFS"


def test_environment_change_resets_comparison():
    manager = AnalyticsManager()
    environment = create_environment()

    result = PathfindingResult(found=True)

    manager.record_result("BFS", result, environment)

    # Change environment
    environment.set_obstacle(2, 2)

    manager.record_result("DFS", result, environment)

    # Historical records remain
    assert len(manager.get_results()) == 2

    # Current comparison starts fresh
    comparison = manager.get_current_comparison()

    assert len(comparison) == 1
    assert comparison[0]["algorithm"] == "DFS"

def test_get_saved_results_by_environment(tmp_path):
    manager = AnalyticsManager( str(tmp_path / "test_analytics.db"))
    
    environment = create_environment()

    result = PathfindingResult(
        found=True,
        path=[(0, 0), (0, 1), (0, 2)],
        visited=[(0, 0), (0, 1), (0, 2)],
        nodes_explored=3,
        execution_time=0.001,
        total_cost=2
    )

    manager.record_result("Dijkstra", result, environment)

    saved_results = manager.get_saved_results_by_environment(environment)
    

    assert len(saved_results) == 1
    assert saved_results[0]["algorithm"] == "Dijkstra"
    assert saved_results[0]["path_found"] is True


def test_saved_results_exclude_other_environments(tmp_path):
    manager = AnalyticsManager(str(tmp_path / "test_analytics.db"))
    
    environment = create_environment()
    result = PathfindingResult(found=True)

    manager.record_result("Dijkstra", result, environment)

    different_environment = create_environment()
    different_environment.set_obstacle(5, 5)

    saved_results = manager.get_saved_results_by_environment(different_environment)

    assert len(saved_results) == 0

def test_saved_results_by_algorithm_and_environment(tmp_path):
    manager = AnalyticsManager(str(tmp_path / "test_analytics.db"))

    environment = create_environment()
    result = PathfindingResult(found=True)

    # Save two algorithms in the same environment
    manager.record_result("Dijkstra", result, environment)
    manager.record_result("BFS", result, environment)

    # Save Dijkstra in a different environment
    different_environment = create_environment()
    different_environment.set_obstacle(5, 5)

    manager.record_result(
        "Dijkstra", result, different_environment)

    # Retrieve only Dijkstra results from the original environment
    saved_results = (manager.get_saved_results_by_algorithm_and_environment("Dijkstra", environment))

    assert len(saved_results) == 1
    assert saved_results[0]["algorithm"] == "Dijkstra"