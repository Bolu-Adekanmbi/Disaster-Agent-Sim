import copy
import heapq
import random

from moves import DOWN, LEFT, RIGHT, UP, Move, Suppress


class Actor:
    def __init__(self, name):
        self.name = name
        self.strategy = None

    def __str__(self):
        return self.name

    def next_move(self, world):
        if world:
            return Move(RIGHT)


class RandomTruckAgent:
    """Temporary controller that proposes one random action per truck."""

    def next_moves(self, world):
        actions = []
        for truck_id, truck in world.trucks.items():
            if random.choice((True, False)):
                actions.append(Move(random.choice((UP, DOWN, LEFT, RIGHT)), subject_id=truck_id))
            else:
                row, column = truck.location
                dr, dc = random.choice(tuple((dr, dc) for dr in (-1, 0, 1)
                                              for dc in (-1, 0, 1) if (dr, dc) != (0, 0)))
                actions.append(Suppress(truck_id, (row + dr, column + dc)))
        return actions


class NearestFireAgent:
    """Choose shortest routes to fires, accounting for earlier truck actions."""

    def next_moves(self, world):
        planned_world = copy.deepcopy(world)
        actions = []
        for truck_id in planned_world.trucks:
            action = self._next_action(planned_world, truck_id)
            if action is not None:
                actions.append(action)
                planned_world.update([action])
        return actions

    def _next_action(self, world, truck_id):
        grid = world.grid
        start = world.trucks[truck_id].location
        fires = [(r, c) for r, row in enumerate(grid)
                 for c, cell in enumerate(row) if cell == 'f']
        if not fires:
            return None

        # Map every legal suppression position to the fires it can reach.
        goals = {}
        for fire_row, fire_column in fires:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr, dc) == (0, 0):
                        continue
                    position = (fire_row + dr, fire_column + dc)
                    r, c = position
                    if (0 <= r < len(grid) and 0 <= c < len(grid[r])
                            and (position == start or grid[r][c] in (' ', 'x'))):
                        goals.setdefault(position, []).append((fire_row, fire_column))
        if not goals:
            return None

        def heuristic(position):
            r, c = position
            return min(abs(r - gr) + abs(c - gc) for gr, gc in goals)

        directions = (UP, LEFT, DOWN, RIGHT)
        # The path tuple records direction preferences and breaks ties at
        # every branch, independently of heap insertion order.
        frontier = [(heuristic(start), (), 0, start)]
        best_paths = {start: (0, ())}
        best_goal = None
        while frontier:
            estimate, path, distance, position = heapq.heappop(frontier)
            if best_goal is not None and estimate > best_goal[0]:
                break
            if best_paths.get(position) != (distance, path):
                continue
            for fire in goals.get(position, ()):
                candidate = (distance, fire, position, path)
                if best_goal is None or candidate < best_goal:
                    best_goal = candidate
            for index, direction in enumerate(directions):
                r = position[0] + direction.row_change
                c = position[1] + direction.column_change
                if not (0 <= r < len(grid) and 0 <= c < len(grid[r])):
                    continue
                if grid[r][c] not in (' ', 'x'):
                    continue
                neighbor = (r, c)
                next_path = path + (index,)
                next_distance = distance + 1
                if (next_distance, next_path) < best_paths.get(neighbor, (float('inf'), ())):
                    best_paths[neighbor] = (next_distance, next_path)
                    heapq.heappush(frontier, (next_distance + heuristic(neighbor), next_path,
                                              next_distance, neighbor))
        if best_goal is None:
            return None
        _, fire, _, path = best_goal
        if not path:
            return Suppress(truck_id, fire)
        return Move(directions[path[0]], subject_id=truck_id)
