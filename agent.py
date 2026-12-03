import random

from moves import DOWN, LEFT, RIGHT, UP, Move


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
    """Temporary controller that proposes one random move per truck."""

    def next_moves(self, world):
        return [Move(random.choice((UP, DOWN, LEFT, RIGHT)), subject_id=truck_id)
                for truck_id in world.trucks]
