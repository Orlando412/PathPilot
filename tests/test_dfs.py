import unittest
from simulation.environment import Environment
from algorithms.depth_first_search import DFS


class TestDFS(unittest.TestCase):
    def setUp(self):
        self.environment = Environment(10, 10)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(9, 9)
        self.dfs = DFS()

    def test_empty_grid(self):
        result = self.dfs.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (9, 9))

    def test_grid_with_obstacles(self):
        self.environment.set_obstacle(1, 0)
        self.environment.set_obstacle(0, 1)

        result = self.dfs.search(self.environment)

        self.assertFalse(result.found)

    def test_result_contains_metrics(self):
        result = self.dfs.search(self.environment)

        self.assertIsInstance(result.nodes_explored, int)
        self.assertGreater(result.nodes_explored, 0)
        self.assertGreater(result.execution_time, 0)

    def test_start_equals_goal(self):
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(0, 0)

        result = self.dfs.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.path, [(0, 0)])

    def test_unreachable_goal(self):
        for col in range(10):
            self.environment.set_obstacle(5, col)

        result = self.dfs.search(self.environment)

        self.assertFalse(result.found)


if __name__ == "__main__":
    unittest.main()