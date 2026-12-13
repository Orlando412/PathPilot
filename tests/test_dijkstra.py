import unittest
from simulation.environment import Environment
from algorithms.dijkstra import Dijkstra


class TestDijkstra(unittest.TestCase):
    def setUp(self):
        self.environment = Environment(5, 5)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(4, 4)
        self.dijkstra = Dijkstra()
        
    def test_empty_grid(self):
        #Dijkstra finds the lowest-cost path on an empty grid.
        
        result = self.dijkstra.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.total_cost, 8)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (4, 4))

    def test_lower_cost_route_over_shorter_route(self):
        #Dijkstra chooses a longer route when it has a lower cost.
        environment = Environment(2, 5)
        environment.set_start_position(0, 0)
        environment.set_end_position(0, 4)

        #Make the direct route expensive.
        environment.set_movement_cost(0, 1, 10)
        environment.set_movement_cost(0, 2, 10)
        environment.set_movement_cost(0, 3, 10)

        result = self.dijkstra.search(environment)

        self.assertTrue(result.found)

        #The direct route takes 4 steps but costs 31.
        #The alternative route takes 6 steps but costs 6.
        self.assertEqual(result.total_cost, 6)
        self.assertGreater(len(result.path) - 1, 4)

        #Verify Dijkstra avoids the expensive cells.
        self.assertNotIn((0, 1), result.path)
        self.assertNotIn((0, 2), result.path)
        self.assertNotIn((0, 3), result.path)

    def test_start_equals_goal(self):
        #Path cost should be zero when start equals goal.

        self.environment.set_end_position(0, 0)

        result = self.dijkstra.search(self.environment)

        self.assertTrue(result.found)
        self.assertEqual(result.total_cost, 0)
        self.assertEqual(result.path, [(0, 0)])

    def test_unreachable_goal(self):
        #Dijkstra should report failure when the goal is blocked.

        self.environment.set_obstacle(3, 4)
        self.environment.set_obstacle(4, 3)

        result = self.dijkstra.search(self.environment)

        self.assertFalse(result.found)
        self.assertEqual(result.path, [])
        self.assertIsNone(result.total_cost)

    def test_result_contains_metrics(self):
        #Dijkstra should return execution and exploration metrics.

        result = self.dijkstra.search(self.environment)

        self.assertIsInstance(result.nodes_explored, int)
        self.assertGreater(result.nodes_explored, 0)
        self.assertGreater(result.execution_time, 0)
        self.assertIsNotNone(result.total_cost)


if __name__ == "__main__":
    unittest.main()