import random

class MazeGenerator:

    def generate(self, environment):
        rows = environment.rows
        cols = environment.cols
        start = environment.robot_start_position
        goal = environment.robot_end_position

        if start is None or goal is None:
            raise ValueError("Start and Goal positions must be set.")

        #Clear previous obstacles and visualization
        for row in environment.grid:
            for cell in row:
                environment.set_obstacle(cell.row, cell.col, False)
                cell.is_visited = False
                cell.is_path = False

        #Create logical maze cells
        maze_rows = list(range(0, rows, 2))
        maze_cols = list(range(0, cols, 2))

        visited = set()
        open_cells = set()

        #Start at the first logical cell
        start_cell = (0, 0)

        stack = [start_cell]
        visited.add(start_cell)
        open_cells.add(start_cell)

        #Recursive Backtracking using an iterative stack
        while stack:

            current_row, current_col = stack[-1]

            neighbors = [
                (current_row - 2, current_col),
                (current_row + 2, current_col),
                (current_row, current_col - 2),
                (current_row, current_col + 2)
            ]

            #Keep only valid, unvisited neighbors
            neighbors = [
                (r, c) for r, c in neighbors
                if r in maze_rows
                and c in maze_cols
                and (r, c) not in visited
            ]

            if neighbors:
                #Randomly select a neighbor
                next_row, next_col = random.choice(neighbors)

                #Calculate the wall between both cells
                wall_row = (current_row + next_row) // 2
                wall_col = (current_col + next_col) // 2

                #Carve a passage
                open_cells.add((wall_row, wall_col))
                open_cells.add((next_row, next_col))

                visited.add((next_row, next_col))
                stack.append((next_row, next_col))

            else:

                #Backtrack when no neighbors remain
                stack.pop()

        #Connect arbitrary Start and Goal positions
        def connect_endpoint(endpoint):

            row, col = endpoint

            nearest_room = min(
                open_cells.intersection(
                    (r, c)
                    for r in maze_rows
                    for c in maze_cols
                ),
                key=lambda position:
                    abs(position[0] - row) +
                    abs(position[1] - col)
            )

            room_row, room_col = nearest_room

            #Connect vertically
            while row != room_row:
                open_cells.add((row, col))
                row += 1 if room_row > row else -1

            #Connect horizontally
            while col != room_col:
                open_cells.add((row, col))
                col += 1 if room_col > col else -1

            open_cells.add(endpoint)

        connect_endpoint(start)
        connect_endpoint(goal)

        #Convert uncarved cells into obstacles
        obstacles = []

        for row in range(rows):
            for col in range(cols):
                if (row, col) not in open_cells:
                    if (row, col) == start or (row, col) == goal:
                        continue

                    environment.set_obstacle(row, col, True)
                    obstacles.append((row, col))

        return obstacles