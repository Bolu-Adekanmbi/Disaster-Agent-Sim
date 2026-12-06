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
