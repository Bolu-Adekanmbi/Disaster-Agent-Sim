import tempfile
import unittest
from pathlib import Path

from scene import World
from simulator import Simulator


class FireSpreadTests(unittest.TestCase):
    def world(self, rows):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "world.csv"
        path.write_text("".join(",".join(row) + "\n" for row in rows), encoding="utf-8")
        return World("fire", path)

    def simulator(self, world, probability=1, seed=4):
        simulator = Simulator(seed=seed, fire_spread_probability=probability)
        simulator.add_world(world)
        simulator.truck_agent.next_moves = lambda world: []
        return simulator

    def test_one_cell_per_source_and_new_fire_waits(self):
        world = self.world(["f   "])
        simulator = self.simulator(world)
        simulator.wildfire_step()
        self.assertEqual(world.grid, [list("ff  ")])
        simulator.wildfire_step()
        self.assertEqual(world.grid, [list("fff ")])
        simulator.wildfire_step()
        self.assertEqual(world.grid, [list("ffff")])

    def test_edge_spread_all_directions(self):
        for rows, expected in ((["f "], ["ff"]), ([" f"], ["ff"]),
                               (["f", " "], ["f", "f"]), ([" ", "f"], ["f", "f"])):
            with self.subTest(rows=rows):
                world = self.world(rows)
                self.simulator(world).wildfire_step()
                self.assertEqual(world.grid, [list(row) for row in expected])

    def test_trucks_burned_and_other_cells_do_not_ignite(self):
        world = self.world(["T x", " f ", "# T"])
        self.simulator(world).wildfire_step()
        self.assertEqual((world.grid[0][0], world.grid[0][2], world.grid[2][0], world.grid[2][2]),
                         ("T", "x", "#", "T"))
        self.assertEqual(sum(row.count("f") for row in world.grid), 2)
        blocked = self.world(["Tfx"])
        self.simulator(blocked).wildfire_step()
        self.assertEqual(blocked.grid, [list("Tfx")])

    def test_probability_is_configurable_and_checked(self):
        world = self.world(["f "])
        simulator = self.simulator(world, 0)
        simulator.wildfire_step()
        self.assertEqual(world.grid, [list("f ")])
        simulator.fire_spread_probability = 1
        simulator.wildfire_step()
        self.assertEqual(world.grid, [list("ff")])
        for value in (-0.1, 1.1, float('nan')):
            with self.assertRaises(ValueError):
                simulator.fire_spread_probability = value

    def test_saved_grid_seed_and_full_turn_sequence_are_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'world.csv'
            path.write_text(' , , , , \n , ,f, , \n , , , , \n', encoding='utf-8')
            def run(seed):
                world = World('loaded', path)
                simulator = self.simulator(world, 0.3, seed)
                states = []
                for _ in range(8):
                    simulator.wildfire_step()
                    states.append([row[:] for row in world.grid])
                return states
            self.assertEqual(run(42), run(42))
            self.assertNotEqual(run(42), run(43))
            self.assertNotEqual(run(42)[0], run(42)[-1])


if __name__ == '__main__':
    unittest.main()
