import tempfile
import unittest
from pathlib import Path

from agent import NearestFireAgent
from moves import DOWN, LEFT, RIGHT, UP, Move, Suppress
from scene import World
from simulator import Simulator


class NearestFireTests(unittest.TestCase):
    def load(self, rows):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / 'world.csv'
        path.write_text(''.join(','.join(row) + '\n' for row in rows), encoding='utf-8')
        return World('test', path)

    def test_obstacles_make_visually_closer_fire_slower(self):
        world = self.load(['  #f   ', '  #    ', ' T#    ', '  #    ',
                           '  #    ', '       ', 'f      '])
        # The upper fire is closer geometrically but requires a long detour.
        self.assertEqual(NearestFireAgent().next_moves(world), [Move(DOWN, subject_id='truck-1')])

    def test_adjacent_and_diagonal_suppression_and_fire_tie(self):
        agent = NearestFireAgent()
        world = self.load(['f f', ' T ', ' f '])
        self.assertEqual(agent.next_moves(world), [Suppress('truck-1', (0, 0))])
        other = self.load(['T ', ' f'])
        self.assertEqual(agent.next_moves(other), [Suppress('truck-1', (1, 1))])

    def test_no_fire_or_reachable_fire(self):
        agent = NearestFireAgent()
        self.assertEqual(agent.next_moves(self.load(['T  '])), [])
        self.assertEqual(agent.next_moves(self.load(['T#f', '###'])), [])

    def test_suppression_position_tie(self):
        world = self.load(['  f  ', '  #  ', '  T  '])
        self.assertEqual(NearestFireAgent().next_moves(world), [Move(LEFT, subject_id='truck-1')])

    def test_fire_tie_and_multiple_trucks_can_target_same_fire(self):
        agent = NearestFireAgent()
        world = self.load(['f   f', '  #  ', '  T  '])
        self.assertEqual(agent.next_moves(world), [Move(LEFT, subject_id='truck-1')])
        world = self.load(['T    T', '   f  '])
        self.assertEqual(agent.next_moves(world), [Move(RIGHT, subject_id='truck-1'),
                                                   Move(LEFT, subject_id='truck-2')])

    def test_shortest_path_tie_at_multiple_branches(self):
        world = self.load(['###f#', '### #', '     ', ' T   '])
        agent = NearestFireAgent()
        self.assertEqual(agent.next_moves(world), [Move(UP, subject_id='truck-1')])
        world.update([Move(UP, subject_id='truck-1')])
        self.assertEqual(agent.next_moves(world), [Move(RIGHT, subject_id='truck-1')])

    def test_later_trucks_see_suppression_and_moves_without_mutating_world(self):
        agent = NearestFireAgent()
        world = self.load(['TfT f'])
        before = [row[:] for row in world.grid]
        self.assertEqual(agent.next_moves(world), [Suppress('truck-1', (0, 1)),
                                                   Move(RIGHT, subject_id='truck-2')])
        self.assertEqual(world.grid, before)
        self.assertEqual([t.location for t in world.trucks.values()], [(0, 0), (0, 2)])
        self.assertEqual([t.underlying_cell for t in world.trucks.values()], [' ', ' '])
        world = self.load(['TT  f', '#    '])
        self.assertEqual(agent.next_moves(world), [Move(RIGHT, subject_id='truck-2')])
        world = self.load(['TT  f', '#    '])
        # The second truck can move into the square vacated by the first.
        world.trucks = dict(reversed(list(world.trucks.items())))
        self.assertEqual(agent.next_moves(world), [Move(RIGHT, subject_id='truck-2'),
                                                   Move(RIGHT, subject_id='truck-1')])
        self.assertEqual(world.grid, [list('TT  f'), list('#    ')])

    def test_simulator_uses_nearest_fire_before_spreading(self):
        world = self.load(['Tf '])
        sim = Simulator(fire_spread_probability=1)
        sim.add_world(world)
        sim.wildfire_step()
        self.assertEqual(world.grid, [list('Tx ')])
        self.assertEqual(sim.move_count, 1)


if __name__ == '__main__':
    unittest.main()
