import math
import random
from agent import NearestFireAgent


class Simulator:
    def __init__(self, *, seed=None, fire_spread_probability=0.1):
        self.rng = random.Random(seed)
        self.fire_spread_probability = fire_spread_probability
        self.world = []
        self.actors = []
        self.current_world = None
        self.current_world_index = -1

        self.current_actor = None
        self.current_actor_index = -1

        self.world_count = 0
        self.actor_count = 0

        self.move_count = 0  # Might be better handled in the world class since we might end up with multiple worlds and actors in parallel with different move counts, but ok for now
        self.successful_move_count = 0
        self.truck_agent = NearestFireAgent()

    @property
    def fire_spread_probability(self):
        return self._fire_spread_probability

    @fire_spread_probability.setter
    def fire_spread_probability(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("fire spread probability must be a number")
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("fire spread probability must be between 0 and 1")
        self._fire_spread_probability = value

    def add_world(self, world):
        self.world.append(world)
        self.world_count += 1
        self.current_world_index = self.world_count - 1

        # Current world is the first world added to the simulator, if no other world is set
        if self.current_world is None:
            self.current_world = world

    def add_actor(self, actor):
        self.actors.append(actor)
        self.actor_count += 1
        self.current_actor_index = self.actor_count - 1

        # Current actor is the first actor added to the simulator, if no other actor is set
        if self.current_actor is None:
            self.current_actor = actor

    def set_current_world(self, world_index):
        self.current_world = self.world[world_index]
        self.current_world_index = world_index

    def set_current_actor(self, actor_index):
        self.current_actor = self.actors[actor_index]
        self.current_actor_index = actor_index

    def sim_step(self, world, actor):
        next_move = actor.next_move(world)
        self.move_count += 1
        if world.update(next_move):
            self.successful_move_count += 1

    def is_complete(self):
        return self.current_world is not None and self.current_world.get_cells_on_fire() == 0

    def wildfire_step(self):
        """Apply truck actions in order, then advance fire once."""
        if self.current_world is None:
            raise ValueError("Cannot advance without a current world")
        if self.is_complete():
            return
        moves = self.truck_agent.next_moves(self.current_world)
        self.current_world.update(moves)
        self.current_world.spread_fire(self.fire_spread_probability, self.rng)
        self.move_count += 1

    def print_world(self, world):
        world.print_world()
