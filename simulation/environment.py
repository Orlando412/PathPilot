from simulation.grid_cell import GridCell
import random

class Environment:
    def __init__(self, rows=10, cols=10):
        self.rows = rows
        self.cols = cols

        #simulation grid
        self.grid = self.create_grid()

        #robot position
        self.robot_start_position = None  # Start position of the robot
        self.robot_end_position = None  # End position of the robot

    def create_grid(self):
        return [
            [GridCell(row, col) 
            for col in range(self.cols)]
            for row in range(self.rows)
        ]

    def resize(self, rows, cols):
        #Validate dimensions
        if not isinstance(rows, int) or isinstance(rows, bool):
            raise ValueError("Rows must be an integer.")

        if not isinstance(cols, int) or isinstance(cols, bool):
            raise ValueError("Columns must be an integer.")

        if rows < 2 or cols < 2:
            raise ValueError("Grid dimensions must be at least 2.")

        #Update dimensions
        self.rows = rows
        self.cols = cols

        #Recreate grid
        self.grid = self.create_grid()

        #Reset start and goal positions
        self.robot_start_position = None
        self.robot_end_position = None

        #Restore default positions
        self.set_start_position(0, 0)
        self.set_end_position(rows - 1, cols - 1)
        print(f"Grid resized to {rows} x {cols}")



    def is_valid_position(self, row, col):
        return (0 <= row < self.rows and 0 <= col < self.cols)

    def get_cell(self, row, col):
        if self.is_valid_position(row, col):
            return self.grid[row][col]
        else:
            raise IndexError("Cell is outside of grid.")

    def set_start_position(self, row, col):
        if not self.is_valid_position(row, col):
            raise IndexError("Start position is outside of grid.")

        cell = self.get_cell(row, col)

        if cell.is_obstacle:
            raise ValueError("Cannot set start position on an obstacle.")

        #Clear previous start position
        if self.robot_start_position is not None:
            prev_row, prev_col = self.robot_start_position
            self.get_cell(prev_row, prev_col).is_start = False

        #Set new start position
        cell.set_start()
        self.robot_start_position = (row, col)

    def set_end_position(self, row, col):
        if not self.is_valid_position(row, col):
         raise IndexError("End position is outside of grid.")

        cell = self.get_cell(row, col)

        if cell.is_obstacle:
            raise ValueError("Cannot set goal position on an obstacle.")

        #Clear previous goal position
        if self.robot_end_position is not None:
            prev_row, prev_col = self.robot_end_position
            self.get_cell(prev_row, prev_col).is_end = False

        #Set new goal position
        cell.set_end()
        self.robot_end_position = (row, col)

    def reset(self):
            self.is_visited = False
            #Reset every cell
            for row in self.grid:
                for cell in row:
                    cell.reset()

            #Clear stored positions
            self.robot_start_position = None
            self.robot_end_position = None

            #Restore default positions
            self.set_start_position(0, 0)
            self.set_end_position(
                len(self.grid) - 1,
                len(self.grid[0]) - 1
            )

            print("Environment reset successfully.")

    def set_obstacle(self, row, col, value=True):
        if not self.is_valid_position(row, col):
            raise IndexError("Obstacle position is outside of grid.")

        cell = self.get_cell(row, col)

        if value and (cell.is_start or cell.is_end):
            raise ValueError("Cannot place an obstacle on the start or goal.")

        cell.set_obstacle(value)

    def set_movement_cost(self, row, col, cost):
        if not self.is_valid_position(row, col):
            raise IndexError("Cell position is outside of grid.")

        if not isinstance(cost, int) or isinstance(cost, bool) or cost < 1:
            raise ValueError("Movement cost must be a positive integer.")

        cell = self.get_cell(row, col)

        if cell.is_obstacle:
            raise ValueError("Cannot assign movement cost to an obstacle.")

        cell.movement_cost = cost

    def generate_random_obstacles(self, density=0.30):
        # Validate obstacle density
        if not 0 <= density <= 1:
            raise ValueError("Density must be between 0 and 1.")

        rows = len(self.grid)
        cols = len(self.grid[0])

        #Remove existing obstacles
        for row in range(rows):
            for col in range(cols):
                self.set_obstacle(row, col, False)

        #Identify cells available for obstacles
        available_cells = []

        for row in range(rows):
            for col in range(cols):

                position = (row, col)

                if position == self.robot_start_position:
                    continue

                if position == self.robot_end_position:
                    continue

                available_cells.append(position)

        #Calculate number of obstacles
        obstacle_count = int(len(available_cells) * density)

        #Randomly select obstacle positions
        obstacle_positions = random.sample(
            available_cells,
            obstacle_count
        )

        #Place obstacles
        for row, col in obstacle_positions:
            self.set_obstacle(row, col, True)

        return obstacle_positions

   
        