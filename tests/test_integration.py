import unittest
from simulation.environment import Environment
from algorithms.maze_generator import MazeGenerator
from algorithms.breadth_first_search import BFS
from algorithms.a_star import AStar
from algorithms.dijkstra import Dijkstra

class TestPathPilotIntegration(unittest.TestCase):

    def test_bfs_can_navigate_generated_maze(self):
        #Configure the simulation.
        environment = Environment(10, 10)
        environment.set_start_position(0, 0)
        environment.set_end_position(9, 9)

        #Generate a maze.
        maze_generator = MazeGenerator()
        maze_generator.generate(environment)

        #Execute BFS against the generated maze.
        bfs = BFS()
        result = bfs.search(environment)

        #Verify successful navigation.
        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (9, 9))

        #Ensure the route doesn't cross obstacles.
        for row, col in result.path:
            self.assertFalse(
                environment.get_cell(row, col).is_obstacle
            )

    def test_a_star_can_navigate_generated_maze(self):
        # Configure the simulation.
        environment = Environment(10, 10)
        environment.set_start_position(0, 0)
        environment.set_end_position(9, 9)

        # Generate a maze.
        maze_generator = MazeGenerator()
        maze_generator.generate(environment)

        # Execute A* against the generated maze.
        a_star = AStar()
        result = a_star.search(environment)

        # Verify successful navigation.
        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (9, 9))

        # Ensure the route doesn't cross obstacles.
        for row, col in result.path:
            self.assertFalse(
                environment.get_cell(row, col).is_obstacle
            )

    def test_dijkstra_can_navigate_generated_maze(self):
        # Configure the simulation.
        environment = Environment(10, 10)
        environment.set_start_position(0, 0)
        environment.set_end_position(9, 9)

        # Generate a maze.
        maze_generator = MazeGenerator()
        maze_generator.generate(environment)

        # Execute Dijkstra against the generated maze.
        dijkstra = Dijkstra()
        result = dijkstra.search(environment)

        # Verify successful navigation.
        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0))
        self.assertEqual(result.path[-1], (9, 9))

        # Ensure the route doesn't cross obstacles.
        for row, col in result.path:
            self.assertFalse(
                environment.get_cell(row, col).is_obstacle
            )

if __name__ == "__main__":
    unittest.main()
