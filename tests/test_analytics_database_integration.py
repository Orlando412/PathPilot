from types import SimpleNamespace

import pytest

from analytics.analytics_manager import AnalyticsManager
from simulation.environment import Environment


@pytest.fixture
def analytics_manager(tmp_path):
    """Create AnalyticsManager with a temporary database."""

    database_path = tmp_path / "test_analytics.db"

    return AnalyticsManager(str(database_path))


@pytest.fixture
def environment():
    """Create a standard PathPilot environment."""

    env = Environment(10, 10)
    env.set_start_position(0, 0)
    env.set_end_position(9, 9)

    return env


def create_result(
    execution_time=0.0025,
    nodes_explored=25,
    path_length=18,
    total_cost=None,
    found=True
):
    """Create a simulated pathfinding result."""

    return SimpleNamespace(
        execution_time=execution_time,
        nodes_explored=nodes_explored,
        path_length=path_length,
        total_cost=total_cost,
        found=found
    )


def test_record_result_saves_to_database(
    analytics_manager,
    environment
):
    """Verify that recording a result saves it to SQLite."""

    result = create_result()

    analytics_manager.record_result(
        "BFS",
        result,
        environment
    )

    saved_results = analytics_manager.get_saved_results()

    assert len(saved_results) == 1
    assert saved_results[0]["algorithm"] == "BFS"
    assert saved_results[0]["execution_time"] == 0.0025
    assert saved_results[0]["nodes_explored"] == 25


def test_record_result_updates_memory_and_database(
    analytics_manager,
    environment
):
    """Verify that memory and database both receive the result."""

    result = create_result()

    analytics_manager.record_result(
        "BFS",
        result,
        environment
    )

    assert len(analytics_manager.get_results()) == 1
    assert len(analytics_manager.get_saved_results()) == 1

    assert analytics_manager.get_results()[0]["algorithm"] == "BFS"
    assert analytics_manager.get_saved_results()[0]["algorithm"] == "BFS"


def test_multiple_algorithms_are_saved(
    analytics_manager,
    environment
):
    """Verify that multiple algorithms are persisted."""

    bfs_result = create_result()

    dijkstra_result = create_result(
        execution_time=0.004,
        nodes_explored=30,
        path_length=18,
        total_cost=22.5
    )

    analytics_manager.record_result(
        "BFS",
        bfs_result,
        environment
    )

    analytics_manager.record_result(
        "Dijkstra",
        dijkstra_result,
        environment
    )

    saved_results = analytics_manager.get_saved_results()

    assert len(saved_results) == 2
    assert saved_results[0]["algorithm"] == "BFS"
    assert saved_results[1]["algorithm"] == "Dijkstra"
    assert saved_results[0]["total_cost"] is None
    assert saved_results[1]["total_cost"] == 22.5


def test_saved_results_can_be_filtered_by_algorithm(
    analytics_manager,
    environment
):
    """Verify that historical database results can be filtered."""

    analytics_manager.record_result(
        "BFS",
        create_result(),
        environment
    )

    analytics_manager.record_result(
        "Dijkstra",
        create_result(total_cost=22.5),
        environment
    )

    results = analytics_manager.get_saved_results_by_algorithm(
        "Dijkstra"
    )

    assert len(results) == 1
    assert results[0]["algorithm"] == "Dijkstra"


def test_environment_change_resets_comparison_but_preserves_history(
    analytics_manager,
    environment
):
    """Verify that a new environment resets only the comparison."""

    analytics_manager.record_result(
        "BFS",
        create_result(),
        environment
    )

    assert len(analytics_manager.get_current_comparison()) == 1

    # Change the environment by adding an obstacle
    environment.set_obstacle(2, 3)

    analytics_manager.record_result(
        "Dijkstra",
        create_result(total_cost=22.5),
        environment
    )

    # Previous comparison should be cleared
    assert len(analytics_manager.get_current_comparison()) == 1
    assert analytics_manager.get_current_comparison()[0]["algorithm"] == "Dijkstra"

    # Both simulations should remain in history
    assert len(analytics_manager.get_results()) == 2
    assert len(analytics_manager.get_saved_results()) == 2


def test_clear_results_does_not_delete_database_history(
    analytics_manager,
    environment
):
    """Verify that clearing memory does not erase SQLite records."""

    analytics_manager.record_result(
        "BFS",
        create_result(),
        environment
    )

    analytics_manager.clear_results()

    assert analytics_manager.get_results() == []
    assert analytics_manager.get_current_comparison() == []

    # Database history should remain intact
    assert len(analytics_manager.get_saved_results()) == 1
