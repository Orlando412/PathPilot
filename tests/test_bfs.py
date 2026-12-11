import unittest
from simulation.environment import Environment
from algorithms.breadth_first_search import BFS


class TestBFS(unittest.TestCase):

    def setUp(self):
        self.environment = Environment(10, 10)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(9, 9)

        self.bfs = BFS()

    def test_empty_grid(self):
        #"""BFS should find the shortest path on an empty grid."""
        result = self.bfs.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (9, 9))

        # Manhattan shortest path: 18 moves + starting cell
        self.assertEqual(len(result.path), 19)

    def test_grid_with_obstacles(self):
        #"""BFS should find a path around obstacles."""

        # Create a vertical obstacle wall with an opening
        for row in range(9):
            self.environment.set_obstacle(row, 5)

        result = self.bfs.search(self.environment)

        self.assertTrue(result.found)

        # Verify that the path avoids obstacles
        for row, col in result.path:
            cell = self.environment.get_cell(row, col)
            self.assertFalse(cell.is_obstacle)

    def test_unreachable_goal(self):
        #"""BFS should report failure when no path exists."""

        # Block the entire second row
        for col in range(10):
            self.environment.set_obstacle(1, col)

        result = self.bfs.search(self.environment)

        self.assertFalse(result.found)
        self.assertEqual(result.path, [])

    def test_start_equals_goal(self):
        #"""BFS should handle identical start and goal positions."""

        self.environment.set_start_position(5, 5)
        self.environment.set_end_position(5, 5)

        result = self.bfs.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.path, [(5, 5)])
        self.assertEqual(result.nodes_explored, 1)

    def test_result_contains_metrics(self):
        #"""BFS should return search metrics."""

        result = self.bfs.search(self.environment)

        self.assertGreater(result.nodes_explored, 0)
        self.assertGreater(result.execution_time, 0)
        self.assertGreater(len(result.visited), 0)


if __name__ == "__main__":
    unittest.main()
