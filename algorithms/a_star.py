import heapq
from time import perf_counter
from algorithms.pathfinding_strategy import PathfindingStrategy
from algorithms.pathfinding_result import PathfindingResult

class AStar(PathfindingStrategy):

    def heuristic(self, position, goal):
        row_distance = abs(position[0] - goal[0])
        col_distance = abs(position[1] - goal[1])

        return row_distance + col_distance

    def search(self, environment):
        start = environment.robot_start_position
        goal = environment.robot_end_position

        if start is None or goal is None:
            raise ValueError("Start and goal positions must be set.")

        start_time = perf_counter()
        priority_queue = [(self.heuristic(start, goal), 0, start[0], start[1])]
        distances = {start: 0}
        predecessors = {}
        visited = set()
        visited_order = []
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] 
        found = False

        while priority_queue:
            f_score, current_cost, row, col = heapq.heappop(priority_queue)
            current = (row, col)

            #Ignore outdated queue entries.
            if current_cost != distances.get(current):
                continue

            if current in visited:
                continue

            visited.add(current)
            visited_order.append(current)

            if current == goal:
                found = True
                break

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

                new_cost = current_cost + cell.movement_cost

                if new_cost < distances.get(neighbor, float("inf")):

                    distances[neighbor] = new_cost
                    predecessors[neighbor] = current

                    heuristic_cost = self.heuristic(neighbor, goal)
                    estimated_total_cost = new_cost + heuristic_cost

                    heapq.heappush(priority_queue, (estimated_total_cost, new_cost, neighbor_row, neighbor_col))

    #Reconstruct path.
        path = []

        if found:
            current = goal
            while current != start:
                path.append(current)
                current = predecessors[current]

            path.append(start)
            path.reverse()

        execution_time = perf_counter() - start_time
        total_cost = distances[goal] if found else None

        return PathfindingResult(found=found, path=path, visited=visited_order, nodes_explored=len(visited_order), execution_time=execution_time, total_cost=total_cost)