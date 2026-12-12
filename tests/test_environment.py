import unittest
from simulation.environment import Environment


class TestEnvironment(unittest.TestCase):

    def setUp(self):
        self.environment = Environment(5, 5)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(4, 4)

    def test_reset_restores_default_environment(self):
        #Reset should clear custom positions and obstacles.
        self.environment.set_start_position(1, 1)
        self.environment.set_end_position(3, 3)
        self.environment.set_obstacle(2, 2)

        self.environment.reset()

        self.assertEqual(self.environment.robot_start_position, (0, 0))
        self.assertEqual(self.environment.robot_end_position, (4, 4))
        self.assertFalse(self.environment.get_cell(2, 2).is_obstacle)

    def test_cannot_place_obstacle_on_start(self):
        #The robot's starting position must remain accessible.
        with self.assertRaises(ValueError):
            self.environment.set_obstacle(0, 0)

    def test_cannot_place_obstacle_on_goal(self):
        #The destination must remain accessible.
        with self.assertRaises(ValueError):
            self.environment.set_obstacle(4, 4)

    def test_cannot_set_start_on_obstacle(self):
        #A robot cannot start inside an obstacle.
        self.environment.set_obstacle(2, 2)

        with self.assertRaises(ValueError):
            self.environment.set_start_position(2, 2)

    def test_rejects_invalid_movement_cost(self):
        #Movement costs must be positive integers.
        invalid_costs = [0, -1, 1.5, True]

        for cost in invalid_costs:
            with self.subTest(cost=cost):
                with self.assertRaises(ValueError):
                    self.environment.set_movement_cost(2, 2, cost)

    def test_random_obstacles_preserve_start_and_goal(self):
        #Random obstacle generation must protect endpoints.
        obstacles = self.environment.generate_random_obstacles(
            density=1.0
        )

        self.assertNotIn((0, 0), obstacles)
        self.assertNotIn((4, 4), obstacles)

        self.assertFalse(
            self.environment.get_cell(0, 0).is_obstacle
        )
        self.assertFalse(
            self.environment.get_cell(4, 4).is_obstacle
        )


if __name__ == "__main__":
    unittest.main()
