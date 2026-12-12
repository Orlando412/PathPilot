import unittest

from simulation.environment import Environment
from algorithms.a_star import AStar
from algorithms.dijkstra import Dijkstra


class TestAStar(unittest.TestCase):
    def setUp(self):
        self.environment = Environment(5, 5)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(4, 4)
        self.a_star = AStar()
        self.dijkstra = Dijkstra()

    def test_empty_grid(self):
        #A* finds the optimal path on an empty grid.
        result = self.a_star.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.total_cost, 8)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (4, 4))

    def test_grid_with_obstacles(self):
        #A* navigates around obstacles.
        self.environment.set_obstacle(1, 0)
        self.environment.set_obstacle(1, 1)
        self.environment.set_obstacle(1, 2)

        result = self.a_star.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (4, 4))

        for position in result.path:
            cell = self.environment.get_cell(*position)
            self.assertFalse(cell.is_obstacle)

    def test_start_equals_goal(self):
        #A* returns a zero-cost path when start equals goal.
        self.environment.set_end_position(0, 0)

        result = self.a_star.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.total_cost, 0)
        self.assertEqual(result.path, [(0, 0)])

    def test_unreachable_goal(self):
        #A* reports failure when the goal is unreachable.
        self.environment.set_obstacle(3, 4)
        self.environment.set_obstacle(4, 3)

        result = self.a_star.search(self.environment)

        self.assertFalse(result.found)
        self.assertEqual(result.path, [])
        self.assertIsNone(result.total_cost)

    def test_weighted_route(self):
        #A* finds the lowest-cost route instead of the shortest route.
        environment = Environment(2, 5)
        environment.set_start_position(0, 0)
        environment.set_end_position(0, 4)
        environment.set_movement_cost(0, 1, 10)
        environment.set_movement_cost(0, 2, 10)
        environment.set_movement_cost(0, 3, 10)

        a_star_result = self.a_star.search(environment)
        dijkstra_result = self.dijkstra.search(environment)

        self.assertTrue(a_star_result.found)
        self.assertEqual(a_star_result.total_cost, 6)
        self.assertEqual( a_star_result.total_cost, dijkstra_result.total_cost)
        self.assertGreater(len(a_star_result.path) - 1, 4)


if __name__ == "__main__":
    unittest.main()