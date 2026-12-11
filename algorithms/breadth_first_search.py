from collections import deque
from time import perf_counter

from algorithms.pathfinding_strategy import PathfindingStrategy
from algorithms.pathfinding_result import PathfindingResult


class BFS(PathfindingStrategy):

    def search(self, environment):

        start = environment.robot_start_position
        goal = environment.robot_end_position

        if start is None or goal is None:
            raise ValueError("Start and goal positions must be set.")

        start_time = perf_counter()

        queue = deque([start])

        visited = {start}
        predecessors = {}
        visited_order = []

        #direction up, down, left, right
        directions = [ (-1, 0), (1, 0), (0, -1), (0, 1)]
        found = False

        while queue:
            current = queue.popleft()
            visited_order.append(current)

            if current == goal:
                found = True
                break

            row, col = current

            for row_change, col_change in directions:
                neighbor = (row + row_change, col + col_change)
                neighbor_row, neighbor_col = neighbor

                if not environment.is_valid_position(neighbor_row, neighbor_col):
                    continue

                if neighbor in visited:
                    continue

                cell = environment.get_cell(neighbor_row, neighbor_col)

                if cell.is_obstacle:
                    continue

                visited.add(neighbor)
                predecessors[neighbor] = current
                queue.append(neighbor)

        path = []

        if found:
            current = goal

            while current != start:
                path.append(current)
                current = predecessors[current]

            path.append(start)
            path.reverse()

        execution_time = perf_counter() - start_time

        return PathfindingResult(found=found, path=path, visited=visited_order,nodes_explored=len(visited_order),execution_time=execution_time)