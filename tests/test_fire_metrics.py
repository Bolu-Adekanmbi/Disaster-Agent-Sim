import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agent import NearestFireAgent
from moves import LEFT, RIGHT, Move, Suppress
from scene import World
from simulator import Simulator


class FireMetricsTests(unittest.TestCase):
    def load(self, rows):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / 'world.csv'
        path.write_text(''.join(','.join(row) + '\n' for row in rows), encoding='utf-8')
        return World('test', path)

    def counts(self, world):
        return world.get_world_size(), world.get_cells_on_fire(), world.get_cells_burned()

    def test_initialization_and_regeneration(self):
        world = World('empty')
        self.assertEqual(self.counts(world), (0, 0, 0))
        world = self.load(['Tfx', ' f '])
        self.assertEqual(self.counts(world), (6, 2, 1))
        world.generate_world(4, 3, 1, 25, rng=random.Random(3))
        self.assertEqual(self.counts(world), (12, 3, 0))
        with self.assertRaises(ValueError):
            world.generate_world(1, 1, 1, 100)
        self.assertEqual(self.counts(world), (12, 3, 0))

    def test_suppression_movement_and_invalid_actions(self):
        world = self.load(['Tfx'])
        for action in (Suppress('truck-1', (0, 2)), Move(LEFT, subject_id='truck-1'),
                       Suppress('missing', (0, 1))):
            self.assertFalse(world.update(action))
            self.assertEqual(self.counts(world), (3, 1, 1))
        self.assertTrue(world.update(Suppress('truck-1', (0, 1))))
        self.assertEqual(self.counts(world), (3, 0, 2))
        for direction in (RIGHT, RIGHT, LEFT, LEFT):
            self.assertTrue(world.update(Move(direction, subject_id='truck-1')))
            self.assertEqual(self.counts(world), (3, 0, 2))
        self.assertEqual(world.grid, [list('Txx')])

    def test_spread_counts_duplicate_targets_once(self):
        world = self.load(['f f'])
        world.spread_fire(1, random.Random(1))
        self.assertEqual(world.grid, [list('fff')])
        self.assertEqual(self.counts(world), (3, 3, 0))

    def test_planning_copy_has_independent_counts(self):
        world = self.load(['TfT f'])
        agent = NearestFireAgent()
        original = agent._next_action
        seen = []
        def observe(planned, truck_id):
            seen.append((planned.get_cells_on_fire(), planned.get_cells_burned()))
            return original(planned, truck_id)
        with patch.object(agent, '_next_action', side_effect=observe):
            agent.next_moves(world)
        self.assertEqual(seen, [(2, 0), (1, 1)])
        self.assertEqual(self.counts(world), (5, 2, 0))

    def test_completion_before_and_after_step(self):
        world = self.load(['Tx'])
        sim = Simulator()
        sim.add_world(world)
        with patch.object(sim.truck_agent, 'next_moves') as moves:
            sim.wildfire_step()
            self.assertTrue(sim.is_complete())
            self.assertEqual(sim.move_count, 0)
            moves.assert_not_called()
        world = self.load(['Tf '])
        sim = Simulator(fire_spread_probability=1)
        sim.add_world(world)
        self.assertFalse(sim.is_complete())
        sim.wildfire_step()
        self.assertTrue(sim.is_complete())
        self.assertEqual(self.counts(world), (3, 0, 1))
        for _ in range(3):
            sim.wildfire_step()
        self.assertEqual(sim.move_count, 1)
        self.assertEqual(world.grid, [list('Tx ')])
