import pytest
from analytics.database_manager import DatabaseManager


@pytest.fixture
def database_manager(tmp_path):
    """Create a temporary database for testing."""

    database_path = tmp_path / "test_pathpilot.db"

    return DatabaseManager(str(database_path))


@pytest.fixture
def sample_record():
    """Create a sample simulation result."""

    return {
        "algorithm": "BFS",
        "execution_time": 0.0025,
        "nodes_explored": 25,
        "path_length": 18,
        "total_cost": None,
        "path_found": True
    }


@pytest.fixture
def sample_environment_signature():
    return {
        "grid_size": [10, 10],
        "start": [0, 0],
        "goal": [9, 9],
        "obstacles": [[2, 3], [3, 4]]
    }


def test_database_creation(database_manager):
    """Verify that the database table is created."""

    results = database_manager.get_all_results()

    assert results == []


def test_save_result(database_manager, sample_record,
                     sample_environment_signature):
    """Verify that a simulation result can be saved."""

    record_id = database_manager.save_result(
        sample_record,
        sample_environment_signature
    )

    assert record_id == 1


def test_get_all_results(database_manager, sample_record,
                         sample_environment_signature):
    """Verify that saved results can be retrieved."""

    database_manager.save_result(
        sample_record,
        sample_environment_signature
    )

    results = database_manager.get_all_results()

    assert len(results) == 1
    assert results[0]["algorithm"] == "BFS"
    assert results[0]["execution_time"] == 0.0025
    assert results[0]["nodes_explored"] == 25
    assert results[0]["path_length"] == 18


def test_environment_signature_retrieval(
    database_manager,
    sample_record,
    sample_environment_signature
):
    """Verify that JSON signatures are restored correctly."""

    database_manager.save_result(
        sample_record,
        sample_environment_signature
    )

    results = database_manager.get_all_results()

    assert results[0]["environment_signature"] == sample_environment_signature


def test_path_found_boolean(database_manager, sample_record,
                            sample_environment_signature):
    """Verify that path_found is returned as a Boolean."""

    database_manager.save_result(
        sample_record,
        sample_environment_signature
    )

    results = database_manager.get_all_results()

    assert results[0]["path_found"] is True


def test_get_results_by_algorithm(
    database_manager,
    sample_environment_signature
):
    """Verify that results can be filtered by algorithm."""

    bfs_record = {
        "algorithm": "BFS",
        "execution_time": 0.0025,
        "nodes_explored": 25,
        "path_length": 18,
        "total_cost": None,
        "path_found": True
    }

    dijkstra_record = {
        "algorithm": "Dijkstra",
        "execution_time": 0.004,
        "nodes_explored": 30,
        "path_length": 18,
        "total_cost": 22.5,
        "path_found": True
    }

    database_manager.save_result(
        bfs_record, sample_environment_signature
    )

    database_manager.save_result(
        dijkstra_record, sample_environment_signature
    )

    results = database_manager.get_results_by_algorithm("Dijkstra")

    assert len(results) == 1
    assert results[0]["algorithm"] == "Dijkstra"
    assert results[0]["total_cost"] == 22.5


def test_unsuccessful_path(
    database_manager,
    sample_environment_signature
):
    """Verify that unsuccessful simulations can be saved."""

    record = {
        "algorithm": "A*",
        "execution_time": 0.001,
        "nodes_explored": 15,
        "path_length": 0,
        "total_cost": None,
        "path_found": False
    }

    database_manager.save_result(
        record,
        sample_environment_signature
    )

    results = database_manager.get_all_results()

    assert len(results) == 1
    assert results[0]["path_found"] is False
    assert results[0]["total_cost"] is None


def test_clear_results(database_manager, sample_record,
                       sample_environment_signature):
    """Verify that saved simulation records can be cleared."""

    database_manager.save_result(
        sample_record,
        sample_environment_signature
    )

    database_manager.clear_results()

    results = database_manager.get_all_results()

    assert results == []