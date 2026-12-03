import random
import tempfile
import unittest
from pathlib import Path

from agent import RandomTruckAgent
from moves import DOWN, LEFT, RIGHT, UP, Direction, Move
from scene import World
from simulator import Simulator


class TruckTests(unittest.TestCase):
    def load(self, rows):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / 'world.csv'
        path.write_text(''.join(','.join(row) + '\n' for row in rows), encoding='utf-8')
        return World('test', path)

    def assert_synced(self, world):
        positions = {truck.location for truck in world.trucks.values()}
        visible = {(r, c) for r, row in enumerate(world.grid)
                   for c, cell in enumerate(row) if cell == 'T'}
        self.assertEqual(positions, visible)
        self.assertEqual(len(positions), len(world.trucks))

    def test_ids_for_loaded_and_generated_worlds(self):
        world = self.load([' T ', 'T T'])
        self.assertEqual({key: truck.location for key, truck in world.trucks.items()},
                         {'truck-1': (0, 1), 'truck-2': (1, 0), 'truck-3': (1, 2)})
        world.generate_world(5, 4, 4, 10, rng=random.Random(3))
        positions = sorted(truck.location for truck in world.trucks.values())
        self.assertEqual(list(world.trucks), [f'truck-{i}' for i in range(1, 5)])
        self.assertEqual([truck.location for truck in world.trucks.values()], positions)
        self.assert_synced(world)

    def test_burned_cell_restored_and_sequential_collisions(self):
        world = self.load(['Tx T '])
        results = world.update([Move(RIGHT, subject_id='truck-1'),
                                Move(LEFT, subject_id='truck-2'),
                                Move(RIGHT, subject_id='truck-1')])
        self.assertEqual(results, [True, True, False])
        self.assertEqual(world.grid, [list(' TT  ')])
        self.assertEqual(world.trucks['truck-1'].underlying_cell, 'x')
        self.assertTrue(world.update(Move(LEFT, subject_id='truck-1')))
        self.assertEqual(world.grid, [list('TxT  ')])
        self.assert_synced(world)

    def test_invalid_moves_do_not_change_state(self):
        world = self.load(['Tf', 'Tx'])
        before = [row[:] for row in world.grid]
        for move in (Move(UP, subject_id='truck-1'), Move(RIGHT, subject_id='truck-1'),
                     Move(DOWN, subject_id='truck-1'), Move(LEFT, subject_id='missing'),
                     Move(RIGHT, 2, 'truck-2'),
                     Move(Direction('diagonal', 1, 1, 'diagonal'), subject_id='truck-1')):
            self.assertFalse(world.update(move))
            self.assertEqual(world.grid, before)
            self.assertEqual(world.trucks['truck-1'].location, (0, 0))
            self.assert_synced(world)

    def test_placeholder_and_turn_order(self):
        multiple = self.load(['T T T'])
        moves = RandomTruckAgent().next_moves(multiple)
        self.assertEqual([move.subject_id for move in moves], list(multiple.trucks))
        self.assertTrue(all(move.direction in (UP, DOWN, LEFT, RIGHT) for move in moves))
        world = self.load(['fT '])
        moves = RandomTruckAgent().next_moves(world)
        self.assertEqual([move.subject_id for move in moves], ['truck-1'])
        self.assertIn(moves[0].direction, (UP, DOWN, LEFT, RIGHT))
        sim = Simulator(fire_spread_probability=1)
        sim.add_world(world)
        sim.truck_agent.next_moves = lambda world: [Move(RIGHT, subject_id='truck-1')]
        sim.wildfire_step()
        self.assertEqual(world.grid, [list('ffT')])
        self.assertEqual(world.trucks['truck-1'].location, (0, 2))
        self.assert_synced(world)


if __name__ == '__main__':
    unittest.main()
