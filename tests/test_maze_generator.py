import unittest
from simulation.environment import Environment
from algorithms.maze_generator import MazeGenerator


class TestMazeGenerator(unittest.TestCase):

    def setUp(self):
        self.environment = Environment(10, 10)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(9, 9)

        self.maze_generator = MazeGenerator()

    def test_generates_obstacles(self):
        #Maze generation should create walls.
        obstacles = self.maze_generator.generate(
            self.environment
        )

        self.assertGreater(len(obstacles), 0)

        for row, col in obstacles:
            self.assertTrue(
                self.environment.get_cell(row, col).is_obstacle
            )

    def test_preserves_start_and_goal(self):
        #Start and goal must remain accessible.
        self.maze_generator.generate(self.environment)

        start = self.environment.robot_start_position
        goal = self.environment.robot_end_position

        self.assertFalse(
            self.environment.get_cell(*start).is_obstacle
        )

        self.assertFalse(
            self.environment.get_cell(*goal).is_obstacle
        )

    def test_clears_previous_obstacles(self):
        #Previously placed obstacles should be removed.
        self.environment.set_obstacle(1, 1)

        self.maze_generator.generate(self.environment)

        # (1, 1) is not a logical room or carved passage
        # in the generated maze, so it should become a wall.
        self.assertTrue(
            self.environment.get_cell(1, 1).is_obstacle
        )

    def test_requires_start_and_goal(self):
        #Maze generation requires configured endpoints.
        environment = Environment(10, 10)

        with self.assertRaises(ValueError):
            self.maze_generator.generate(environment)


if __name__ == "__main__":
    unittest.main()
