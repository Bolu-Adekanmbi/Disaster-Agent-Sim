import random
import tempfile
import unittest
from pathlib import Path

from agent import RandomTruckAgent
from moves import DOWN, LEFT, RIGHT, UP, Direction, Move, Suppress
from unittest.mock import patch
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
        self.assertTrue(all(isinstance(move, (Move, Suppress)) for move in moves))
        world = self.load(['fT '])
        moves = RandomTruckAgent().next_moves(world)
        self.assertEqual([move.subject_id for move in moves], ['truck-1'])
        self.assertIsInstance(moves[0], (Move, Suppress))
        sim = Simulator(fire_spread_probability=1)
        sim.add_world(world)
        sim.truck_agent.next_moves = lambda world: [Move(RIGHT, subject_id='truck-1')]
        sim.wildfire_step()
        self.assertEqual(world.grid, [list('ffT')])
        self.assertEqual(world.trucks['truck-1'].location, (0, 2))
        self.assert_synced(world)

    def test_suppress_each_adjacent_fire_while_surrounded(self):
        for row in range(3):
            for column in range(3):
                if (row, column) == (1, 1):
                    continue
                with self.subTest(target=(row, column)):
                    world = self.load(['fff', 'fTf', 'fff'])
                    self.assertTrue(world.update(Suppress('truck-1', (row, column))))
                    self.assertEqual(world.grid[row][column], 'x')
                    self.assertEqual(world.trucks['truck-1'].location, (1, 1))
                    self.assert_synced(world)

    def test_invalid_suppression(self):
        world = self.load(['T f', ' xf', 'fff'])
        before = [row[:] for row in world.grid]
        for subject, target in [('missing', (1, 0)), ('truck-1', (-1, 0)),
                                ('truck-1', (0, 3)), ('truck-1', (2, 0)),
                                ('truck-1', (0, 0)), ('truck-1', (0, 1)),
                                ('truck-1', (1, 1)), ('truck-1', (True, 1)),
                                ('truck-1', (0,)), ('truck-1', None)]:
            with self.subTest(subject=subject, target=target):
                self.assertFalse(world.update(Suppress(subject, target)))
                self.assertEqual(world.grid, before)
                self.assert_synced(world)

    def test_one_action_per_truck_and_sequential_actions(self):
        world = self.load(['T fT'])
        actions = [Move(RIGHT, subject_id='truck-1'), Suppress('truck-1', (0, 2)),
                   Suppress('truck-2', (0, 2)), Move(LEFT, subject_id='truck-2')]
        self.assertEqual(world.update(actions), [True, False, True, False])
        self.assertEqual(world.grid, [list(' TxT')])
        self.assert_synced(world)
        world = self.load(['Tf '])
        self.assertEqual(world.update([Move(LEFT, subject_id='truck-1'),
                                       Suppress('truck-1', (0, 1))]), [False, False])
        self.assertEqual(world.grid, [list('Tf ')])

    def test_random_agent_chooses_action_then_direction_or_target(self):
        world = self.load(['T T'])
        with patch('agent.random.choice', side_effect=[True, RIGHT, False, (-1, 1)]) as choice:
            actions = RandomTruckAgent().next_moves(world)
        self.assertEqual(actions, [Move(RIGHT, subject_id='truck-1'), Suppress('truck-2', (-1, 3))])
        self.assertEqual(choice.call_args_list[0].args[0], (True, False))
        self.assertEqual(choice.call_args_list[1].args[0], (UP, DOWN, LEFT, RIGHT))
        self.assertEqual(choice.call_args_list[2].args[0], (True, False))
        self.assertEqual(set(choice.call_args_list[3].args[0]),
                         {(r, c) for r in (-1, 0, 1) for c in (-1, 0, 1)} - {(0, 0)})

    def test_suppression_before_fire_spread_and_burned_cell_stays_burned(self):
        world = self.load(['Tf '])
        sim = Simulator(fire_spread_probability=1)
        sim.add_world(world)
        sim.truck_agent.next_moves = lambda world: [Suppress('truck-1', (0, 1))]
        sim.wildfire_step()
        self.assertEqual(world.grid, [list('Tx ')])
        self.assertTrue(world.update(Move(RIGHT, subject_id='truck-1')))
        self.assertTrue(world.update(Move(RIGHT, subject_id='truck-1')))
        self.assertEqual(world.grid, [list(' xT')])


if __name__ == '__main__':
    unittest.main()
